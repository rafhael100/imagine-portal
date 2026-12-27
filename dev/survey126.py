"""Checagens estáticas de compatibilidade dos painéis de cliente. Sem consultas a pedidos."""
import sys,inspect,runpy,hashlib,os
from pathlib import Path
def survey(g):
    import re
    assert not g['PROD56'] and g['ENV56']=='dev'
    for k in ['HTML48','ADMIN79','PAGE74','PAGE80','TEMPLATE25','agentView2612']:
        h=g[k]
        selected={'HTML48':['function draw49(html){','root.innerHTML=`<div class="layout"><aside>${mark.replace','function renderOrder49(){',' if(o.customer54){','const ledger=o.terms?', 'run(resume53);','if(client49){','const history=','function card53','<script','function overview54','let desk49,tab49','if(a===\'tab49\')','const delivery=','const buttons=','const brief='],
        'PAGE74':['function render(){','/financeiro/','if(!w.active){','let views={home','financeLink()','if(fin)return finance();','nav.push([','contract','function home(){','<script'],
        'PAGE80':['function config(k){','portal90.mount(t);','resume82','function routeBody105','<script','data.catalog','data.sales'],
        'TEMPLATE25':['function nav40(){','const items=menu40(),','function draw(','function cash40','/financeiro','Financeiro','Contratos','<script','__DATA25__','function reviewHTML','function ordersPage35','function mineHTML','function billing36','function link40']}
        print('CHECK',k,len(h),*(h.count(x) for x in selected.get(k,selected['HTML48' if k=='ADMIN79' else 'TEMPLATE25'])))
        if k in ('agentView2612','PAGE74'):
            for x in (['Financeiro','/financeiro','Contratos'] if k=='agentView2612' else ["'/financeiro/'"]):
                for m in list(re.finditer(re.escape(x),h))[:6]:
                    z=h[m.start()-38:m.end()+37]
                    print('CHECK',re.sub(r'https?://[^/ ]+|[A-Za-z0-9_]{20,}|[\w.]+@[\w.]+','*',z.replace('\n',' ')))
    for k in g['A24']:
        h=g['box24'](k,'')[0]
        print('CHECK',k,*(h.count(x) for x in ['/financeiro','Financeiro','Contratos','<main','data-return122="portal"','<script']))
    for k in ['workspace24','client52','current54','box24','work49','area24','home24','view26','panel40']:
        fn=g.get(k)
        if not callable(fn):continue
        c=fn.__code__
        print('CHECK',k,c.co_name,c.co_varnames[:c.co_argcount])
    print('CHECK templates',[(k,len(v)) for k,v in g.items() if isinstance(v,str) and k.startswith('PAGE') and '<header' in v][:7])
def main():
    assert sys.flags.isolated and __debug__ and os.geteuid()==0
    cwd=Path.cwd()
    assert cwd==Path('/root/imagine-meta-dev-117')
    p=cwd/'r124.py'
    assert p.resolve()==p and p.stat().st_uid==0 and not p.stat().st_mode&0o022
    assert hashlib.sha256(p.read_bytes()).hexdigest()=='c5793f1eef46c198a82a78db90b12b07bc514f8325d5c8bf69488c4d304fc343'
    v=runpy.run_path(str(p))
    e,(m,paths,domain,get)=v['setup124']()
    b=m['trusted118'](Path('/opt/imagine-conta21/api.py')).read_bytes()
    print('BASE',hashlib.sha256(b).hexdigest(),flush=True)
    assert b==v['social124'](m['trusted118'](cwd/'api.py.before124').read_text()).encode()
    m['run118local']("g={'__name__':'qa'}\nexec(compile("+repr(b)+",'conta','exec'),g)\n"+inspect.getsource(survey)+"\nsurvey(g)\n")
    for a,path in [('performance','/cliente-performance/'),('sites','/cliente-sites/'),('portal','/contratar/'),('agents','/cliente'),('portal','/social/'),('crm','/login'),('whatsapp','/entrar')]:
        c,h,t=get(a,path)
        print(a,path,c,len(t),t.count(b'function draw49'),t.count(b'function nav40'),flush=True)
if __name__=='__main__':
    try:main()
    except Exception as e:
        print(type(e).__name__)
        sys.exit(1)
