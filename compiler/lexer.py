"""Сканер варианта 116. Таблицы TW=1, TL=2, TN=3, TI=4."""
from dataclasses import dataclass
import re
import math

TW = tuple('begin end var int float bool assign if then else for val do while next enter displ true false NE EQ LT LE GT GE plus min or mult and'.split())
TL = (';', ',', ':', '[', ']', '(', ')', '/', '~', '\n')
LETTER = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
DIGIT = '0123456789'
REAL = re.compile(r'(?:[0-9]+[Ee][+-]?[0-9]+|[0-9]*\.[0-9]+(?:[Ee][+-]?[0-9]+)?)')
INTEGER = [(re.compile(p), b, suffix) for p,b,suffix in [(r'[01]+[Bb]',2,True),(r'[0-7]+[Oo]',8,True),(r'[0-9][0-9A-Fa-f]*[Hh]',16,True),(r'[0-9]+[Dd]?',10,False)]]

@dataclass(frozen=True)
class Token:
    text: str
    table: int
    index: int
    line: int
    column: int
    value: object = None

class LexError(ValueError):
    pass

class Lexer:
    def scan(self, source):
        source = source.replace('\r\n','\n').replace('\r','\n')
        self.tables = {1:list(TW),2:list(TL),3:[],4:[]}
        self.tokens = []
        i=0; line=1; col=1
        def advance():
            nonlocal i,line,col
            if source[i]=='\n': line+=1; col=1
            else: col+=1
            i+=1
        def emit(s,t,l,c,v=None):
            tab=self.tables[t]
            if s not in tab: tab.append(s)
            self.tokens.append(Token(s,t,tab.index(s)+1,l,c,v))
        def fail(msg,l,c):
            raise LexError(f'{l}:{c}: {msg}')
        while i<len(source):
            ch=source[i]; start=i; l=line; c=col
            if ch in ' \t': advance(); continue
            if ch=='{':
                advance()
                while i<len(source) and source[i]!='}':
                    # Сохраняем переводы строк как потенциальные разделители.
                    if source[i]=='\n': emit('\n',2,line,col)
                    advance()
                if i==len(source): fail('Незакрытый комментарий',l,c)
                advance(); continue
            if ch in LETTER:
                while i<len(source) and source[i] in LETTER+DIGIT: advance()
                s=source[start:i]; emit(s,1 if s in TW else 4,l,c); continue
            if ch in DIGIT or ch=='.':
                while i<len(source):
                    a=source[i]
                    if a in LETTER+DIGIT+'.' or (a in '+-' and i>start and source[i-1] in 'Ee'): advance()
                    else: break
                s=source[start:i]; v=None
                try:
                    if REAL.fullmatch(s):
                        v=float(s)
                        if not math.isfinite(v): fail('Число вне диапазона float',l,c)
                    else:
                        for pattern,base,suffix in INTEGER:
                            if pattern.fullmatch(s):
                                v=int(s[:-1] if suffix or s[-1] in 'Dd' else s,base); break
                except (ValueError,OverflowError): fail('Некорректное число: '+s,l,c)
                if v is None: fail('Некорректное число: '+s,l,c)
                emit(s,3,l,c,v); continue
            if ch in TL: emit(ch,2,l,c); advance(); continue
            fail('Недопустимый символ: '+repr(ch),l,c)
        return self.tokens
