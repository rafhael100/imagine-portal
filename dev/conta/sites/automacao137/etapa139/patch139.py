"""Compilação em memória da versão de homologação."""
def swap139(s,k,v):
    if s.count(k)!=1:raise ValueError('Rever integração '+k[:26]+' '+str(s.count(k)))
    return s.replace(k,v,1)
def portal139(raw,flow,js,fixtures):
    s=raw.decode()
    s=swap139(s,'sites137=Sites137(globals())','FICHAS139='+repr(fixtures)+'\n'+flow+'\nsites137=Sites139(globals())')
    s=swap139(s,"payload.get('kind')=='sites138'","payload.get('kind') in ('sites138','sites139')")
    # Conserva os marcadores das versões anteriores e troca só o painel de projeto.
    marker="if ENV56=='dev' and not PROD56:PAGE80=portal137(PAGE80)"
    s=swap139(s,marker,marker+"""
def portalPanel139(raw):
    start=raw.index('function project137(x){')
    end=raw.index('function service83(x){',start)
    return (raw[:start]+%r+raw[end:]).replace('return project137(x);','return project139(x);').replace('return submit137(f,b);','return submit139(f,b);')
if ENV56=='dev' and not PROD56:
    PAGE80=portalPanel139(PAGE80)
    if __name__=='__main__':sites137.start139()
"""%js)
    compile(s,'Portal139','exec')
    return s.encode()
def central139(raw,code):
    s=raw.decode()
    marker="if k=='sites138':return self.send(200,agents138(c,x['role'],x['q'],completion138))"
    line,=[l for l in s.splitlines() if marker in l]
    s=swap139(s,line,line.replace('sites138','sites139').replace('agents138','dev139')+'\n'+line)
    s=swap139(s,'def completion138(',code+'\ndef completion138(')
    compile(s,'Central139','exec')
    return s.encode()
