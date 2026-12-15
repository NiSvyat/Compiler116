import unittest
from tests.test_system import execute, compile_source
from compiler.interpreter import ExecutionError, Interpreter

class ReleaseTests(unittest.TestCase):
    def test_numeric_values(self):
        self.assertEqual(execute('begin displ (2 plus 3) mult 4, 8 min 3 min 2, 8 / 2 / 2 end').output,['20','3','2.0'])
    def test_false_branch(self):
        self.assertEqual(execute('begin if false then displ 1 else displ 2 end; if false then displ 3 end end').output,['2'])
    def test_conversion(self):
        self.assertEqual(execute('begin var x : float;; x assign 2; displ x end').output,['2.0'])
    def test_independent_runs(self):
        p=compile_source('begin var x : int;; enter x; displ x end')
        for value in ('2','7'):
            m=Interpreter(p,[value]); self.assertEqual(m.run(),[value]); self.assertEqual(m.stack,[])
    def test_error_halts(self):
        m=Interpreter(compile_source('begin displ 1 / 0 end'))
        with self.assertRaises(ExecutionError): m.run()
        self.assertTrue(m.halted); self.assertIsNone(m.step())
    def test_exact_limit(self):
        p=compile_source('begin displ 1 end'); m=Interpreter(p,max_steps=len(p.code)); self.assertEqual(m.run(),['1'])
        with self.assertRaises(ExecutionError): Interpreter(p,max_steps=len(p.code)-1).run()
