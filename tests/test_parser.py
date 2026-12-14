import unittest
from compiler.lexer import Lexer
from compiler.parser import Parser, ParseError

class ParserTests(unittest.TestCase):
    def parse(self,s): return Parser().parse(Lexer().scan(s))
    def test_declaration(self):
        self.parse('begin var x,y:int; z:float; b:bool;; x assign 1 end')
    def test_empty_declaration(self): self.parse('begin var end')
    def test_declaration_last(self): self.parse('begin displ 1; var x:int; end')
    def test_assignment(self): self.parse('begin x assign 1 end')
    def test_if(self): self.parse('begin if true then displ 1 else displ 2 end end')
    def test_if_without_else(self): self.parse('begin if false then displ 1 end end')
    def test_for(self): self.parse('begin for i assign 1 val 5 do displ i end')
    def test_while(self): self.parse('begin while x LT 5 do x assign x plus 1 next end')
    def test_input_output(self): self.parse('begin enter x y; displ x,y end')
    def test_block(self): self.parse('begin [\nenter x\n displ x : displ 2\n] end')
    def test_nested(self): self.parse('begin [if true then [displ 1\ndispl 2] end\nwhile false do displ 3 next] end')
    def test_precedence(self):
        tree=self.parse('begin displ 1 plus 2 mult 3 EQ 7 end')
        expr=tree.children[1].children[0].children[1]
        self.assertEqual(expr.children[1].name,'EQ')
        operand=expr.children[0]
        self.assertEqual(operand.children[1].name,'plus')
        self.assertEqual(operand.children[2].children[1].name,'mult')
    def test_unary(self): self.parse('begin displ ~~(true or false) end')
    def test_errors(self):
        for s in ['begin end','begin var x:int; x assign 1 end','begin displ end','begin displ 1; end','begin [] end','begin [displ 1;displ 2] end','begin if true then displ 1 end','begin while true do displ 1 end','begin displ (1 end','begin displ 1 end end','begin enter x,y end','begin var x:; end','begin displ 1 plus end']:
            with self.subTest(s=s),self.assertRaises(ParseError): self.parse(s)
