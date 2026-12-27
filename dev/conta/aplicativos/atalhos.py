"""Meus aplicativos. Atualização manual e exclusiva da Conta Dev."""
import ast
import fcntl
import hashlib
import os
from pathlib import Path
import re
import subprocess
import sys
import time

OPS = Path('/var/lib/imagine-ops')
OLD = OPS/'conta107'
HERE = Path(__file__).resolve().parent
BEFORE = '<a href="{PORT}painel">Meus aplicativos</a>'
AFTER = '<a href="{meusAplicativos108}">Meus aplicativos</a>'
SIGNED = {
    'conferir.py': '2034cf13cbb571eddb32bbd09e96a961fcd3b89842baefe76834a0f255346a65',
    'migrar.py': 'c243822feb19a35e29f245e2a6f92ac61ba28cc37cf5030e6600abf0d0b966e7'
}

# BOOT.portal e start também servem para faturas e administração.
# Mudar apenas o destino do item com o rótulo Meus aplicativos.
VIEWS = r"""
meusAplicativos108=PORT+'painel'
if not PROD56 and ENV56=='dev':
    meusAplicativos108=ORIGIN['portal']+'/contratar/#aplicativos'
    def menuAgentes108(html):
        antigo='<a href="${esc(BOOT.portal)}">Meus aplicativos'
        novo='<a href="'+meusAplicativos108+'">Meus aplicativos'
        if html.count(antigo)!=1:raise ValueError('menu dos Agentes')
        return html.replace(antigo,novo,1)
    TEMPLATE25=menuAgentes108(TEMPLATE25)
    agentView2612=menuAgentes108(agentView2612)
    def menuFinanceiro108(html):
        sufixo="\">${icon('grid')}${staff?'Trocar projeto':native?'Voltar ao produto':'Meus aplicativos'}</a>"
        pos=html.find(sufixo)
        if pos<0 or html.count(sufixo)!=1:raise ValueError('menu do Financeiro')
        left=html.rfind('<a href="',max(0,pos-170),pos)
        original=html[left:pos]
        permitidos=("start","!staff&&!native&&['main','shop'].includes(D.mode)?'/contratar/#inicio':start",
                    "!staff&&!native&&D.mode==='shop'?'/contratar/#aplicativos':start")
        if original not in ['<a href="${'+expr+'}' for expr in permitidos]:
            raise ValueError('destino do Financeiro')
        return html[:left]+'''<a href="${staff||native?start:'/contratar/#aplicativos'}'''+html[pos:]
    PAGE75=menuFinanceiro108(PAGE75)
"""


def require(ok, why):
    if not ok:
        raise RuntimeError(why)


def digest(b):
    return hashlib.sha256(b).hexdigest()


def checked(p):
    require(p.resolve()==p and p.stat().st_uid==0 and not (p.stat().st_mode&0o022), 'Conferir permissões')
    return p


def integrate(b):
    s=b.decode()
    require('meusAplicativos108' not in s, 'Atalho já instalado')
    anchor='class Endpoint(BaseHTTPRequestHandler):'
    require(s.count(anchor)==1 and s.count(BEFORE)==1, 'Conferir cabeçalho dos painéis')
    func,=[n for n in ast.parse(s).body if isinstance(n,ast.FunctionDef) and n.name=='box24']
    require(BEFORE in '\n'.join(s.splitlines()[func.lineno-1:func.end_lineno]), 'Cabeçalho fora de box24')
    s=s.replace(BEFORE,AFTER,1).replace(anchor,VIEWS+'\n'+anchor,1)
    compile(s,'conta108','exec')
    return s.encode()


INSPECT = r"""
import re
assert g['ENV56']=='dev' and not g['PROD56']
for key in ('TEMPLATE25','agentView2612','PAGE75','PAGE74','PAGE80','ADMIN79'):
    html=g.get(key,'')
    print(key,html.lower().count('meus aplicativos'),flush=True)
    for m in list(re.finditer('Meus aplicativos',html,re.I))[:5]:
        start=html.rfind('href="',max(0,m.start()-215),m.start())
        if start>=0:
            href=html[start+6:m.start()].split('"',1)[0]
            if re.fullmatch(r"[#a-zA-Z0-9/'$_.:?!|&\[\](){},= -]{1,146}",href) and not re.search(r'[0-9a-f]{16}',href):
                print(' href',href,flush=True)
for k in ('sites','seo','universidade','performance'):
    page=g['box24'](k,'')[0]
    print(k,'cabecalho',page.count('Meus aplicativos</a>'),flush=True)
"""

