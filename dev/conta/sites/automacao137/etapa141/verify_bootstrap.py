"""Testes sem conexão ao provedor, sem credenciais ou configuração de DNS."""
import json, tempfile, unittest, os
from types import SimpleNamespace
from pathlib import Path
from unittest.mock import patch
from account import inspect_account,Unavailable
from preview import project,deploy,Ed25519PrivateKey
HERE=Path(__file__).resolve().parent
class Account(unittest.TestCase):
    def test_scopes(self):
        a='0'*32
        w='1'*32
        h='imagine-sites-exemplo.exemplo.workers.dev'
        calls=[]
        def run(state='active',expires='2027-01-01T00:00:00Z',worker=w,url='https://'+h,callback=None):
            def api(path,secret):
                calls.append(path)
                if path.endswith('verify'):return dict(status=state,expires_on=expires)
                return dict(id=worker,name=h.split('.')[0],subdomain=dict(enabled=True,url=url))
            return inspect_account(a,w,h,lambda:'x'*40,fetch=callback or api,clock=lambda:1798675200)
        self.assertEqual(run()['estado'],'leitura_confirmada')
        self.assertEqual(calls,[a+'/tokens/verify',a+'/workers/workers/'+w])
        self.assertTrue(run()['renovar'])
        self.assertEqual(run('disabled')['estado'],'inativo')
        self.assertEqual(run(expires='2020-01-01T00:00:00Z')['estado'],'expirado')
        self.assertEqual(run(worker='2'*32)['estado'],'recurso')
        self.assertEqual(run(url='https://example.com')['estado'],'rota')
        def deny(*args):raise Unavailable('permissao')
        self.assertEqual(run(callback=deny),{'estado':'permissao'})
        def secret_error(*args):raise ValueError(args)
        self.assertEqual(run(callback=secret_error),{'estado':'indisponivel'})
        self.assertEqual(inspect_account(a,w,'exemplo.com',None),{'estado':'endereco'})
    def test_process(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp)
            name,pk=project(d,(HERE.parent/'etapa140/worker.mjs').read_text(),Ed25519PrivateKey.generate())
            spec=json.loads((d/'wrangler.jsonc').read_text())
            self.assertFalse(spec['preview_urls'])
            self.assertEqual(spec['vars'],dict(PUBLIC_KEY=pk,PILOT_NAME=name))
            self.assertNotIn('routes',spec)
            self.assertFalse(any('PRIVATE KEY' in f.read_text() for f in d.iterdir()))
            def fake(args,**opt):
                self.assertNotIn('CLOUDFLARE_API_TOKEN',opt['env'])
                self.assertEqual(opt['env']['HOME'],tmp)
                if '--version' in args:return SimpleNamespace(returncode=0,stdout='wrangler 4.102.0')
                self.assertIn('--temporary',args)
                return SimpleNamespace(returncode=0,stdout='private-placeholder\nhttps://'+name+'.exemplo.workers.dev\n')
            with patch.dict(os.environ,{'CLOUDFLARE_API_TOKEN':'for-test-only'}):
                out=deploy(d,Path('/mock/wrangler'),name,fake)
                self.assertEqual(out[0],name+'.exemplo.workers.dev')
            def reject(args,**kw):
                return SimpleNamespace(returncode=1,stdout='sensitive-example')
            with self.assertRaises(RuntimeError) as e:deploy(d,Path('/mock/wrangler'),name,reject)
            self.assertNotIn('sensitive-example',str(e.exception))
if __name__=='__main__':unittest.main()
