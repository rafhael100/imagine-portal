"""Testa as transformações dos instaladores sobre uma aplicação fictícia."""
import ast
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import Mock

import links
import painel
from reproduzir import EXAMPLE, run


# Um ponto de abertura, uma chamada no exemplo e mais cinco chamadas.
BASE = (EXAMPLE + "\n" + "def consultar():\n    return [" +
        ", ".join(["store24()"] * 5) + "]\n" + """
ORIGIN = {"portal": "https://portal.example"}
ORIGINS56 = {"comercial": "https://comercial.example"}
def endereco():
    return ORIGIN['comercial'] + '/social/'
""").encode()


def candidato(module, source, original=BASE):
    """Exercita o trecho puro entre a leitura da base e o controle de concorrência.

    O intervalo vem da função release real. Não executa o fluxo administrativo.
    """
    tree = ast.parse(Path(module.__file__).read_text(encoding='utf-8'))
    release = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'release')
    block = next(n for n in release.body if isinstance(n, ast.With)).body
    start = next(i for i, stmt in enumerate(block)
                 if ast.unparse(stmt).startswith('require(base == integrate('))
    end = next(i for i, stmt in enumerate(block)
               if ast.unparse(stmt).startswith('updated = '))
    stub = SimpleNamespace(read_bytes=lambda: original)
    ctx = dict(base=source, ops=Path('fixture'), scope='products',
               check_permissions=Mock(return_value=stub), integrate=lambda b, _: b,
               once=module.once, require=module.require)
    exec(compile(ast.Module(block[start:end + 1], []), '<fixture>', 'exec'), ctx)
    return ctx['updated']


class Paineis(unittest.TestCase):
    def test_fluxo_e_limites(self):
        before = run(BASE, True)
        with self.assertRaises(TypeError):
            before['area24']('sites')
        stage = candidato(painel, BASE)
        with self.assertRaises(KeyError):
            run(stage, True)['endereco']()
        final = candidato(links, stage)
        after = run(final, True)
        for app in ('sites', 'seo', 'universidade', 'performance'):
            self.assertEqual(after['area24'](app), app)
        db = {}
        after['use_social'](db)
        self.assertEqual(db, {'demo': ('ficticio', 1)})
        self.assertEqual(after['endereco'](), 'https://comercial.example/social/')
        self.assertEqual(after['ORIGIN'], before['ORIGIN'])
        self.assertEqual(after['ORIGINS56'], before['ORIGINS56'])
        self.assertEqual(final.replace(b'openPanel24()', b'store24()')
                         .replace(b"ORIGINS56['comercial']", b"ORIGIN['comercial']"), BASE)

    def test_etapa_fora_de_ordem(self):
        with self.assertRaisesRegex(RuntimeError, 'Base inesperada'):
            candidato(links, BASE)
        with self.assertRaisesRegex(RuntimeError, 'Base inesperada'):
            candidato(painel, BASE + b'# alterado')

    def test_assinatura_inesperada(self):
        for source in (BASE + b'\nstore24()', BASE + b'\nopenPanel24 = None'):
            with self.assertRaisesRegex(RuntimeError, 'Assinaturas inesperadas'):
                candidato(painel, source, source)

    def test_link_ausente_ou_duplicado(self):
        key = b"ORIGIN['comercial']"
        for source in (BASE.replace(key, b'None'), BASE + b'\n' + key):
            with self.assertRaises(ValueError):
                candidato(links, candidato(painel, source, source), source)


if __name__ == '__main__':
    unittest.main()
