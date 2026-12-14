"""Нумерованная КС-грамматика над токенами и левосторонний вывод."""
from dataclasses import dataclass
from .parser import Node

# Нетерминалы в угловых скобках, терминалы в кавычках при отображении.
def N(s): return '<'+s+'>'
RULES=[]
def rule(lhs,*alternatives):
    for rhs in alternatives: RULES.append((N(lhs),tuple(rhs.split()) if rhs else ()))
rule('программа','begin <элемент> <хвост_программы> end')
rule('элемент','<описание>','<оператор>')
rule('хвост_программы','; <элемент> <хвост_программы>','')
rule('описание','var <группы>')
rule('группы','<идентификатор> <имена> : <тип> ; <группы>','')
rule('имена',', <идентификатор> <имена>','')
rule('тип','int','float','bool')
rule('оператор',*(N(x) for x in ('составной','присваивания','условный','фиксированного_цикла','условного_цикла','ввода','вывода')))
rule('составной','[ <оператор> <хвост_блока> ]')
rule('хвост_блока','<разделитель> <оператор> <хвост_блока>','')
rule('разделитель',':','NL')
rule('присваивания','<идентификатор> assign <выражение>')
rule('условный','if <выражение> then <оператор> <иначе> end')
rule('иначе','else <оператор>','')
rule('фиксированного_цикла','for <присваивания> val <выражение> do <оператор>')
rule('условного_цикла','while <выражение> do <оператор> next')
rule('ввода','enter <идентификатор> <хвост_ввода>')
rule('хвост_ввода','<идентификатор> <хвост_ввода>','')
rule('вывода','displ <выражение> <хвост_вывода>')
rule('хвост_вывода',', <выражение> <хвост_вывода>','')
for lhs,child,tail,op,ops in [('выражение','операнд','хвост_отношения','отношение','NE EQ LT LE GT GE'),('операнд','слагаемое','хвост_сложения','сложение','plus min or'),('слагаемое','множитель','хвост_умножения','умножение','mult / and')]:
    rule(lhs,f'{N(child)} {N(tail)}'); rule(tail,f'{N(op)} {N(child)} {N(tail)}',''); rule(op,*ops.split())
rule('множитель','<идентификатор>','<число>','<логическая_константа>','~ <множитель>','( <выражение> )')
rule('логическая_константа','true','false')
rule('идентификатор','ID'); rule('число','NUM')
RULES=tuple(RULES)
INDEX={r:i for i,r in enumerate(RULES,1)}

def production_text(i):
    lhs,rhs=RULES[i-1]; return f'{i}. {lhs} → '+(' '.join(rhs) or 'ε')

@dataclass(frozen=True)
class Symbol:
    name:str
    children:tuple=()
    value:str|None=None

def nt(name,*children): return Symbol(N(name),tuple(children))
def convert(node):
    if node.token is not None:
        t=node.token; return Symbol('ID' if t.table==4 else 'NUM' if t.table==3 else 'NL' if t.text=='\n' else t.text,value=t.text)
    name=node.name; c=[convert(x) for x in node.children]
    def tail(label,items,width,wrap=lambda x:x):
        result=nt(label)
        for i in range(len(items)-width,-1,-width): result=nt(label,*wrap(items[i:i+width]),result)
        return result
    if name=='программа':
        item=lambda x:nt('элемент',x)
        return nt(name,c[0],item(c[1]),tail('хвост_программы',c[2:-1],2,lambda x:[x[0],item(x[1])]),c[-1])
    if name=='описание':
        groups=[]; i=1
        while i<len(c):
            first=c[i]; i+=1; names=[]
            while c[i].name==',': names.extend(c[i:i+2]); i+=2
            groups.append((first,tail('имена',names,2),*c[i:i+3])); i+=3
        g=nt('группы')
        for group in reversed(groups): g=nt('группы',*group,g)
        return nt(name,c[0],g)
    if name=='составной': return nt(name,c[0],c[1],tail('хвост_блока',c[2:-1],2,lambda x:[nt('разделитель',x[0]),x[1]]),c[-1])
    if name=='условный': return nt(name,*c[:4],nt('иначе',*c[4:-1]),c[-1])
    if name=='ввода': return nt(name,*c[:2],tail('хвост_ввода',c[2:],1))
    if name=='вывода': return nt(name,*c[:2],tail('хвост_вывода',c[2:],2))
    if name in ('выражение','операнд','слагаемое'):
        label,op={'выражение':('хвост_отношения','отношение'),'операнд':('хвост_сложения','сложение'),'слагаемое':('хвост_умножения','умножение')}[name]
        return nt(name,c[0],tail(label,c[1:],2,lambda x:[nt(op,x[0]),x[1]]))
    return nt(name,*c)

def derive(tree):
    """Возвращает (номер продукции, сентенциальная форма); 0 — старт."""
    form=[convert(tree)]; steps=[(0,form[0].name)]
    while True:
        i=next((i for i,s in enumerate(form) if s.name.startswith('<')),None)
        if i is None: return steps
        s=form[i]; number=INDEX[(s.name,tuple(x.name for x in s.children))]
        form[i:i+1]=s.children
        steps.append((number,' '.join(x.name for x in form) or 'ε'))

def tree_text(tree):
    lines=[]; stack=[(tree,0)]
    while stack:
        node,depth=stack.pop(); lines.append('  '*depth+node.name)
        stack.extend((child,depth+1) for child in reversed(node.children))
    return '\n'.join(lines)

def export_text(tree):
    steps=derive(tree)
    return 'ДЕРЕВО РАЗБОРА\n'+tree_text(tree)+'\n\nПРОДУКЦИИ\n'+'\n'.join(production_text(i) for i in range(1,len(RULES)+1))+'\n\nЛЕВОСТОРОННИЙ ВЫВОД\n'+'\n'.join(f'{j}: '+(f'[{n}] ⇒ ' if n else '')+s for j,(n,s) in enumerate(steps))+'\n'
