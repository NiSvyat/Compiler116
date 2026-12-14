"""Рекурсивный спуск для варианта 116; дерево конкретного синтаксиса."""
from dataclasses import dataclass
from .lexer import Token

@dataclass(frozen=True)
class Node:
    name: str
    children: tuple = ()
    token: Token | None = None

class ParseError(ValueError):
    pass

class Parser:
    def parse(self, tokens):
        self.tokens = list(tokens)
        self.i = 0
        try:
            result = self.program()
            self.skip_lines()
            if self.peek(): self.fail('конец текста')
            return result
        except RecursionError as exc:
            raise ParseError('Слишком глубокая вложенность конструкций') from exc

    def peek(self):
        return self.tokens[self.i] if self.i < len(self.tokens) else None

    def skip_lines(self):
        while self.peek() and self.peek().text == '\n': self.i += 1

    def look(self, offset=0):
        j = self.i
        while j < len(self.tokens):
            t = self.tokens[j]
            if t.text != '\n':
                if offset == 0: return t
                offset -= 1
            j += 1
        return None

    def at(self, *words):
        t = self.look()
        return t is not None and t.text in words

    def fail(self, expected):
        t = self.look()
        if t: raise ParseError(f'{t.line}:{t.column}: ожидалось {expected}, получено {t.text!r}')
        raise ParseError(f'Конец текста: ожидалось {expected}')

    def take(self, *words, table=None, lines=True):
        if lines: self.skip_lines()
        t = self.peek()
        if t is None or (words and t.text not in words) or (table is not None and t.table != table):
            self.fail(' / '.join(words) if words else {3:'число',4:'идентификатор'}[table])
        self.i += 1
        return Node(t.text if t.text != '\n' else 'перевод строки', token=t)

    def identifier(self): return Node('идентификатор',(self.take(table=4),))

    def program(self):
        c = [self.take('begin'), self.item()]
        while self.at(';'):
            c.extend((self.take(';'), self.item()))
        c.append(self.take('end'))
        return Node('программа',tuple(c))

    def item(self):
        return self.declaration() if self.at('var') else self.statement()

    def declaration(self):
        c = [self.take('var')]
        while self.look() and self.look().table == 4:
            c.append(self.identifier())
            while self.at(','): c.extend((self.take(','),self.identifier()))
            c.extend((self.take(':'),Node('тип',(self.take('int','float','bool'),)),self.take(';')))
        return Node('описание',tuple(c))

    def statement(self):
        t = self.look()
        if t is None: self.fail('оператор')
        methods = {'[':self.compound,'if':self.conditional,'for':self.fixed,'while':self.loop,'enter':self.input_stmt,'displ':self.output_stmt}
        if t.table == 4: n = self.assignment()
        elif t.text in methods: n = methods[t.text]()
        else: self.fail('оператор')
        return Node('оператор',(n,))

    def compound(self):
        c = [self.take('['),self.statement()]
        while True:
            # Переводы строк у границ блока и рядом с ':' — форматирование.
            if self.at(']'): break
            if self.at(':'): c.append(self.take(':'))
            elif self.peek() and self.peek().text == '\n': c.append(self.take('\n',lines=False))
            else: self.fail(': / перевод строки / ]')
            c.append(self.statement())
        c.append(self.take(']'))
        return Node('составной',tuple(c))

    def assignment(self): return Node('присваивания',(self.identifier(),self.take('assign'),self.expression()))

    def conditional(self):
        c = [self.take('if'),self.expression(),self.take('then'),self.statement()]
        if self.at('else'): c.extend((self.take('else'),self.statement()))
        c.append(self.take('end'))
        return Node('условный',tuple(c))

    def fixed(self): return Node('фиксированного_цикла',(self.take('for'),self.assignment(),self.take('val'),self.expression(),self.take('do'),self.statement()))
    def loop(self): return Node('условного_цикла',(self.take('while'),self.expression(),self.take('do'),self.statement(),self.take('next')))

    def input_stmt(self):
        c = [self.take('enter'),self.identifier()]
        while self.peek() and self.peek().table == 4: c.append(self.identifier())
        return Node('ввода',tuple(c))

    def output_stmt(self):
        c = [self.take('displ'),self.expression()]
        while self.at(','): c.extend((self.take(','),self.expression()))
        return Node('вывода',tuple(c))

    def binary(self,name,child,ops):
        c = [child()]
        while self.at(*ops): c.extend((self.take(*ops),child()))
        return Node(name,tuple(c))

    def expression(self): return self.binary('выражение',self.operand,('NE','EQ','LT','LE','GT','GE'))
    def operand(self): return self.binary('операнд',self.term,('plus','min','or'))
    def term(self): return self.binary('слагаемое',self.factor,('mult','/','and'))
    def factor(self):
        t = self.look()
        if t is None: self.fail('множитель')
        if t.table == 4: c = (self.identifier(),)
        elif t.table == 3: c = (Node('число',(self.take(table=3),)),)
        elif self.at('true','false'): c = (Node('логическая_константа',(self.take('true','false'),)),)
        elif self.at('~'): c = (self.take('~'),self.factor())
        elif self.at('('): c = (self.take('('),self.expression(),self.take(')'))
        else: self.fail('множитель')
        return Node('множитель',c)
