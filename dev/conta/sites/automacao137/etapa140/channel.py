"""Transporte único para o projeto fictício, sem token de administração da Cloudflare."""
import base64, hashlib, http.client, json, re, time
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

def require140(ok):
    if not ok:raise RuntimeError('Etapa não confirmada')

class Pilot140:
    ttl=86400
    def __init__(self,host,signer):
        require140(re.fullmatch(r'imagine-sites-piloto-[a-z0-9]{6,12}\.[a-z0-9-]{1,63}\.workers\.dev',host))
        self.host=host
        self.signer=signer
        self.public=base64.b64encode(signer.public_key().public_bytes(
            serialization.Encoding.Raw,serialization.PublicFormat.Raw)).decode()
        self.posted=None
        self.evidence={}
    def connect(self):
        return http.client.HTTPSConnection(self.host,timeout=12)
    def call(self,path,data=None):
        c=self.connect()
        try:
            c.request('POST' if data else 'GET',path,body=data,headers={'Host':self.host,
               'Content-Type':'application/json','Cache-Control':'no-cache','Accept-Encoding':'identity'})
            r=c.getresponse()
            body=r.read(64001)
            require140(len(body)<64001 and not r.getheader('Set-Cookie') and not r.getheader('Location'))
            require140('noindex' in r.getheader('X-Robots-Tag','') and 'no-store' in r.getheader('Cache-Control',''))
            return r.status,body
        finally:c.close()
    def ready(self):
        require140(self.call('/.well-known/imagine-ready')==(200,('imagine-140 '+self.public).encode()))
    def closed(self):
        self.ready()
        for path in ('/','/servicos/','/contato/'):require140(self.call(path)[0]==404)
    def release(self,t,stamp,pages,verify):
        require140(t['host']==self.host and t['ver']==2 and t['actor'] and t['consent'] and
            t['manifest']==stamp and set(pages)=={'/','/servicos/','/contato/'} and
            all('Demonstração fictícia' in s and 'Ateliê Ipê' in s and 'mailto:' not in s for s in pages.values()))
        verify()
        self.ready()
        payload=json.dumps(dict(host=self.host,version=t['ver'],approvedAt=t['consent'],end=t['consent']+self.ttl,
            stamp=stamp,pages=pages,pilot='imagine-140'),ensure_ascii=False,sort_keys=True,separators=(',',':'))
        verify()
        if self.posted is None:
            sig=base64.b64encode(self.signer.sign(payload.encode())).decode()
            self.signer=None
            self.posted=(payload,json.dumps(dict(payload=payload,signature=sig),ensure_ascii=False).encode())
        require140(self.posted[0]==payload)
        require140(self.call('/_publish',self.posted[1])==(200,stamp.encode()))
        deadline=time.monotonic()+105
        for path,html in pages.items():
            while True:
                verify()
                code,body=self.call(path)
                if code!=404 or time.monotonic()>=deadline:break
                time.sleep(4)
            require140(code==200 and body==html.encode())
            self.evidence[path]=hashlib.sha256(body).hexdigest()
        return 'publicado'
