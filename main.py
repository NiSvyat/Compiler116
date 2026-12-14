import tkinter as tk
from tkinter import ttk, filedialog
from pathlib import Path
from compiler.lexer import Lexer, LexError
from compiler.parser import Parser, ParseError
from compiler.poliz import Generator
from compiler.interpreter import Interpreter, ExecutionError, display
from compiler.semantic import SemanticAnalyzer, SemanticError
from compiler.derivation import derive, production_text, export_text, RULES

def main():
    root=tk.Tk(); root.title('Compiler116 v0.6.0'); root.geometry('1050x650')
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
    syntax=ttk.Treeview(right,show='tree'); right.add(syntax,text='Дерево разбора')
    deriv_frame=ttk.Frame(right); right.add(deriv_frame,text='Цепочка вывода')
    deriv=tk.Text(deriv_frame,wrap='none',state='disabled'); deriv.grid(row=0,column=0,sticky='nsew'); deriv_frame.rowconfigure(0,weight=1); deriv_frame.columnconfigure(0,weight=1)
    for axis in ('x','y'):
        scroll=ttk.Scrollbar(deriv_frame,orient='horizontal' if axis=='x' else 'vertical',command=getattr(deriv,axis+'view')); scroll.grid(row=1 if axis=='x' else 0,column=0 if axis=='x' else 1,sticky='ew' if axis=='x' else 'ns'); deriv.configure(**{axis+'scrollcommand':scroll.set})
    sem_frame=ttk.Frame(right); right.add(sem_frame,text='Семантика / TI / TOP / стек')
    sem_text=tk.Text(sem_frame,wrap='none',state='disabled'); sem_text.pack(side='left',fill='both',expand=True)
    sem_scroll=ttk.Scrollbar(sem_frame,command=sem_text.yview); sem_scroll.pack(side='right',fill='y'); sem_text.configure(yscrollcommand=sem_scroll.set)
    pol_frame=ttk.Frame(right); right.add(pol_frame,text='ПОЛИЗ')
    pol_text=tk.Text(pol_frame,wrap='none',state='disabled'); pol_text.pack(fill='both',expand=True)
    run_frame=ttk.Frame(right); right.add(run_frame,text='Выполнение')
    ttk.Label(run_frame,text='Входные данные (через пробел):').pack(anchor='w')
    input_text=ttk.Entry(run_frame); input_text.pack(fill='x')
    run_text=tk.Text(run_frame,wrap='none',state='disabled'); run_text.pack(fill='both',expand=True)
    machine=None
    def show_run():
        run_text.configure(state='normal'); run_text.delete('1.0','end')
        if machine is not None:
            run_text.insert('end','Вывод: '+ ' '.join(machine.output)+'\n\n'+machine.export())
        run_text.configure(state='disabled'); right.select(run_frame)
    def start_run():
        nonlocal machine
        analyze(True,True,True)
        if last_pol is None: return False
        machine=Interpreter(last_pol,input_text.get().split()); show_run(); status.set('Готов к выполнению'); return True
    def execute(single=False):
        if machine is None and not start_run(): return
        try:
            if single: machine.step()
            else: machine.run()
            status.set('Выполнение завершено' if machine.halted else f'Следующая команда: {machine.pc}')
        except ExecutionError as e: status.set('Ошибка выполнения: '+str(e))
        show_run()
    def export_run():
        if machine is None: status.set('Нет трассировки'); return
        p=filedialog.asksaveasfilename(defaultextension='.txt')
        if p:
            try: Path(p).write_text(machine.export(),encoding='utf-8')
            except OSError as e: status.set(str(e))
    last_pol=None
    def show_pol(text):
        pol_text.configure(state='normal'); pol_text.delete('1.0','end'); pol_text.insert('1.0',text); pol_text.configure(state='disabled')
    def export_pol():
        if last_pol is None: status.set('Сначала сформируйте ПОЛИЗ'); return
        p=filedialog.asksaveasfilename(defaultextension='.txt')
        if p:
            try: Path(p).write_text(last_pol.export(),encoding='utf-8'); status.set('ПОЛИЗ экспортирован')
            except OSError as e: status.set(str(e))
    last_sem=None
    def show_sem(text):
        sem_text.configure(state='normal'); sem_text.delete('1.0','end'); sem_text.insert('1.0',text); sem_text.configure(state='disabled')
    def export_sem():
        if last_sem is None: status.set('Сначала выполните успешный семантический анализ'); return
        p=filedialog.asksaveasfilename(defaultextension='.txt')
        if p:
            try: Path(p).write_text(last_sem.export(),encoding='utf-8'); status.set('Семантика экспортирована')
            except OSError as e: status.set(str(e))
    last_tree=None
    def show_derivation(text):
        deriv.configure(state='normal'); deriv.delete('1.0','end'); deriv.insert('1.0',text); deriv.configure(state='disabled')
    def export():
        if last_tree is None: status.set('Сначала выполните синтаксический анализ'); return
        p=filedialog.asksaveasfilename(defaultextension='.txt')
        if p:
            try: Path(p).write_text(export_text(last_tree),encoding='utf-8'); status.set('Результаты экспортированы')
            except OSError as e: status.set(str(e))
    def show_node(node,parent=''):
        item=syntax.insert(parent,'end',text=node.name,open=parent=='')
        for child in node.children: show_node(child,item)
    status=tk.StringVar(value='Готов к анализу'); ttk.Label(root,textvariable=status).pack(fill='x')
    def analyze(parse=False, semantic=False, poliz=False):
        nonlocal last_tree, last_sem, last_pol, machine
        machine=None
        last_pol=None; show_pol('')
        last_sem=None; show_sem('')
        last_tree=None; show_derivation('')
        syntax.delete(*syntax.get_children())
        for tree in views: tree.delete(*tree.get_children())
        lexer=Lexer()
        try: tokens=lexer.scan(editor.get('1.0','end-1c'))
        except LexError as e: status.set(str(e)); return
        for t in tokens: views[0].insert('', 'end',values=(repr(t.text) if t.text=='\n' else t.text,t.table,t.index,t.line,t.column,'' if t.value is None else t.value))
        for k,tab in lexer.tables.items():
            for i,s in enumerate(tab,1): views[k].insert('','end',values=(i,repr(s) if s=='\n' else s))
        status.set(f'Лексический анализ завершён: {len(tokens)} лексем')
        if parse:
            try: tree=Parser().parse(tokens)
            except ParseError as e: status.set('Синтаксическая ошибка: '+str(e)); return
            try: steps=derive(tree)
            except RecursionError: status.set('Слишком глубокое дерево для вывода'); return
            last_tree=tree
            show_derivation('\n'.join(f'{j}: '+(f'[{n}] ⇒ ' if n else '')+v for j,(n,v) in enumerate(steps))+'\n\nПРОДУКЦИИ\n'+'\n'.join(production_text(i) for i in range(1,len(RULES)+1)))
            show_node(tree); right.select(syntax)
            status.set('Лексический и синтаксический анализ завершены успешно')
            if semantic:
                analyzer=SemanticAnalyzer()
                try: analyzer.analyze(tree)
                except SemanticError as e:
                    show_sem(analyzer.export()+'\n\nОшибка: '+str(e)); right.select(sem_frame); status.set('Семантическая ошибка: '+str(e)); return
                last_sem=analyzer; show_sem(analyzer.export()); right.select(sem_frame); status.set('Семантический анализ завершён успешно')
                if poliz:
                    last_pol=Generator().generate(tree); show_pol(last_pol.export()); right.select(pol_frame); status.set('ПОЛИЗ сформирован')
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
    for label,cmd in [('Открыть',load),('Сохранить',save),('Лексический анализ',analyze),('Синтаксический анализ',lambda: analyze(True)),('Экспорт разбора',export),('Семантический анализ',lambda: analyze(True,True)),('Экспорт семантики',export_sem)]: ttk.Button(bar,text=label,command=cmd).pack(side='left',padx=4,pady=4)
    bar2=ttk.Frame(root); bar2.pack(fill='x',before=pane)
    ttk.Button(bar2,text='Генерация ПОЛИЗа',command=lambda: analyze(True,True,True)).pack(side='left')
    ttk.Button(bar2,text='Экспорт ПОЛИЗа',command=export_pol).pack(side='left')
    for label,cmd in [('Начать',start_run),('Выполнить',lambda: execute()),('Шаг',lambda: execute(True)),('Экспорт трассы',export_run)]: ttk.Button(bar2,text=label,command=cmd).pack(side='left')
    editor.insert('1.0','begin\nvar x, y : int;\n;\nenter x y;\ndispl x plus y\nend')
    def edited(event):
        nonlocal last_tree, last_sem, last_pol, machine
        if editor.edit_modified():
            last_tree=None; last_sem=None; last_pol=None; machine=None; editor.edit_modified(False)
    editor.edit_modified(False); editor.bind('<<Modified>>',edited)
    root.mainloop()
if __name__=='__main__': main()
