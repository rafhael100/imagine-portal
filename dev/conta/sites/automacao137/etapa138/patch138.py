"""Montagem em memória sobre a versão anterior, sem ativação de infraestrutura."""
import ast
def only138(src,key,replacement):
    if src.count(key)!=1:raise ValueError('Ponto ambíguo '+key[:23]+' '+str(src.count(key)))
    return src.replace(key,replacement,1)

def central138(src,agents,adapter):
    s=src.decode()
    if 'def agents138(' in s:raise ValueError('Duplicação')
    line,=[l for l in s.splitlines() if "if k=='balance24':" in l]
    tab=line[:len(line)-len(line.lstrip())]
    s=only138(s,line,tab+"if k=='sites138':return self.send(200,agents138(c,x['role'],x['q'],completion138))\n"+line)
    first=next(l for l in s.splitlines() if l.startswith('class '))
    s=only138(s,first,agents+'\n'+adapter+'\n'+first)
    compile(s,'agentes-sites','exec')
    return s.encode()

def portal138(src,agents,public,location,templates):
    s=src.decode()
    if 'def render138(' in s:raise ValueError('Duplicação')
    if 'def private36(' in s:
        marker36="timeout=45 if payload and payload['kind']=='ai' else 4"
        s=only138(s,marker36,"timeout=140 if payload and payload.get('kind')=='sites138' else ("+marker36.removeprefix("timeout=")+")")
    defs=agents.split('def agents138(')[0]
    code=defs+'\n'+public.split('def lab138(')[0]+'''
def catalog138():
    from pathlib import Path
    path=Path(%r)
    if not path.is_file() or path.is_symlink() or path.stat().st_uid!=0 or path.stat().st_mode&18 or path.stat().st_size>180000:return {}
    try:return json138.loads(path.read_bytes())
    except Exception:return {}
'''%location
    s=only138(s,'sites137=Sites137(globals())',code+'\nsites137=Sites137(globals())\nsites137.editorial='+repr(templates))
    marker="        if h.command=='GET' and path.path=='/contratar/' and app=='portal' and 'site137=' in path.query:"
    new="""        if h.command=='GET' and path.path=='/contratar/' and 'mostra138=' in path.query:
            from urllib.parse import parse_qs
            need80(app=='comercial' and len(path.query)<=108,'Indisponível.',404)
            demo138=render138(catalog138(),parse_qs(path.query,keep_blank_values=True,max_num_fields=3),int(time138.time()))
            need80(demo138,'Exemplo indisponível ou expirado.',404)
            mime='text/html; charset=utf-8'
            body=demo138.replace('<style>','<style nonce="'+n+'">',1).encode()
            h.send_response(200)
            h.send_header('Content-Type',mime)
            h.send_header('Content-Length',str(len(body)))
            h.send_header('Cache-Control','private, no-store, max-age=0')
            h.send_header('X-Robots-Tag','noindex, nofollow, noarchive')
            h.send_header('Referrer-Policy','no-referrer')
            h.send_header('X-Content-Type-Options','nosniff')
            h.send_header('Content-Security-Policy',"default-src 'none'; style-src 'nonce-"+n+"'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'")
            h.end_headers()
            h.wfile.write(body)
            return
        elif"""+marker.split('if',1)[1]
    s=only138(s,marker,new)
    s=s.replace("and 'site137=' not in path.query and _ativo112()", "and 'site137=' not in path.query and 'mostra138=' not in path.query and _ativo112()")
    compile(s,'publicacao-sites','exec')
    return s.encode()
