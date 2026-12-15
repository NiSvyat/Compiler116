import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import re
from gui.editor import Editor
from pathlib import Path
from compiler.lexer import Lexer, LexError
from compiler.parser import Parser, ParseError
from compiler.poliz import Generator
from compiler.interpreter import Interpreter, ExecutionError, display
from compiler.semantic import SemanticAnalyzer, SemanticError
from compiler.derivation import derive, production_text, export_text, RULES

def main(test_hook=None):
    root=tk.Tk(); root.title('Compiler116 v1.0.0'); root.geometry('1250x780'); root.minsize(850,550)
    bar=ttk.Frame(root); bar.pack(fill='x')
    pane=ttk.Panedwindow(root,orient='horizontal'); pane.pack(fill='both',expand=True)
    editor_panel=Editor(pane); editor=editor_panel.text; pane.add(editor_panel,weight=1)
    right=ttk.Notebook(pane); pane.add(right,weight=2)
    lex_frame=ttk.Frame(right); right.add(lex_frame,text='Лексика'); lex_tabs=ttk.Notebook(lex_frame); lex_tabs.pack(fill='both',expand=True)
    views=[]
    for name,cols in [('Лексемы',('Текст','Таблица','Индекс','Строка','Столбец','Значение')),('TW',('Индекс','Текст')),('TL',('Индекс','Текст')),('TN',('Индекс','Текст')),('TI',('Индекс','Текст'))]:
        frame=ttk.Frame(lex_tabs); lex_tabs.add(frame,text=name)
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
    def table(parent, cols):
        frame=ttk.Frame(parent); frame.pack(fill='both',expand=True)
        tree=ttk.Treeview(frame,columns=cols,show='headings',height=6)
        y=ttk.Scrollbar(frame,command=tree.yview); x=ttk.Scrollbar(frame,orient='horizontal',command=tree.xview)
        tree.configure(yscrollcommand=y.set,xscrollcommand=x.set)
        tree.grid(row=0,column=0,sticky='nsew'); y.grid(row=0,column=1,sticky='ns'); x.grid(row=1,column=0,sticky='ew'); frame.rowconfigure(0,weight=1); frame.columnconfigure(0,weight=1)
        for c in cols: tree.heading(c,text=c); tree.column(c,width=100)
        return tree
    pol_table=table(pol_frame,('Позиция','n','k','Команда'))
    run_frame=ttk.Frame(right); right.add(run_frame,text='Выполнение')
    ttk.Label(run_frame,text='Входные данные (через пробел):').pack(anchor='w')
    input_text=ttk.Entry(run_frame); input_text.pack(fill='x')
    run_info=tk.StringVar(value='Нет активного выполнения'); ttk.Label(run_frame,textvariable=run_info).pack(anchor='w')
    current_cmd=tk.StringVar(value=''); ttk.Label(run_frame,textvariable=current_cmd).pack(anchor='w')
    split=ttk.Panedwindow(run_frame,orient='horizontal'); split.pack(fill='both',expand=True)
    left=ttk.Labelframe(split,text='Память'); split.add(left,weight=2); memory_table=table(left,('Адрес','Имя','Тип','Значение'))
    stack_frame=ttk.Labelframe(split,text='Стек (вершина сверху)'); split.add(stack_frame,weight=1); stack_table=table(stack_frame,('Позиция','Значение'))
    ttk.Label(run_frame,text='Консоль вывода').pack(anchor='w')
    run_text=tk.Text(run_frame,height=6,wrap='word',state='disabled'); run_text.pack(fill='both',expand=True)
    trace_frame=ttk.Frame(right); right.add(trace_frame,text='Трасса'); trace_table=table(trace_frame,('Шаг','PC','Команда','Следующий PC','Стек'))
    machine=None; running=False; job=None; run_error=''; shown_steps=0
    def clear_table(t): t.delete(*t.get_children())
    def stop():
        nonlocal running,job
        running=False
        if job is not None: root.after_cancel(job); job=None
    def show_run(select=True):
        nonlocal shown_steps
        clear_table(memory_table); clear_table(stack_table)
        run_text.configure(state='normal'); run_text.delete('1.0','end')
        pol_table.selection_remove(*pol_table.selection())
        if machine is not None:
            for name,typ,addr in machine.symbols.values(): memory_table.insert('','end',values=(addr,name,typ,display(machine.memory[addr])))
            for i in reversed(range(len(machine.stack))): stack_table.insert('','end',values=(i,display(machine.stack[i])))
            run_text.insert('end','\n'.join(machine.output)+('\nОшибка: '+run_error if run_error else ''))
            for i,r in enumerate(machine.trace[shown_steps:],shown_steps+1): trace_table.insert('','end',values=(i,r.position,r.command,r.next_position,', '.join(map(display,r.stack))))
            shown_steps=len(machine.trace)
            if shown_steps: trace_table.see(trace_table.get_children()[-1])
            run_info.set(f'Шагов: {shown_steps} | '+('Ошибка' if run_error else 'Завершено' if machine.halted else f'Следующая команда: {machine.pc}'))
            current_cmd.set('Следующий элемент ПОЛИЗа: '+machine.program.code[machine.pc-1].text if not machine.halted and 1<=machine.pc<=len(machine.program.code) else '')
            if not machine.halted and pol_table.exists(str(machine.pc)): pol_table.selection_set(str(machine.pc)); pol_table.see(str(machine.pc))
        else:
            clear_table(trace_table); shown_steps=0; run_info.set('Нет активного выполнения'); current_cmd.set('')
        run_text.configure(state='disabled')
        if select: right.select(run_frame)
    def start_run():
        nonlocal machine,run_error
        stop(); analyze(True,True,True)
        if last_pol is None: return False
        machine=Interpreter(last_pol,input_text.get().split()); run_error=''; show_run(); status.set('Готов к выполнению'); return True
    def tick(single=False):
        nonlocal job,running,run_error
        job=None
        try:
            for _ in range(1 if single else 100):
                if machine.halted: break
                machine.step()
            status.set('Выполнение завершено' if machine.halted else f'Следующая команда: {machine.pc}')
        except ExecutionError as e: run_error=str(e); status.set('Ошибка выполнения: '+run_error)
        show_run(False)
        if running and not machine.halted: job=root.after(15,tick)
        else: running=False
    def execute(single=False):
        nonlocal running
        if editor.edit_modified(): edited()
        if running: return
        if machine is None and not start_run(): return
        if machine.halted: status.set('Для повторного запуска нажмите «Начать»'); return
        right.select(run_frame); running=not single; tick(single)
    def pause():
        stop(); status.set('Выполнение приостановлено')
    def export_run():
        if machine is None: status.set('Нет трассировки'); return
        p=filedialog.asksaveasfilename(defaultextension='.txt')
        if p:
            try: Path(p).write_text(machine.export(),encoding='utf-8')
            except OSError as e: status.set(str(e))
    last_pol=None
    def show_pol(text):
        clear_table(pol_table)
        if last_pol is not None:
            for i,x in enumerate(last_pol.code,1): pol_table.insert('','end',iid=str(i),values=(i,x.table,x.index,x.text))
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
        stop(); machine=None; show_run(False)
        last_pol=None; show_pol('')
        last_sem=None; show_sem('')
        last_tree=None; show_derivation('')
        syntax.delete(*syntax.get_children())
        for tree in views: tree.delete(*tree.get_children())
        lexer=Lexer()
        try: tokens=lexer.scan(editor.get('1.0','end-1c'))
        except LexError as e: status.set('Лексическая ошибка: '+str(e)); return
        for t in tokens: views[0].insert('', 'end',values=(repr(t.text) if t.text=='\n' else t.text,t.table,t.index,t.line,t.column,'' if t.value is None else t.value))
        for k,tab in lexer.tables.items():
            for i,s in enumerate(tab,1): views[k].insert('','end',values=(i,repr(s) if s=='\n' else s))
        right.select(lex_frame); status.set(f'Лексический анализ завершён: {len(tokens)} лексем')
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
    def theme(dark):
        style=ttk.Style(root); style.theme_use('clam')
        bg,fg,field=('#303846','#e5e7eb','#202630') if dark else ('#edf1f5','#182230','#ffffff')
        style.configure('.',background=bg,foreground=fg,fieldbackground=field); style.configure('Treeview',background=field,fieldbackground=field,foreground=fg); style.map('Treeview',background=[('selected','#426baf')],foreground=[('selected','white')]); style.map('TButton',background=[('active','#64748b')]); style.configure('TNotebook.Tab',padding=(7,5)); root.configure(bg=bg)
        for w in (deriv,sem_text,run_text): w.configure(bg=field,fg=fg,insertbackground=fg)
        editor_panel.theme(dark)
    menu=tk.Menu(root); root.config(menu=menu)
    def submenu(name,items):
        m=tk.Menu(menu,tearoff=False); menu.add_cascade(label=name,menu=m)
        for label,cmd in items: m.add_command(label=label,command=cmd)
    submenu('Файл',[('Открыть',load),('Сохранить как',save),('Экспорт разбора',export),('Экспорт семантики',export_sem),('Экспорт ПОЛИЗа',export_pol),('Экспорт трассы',export_run)])
    submenu('Анализ',[('Лексический',analyze),('Синтаксический',lambda:analyze(True)),('Семантический',lambda:analyze(True,True)),('Генерация ПОЛИЗа',lambda:analyze(True,True,True))])
    submenu('Выполнение',[('Начать',start_run),('Выполнить',execute),('Шаг',lambda:execute(True)),('Пауза',pause)])
    submenu('Вид',[('Светлая тема',lambda:theme(False)),('Тёмная тема',lambda:theme(True))])
    for label,cmd in [('Открыть',load),('Сохранить',save),('Лексика',analyze),('Синтаксис',lambda:analyze(True)),('Семантика',lambda:analyze(True,True)),('ПОЛИЗ',lambda:analyze(True,True,True)),('Начать',start_run),('Выполнить',execute),('Шаг',lambda:execute(True)),('Пауза',pause)]: ttk.Button(bar,text=label,command=cmd).pack(side='left',padx=2,pady=5)
    editor.insert('1.0','begin\n    var x, y : int;;\n    enter x y;\n    displ x plus y\nend')
    def edited(event=None):
        nonlocal last_tree,last_sem,last_pol,machine
        if editor.edit_modified():
            stop(); last_tree=None; last_sem=None; last_pol=None; machine=None; show_run(False); show_pol(''); show_sem(''); show_derivation(''); clear_table(syntax)
            for t in views: clear_table(t)
            editor.tag_remove('error','1.0','end'); editor.edit_modified(False); editor_panel.highlight(); status.set('Текст изменён — требуется анализ')
    def mark_error(*args):
        editor.tag_remove('error','1.0','end'); m=re.search(r'(\d+):(\d+):',status.get())
        if m:
            line,col=map(int,m.groups()); pos=f'{line}.{max(0,col-1)}'; editor.tag_add('error',pos,pos+'+1c'); editor.see(pos)
    status.trace_add('write',mark_error)
    editor.edit_modified(False); editor.bind('<<Modified>>',edited); editor_panel.highlight(); theme(False)
    root.bind('<Control-o>',lambda e:load()); root.bind('<Control-s>',lambda e:save()); root.bind('<F5>',lambda e:execute()); root.bind('<F10>',lambda e:execute(True))
    root.protocol('WM_DELETE_WINDOW',lambda:(stop(),root.destroy()))
    if test_hook: root.after_idle(lambda:test_hook(root,editor,input_text,start_run,execute,pause,lambda:machine,theme))
    root.mainloop()
if __name__=='__main__': main()
