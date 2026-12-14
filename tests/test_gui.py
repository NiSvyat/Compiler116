import tkinter as tk
import unittest
from main import main

class GuiTests(unittest.TestCase):
    def test_execution_and_edit(self):
        try:
            probe=tk.Tk(); probe.destroy()
        except tk.TclError:
            self.skipTest('Нет графического дисплея')
        errors=[]
        def hook(root,editor,inp,start,execute,pause,machine,theme):
            try:
                inp.insert(0,'5 10'); self.assertTrue(start()); execute(True)
                self.assertEqual(len(machine().trace),1); execute(); self.assertEqual(machine().output,['15'])
                theme(True); theme(False)
                editor.insert('end',' '); root.update(); self.assertIsNone(machine())
                editor.delete('1.0','end'); editor.insert('1.0','begin while true do displ 1 next end'); root.update()
                self.assertTrue(start()); execute(); pause(); n=len(machine().trace); root.update(); self.assertEqual(len(machine().trace),n)
            except Exception as e: errors.append(e)
            finally: root.destroy()
        main(hook)
        if errors: raise errors[0]
