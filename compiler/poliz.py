"""Генерация ПОЛИЗа по проверенному дереву. Метки и индексы таблиц с 1."""
from dataclasses import dataclass
from .lexer import TL
from .semantic import SemanticAnalyzer, first_token

OPS = TL + ('plus','min','mult','or','and','NE','EQ','LT','LE','GT','GE',':=','!','!F','R','W','.')

@dataclass(frozen=True)
class Instruction:
    table: int
    index: int
    text: str
    value: object = None

@dataclass(frozen=True)
class Program:
    code: tuple
    symbols: tuple
    constants: tuple
    def export(self):
        rows=['Позиция | (n,k) | Элемент']
        rows += [f'{i} | ({x.table},{x.index}) | {x.text}' for i,x in enumerate(self.code,1)]
        rows += ['', 'TI (включая временные): индекс | имя | тип | адрес']
        rows += [f'{i} | {name} | {typ} | {addr}' for i,name,typ,addr in self.symbols]
        rows += ['', 'TN: индекс | значение'] + [f'{i} | {v}' for i,v in enumerate(self.constants,1)]
        rows += ['', 'TL ПОЛИЗа: индекс | операция'] + [f'{i} | {s!r}' for i,s in enumerate(OPS,1)]
        return '\n'.join(rows)

class Generator:
    def generate(self, tree):
        sem=SemanticAnalyzer().analyze(tree)
        self.code=[]; self.symbols=[(s.index,s.name,s.type,s.address) for s in sem.symbols.values()]; self.constants=[]
        def collect(n):
            if n.token and n.token.table==3:
                t=n.token
                while len(self.constants)<t.index: self.constants.append(None)
                self.constants[t.index-1]=t.value
            for c in n.children: collect(c)
        collect(tree)
        for n in tree.children:
            if n.name=='оператор': self.statement(n)
        self.op('.')
        assert all(x.table!=0 or 1<=x.index<=len(self.code) for x in self.code)
        return Program(tuple(self.code),tuple(self.symbols),tuple(self.constants))
    @property
    def free(self): return len(self.code)+1
    def emit(self,n,k,text,value=None): self.code.append(Instruction(n,k,text,value))
    def op(self,s): self.emit(2,OPS.index(s)+1,s)
    def label(self,p=0):
        pos=self.free; self.emit(0,p,str(p)); return pos
    def patch(self,pos): self.code[pos-1]=Instruction(0,self.free,str(self.free))
    def var(self,n,address=False):
        t=first_token(n); self.ref(t.index,t.text,address)
    def ref(self,i,name,address=False): self.emit(5 if address else 4,i,('&' if address else '')+name)
    def one(self):
        for i,v in enumerate(self.constants,1):
            if type(v) is int and v==1: break
        else: self.constants.append(1); i=len(self.constants)
        self.emit(3,i,'1',1)
    def expr(self,n):
        c=n.children
        if n.name in ('выражение','операнд','слагаемое'):
            self.expr(c[0])
            for i in range(1,len(c),2): self.expr(c[i+1]); self.op(c[i].name)
        elif n.name=='множитель':
            if c[0].name=='~': self.expr(c[1]); self.op('~')
            elif c[0].name=='(': self.expr(c[1])
            else: self.expr(c[0])
        elif n.name=='идентификатор': self.var(n)
        elif n.name in ('число','логическая_константа'):
            t=first_token(n); self.emit(t.table,t.index,t.text,t.value if t.table==3 else t.text=='true')
        else: raise AssertionError(n.name)
    def statement(self,n):
        c=n.children
        if n.name=='оператор': self.statement(c[0])
        elif n.name=='составной':
            for x in c:
                if x.name=='оператор': self.statement(x)
        elif n.name=='присваивания': self.var(c[0],True); self.expr(c[2]); self.op(':=')
        elif n.name=='ввода':
            for x in c[1:]: self.var(x,True); self.op('R')
        elif n.name=='вывода':
            for x in c:
                if x.name=='выражение': self.expr(x); self.op('W')
        elif n.name=='условный':
            self.expr(c[1]); p=self.label(); self.op('!F'); self.statement(c[3])
            if len(c)==7:
                q=self.label(); self.op('!'); self.patch(p); self.statement(c[5]); self.patch(q)
            else: self.patch(p)
        elif n.name=='условного_цикла':
            start=self.free; self.expr(c[1]); p=self.label(); self.op('!F'); self.statement(c[3]); self.label(start); self.op('!'); self.patch(p)
        elif n.name=='фиксированного_цикла':
            self.statement(c[1]); ident=c[1].children[0]
            i=len(self.symbols)+1; name=f'$limit{i}'; self.symbols.append((i,name,'int',i-1))
            self.ref(i,name,True); self.expr(c[3]); self.op(':=')
            start=self.free; self.var(ident); self.ref(i,name); self.op('LE'); p=self.label(); self.op('!F')
            self.statement(c[5]); self.var(ident,True); self.var(ident); self.one(); self.op('plus'); self.op(':='); self.label(start); self.op('!'); self.patch(p)
        else: raise AssertionError(n.name)
