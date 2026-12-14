"""Контекстные проверки по дереву рекурсивного спуска."""
from dataclasses import dataclass

class SemanticError(ValueError): pass

@dataclass
class Symbol:
    index: int
    name: str
    type: str | None = None
    address: int | None = None

NUMERIC = ('int', 'float')
TOP = {}
for a in NUMERIC:
    for b in NUMERIC:
        for op in ('plus','min','mult','/'):
            TOP[op,a,b] = 'float' if op == '/' or 'float' in (a,b) else 'int'
        for op in ('NE','EQ','LT','LE','GT','GE'):
            TOP[op,a,b] = 'bool'
for op in ('and','or','EQ','NE'):
    TOP[op,'bool','bool'] = 'bool'

def first_token(node):
    if node.token: return node.token
    return first_token(node.children[0])

def compatible(target, source):
    return target == source or (target,source) == ('float','int')

class SemanticAnalyzer:
    def analyze(self, tree):
        self.symbols = {}
        self.stack = []
        self.trace = []
        self.types = {}
        self.initialized = set()
        self.next_address = 0
        def collect(n):
            if n.token and n.token.table == 4:
                t=n.token
                self.symbols.setdefault(t.text, Symbol(t.index,t.text))
            for c in n.children: collect(c)
        collect(tree)
        for n in tree.children:
            if n.name == 'описание': self.declaration(n)
            elif n.name == 'оператор': self.statement(n)
        return self

    def fail(self,n,msg):
        t=first_token(n)
        raise SemanticError(f'{t.line}:{t.column}: {msg}')

    def record(self,action): self.trace.append((action,tuple(self.stack)))
    def push(self,v,action):
        self.stack.append(v); self.record(action)
    def symbol(self,n,read=False):
        name=first_token(n).text; s=self.symbols[name]
        if s.type is None: self.fail(n,f'Переменная {name} не объявлена')
        if read and name not in self.initialized: self.fail(n,f'Переменная {name} может быть не инициализирована')
        return s

    def declaration(self,n):
        pending=[]
        for c in n.children:
            if c.name=='идентификатор': pending.append(c)
            elif c.name=='тип':
                typ=first_token(c).text
                for ident in pending:
                    s=self.symbols[first_token(ident).text]
                    if s.type is not None: self.fail(ident,f'Повторное объявление {s.name}')
                    s.type=typ; s.address=self.next_address; self.next_address+=1
                pending=[]

    def expression(self,n):
        self.eval_type(n)
        typ=self.stack.pop(); self.record(f'Тип выражения: {typ}; снять результат')
        return typ

    def eval_type(self,n):
        c=n.children
        if n.name in ('выражение','операнд','слагаемое'):
            self.eval_type(c[0])
            for i in range(1,len(c),2):
                op=c[i].name; self.push(op,f'Операция {op}')
                self.eval_type(c[i+1])
                b=self.stack.pop(); self.stack.pop(); a=self.stack.pop()
                typ=TOP.get((op,a,b))
                if typ is None: self.fail(c[i],f'Операция {op} недопустима для {a}, {b}')
                self.push(typ,f'{a} {op} {b} → {typ}')
        elif n.name=='множитель':
            if c[0].name=='~':
                self.push('~','Унарная операция ~'); self.eval_type(c[1]); a=self.stack.pop(); self.stack.pop()
                if a!='bool': self.fail(c[0],'Операция ~ требует bool')
                self.push('bool','~ bool → bool')
            elif c[0].name=='(': self.eval_type(c[1])
            else: self.eval_type(c[0])
        elif n.name=='идентификатор':
            s=self.symbol(n,True); self.push(s.type,f'{s.name}: {s.type}')
        elif n.name=='число':
            t=first_token(n); typ='int' if isinstance(t.value,int) else 'float'; self.push(typ,f'{t.text}: {typ}')
        elif n.name=='логическая_константа': self.push('bool',f'{first_token(n).text}: bool')
        else: raise AssertionError(n.name)
        self.types[id(n)]=self.stack[-1]

    def assignment(self,n):
        ident,_,expr=n.children; s=self.symbol(ident); typ=self.expression(expr)
        if not compatible(s.type,typ): self.fail(ident,f'Нельзя присвоить {typ} переменной типа {s.type}')
        self.initialized.add(s.name)

    def condition(self,n):
        if self.expression(n)!='bool': self.fail(n,'Условие должно иметь тип bool')

    def statement(self,n):
        if n.name=='оператор': return self.statement(n.children[0])
        c=n.children
        if n.name=='присваивания': self.assignment(n)
        elif n.name=='составной':
            for child in c:
                if child.name=='оператор': self.statement(child)
        elif n.name=='ввода':
            for child in c[1:]: self.initialized.add(self.symbol(child).name)
        elif n.name=='вывода':
            for child in c:
                if child.name=='выражение': self.expression(child)
        elif n.name=='условный':
            self.condition(c[1]); before=self.initialized.copy(); self.statement(c[3]); yes=self.initialized.copy()
            self.initialized=before.copy()
            if len(c)==7: self.statement(c[5])
            self.initialized &= yes
        elif n.name=='условного_цикла':
            self.condition(c[1]); before=self.initialized.copy(); self.statement(c[3]); self.initialized=before
        elif n.name=='фиксированного_цикла':
            s=self.symbol(c[1].children[0])
            if s.type!='int': self.fail(c[1],'Счётчик for должен иметь тип int')
            self.assignment(c[1])
            if self.expression(c[3])!='int': self.fail(c[3],'Граница for должна иметь тип int')
            before=self.initialized.copy(); self.statement(c[5]); self.initialized=before
        else: raise AssertionError(n.name)

    def export(self):
        rows=['TI: индекс | имя | описан | тип | адрес']
        rows += [f'{s.index} | {s.name} | {int(s.type is not None)} | {s.type or "—"} | {s.address if s.address is not None else "—"}' for s in self.symbols.values()]
        rows += ['','TOP: операция | тип 1 | тип 2 | результат']
        rows += [' | '.join((*key,value)) for key,value in sorted(TOP.items())]
        rows += ['','Семантический стек (вершина справа)']
        rows += [f'{i}. {action}: [{", ".join(stack)}]' for i,(action,stack) in enumerate(self.trace,1)]
        return '\n'.join(rows)
