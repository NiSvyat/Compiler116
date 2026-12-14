import unittest
from compiler.lexer import Lexer, LexError
class LexerTests(unittest.TestCase):
    def test_numbers(self):
        self.assertEqual([t.value for t in Lexer().scan('101B 17O 42D 0FFH .5 1E-3 1E3H')],[5,15,42,255,.5,.001,483])
    def test_keywords(self):
        self.assertEqual([t.table for t in Lexer().scan('NE plus mult assign x NE1')],[1,1,1,1,4,4])
    def test_tables(self):
        l=Lexer(); ts=l.scan('x x 5 5'); self.assertEqual([t.index for t in ts],[1,1,1,1])
    def test_newline(self):
        self.assertEqual([t.text for t in Lexer().scan('[x\r\ny]')],['[','x','\n','y',']'])
    def test_comment(self):
        self.assertEqual([t.text for t in Lexer().scan('x{abc\ndef}y')],['x','\n','y'])
    def test_errors(self):
        for s in ['102B','8O','12.','1E+','_','я','{abc','+','1.2.3']:
            with self.subTest(s=s),self.assertRaises(LexError): Lexer().scan(s)
    def test_position(self):
        t=Lexer().scan('x\n  y')[-1]; self.assertEqual((t.line,t.column),(2,3))
if __name__=='__main__': unittest.main()
