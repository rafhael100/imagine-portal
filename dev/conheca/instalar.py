"""Aplicação incremental e reversível restrita ao Portal Dev."""
from pathlib import Path
import fcntl,hashlib,importlib.util,os,re,subprocess,sys,time
OPS=Path('/var/lib/imagine-ops')
HERE=Path(__file__).resolve().parent
PREV={'conta107/conferir.py':'2034cf13cbb571eddb32bbd09e96a961fcd3b89842baefe76834a0f255346a65',
      'conta107/migrar.py':'c243822feb19a35e29f245e2a6f92ac61ba28cc37cf5030e6600abf0d0b966e7',
      'conta108/atalhos.py':'ee3c09468cc5ae6bb2c4bff1a3fc16800cd6be7f48c1c01bbb3ea600180e4005'}
HASHES={'admin.js': '2491297618ecf3a79c6eba565910473beea6c266567f2c6c281504b2c79c01ab', 'eventos.py': 'a01d9183438cd5f7b5da074649e490b0d3b9e1cfb740212c246c767c0b5fc437', 'integrar.py': '78239f2c142633870578590813dc70f9d973e84442c769d0655d5210347e0162', 'roteiros.json': '4228f078dae74dd2ec473be5b56c2aed3ffac9dd87606898f7a26e9a78da92f6', 'tour.css': 'c4b1bcbdd0fa2dc031a5ca17b7e839ad4a2fbe0b003c41008bc015aa22bb1180', 'tour.js': '41f9dbceda361217dd4227d67c5a99a0a0a7a89b77bdd6c148af6d0c7fa10754', 'test_tour.py': 'dd0abeb357aea29571201a9aca99252bb3e78c6b5851ce8020e17f158f77dd70', 'test_interface.py': 'e59ea31f885c4cef362c920775227104545b9334bd84bcb00e2dd96721831a85'}
def sha(b):return hashlib.sha256(b).hexdigest()
def check(ok,msg):
    if not ok:raise RuntimeError(msg)

def safe(p):
    check(p.resolve()==p and p.stat().st_uid==0 and not p.stat().st_mode&0o022,'Permissões inesperadas')
    return p

def load(p,expected):
    check(sha(safe(p).read_bytes())==expected,'Código divergente '+p.name)
    spec=importlib.util.spec_from_file_location('tfc_'+p.stem,p)
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

def prepare(ref):
    for name,expected in HASHES.items():
        dest=HERE/name
        if not dest.exists():
            check(re.fullmatch('[a-f0-9]{40}',ref),'Commit necessário')
            url='https://raw.githubusercontent.com/rafhael100/imagine-portal/'+ref+'/dev/conheca/'+name
            data=subprocess.check_output(['curl','-qfsS','--max-time','25','--retry','2','--max-filesize','100000',url],timeout=86)
            check(sha(data)==expected,'Conteúdo divergente '+name)
            with dest.open('xb') as f:f.write(data)
        check(sha(safe(dest).read_bytes())==expected,'Arquivo divergente '+name)
    return load(HERE/'integrar.py',HASHES['integrar.py'])

