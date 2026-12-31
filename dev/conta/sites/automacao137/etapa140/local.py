import subprocess as sp,sys,tempfile,ssl,http.client
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from channel import Pilot140,Ed25519PrivateKey
from rehearsal import isolated140
class Local140(Pilot140):
    def connect(self):return http.client.HTTPSConnection('127.0.0.1',self.port,context=self.context,timeout=8)
def exercise140(g,flow,verify):
    with tempfile.TemporaryDirectory() as tmp:
        sp.run(['openssl','req','-x509','-newkey','rsa:2048','-nodes','-keyout',tmp+'/key','-out',tmp+'/cert',
            '-days','1','-subj','/CN=localhost','-addext','subjectAltName=IP:127.0.0.1'],check=True,capture_output=True)
        ch=Local140('imagine-sites-piloto-local140.exemplo.workers.dev',Ed25519PrivateKey.generate())
        ch.context=ssl.create_default_context(cafile=tmp+'/cert')
        s=sp.Popen(['node',str(HERE/'local_https.mjs'),tmp,ch.host,ch.public],stdin=sp.PIPE,stdout=sp.PIPE,text=True)
        try:
            ch.port=int(s.stdout.readline())
            ch.closed()
            isolated140(g,flow,verify,ch,lambda peer:peer==('127.0.0.1',ch.port))
            s.stdin.write('check\n');s.stdin.close()
            print(s.stdout.read())
            assert s.wait(8)==0
        finally:
            if s.poll() is None:s.terminate()
