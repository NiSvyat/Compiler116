import unittest
from compiler.lexer import Lexer
from compiler.parser import Parser
from compiler.poliz import Generator, OPS
from compiler.semantic import SemanticError

def gen(s): return Generator().generate(Parser().parse(Lexer().scan('begin '+s+' end')))
def texts(p): return [x.text for x in p.code]
class PolizTests(unittest.TestCase):
    def test_expression(self): self.assertEqual(texts(gen('displ 2 plus 3 mult 4')),['2','3','4','mult','plus','W','.'])
    def test_associativity(self): self.assertEqual(texts(gen('displ 8 min 3 min 2')),['8','3','min','2','min','W','.'])
    def test_unary(self): self.assertEqual(texts(gen('displ ~(true or false)')),['true','false','or','~','W','.'])
    def test_io(self): self.assertEqual(texts(gen('var x,y : int;; enter x y; displ x,y')),['&x','R','&y','R','x','W','y','W','.'])
    def test_assign(self): self.assertEqual(texts(gen('var x : int;; x assign 5')),['&x','5',':=','.'])
    def test_if(self): self.assertEqual(texts(gen('if true then displ 1 end')),['true','6','!F','1','W','.'])
    def test_else(self): self.assertEqual(texts(gen('if true then displ 1 else displ 2 end')),['true','8','!F','1','W','10','!','2','W','.'])
    def test_while(self): self.assertEqual(texts(gen('while false do displ 1 next')),['false','8','!F','1','W','1','!','.'])
    def test_for(self):
        p=gen('var i : int;; for i assign 1 val 5 do displ i'); self.assertEqual(texts(p),['&i','1',':=','&$limit2','5',':=','i','$limit2','LE','21','!F','i','W','&i','i','1','plus',':=','7','!','.'])
        self.assertEqual(p.symbols[-1],(2,'$limit2','int',1))
    def test_nested(self):
        p=gen('var i,j : int;; for i assign 2 val 3 do for j assign 2 val 3 do displ i,j'); self.assertEqual(len(p.symbols),4); self.assertEqual(p.constants,(2,3,1)); self.assertTrue(all(1<=x.index<=len(p.code) for x in p.code if x.table==0))
    def test_pairs(self):
        p=gen('var x : int;; x assign 5; displ x'); self.assertEqual([(x.table,x.index) for x in p.code],[(5,1),(3,1),(2,OPS.index(':=')+1),(4,1),(2,OPS.index('W')+1),(2,OPS.index('.')+1)])
    def test_error(self):
        with self.assertRaises(SemanticError): gen('x assign 5')
    def test_declaration_only(self): self.assertEqual(texts(gen('var x : int;')),['.'])
