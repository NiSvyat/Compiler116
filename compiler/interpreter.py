"""Стековая машина ПОЛИЗа. Позиции команд с 1, адреса памяти с 0."""
from dataclasses import dataclass
import math
import operator
from .lexer import Lexer, LexError
from .poliz import OPS

class ExecutionError(ValueError): pass

@dataclass(frozen=True)
class Address:
    index: int

@dataclass(frozen=True)
class Label:
    position: int

@dataclass(frozen=True)
class Step:
    position: int
    command: str
    next_position: int
    stack: tuple
    memory: tuple
    output: tuple

def display(v):
    if isinstance(v, Address): return f'&TI[{v.index}]'
    if isinstance(v, Label): return f'→{v.position}'
    if type(v) is bool: return str(v).lower()
    return '—' if v is None else str(v)

class Interpreter:
    def __init__(self, program, inputs=(), max_steps=10000):
        self.program=program; self.inputs=iter(inputs); self.max_steps=max_steps
        self.symbols={i:(name,typ,addr) for i,name,typ,addr in program.symbols}
        self.memory=[None]*len(self.symbols); self.stack=[]; self.output=[]; self.trace=[]
        self.pc=1; self.halted=False
    def pop(self):
        if not self.stack: raise ExecutionError('Стек пуст')
        return self.stack.pop()
    def symbol(self,i):
        if i not in self.symbols: raise ExecutionError('Неизвестный индекс TI')
        return self.symbols[i]
    def store(self,a,v):
        if not isinstance(a,Address): raise ExecutionError('Ожидался адрес')
        name,typ,addr=self.symbol(a.index)
        if typ=='float' and type(v) is int: v=float(v)
        if type(v) is not {'int':int,'float':float,'bool':bool}[typ]: raise ExecutionError(f'Несовместимый тип для {name}')
        if type(v) is float and not math.isfinite(v): raise ExecutionError('Переполнение float')
        self.memory[addr]=v
    def read(self,a):
        if not isinstance(a,Address): raise ExecutionError('Ожидался адрес ввода')
        name,typ,_=self.symbol(a.index)
        try: s=next(self.inputs).strip()
        except StopIteration: raise ExecutionError(f'Недостаточно входных данных: {name}') from None
        if typ=='bool':
            if s not in ('true','false'): raise ExecutionError(f'Ожидалось true или false: {name}')
            v=s=='true'
        else:
            sign=-1 if s.startswith('-') else 1
            raw=s[1:] if s.startswith(('-','+')) else s
            try: tokens=Lexer().scan(raw)
            except LexError: raise ExecutionError(f'Некорректное число: {s}') from None
            if len(tokens)!=1 or tokens[0].table!=3 or tokens[0].text!=raw: raise ExecutionError(f'Некорректное число: {s}')
            v=sign*tokens[0].value
        self.store(a,v)
    def jump(self,label):
        if not isinstance(label,Label) or not 1<=label.position<=len(self.program.code): raise ExecutionError('Некорректная метка')
        self.pc=label.position
    def step(self):
        if self.halted: return None
        pos=self.pc
        try:
            if len(self.trace)>=self.max_steps: raise ExecutionError('Превышен лимит команд')
            if not 1<=pos<=len(self.program.code): raise ExecutionError('Выход за границы ПОЛИЗа')
            x=self.program.code[pos-1]; self.pc+=1
            if x.table==0: self.stack.append(Label(x.index))
            elif x.table==1: self.stack.append(x.value)
            elif x.table==3: self.stack.append(self.program.constants[x.index-1])
            elif x.table==5: self.symbol(x.index); self.stack.append(Address(x.index))
            elif x.table==4:
                name,_,addr=self.symbol(x.index); v=self.memory[addr]
                if v is None: raise ExecutionError(f'Переменная {name} не инициализирована')
                self.stack.append(v)
            elif x.table==2:
                op=OPS[x.index-1]
                if op=='.':
                    if self.stack: raise ExecutionError('Стек не пуст при завершении')
                    self.halted=True
                elif op==':=': v=self.pop(); self.store(self.pop(),v)
                elif op=='R': self.read(self.pop())
                elif op=='W': self.output.append(display(self.pop()))
                elif op=='!': self.jump(self.pop())
                elif op=='!F':
                    label=self.pop(); cond=self.pop()
                    if type(cond) is not bool: raise ExecutionError('Условие не bool')
                    if not cond: self.jump(label)
                elif op=='~': self.stack.append(not self.pop())
                else:
                    b=self.pop(); a=self.pop()
                    funcs={'plus':operator.add,'min':operator.sub,'mult':operator.mul,'/':operator.truediv,'EQ':operator.eq,'NE':operator.ne,'LT':operator.lt,'LE':operator.le,'GT':operator.gt,'GE':operator.ge,'and':operator.and_,'or':operator.or_}
                    if op not in funcs: raise ExecutionError(f'Неизвестная операция {op}')
                    v=funcs[op](a,b)
                    if type(v) is float and not math.isfinite(v): raise ExecutionError('Переполнение float')
                    self.stack.append(v)
            else: raise ExecutionError('Неизвестная таблица')
        except (ExecutionError,ArithmeticError,IndexError,TypeError) as e:
            self.halted=True
            raise ExecutionError(f'ПОЛИЗ {pos}: '+('Деление на ноль' if isinstance(e,ZeroDivisionError) else str(e))) from None
        record=Step(pos,x.text,self.pc,tuple(self.stack),tuple(self.memory),tuple(self.output)); self.trace.append(record); return record
    def run(self):
        while not self.halted: self.step()
        return self.output
    def export(self):
        rows=['Шаг | Позиция | Команда | Следующая | Стек | Память | Вывод']
        for i,s in enumerate(self.trace,1):
            rows.append(f'{i} | {s.position} | {s.command} | {s.next_position} | '+', '.join(map(display,s.stack))+' | '+', '.join(f'{name}={display(s.memory[addr])}' for name,_,addr in self.symbols.values())+' | '+', '.join(s.output))
        return '\n'.join(rows)
