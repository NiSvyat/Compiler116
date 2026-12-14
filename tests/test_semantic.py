import unittest
from compiler.lexer import Lexer
from compiler.parser import Parser
from compiler.semantic import SemanticAnalyzer, SemanticError, TOP

def analyze(s): return SemanticAnalyzer().analyze(Parser().parse(Lexer().scan('begin '+s+' end')))

class SemanticTests(unittest.TestCase):
    def test_types(self):
        a=analyze('var x : int; y : float; b : bool;; x assign 2; y assign x / 3; b assign y GT 0; displ b')
        self.assertEqual([s.type for s in a.symbols.values()],['int','float','bool']); self.assertEqual(a.stack,[])
    def test_duplicate(self):
        with self.assertRaises(SemanticError): analyze('var x,x : int;')
    def test_undeclared(self):
        with self.assertRaises(SemanticError): analyze('x assign 1')
    def test_uninitialized(self):
        with self.assertRaises(SemanticError): analyze('var x : int;; displ x')
    def test_assignment(self):
        with self.assertRaises(SemanticError): analyze('var x : int;; x assign 1.5')
    def test_binary(self):
        with self.assertRaises(SemanticError): analyze('displ true plus 1')
    def test_unary(self):
        with self.assertRaises(SemanticError): analyze('displ ~1')
    def test_condition(self):
        with self.assertRaises(SemanticError): analyze('if 1 then displ 2 end')
    def test_branch(self):
        analyze('var x : int;; if true then x assign 1 else x assign 2 end; displ x')
        with self.assertRaises(SemanticError): analyze('var x : int;; if true then x assign 1 end; displ x')
    def test_loop(self):
        with self.assertRaises(SemanticError): analyze('var x : int;; while false do x assign 1 next; displ x')
    def test_for(self):
        analyze('var i : int;; for i assign 1 val 5 do displ i; displ i')
        with self.assertRaises(SemanticError): analyze('var i : float;; for i assign 1 val 5 do displ i')
    def test_input(self): analyze('var x : int;; enter x; displ x')
    def test_trace(self):
        a=analyze('displ 2 plus 3 mult 4'); self.assertIn(('Операция mult',('int','plus','int','mult')),a.trace); self.assertEqual(len(TOP),44)
