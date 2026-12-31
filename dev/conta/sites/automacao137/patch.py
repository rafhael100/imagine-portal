"""Montagem em memória. Nunca carrega o aplicativo nem abre o banco para alterar o código."""
import ast,re
from pathlib import Path
def replace(s,old,new):
    if s.count(old)!=1:raise ValueError('Conferir referência '+old[:38]+' '+str(s.count(old)))
    return s.replace(old,new,1)
def integrate(raw,module,js,editorial=None):
    if editorial:module+='\nSites137.editorial='+repr(editorial)+'\n'
    s=raw.decode()
    if 'class Sites137:' in s:raise ValueError('Versão já incorporada')
    def update(name,fn):
        nonlocal s
        node,=[n for n in ast.parse(s).body if isinstance(n,ast.FunctionDef) and n.name==name]
        a=''.join(s.splitlines(True)[node.lineno-1:node.end_lineno])
        s=replace(s,a,fn(a))
    def provision(src):
        lines=src.splitlines(True)
        i,=[i for i,l in enumerate(lines) if "insert or ignore into work83" in l.lower()]
        if not lines[i].lstrip().startswith('if ') or 'rowcount:' not in lines[i]:raise ValueError('Conferir criação')
        indent=lines[i][:len(lines[i])-len(lines[i].lstrip())]+'    '
        lines.insert(i+1,indent+'sites137.open(d,k,oid,n,offer)\n')
        return ''.join(lines)
    update('provision83',provision)
    update('reservar122',lambda a:replace(a,"{'Onepage':'onepage','Landing page':'landing'}","{'Onepage':'onepage','Landing page':'landing','Site completo':'site'}"))
    def reservation(a):
        old='direito122(con,owner74(),scope[2])'
        return replace(a,old,"(sites137.exclude(con,owner74(),direito122(con,owner74(),'sites')) if scope[2]=='sites' else "+old+")")
    update('projeto122',reservation)
    def work(src):
        old=re.sub(r'\bwork83\(', '_original83(',src)
        old=old.replace("note='Briefing enviado à equipe.'", "note='Briefing recebido pelo Faísca.' if sites137.get(d,n,k) else 'Briefing enviado à equipe.'")
        return old.rstrip()+'\n\n'+module+"""
sites137=Sites137(globals())
def work83(d,b,k='',p='',who='',edit=False,money=False):
    return sites137.work(d,b,k,p,who,edit,money)
"""
    update('work83',work)
    def endpoint(a):
        marker="        if h.command=='GET':"
        a=a.replace("if h.command=='GET' and _ativo112()", "if h.command=='GET' and 'site137=' not in path.query and _ativo112()")
        return replace(a,marker,"""        if h.command=='GET' and path.path=='/contratar/' and app=='portal' and 'site137=' in path.query:
            from urllib.parse import parse_qs
            session137=member80(h)
            need80(session137,'Entre no Portal para acessar o site.',401)
            with closing(con74()) as db137:
                db137.execute('begin')
                doc137=sites137.page(db137,session137['k'],parse_qs(path.query,max_num_fields=3))
            mime='text/html; charset=utf-8'
            body=doc137.replace('<style>','<style nonce="'+n+'">',1).encode()
        elif h.command=='GET':""")
    update('shopEndpoint80',endpoint)
    page="function service83(x){"
    submit="async function submit83(f,b,op){"
    # Atualiza a constante da página antes de iniciar o servidor. Preserva nonce e demais extensões.
    block="""
def portal137(raw):
    page,submit=%r,%r
    if raw.count(page)!=1 or raw.count(submit)!=1:raise RuntimeError('Conferir painel do Portal')
    return raw.replace(page,%r+page+"if(x.site137)return project137(x);").replace(submit,submit+"if(f.dataset.site137)return submit137(f,b);")
if ENV56=='dev' and not PROD56:PAGE80=portal137(PAGE80)
"""%(page,submit,js)
    s=replace(s,'class Endpoint(BaseHTTPRequestHandler):',block+'\nclass Endpoint(BaseHTTPRequestHandler):')
    compile(s,'conta-dev-sites137','exec')
    return s.encode()
def build(raw):
    root=Path(__file__).parent
    return integrate(raw,(root/'site.py').read_text(),(root/'portal.js').read_text())
