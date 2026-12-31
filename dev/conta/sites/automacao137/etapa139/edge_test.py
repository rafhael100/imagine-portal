from edge import Edge139

class Offline(Edge139):
    def __init__(self):
        super().__init__('1'*32,'alvo.example.org','controle.example.org','teste','a'*32)
        self.proof=False
        self.point=False
        self.ssl=False
        self.active=False
        self.created=False
        self.tls=False
        self.public=None
        self.invalid=False
        self.posts=0
    def dns(self,host,rr):
        if host=='_imagine.empresa.example.org' and self.proof and rr=='TXT':return {'imagine='+'0'*40}
        if rr=='CNAME' and self.point:return {self.target}
        return set()
    def request(self,h,path,payload=None,token=None):
        if h=='api.cloudflare.com':
            assert token==self.auth and path.startswith(self.api)
            if payload:
                assert not self.created and payload['hostname']=='empresa.example.org'
                self.created=True
            return dict(success=True,result=[dict(hostname='empresa.example.org',
                status='active' if self.active else 'pending',ssl=dict(status='active' if self.ssl else 'pending'))] if self.created else [])
        assert h==self.control and token==self.key
        self.posts+=1
        self.public=payload['pages']
        return {'stamp':payload['stamp'],'host':payload['host']}
    def read(self,h,path):
        if not self.tls:return None
        if path=='/.well-known/imagine-ready':return ('ready '+h).encode()
        return b'divergente' if self.invalid else self.public[path].encode()

def exercise_edge(pages,stamp):
    edge=Offline()
    def send(check=lambda:None):return edge.release('empresa.example.org','0'*40,'a'*32,2,stamp,pages,check)
    assert send()=='dns' and not edge.created
    edge.proof=True
    assert send()=='dns' and not edge.created
    edge.point=True
    assert send()=='https' and edge.created
    edge.active=True
    assert send()=='https'
    edge.ssl=True
    assert send()=='https' and edge.posts==0
    edge.tls=True
    step=[]
    def suspend():
        step.append(True)
        if len(step)==3:raise PermissionError()
    try:send(suspend)
    except PermissionError:pass
    else:raise AssertionError()
    assert edge.posts==0
    edge.invalid=True
    assert send()=='verificar'
    edge.invalid=False
    assert send()=='publicado' and edge.public==pages
    print('OK DNS, certificado, permissão revogada e conferência HTTPS simulados')
if __name__=='__main__':exercise_edge({'/':'<!doctype html>Teste'},'1'*64)
