import tkinter as tk
from tkinter import ttk, filedialog
from pathlib import Path
from compiler.lexer import Lexer, LexError

def main():
    root=tk.Tk(); root.title('Compiler116 — лексический анализатор'); root.geometry('1050x650')
    bar=ttk.Frame(root); bar.pack(fill='x')
    pane=ttk.Panedwindow(root,orient='horizontal'); pane.pack(fill='both',expand=True)
    editor=tk.Text(pane,undo=True,wrap='none'); pane.add(editor,weight=1)
    right=ttk.Notebook(pane); pane.add(right,weight=1)
    views=[]
    for name,cols in [('Лексемы',('Текст','Таблица','Индекс','Строка','Столбец','Значение')),('TW',('Индекс','Текст')),('TL',('Индекс','Текст')),('TN',('Индекс','Текст')),('TI',('Индекс','Текст'))]:
        frame=ttk.Frame(right); right.add(frame,text=name)
        tree=ttk.Treeview(frame,columns=cols,show='headings'); scroll=ttk.Scrollbar(frame,command=tree.yview); tree.configure(yscrollcommand=scroll.set)
        scroll.pack(side='right',fill='y'); tree.pack(fill='both',expand=True)
        for c in cols: tree.heading(c,text=c); tree.column(c,width=75)
        views.append(tree)
    status=tk.StringVar(value='Готов к анализу'); ttk.Label(root,textvariable=status).pack(fill='x')
    def analyze():
        for tree in views: tree.delete(*tree.get_children())
        lexer=Lexer()
        try: tokens=lexer.scan(editor.get('1.0','end-1c'))
        except LexError as e: status.set(str(e)); return
        for t in tokens: views[0].insert('', 'end',values=(repr(t.text) if t.text=='\n' else t.text,t.table,t.index,t.line,t.column,'' if t.value is None else t.value))
        for k,tab in lexer.tables.items():
            for i,s in enumerate(tab,1): views[k].insert('','end',values=(i,repr(s) if s=='\n' else s))
        status.set(f'Лексический анализ завершён: {len(tokens)} лексем')
    def load():
        p=filedialog.askopenfilename()
        if p:
            try: s=Path(p).read_text(encoding='utf-8-sig'); editor.delete('1.0','end'); editor.insert('1.0',s)
            except (OSError,UnicodeError) as e: status.set(str(e))
    def save():
        p=filedialog.asksaveasfilename(defaultextension='.txt')
        if p:
            try: Path(p).write_text(editor.get('1.0','end-1c'),encoding='utf-8')
            except OSError as e: status.set(str(e))
    for label,cmd in [('Открыть',load),('Сохранить',save),('Лексический анализ',analyze)]: ttk.Button(bar,text=label,command=cmd).pack(side='left',padx=4,pady=4)
    editor.insert('1.0','begin\nvar x, y : int;\n;\nenter x y;\ndispl x plus y\nend')
    root.mainloop()
if __name__=='__main__': main()
