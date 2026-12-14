import re
import tkinter as tk
from tkinter import ttk
from compiler.lexer import TW

PATTERN = re.compile(r'\{[^}]*\}?|[A-Za-z][A-Za-z0-9]*|(?:[0-9]+|\.[0-9]+)[A-Za-z0-9.]*(?:[Ee][+-][0-9]+)?|[;,:\[\]()/~]')

class Editor(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.gutter=tk.Canvas(self,width=48,highlightthickness=0)
        self.text=tk.Text(self,undo=True,wrap='none',font=('TkFixedFont',11),padx=6,pady=4)
        y=ttk.Scrollbar(self,command=self.scroll); x=ttk.Scrollbar(self,orient='horizontal',command=self.text.xview)
        self.text.configure(yscrollcommand=lambda a,b:(y.set(a,b),self.redraw()),xscrollcommand=x.set)
        self.gutter.grid(row=0,column=0,sticky='ns'); self.text.grid(row=0,column=1,sticky='nsew'); y.grid(row=0,column=2,sticky='ns'); x.grid(row=1,column=1,sticky='ew')
        self.rowconfigure(0,weight=1); self.columnconfigure(1,weight=1)
        self.text.bind('<Configure>',lambda e:self.redraw(),add='+')
        self.gutter.bind('<MouseWheel>',lambda e:self.scroll('scroll',-1 if e.delta>0 else 1,'units'))
        self.gutter.bind('<Button-4>',lambda e:self.scroll('scroll',-1,'units')); self.gutter.bind('<Button-5>',lambda e:self.scroll('scroll',1,'units'))
        self.theme(False)
    def scroll(self,*args): self.text.yview(*args); self.redraw()
    def redraw(self):
        self.gutter.delete('all'); idx=self.text.index('@0,0')
        while True:
            info=self.text.dlineinfo(idx)
            if info is None: break
            self.gutter.create_text(40,info[1]+info[3]/2,anchor='e',text=idx.split('.')[0],fill=self.line_color,font='TkFixedFont')
            nxt=self.text.index(idx+' +1line linestart')
            if nxt==idx or self.text.compare(nxt,'>=','end'): break
            idx=nxt
    def theme(self,dark):
        bg,fg,gutter=('#202630','#e5e7eb','#303846') if dark else ('#ffffff','#182230','#edf1f5')
        self.line_color='#aab4c3' if dark else '#64748b'
        self.text.configure(bg=bg,fg=fg,insertbackground=fg,selectbackground='#426baf',selectforeground='white'); self.gutter.configure(bg=gutter)
        for tag,color in {'keyword':'#93b4ff' if dark else '#1749a0','number':'#f5bb77' if dark else '#96520b','comment':'#94c6a4' if dark else '#39734c','delimiter':fg}.items(): self.text.tag_configure(tag,foreground=color)
        self.text.tag_configure('error',background='#a32638',foreground='white'); self.redraw()
    def highlight(self):
        for tag in ('keyword','number','comment','delimiter'): self.text.tag_remove(tag,'1.0','end')
        for m in PATTERN.finditer(self.text.get('1.0','end-1c')):
            s=m.group(); tag='comment' if s.startswith('{') else 'keyword' if s in TW else 'number' if s[0].isdigit() or s.startswith('.') else 'delimiter' if len(s)==1 and not s.isalpha() else None
            if tag: self.text.tag_add(tag,f'1.0+{m.start()}c',f'1.0+{m.end()}c')
        self.redraw()
