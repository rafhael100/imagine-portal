"""Verificação de componentes de navegação. Só modelos estáticos do Dev."""
import sys, inspect, runpy, hashlib, os
from pathlib import Path
def survey122(g):
    import re
    assert g['ENV56']=='dev' and not g['PROD56']
    assert len(g['PROJECT48'])==10
    labels=['Trocar projeto','Meus aplicativos','Aplicativos','Voltar ao Portal','/via-conta/painel','<header','data-return122']
    print('CHECK box',[(k, sum(str(c).count('aplicativos') for c in f.__code__.co_consts if isinstance(c,str))) for k,f in g.items() if callable(f) and hasattr(f,'__code__') and any('aplicativos' in str(c) for c in f.__code__.co_consts if isinstance(c,str))][:8])
    for name,s in sorted(g.items()):
        if not isinstance(s,str) or not re.fullmatch(r'[A-Z][A-Za-z_0-9]{1,36}',name) or len(s)<500:continue
        if not any(i.lower() in s.lower() for i in (*labels,'imagine-admin/','portal}')):continue
        print('CHECK',name,*(s.count(z) for z in labels))
        if name in ('PAGE80','JS81','ADMIN79','HTML48','PAGE74','PAGE76','PAGE75'):continue
        for pat in ('Meus aplicativos','>Aplicativos','Voltar ao Portal'):
            if pat in s:
                left=s.split(pat)[0][-52:].split('\n')[-1]
                if not re.search(r'[@]|[A-Za-z0-9_]{17}',left):print('CHECK nav',name,re.sub(r'https?://[^/ ]+','',left),pat)
    for k,snippets in {'PAGE75':['<header','Meus aplicativos','/via-conta/painel'],'PAGE76':['<header','Meus aplicativos','/via-conta/painel'],'PAGE74':['Trocar projeto','Aplicativos'],'ADMIN79':['Trocar projeto','out49'],'HTML48':['out49']}.items():
        s=g.get(k,'')
        for p in snippets:
            i=s.find(p)
            if i<0:continue
            bit=s[max(0,i-50):i+56].replace('\n',' ')
            bit=re.sub(r'https?://[^/ ]+|[A-Za-z0-9_]{20,}|[\w.]+@[\w.]+','*',bit)
            print('CHECK',k,bit)
def main():
    assert sys.flags.isolated and __debug__ and os.geteuid()==0
    cwd=Path.cwd()
    assert cwd==Path('/root/imagine-meta-dev-117')
    p=cwd/'r118.py'
    assert p.resolve()==p and p.stat().st_uid==0 and not p.stat().st_mode&0o022
    assert hashlib.sha256(p.read_bytes()).hexdigest()=='b3ee5cd79982f10d31382fdb11368c88924543a862d125455a6f5805a2090dca'
    m=runpy.run_path(str(p))
    b=m['trusted118'](Path('/opt/imagine-conta21/api.py')).read_bytes()
    assert b'data-notices=' in b
    m['run118local']("g={'__name__':'qa'}\nexec(compile("+repr(b)+",'conta','exec'),g)\n"+inspect.getsource(survey122)+"\nsurvey122(g)\n")
if __name__=='__main__':
    try:main()
    except Exception as e:
        print(type(e).__name__)
        sys.exit(1)
