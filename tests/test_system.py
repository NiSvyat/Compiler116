import unittest
from pathlib import Path
from compiler.lexer import Lexer, LexError
from compiler.parser import Parser, ParseError
from compiler.semantic import SemanticError, TOP
from compiler.poliz import Generator
from compiler.interpreter import Interpreter, ExecutionError

ROOT=Path(__file__).resolve().parents[1]
CASES=[('sum', ['5','10'], ['15','5','50','0.5']),('factorial',['5'],['120']),('gcd',['48','18'],['6']),('logic',['3','5','true'],['true','false','true','true','false','false','true','false','true']),('numbers',[],['5','15','25','26','0.5','125.0','0.01'])]
ERRORS=[
('lex_symbol','displ @',LexError),('lex_comment','{oops',LexError),('lex_binary','displ 102B',LexError),('lex_octal','displ 8O',LexError),('lex_hex','displ 1GH',LexError),('lex_real','displ 1.',LexError),('lex_exponent','displ 1E+',LexError),('lex_identifier','displ a_b',LexError),
('syntax_empty','',ParseError),('syntax_separator','displ 1 displ 2',ParseError),('syntax_decl','var x : int; x assign 1',ParseError),('syntax_factor','displ (1',ParseError),('syntax_if','if true displ 1 end',ParseError),('syntax_while','while true do displ 1',ParseError),('syntax_for','for i assign 1 do displ i',ParseError),('syntax_block','[displ 1; displ 2]',ParseError),('syntax_input','enter',ParseError),('syntax_output','displ 1,',ParseError),
('semantic_undeclared','x assign 1',SemanticError),('semantic_duplicate','var x : int; x : bool;',SemanticError),('semantic_uninitialized','var x : int;; displ x',SemanticError),('semantic_assign','var x : int;; x assign 1.5',SemanticError),('semantic_binary','displ true plus 1',SemanticError),('semantic_unary','displ ~1',SemanticError),('semantic_if','if 1 then displ 1 end',SemanticError),('semantic_while','while 1 do displ 1 next',SemanticError),('semantic_counter','var i : float;; for i assign 1 val 2 do displ i',SemanticError),('semantic_bound','var i : int;; for i assign 1 val 2.5 do displ i',SemanticError),('semantic_branch','var x : int;; if true then x assign 1 end; displ x',SemanticError),
('runtime_zero','displ 1 / 0',ExecutionError),('runtime_input','var x : int;; enter x',ExecutionError),('runtime_overflow','displ 1E308 mult 1E308',ExecutionError),('runtime_limit','while true do displ 1 next',ExecutionError)]
def compile_source(source):
    return Generator().generate(Parser().parse(Lexer().scan(source)))
def execute(source, inputs=(), limit=10000):
    m=Interpreter(compile_source(source),inputs,limit); m.run(); return m
class SystemTests(unittest.TestCase):
    def test_control_programs(self):
        for name,inputs,expected in CASES:
            with self.subTest(name=name):
                m=execute((ROOT/'examples/control'/f'{name}.txt').read_text(encoding='utf-8'),inputs)
                self.assertEqual(m.output,expected); self.assertTrue(m.halted); self.assertEqual(m.stack,[])
    def test_errors(self):
        for name,source,kind in ERRORS:
            with self.subTest(name=name), self.assertRaises(kind): execute('begin '+source+' end',limit=30)
    def test_all_binary_type_combinations(self):
        literals={'int':'2','float':'2.5','bool':'true'}
        for op in ('plus','min','mult','/','or','and','EQ','NE','LT','LE','GT','GE'):
            for a,x in literals.items():
                for b,y in literals.items():
                    with self.subTest(op=op,a=a,b=b):
                        source=f'begin displ {x} {op} {y} end'
                        if (op,a,b) in TOP: self.assertEqual(len(execute(source).output),1)
                        else:
                            with self.assertRaises(SemanticError): compile_source(source)
    def test_bound_saved(self):
        m=execute('begin var i,n : int;; n assign 3; for i assign 1 val n do [displ i : n assign 0] end'); self.assertEqual(m.output,['1','2','3'])
    def test_zero_iterations(self):
        self.assertEqual(execute('begin var i : int;; for i assign 2 val 1 do displ i; while false do displ 9 next end').output,[])
    def test_crlf(self):
        self.assertEqual(execute('begin\r\n[displ 1\r\ndispl 2]\r\nend').output,['1','2'])
    def test_input_formats(self):
        self.assertEqual(execute('begin var x : int; b : bool;; enter x b; displ x,b end',['-1AH','false']).output,['-26','false'])
        for inputs in (['2.5','true'],['1','yes']):
            with self.subTest(inputs=inputs),self.assertRaises(ExecutionError): execute('begin var x : int; b : bool;; enter x b end',inputs)
