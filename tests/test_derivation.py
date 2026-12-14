import unittest
from compiler.lexer import Lexer
from compiler.parser import Parser
from compiler.derivation import derive, RULES, export_text

class DerivationTests(unittest.TestCase):
    def check(self,source):
        tree=Parser().parse(Lexer().scan(source)); steps=derive(tree)
        form=['<программа>']
        for n,s in steps[1:]:
            i=next(i for i,x in enumerate(form) if x.startswith('<'))
            lhs,rhs=RULES[n-1]; self.assertEqual(form[i],lhs)
            form[i:i+1]=rhs; self.assertEqual(' '.join(form),s)
        leaves=[]
        def visit(t):
            if t.token:
                x=t.token; leaves.append('ID' if x.table==4 else 'NUM' if x.table==3 else 'NL' if x.text=='\n' else x.text)
            for c in t.children: visit(c)
        visit(tree); self.assertEqual(form,leaves)
        return tree,steps
    def test_simple(self): self.check('begin displ 1 end')
    def test_declarations(self): self.check('begin var x,y:int; z:float; b:bool;; x assign 1 end')
    def test_empty(self): self.check('begin var end')
    def test_all_operators(self): self.check('begin enter x y; [if true then displ x else displ y end\nfor i assign 1 val 5 do displ i : while false do x assign 2 next] end')
    def test_expressions(self): self.check('begin displ ~(1 plus 2 mult 3 GE 4), false or true and false end')
    def test_export(self):
        t,_=self.check('begin displ 1 end'); self.assertIn('ЛЕВОСТОРОННИЙ ВЫВОД',export_text(t))
