"""Validação local do projeto que será entregue ao Wrangler. Não executa o CLI."""
import http.client
import ssl
import sys
import subprocess as sp
import tempfile
from pathlib import Path
from preview import project,Ed25519PrivateKey
HERE=Path(__file__).resolve().parent
SRC=HERE.parent/'etapa140'
sys.path.insert(0,str(SRC))
from channel import Pilot140
from rehearsal import isolated140

class Loopback(Pilot140):
    ttl=3600
    def connect(self):
        return http.client.HTTPSConnection('127.0.0.1',self.port,context=self.ctx,timeout=8)

def exercise141(g,flow,verify):
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        pair=Ed25519PrivateKey.generate()
        name,pk=project(root,(SRC/'worker.mjs').read_text(),pair)
        ch=Loopback(name+'.exemplo.workers.dev',pair)
        del pair
        assert pk==ch.public
        server=(SRC/'local_https.mjs').read_text().replace('PILOT_HOST:host,',"PILOT_NAME:host.split('.')[0],").replace(
            "{PILOT_HOST:'diferente.test'}","{PILOT_NAME:'outra-aplicacao'}")
        (root/'test.mjs').write_text(server)
        sp.run(['openssl','req','-x509','-newkey','rsa:2048','-nodes','-keyout',tmp+'/key','-out',tmp+'/cert',
             '-days','1','-subj','/CN=localhost','-addext','subjectAltName=IP:127.0.0.1'],check=True,capture_output=True)
        ch.ctx=ssl.create_default_context(cafile=tmp+'/cert')
        s=sp.Popen(['node',tmp+'/test.mjs',tmp,ch.host,pk],stdin=sp.PIPE,stdout=sp.PIPE,text=True)
        try:
            ch.port=int(s.stdout.readline())
            ch.closed()
            isolated140(g,flow,verify,ch,lambda p:p==('127.0.0.1',ch.port))
            s.stdin.write('check\n')
            s.stdin.close()
            assert s.wait(10)==0
            print(s.stdout.read())
        finally:
            if s.poll() is None:s.terminate()