PROBE = r"""
from html.parser import HTMLParser
class AppLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.dest=[]
        self.href=None
        self.logout=False
    def handle_starttag(self,t,a):
        if t=='a':self.href=dict(a).get('href')
        if t=='form' and dict(a).get('action')=='sair':self.logout=True
    def handle_endtag(self,t):
        if t=='a':self.href=None
    def handle_data(self,d):
        if self.href and d.strip()=='Meus aplicativos':self.dest.append(self.href)
assert g['ENV56']=='dev' and not g['PROD56']
assert g['ORIGIN']['portal']=='https://portal-dev.imaginecomunica.com.br'
assert g['URL107']=='https://conta-dev.imaginecomunica.com.br'
link=g['ORIGIN']['portal']+'/contratar/#aplicativos'
for k in ('sites','seo','universidade','performance'):
    doc,n,cc=g['box24'](k,'')
    refs=AppLinks()
    refs.feed(doc)
    assert refs.dest==[link] and refs.logout and n
    print('cabecalho',k,'OK',flush=True)
for key in ('TEMPLATE25','agentView2612'):
    t=g[key]
    assert t.count('href="'+link+'">Meus aplicativos')==1
    assert 'href="${esc(BOOT.portal)}">Meus aplicativos' not in t
    print('agentes',key,'OK',flush=True)
assert "staff||native?start:'/contratar/#aplicativos'" in g['PAGE75']
assert "side('Meus aplicativos','#aplicativos'" in g['PAGE80']
assert 'resume82' in g['PAGE80']
assert set(g['ENTRY_PRODUCTS_DEV'])=={'agents','sites','seo','performance','universidade','crm','portal'}
print('Financeiro, Portal e destinos dos sete produtos OK',flush=True)
"""

def render(source, inspect=False):
    script="g={'__name__':'qa'}\nexec("+repr(source.decode())+",g)\n"+(INSPECT if inspect else PROBE)
    result=subprocess.run(['runuser','-u','imagine-conta21','-g','www-data','-G','imagine-conta21',
                           '--','python3','-IBu','-'],input=script.encode(),capture_output=True,timeout=60)
    for s in result.stdout.decode(errors='replace').splitlines():
        if s.startswith((' href ','sites ','seo ','universidade ','performance ','cabecalho ','agentes ',
                         'TEMPLATE25 ','agentView2612 ','PAGE75 ','PAGE74 ','PAGE80 ','ADMIN79 ','Financeiro,')):
            print(s[:153],flush=True)
    if result.returncode:
        print('Linhas',re.findall(rb'File "<(stdin|string)>", line ([0-9]+)',result.stderr)[-6:])
        for m in ('menu do Financeiro','destino do Financeiro','menu dos Agentes'):
            if m.encode() in result.stderr:print('Verificar',m)
        raise RuntimeError('Falha no ensaio dos menus')


def exchange(original,target,read,write,restart,health):
    require(read()==original,'Versão ativa alterada durante o ensaio')
    try:
        write(target)
        restart()
        health()
        require(read()==target,'Verificar arquivo aplicado')
    except BaseException:
        if read()==target:
            write(original)
            restart()
            health()
            require(read()==original,'Reversão incompleta')
            print('Versão anterior restaurada e verificada')
        raise


def main(mode):
    require(sys.flags.isolated and __debug__ and os.geteuid()==0,'Use python3 -IB no console Dev')
    require(mode in ('inspect','plan','apply','verify','back'),'Escolha inspect, plan, apply, verify ou back')
    os.umask(0o077)
    require(checked(HERE)==OPS/'conta108','Diretório privado da operação incorreto')
    checked(OPS)
    checked(OLD)
    def module(name):
        path=checked(OLD/name)
        data=path.read_bytes()
        require(digest(data)==SIGNED[name],'Conferir a versão da Conta')
        mod={'__name__':'qa108','__file__':str(path)}
        exec(compile(data,str(path),'exec'),mod)
        return mod
    env=module('conferir.py')['ops']()
    v107=module('migrar.py')
    x=env['x']
    path=x.code
    require(path.is_file() and path.resolve()==path and path.stat().st_nlink==1,'Arquivo ativo inválido')
    backup=HERE/'conta.before'
    with (OLD/'lock').open('a') as f,(x.D/'lock').open('a') as lock,(OPS/'cliente52/qa/lock').open('a') as qa:
        for fd in (f,lock,qa):fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        old=checked(OLD/'conta.before').read_bytes()
        require(digest(old)==v107['PRIOR'],'Rever a base anterior')
        base=v107['integrate'](old)
        active=path.read_bytes()
        print('R107',digest(base),flush=True)
        if mode=='inspect':
            require(active==base,'Base divergente')
            render(active,True)
            return
        target=integrate(base)
        require(active in (base,target),'A Conta mudou, conferir antes de instalar')
        installed=active==target
        print('R108',digest(target),flush=True)
        if installed or backup.exists():
            require(checked(backup).read_bytes()==base,'Backup divergente')
        if mode=='back' and not installed:return
        if mode=='verify':require(installed,'Ainda não instalado')
        def health():
            subprocess.run(['systemctl','is-active','--quiet','imagine-conta21'],check=True)
            v107['probe'](True)
        def restart():
            x.ns['restart']()
            time.sleep(2)
        if mode!='back':
            render(target)
            v107['rehearsal'](target)
            health()
        if mode=='apply' and not installed:
            if not backup.exists():
                with backup.open('xb') as dst:
                    dst.write(base)
                    dst.flush()
                    os.fsync(dst.fileno())
            require(checked(backup).read_bytes()==base,'Backup inválido')
            print('Cópia da R107 conferida',flush=True)
            exchange(base,target,path.read_bytes,lambda data:env['new106'](path,data),restart,health)
        elif mode=='back':
            exchange(target,base,path.read_bytes,lambda data:env['new106'](path,data),restart,health)
        print('Conta Dev',mode,'OK',flush=True)


if __name__=='__main__':
    try:
        main(sys.argv[1])
    except Exception as exc:
        print(type(exc).__name__,str(exc)[:92] if type(exc)==RuntimeError else 'Conferir versão instalada')
        sys.exit(1)
