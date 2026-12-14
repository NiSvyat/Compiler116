import unittest
from compiler.lexer import Lexer
from compiler.parser import Parser
from compiler.poliz import Generator
from compiler.interpreter import Interpreter, ExecutionError

def machine(source,inputs=(),limit=10000):
    return Interpreter(Generator().generate(Parser().parse(Lexer().scan('begin '+source+' end'))),inputs,limit)

class InterpreterTests(unittest.TestCase):
    def check(self,s,out,inputs=()):
        m=machine(s,inputs); self.assertEqual(m.run(),out); self.assertTrue(m.halted); self.assertEqual(m.stack,[]); return m
    def test_arithmetic(self): self.check('displ 2 plus 3 mult 4, (2 plus 3) mult 4, 8 min 3, 5 / 2',['14','20','5','2.5'])
    def test_logic(self): self.check('displ ~(true or false), true and false, 2 NE 3, 2 EQ 2, 2 LT 3, 2 LE 2, 3 GT 2, 3 GE 3',['false','false']+['true']*6)
    def test_assignment(self): self.check('var x : float;; x assign 5; displ x',['5.0'])
    def test_if(self): self.check('if false then displ 1 else displ 2 end; if true then displ 3 end',['2','3'])
    def test_while(self): self.check('var x : int;; x assign 0; while x LT 3 do [displ x : x assign x plus 1] next',['0','1','2'])
    def test_for(self): self.check('var i : int;; for i assign 1 val 3 do displ i',['1','2','3'])
    def test_empty_for(self): self.check('var i : int;; for i assign 3 val 1 do displ i',[])
    def test_nested(self): self.check('var i,j : int;; for i assign 1 val 2 do for j assign 1 val 2 do displ i mult j',['1','2','2','4'])
    def test_input(self): self.check('var x : int; y : float; b : bool;; enter x y b; displ x,y,b',['-5','2.0','true'],['-101B','2','true'])
    def test_bad_input(self):
        with self.assertRaises(ExecutionError): machine('var x : int;; enter x',['2.5']).run()
    def test_missing_input(self):
        with self.assertRaises(ExecutionError): machine('var x : int;; enter x').run()
    def test_zero(self):
        with self.assertRaisesRegex(ExecutionError,'Деление на ноль'): machine('displ 1 / 0').run()
    def test_limit(self):
        with self.assertRaisesRegex(ExecutionError,'лимит'): machine('while true do displ 1 next',limit=20).run()
    def test_trace(self):
        m=machine('displ 1'); self.assertEqual(m.step().stack,(1,)); self.assertEqual(m.run(),['1']); self.assertEqual(len(m.trace),3); self.assertIn('Позиция',m.export())
