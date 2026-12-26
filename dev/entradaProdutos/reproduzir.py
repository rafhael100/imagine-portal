"""Reproduz em memória a colisão entre as assinaturas vistas na Conta Dev."""
from contextlib import closing
import sqlite3
import ast
import unittest
from inspect import signature

EXAMPLE = """
from contextlib import closing
import sqlite3
def store24():
    return sqlite3.connect(':memory:')
def area24(app):
    with closing(store24()) as db:
        return db.execute('select ?', (app,)).fetchone()[0]
if enabled:
    def store24(d,key,doc,exp):
        d[key]=(doc,exp)
    def use_social(d):
        store24(d,'demo','ficticio',1)
"""
def run(source,active):
    ns={'enabled':active}
    exec(compile(source,'fixture','exec'),ns)
    return ns

def isolate(source):
    out=source.replace('store24()', 'openPanel24()')
    ast.parse(out)
    return out

class Regression(unittest.TestCase):
    def test_same_problem(self):
        old=run(EXAMPLE, True)
        for app in ('sites','seo','performance','universidade'):
            with self.assertRaisesRegex(TypeError, '4 required positional arguments'):
                old['area24'](app)
    def test_both_definitions(self):
        for flag in [False,True]:
            fixed=run(isolate(EXAMPLE),flag)
            for app in ('sites','seo','performance','universidade'):
                self.assertEqual(fixed['area24'](app),app)
            if flag:
                d={}
                fixed['use_social'](d)
                self.assertEqual(d,{'demo':('ficticio',1)})
                self.assertEqual(tuple(signature(fixed['store24']).parameters),('d','key','doc','exp'))
    def test_reversible(self):
        self.assertEqual(isolate(EXAMPLE).replace('openPanel24()', 'store24()'),EXAMPLE)
if __name__=='__main__':
    unittest.main(verbosity=2)