CHECK=r"""
assert g['ENV56']=='dev' and not g['PROD56']
assert g['ORIGIN']['portal']=='https://portal-dev.imaginecomunica.com.br'
assert len(g['TOURS_FC'])==11 and sum(len(x[1]) for x in g['TOURS_FC'].values())==42
assert 'fcTour' in g['PORTAL_FC'] and 'Conheça com o Faísca' in g['PORTAL_FC']
assert 'fcTour' not in g['PAGE80'] and 'fcStats' in g['ADMIN79'] and 'data-admin-origin="110"' in g['ADMIN79']
assert set(g['catalog80']())<=set(g['TOURS_FC'])
assert 'form-action' in str(g['shopEndpoint80'].__code__.co_consts)
from types import SimpleNamespace
g['member80']=lambda h:None
for app in ('portal','comercial'):
    try:g['respond80'](SimpleNamespace(headers={}),app,dict(op='tourFaisca',csrf='x'))
    except g['Invalid80'] as exc:assert exc.status in (401,403)
    else:raise AssertionError()
print('TOUR_OK')
"""
def check_source(data):
    prog="g={'__name__':'qa'}\nexec("+repr(data.decode())+",g)\n"+CHECK
    proc=subprocess.run(['runuser','-u','imagine-conta21','-g','www-data','-G','imagine-conta21',
        '--','python3','-IBu','-'],input=prog.encode(),capture_output=True,timeout=80)
    if proc.returncode or b'TOUR_OK' not in proc.stdout:
        print('Ensaio',re.findall(rb'File "<(stdin|string)>", line ([0-9]+)',proc.stderr)[-4:],
              re.findall(rb'^([A-Za-z]+Error)',proc.stderr,re.M)[-1:])
        raise RuntimeError('Ensaio do Portal falhou')
    print('11 tours, 42 etapas, Admin, CSP e sessão OK',flush=True)

def main(mode,ref=''):
    check(sys.flags.isolated and __debug__ and os.geteuid()==0,'Use python3 -IB na VPS Dev')
    check(mode in ('plan','apply','verify','back'),'Modo desconhecido')
    check(safe(HERE)==safe(OPS)/'portal-faisca' and safe(Path(__file__))==HERE/'instalar.py','Diretório incorreto')
    check(safe(Path('/etc/imagine-marketing56/active')).read_text().strip()=='dev','Somente Dev')
    os.umask(0o077)
    for d in ('conta107','conta108'):safe(OPS/d)
    env,mig,old=[load(OPS/key,signature) for key,signature in PREV.items()]
    env=env.ops()
    x=env['x']
    p=x.code
    check(p.is_file() and p.resolve()==p and p.stat().st_nlink==1,'Arquivo de serviço inválido')
    patch=prepare(ref if mode=='plan' else '')
    bak=HERE/'antes.py'
    with (OPS/'conta107/lock').open('a') as f,(x.D/'lock').open('a') as a,(OPS/'cliente52/qa/lock').open('a') as b:
        for fd in (f,a,b):fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        live=p.read_bytes()
        prior=safe(bak).read_bytes() if bak.exists() else live
        candidate=patch.integrate(prior,patch.files())
        check(live in (prior,candidate),'Outra versão ativa. Refazer conferência.')
        print('Antes',sha(prior),'Depois',sha(candidate),flush=True)
        def health():
            subprocess.run(['systemctl','is-active','--quiet','imagine-conta21'],check=True)
            head,doc=mig.request('https://portal-dev.imaginecomunica.com.br','/contratar/')
            check('content-security-policy:' in head.lower() and 'no-store' in head.lower(),'Rever resposta de segurança')
            check((b'fcTour' in doc)==(p.read_bytes()==candidate),'Versão HTTPS divergente')
        def restart():
            x.ns['restart']()
            time.sleep(2)
        if mode!='back':
            check_source(candidate)
            health()
        if mode=='plan':return
        if mode=='verify':
            check(live==candidate and bak.exists(),'Instalação pendente')
            return
        if mode=='back':
            check(bak.exists() and live==candidate,'Conferir cópia e versão ativa')
            target=prior
        else:
            check(sha(prior)==ref,'O Dev mudou depois do ensaio')
            if live==candidate:return
            if not bak.exists():
                with bak.open('xb') as f:
                    f.write(prior)
                    f.flush()
                    os.fsync(f.fileno())
            check(safe(bak).read_bytes()==prior,'Cópia divergente')
            target=candidate
        def write(data):
            check(p.read_bytes()==(live if data==target else target),'Concorrência detectada')
            env['new106'](p,data)
        old.exchange(live,target,p.read_bytes,write,restart,health)
        print('Portal Dev',mode,'OK',flush=True)

if __name__=='__main__':main(*sys.argv[1:])
