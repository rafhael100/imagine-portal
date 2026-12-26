"""Ensaios sem serviço ou sistema de arquivos real."""
import unittest
from unittest.mock import Mock, patch
from install import transition, allowed, probe_http


class Tests(unittest.TestCase):
    def setUp(self):
        self.active = b'original'
        self.write = Mock(side_effect=lambda data: setattr(self,'active',data))
        self.restart = Mock()
        self.health = Mock()
        self.verify = Mock()

    def apply(self):
        transition(b'original',b'candidato',True,lambda:self.active,
                   self.write,self.restart,self.health,self.verify)

    def test_no_concurrency(self):
        self.active = b'outro'
        with self.assertRaises(RuntimeError):
            self.apply()
        self.write.assert_not_called()
        self.restart.assert_not_called()

    def test_success(self):
        self.apply()
        self.assertEqual(self.active,b'candidato')
        self.restart.assert_called_once()
        self.verify.assert_called_once_with(True)

    def test_restore(self):
        for point in ('health','restart','verify'):
            with self.subTest(point=point):
                self.setUp()
                getattr(self,point).side_effect=[RuntimeError('falha simulada'),None]
                with self.assertRaises(RuntimeError):
                    self.apply()
                self.assertEqual(self.active,b'original')
                self.assertEqual(self.restart.call_count,2)
                self.verify.assert_called_with(False)

    def test_scope(self):
        self.assertEqual(allowed('agents'), ('portal','crm','agents'))
        self.assertEqual(len(allowed('products')),7)
        for name in ('','all','prod',None):
            with self.assertRaises(RuntimeError):
                allowed(name)

    @patch('install.subprocess.check_output')
    def test_checks(self, curl):
        key = b'a'*64
        start = b'name="chave" value="'+key+b'" /via-conta/entrar/agents200'
        form = b'id="signin" expired677200'
        screen = b'data-entry677 https://agents-dev.imaginecomunica.com.br/via-conta/entrar'
        curl.side_effect=[start,form,screen+b'200',screen+b'200',screen+b'403']
        probe_http(['agents'])
        for call in curl.call_args_list:
            self.assertIn('--resolve',call.args[0])
            self.assertNotIn(key.decode(),str(call.args[0]))
        for failed in (form,screen+b'403',screen+key+b'200',b'erro200'):
            curl.side_effect=[start,form,failed,screen+b'200',screen+b'403']
            with self.assertRaises(RuntimeError):
                probe_http(['agents'])


if __name__=='__main__':
    unittest.main()
