"""Adaptador sem credenciais ou ativação no Dev. Não grava registros DNS."""
import http.client as edgeHttp139, json as edgeJson139, re as edgeRe139, ssl as edgeSsl139
from urllib.parse import urlencode as queryEdge139

class Edge139:
    def __init__(self,zone,target,control,api_token,deploy_token):
        if not (edgeRe139.fullmatch('[0-9a-f]{32}',zone) and api_token and len(deploy_token)>=32 and
                target!=control and all(edgeRe139.fullmatch(r'[a-z0-9][a-z0-9.-]+\.[a-z]{2,}',x) for x in (control,target))):
            raise ValueError('Configuração de homologação incompleta')
        self.api='/client/v4/zones/'+zone+'/custom_hostnames'
        self.target,self.control,self.auth,self.key=target,control,api_token,deploy_token
    def request(self,host,path,payload=None,token=None):
        c=edgeHttp139.HTTPSConnection(host,timeout=8)
        try:
            headers={'Accept':'application/dns-json' if host=='cloudflare-dns.com' else 'application/json'}
            if token:headers['Authorization']='Bearer '+token
            if payload:headers['Content-Type']='application/json'
            c.request('POST' if payload else 'GET',path,edgeJson139.dumps(payload).encode() if payload else None,headers)
            res=c.getresponse()
            if res.status not in (200,201):raise RuntimeError('Aguardando confirmação do provedor')
            return edgeJson139.loads(res.read(262145))
        finally:c.close()
    def dns(self,host,rr):
        x=self.request('cloudflare-dns.com','/dns-query?'+queryEdge139(dict(name=host,type=rr)))
        if x.get('Status')!=0 or x.get('TC') or x.get('CD'):return set()
        return {a['data'].strip('"').rstrip('.') for a in x.get('Answer',[])
                if a['type']=={'CNAME':5,'TXT':16,'A':1,'AAAA':28}[rr] and a['name'].rstrip('.').lower()==host}
    def ownership(self,host,proof):
        return self.dns('_imagine.'+host,'TXT')=={'imagine='+proof}
    def points(self,host):
        cn=self.dns(host,'CNAME')
        if cn:return cn=={self.target}
        # Domínio raiz com achatamento. Qualquer divergência mantém o bloqueio.
        root={rr:self.dns(host,rr) for rr in ('A','AAAA')}
        return bool(root['A'] or root['AAAA']) and all(root[t]==self.dns(self.target,t) for t in root)
    def provider(self,host,create):
        def api(suffix,data=None):
            x=self.request('api.cloudflare.com',self.api+suffix,data,self.auth)
            if x.get('success') is not True:raise ValueError()
            return x['result']
        matches=api('?'+queryEdge139({'hostname':host}))
        if matches==[] and create:
            api('',{'hostname':host,'ssl':{'method':'http','type':'dv'}})
            return False
        if not (type(matches)==list and len(matches)==1 and matches[0].get('hostname')==host):return False
        item=matches[0]
        return item.get('status')=='active' and item.get('ssl',{}).get('status')=='active'
    def read(self,host,path):
        # O destino de rede é sempre o alvo configurado pela plataforma. Certificado e Host usam o domínio aprovado.
        c=edgeHttp139.HTTPSConnection(self.target,timeout=8,context=edgeSsl139.create_default_context())
        import socket
        try:
            with socket.create_connection((self.target,443),timeout=8) as sock:
                c.sock=edgeSsl139.create_default_context().wrap_socket(sock,server_hostname=host)
                c.request('GET',path,headers={'Host':host,'Accept-Encoding':'identity','Cache-Control':'no-cache'})
                response=c.getresponse()
                if response.status!=200 or response.getheader('Set-Cookie'):return None
                return response.read(131073)
        finally:c.close()
    def allowed(self,host):
        return not host.endswith(('.test','.internal','.localhost','.local','.invalid'))
    def release(self,host,proof,pid,ver,stamp,pages,verify):
        if not (len(host)<=240 and host not in (self.control,self.target) and self.allowed(host) and
             edgeRe139.fullmatch(r'(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}',host)
             and edgeRe139.fullmatch('[a-f0-9]{40}',proof) and edgeRe139.fullmatch('[a-f0-9]{32}',pid)
             and edgeRe139.fullmatch('[a-f0-9]{64}',stamp) and type(ver)==int and ver>0
             and set(pages) in ({'/'},{'/','/servicos/','/contato/'}) and
             all(type(s)==str and len(s.encode())<32000 for s in pages.values())):raise ValueError('Pacote inválido')
        verify()
        if not self.ownership(host,proof) or not self.points(host):return 'dns'
        verify()
        if not self.provider(host,True):return 'https'
        if self.read(host,'/.well-known/imagine-ready')!=('ready '+host).encode():return 'https'
        if not self.ownership(host,proof) or not self.points(host) or not self.provider(host,False):return 'dns'
        verify()
        receipt=self.request(self.control,'/releases',dict(host=host,owner=pid,ver=ver,stamp=stamp,pages=pages),self.key)
        if receipt!={'host':host,'stamp':stamp}:return 'verificar'
        for path,s in pages.items():
            if self.read(host,path)!=s.encode():return 'verificar'
        return 'publicado'
