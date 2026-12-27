"""Compatibilidade das telas Dev. Restringe-se aos modelos da interface e arquivos estáticos."""
from pathlib import Path
import runpy,os,re,sys,hashlib
def setup():
    assert sys.flags.isolated and __debug__ and os.geteuid()==0 and Path.cwd()==Path('/root/imagine-meta-dev-117')
    p=Path.cwd()/'r124.py'
    assert p.resolve()==p and p.stat().st_uid==0 and not p.stat().st_mode&0o022
    assert hashlib.sha256(p.read_bytes()).hexdigest()=='c5793f1eef46c198a82a78db90b12b07bc514f8325d5c8bf69488c4d304fc343'
    prev=runpy.run_path(str(p))
    return prev,prev['setup124']()
def run():
    prev,(e,(m,paths,domain,get))=setup()
    crm=Path('/opt/imagine-crm22/crm-private-journey.blade.php').read_text()
    i=crm.index("@elseif($section==='billing')")
    t=crm[i:i+4000]
    print('CRM',t[:3650].count('Uso do teste'),t.find('@if($owner'),t.find('@endif\n</div>'),crm.count('Plano e pedidos'),crm.count('portal-dev.'),crm.count('Voltar ao Portal'))
    print('CRM links',*[crm.count(x) for x in ['<header><div class="identity">','/pedidos','@if($owner&&count','</style>','$t(\'Plano e pedidos\')','@elseif($section===\'billing\')','<div class="sideinfo">']])
    print('CRM trial',re.sub(r'[A-Za-z0-9_]{17,}','*',t[t.index('Uso do teste'):t.index('Uso do teste')+245]).replace('\n',' '))
    for z in t.splitlines():
        if z.startswith(('@foreach([\'Leads','</tbody>','@endif','@elseif','</section>','@else')):print('CRM',z[:83])
    c,h,b=get('whatsapp','/')
    text=b.decode()
    assert c==200 and 'Imagine WhatsApp' in text
    print('WA public html',len(b),text.count('<script'),text.count('<form'),text.count('id="app"'))
    for a in re.findall('<script([^>]*)>',text)[:8]:
        print('WA js',re.sub(r'[^A-Za-z0-9./=_ -]|[A-Za-z0-9_]{20,}','*',a)[:90])
    print('WA flags',*[text.lower().count(x) for x in ['plano e consumo','contratos','financeiro','consumo','/usage','assinatura','/entrar','/painel','/app','/central','módulos','voltar ao portal']])
    for x in ['Plano e consumo','/usage','Consumo','Módulos','Voltar ao Portal','/painel','/central']:
        i=text.find(x)
        if i>=0:
            z=text[i-47:i+58].replace('\n',' ')
            if not re.search('[A-Za-z0-9+/]{18,}|@|token|secret|password|nonce|csrf',z,re.I):print('WA',z)
    rpc=m['call118']
    print('WA assets',rpc('docker','exec','imagine-whatsapp-dev-app-1','ls','/app/resources/views')[:260])
    print('WA web',rpc('docker','exec','imagine-whatsapp-dev-app-1','ls','/app/resources/js')[:290])
    print('CRM same',rpc('docker','exec','imagine-crm-private-journey-app-1','sha256sum','/var/www/html/resources/views/crm-private-journey.blade.php').split()[0]==hashlib.sha256(crm.encode()).hexdigest().encode())
if __name__=='__main__':
    try:run()
    except BaseException as ex:
        print(type(ex).__name__)
        sys.exit(1)
