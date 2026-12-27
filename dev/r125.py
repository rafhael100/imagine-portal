"""Dev · ajuste de alinhamento do cartão de entrada. Não reinicia a Conta."""
from pathlib import Path
import os,sys,runpy,hashlib,fcntl,time,traceback
def align125(css):
    old='justify-content:center;align-content:center;'
    assert css.count(old)==1
    return css.replace(old,old+'justify-items:stretch;').replace('align-self:start;margin:40px','align-self:start;justify-self:start;margin:40px').replace('Atendimento em\\A um só lugar.', 'Sua equipe,\\A sempre conectada.')
def main(mode):
    assert sys.flags.isolated and __debug__ and os.geteuid()==0 and mode in ('apply','back','verify')
    cwd=Path.cwd()
    assert cwd==Path('/root/imagine-meta-dev-117')
    p=cwd/'r124.py'
    assert p.resolve()==p and p.stat().st_uid==0 and not p.stat().st_mode&0o022
    assert hashlib.sha256(p.read_bytes()).hexdigest()=='c5793f1eef46c198a82a78db90b12b07bc514f8325d5c8bf69488c4d304fc343'
    v=runpy.run_path(str(p))
    e,(m,paths,domain,get)=v['setup124']()
    private=m['trusted118'];rpc=m['call118'];write=m['atomic118']
    f=private(cwd/'lock118').open('a')
    fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
    ng,wa=paths
    a,b=[private(cwd/(x.name+'.before124')).read_text() for x in paths]
    photos=e['images'](get('conta','/via-conta/entrar/sites')[2])
    assert len(photos)==2
    def style(css):
        return css.replace('@@FACE@@',photos[0]).replace('@@LOGO@@',photos[1]).encode()
    before=v['css124'];after=align125(before)
    expected,previous=v['web124'](a,b,domain,style(before))
    assert ng.read_text()==expected
    updated=v['web124'](a,b,domain,style(after))[1]
    assert previous!=updated and previous.count('sub_filter_once on')==updated.count('sub_filter_once on')==2
    current=wa.read_bytes()
    assert current in (previous.encode(),updated.encode())
    backup=cwd/'whatsapp.before125'
    if current==previous.encode() and mode=='apply' and not backup.exists():
        with backup.open('xb') as fp:fp.write(current);fp.flush();os.fsync(fp.fileno())
    assert private(backup).read_bytes()==previous.encode()
    target=(previous if mode=='back' else updated).encode()
    if mode=='verify':assert current==target
    def health():
        rpc('nginx','-t')
        rpc('systemctl','is-active','--quiet','nginx.service','imagine-conta21.service')
        for path in ['/','/entrar','/cadastro']:
            c,h,doc=get('whatsapp',path)
            assert c==200 and v['asset'].encode() in doc if path!='/cadastro' else c==200 and v['asset'].encode() not in doc
            if path!='/cadastro':assert style(before if mode=='back' else after) in doc
            print('CHECK WhatsApp',path,'OK')
        for k in ['sites','portal','agents','universidade','performance','seo']:
            assert get(k)[0]==303
        print('CHECK demais entradas e backup OK')
    try:
        if current!=target:
            write(wa,current,target)
            rpc('nginx','-t');rpc('systemctl','reload','nginx.service');time.sleep(2)
        health()
    except BaseException:
        if current!=target and wa.read_bytes()==target:
            write(wa,target,current)
            rpc('nginx','-t');rpc('systemctl','reload','nginx.service')
            print('CHECK restaurado')
        raise
if __name__=='__main__':
    try:main(sys.argv[1]);print('R125',sys.argv[1],'OK')
    except BaseException as e:
        print('REVER',type(e).__name__,[f.lineno for f in traceback.extract_tb(e.__traceback__)][-6:])
        sys.exit(1)
