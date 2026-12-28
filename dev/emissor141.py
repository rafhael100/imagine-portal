"""Emissor Dev. Boleto e Pix na mesma cobrança mensal. Mantém o checkout existente."""
import hashlib,os,sys,stat,subprocess,runpy,re,time,datetime,traceback,fcntl,tempfile
from pathlib import Path
def sha(x):return hashlib.sha256(x).hexdigest()
def prepare(source):
    def sub(a,b):
        nonlocal source
        if source.count(a)!=1:raise ValueError('base '+a[:16])
        source=source.replace(a,b)
    sub("fields=dict(customer=cid,billingType='PIX',value=total/100", """monthly=q.get('mode141')=='monthly'
        check(not monthly or op in ('issue','sync'))
        kind='BOLETO' if monthly else 'PIX'
        fields=dict(customer=cid,billingType=kind,value=total/100""")
    sub("description='Imagine Comercial - Teste '+oid[:10].upper()", "description=('Imagine - Mensalidade Dev ' if monthly else 'Imagine Comercial - Teste ')+oid[:10].upper()")
    sub("r['billingType']=='PIX'", "(r['billingType']==kind or (monthly and r['billingType']=='PIX' and r['status']=='RECEIVED'))")
    sub("url=p.get('invoiceUrl') or ''",r"""if monthly:
            out['mode141']='monthly'
            slip=p.get('bankSlipUrl') or ''
            if p['status'] in ('PENDING','OVERDUE') and re.fullmatch(r'https://(?:www\.)?sandbox\.asaas\.com/b/(?:pdf/)?[A-Za-z0-9_-]+',slip):
                out['boleto141']=slip
        url=p.get('invoiceUrl') or ''""")
    sub("out.update(png=picture,payload=qr['payload'][:2048])","""out.update(png=picture,payload=qr['payload'][:2048])
                if monthly and 'payload' not in out:out['payload']=qr.get('payload','')[:2048]""")
    assert "HOST='api-sandbox.asaas.com'" in source and 'notificationDisabled=True' in source
    compile(source,'gateway','exec')
    return source.encode()

def main(mode):
    assert mode in ('plan','apply','verify','back','proof') and sys.flags.isolated and __debug__ and os.geteuid()==0
    work=Path.cwd()
    assert work==Path('/root/imagine-meta-dev-117')
    os.umask(0o077)
    lock=(work/'lock118').open('a')
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    path=Path('/opt/imagine-pix80/gateway.py')
    backup=work/'pix141.before'
    def secure(p):
        assert p.resolve()==p and p.is_file() and p.stat().st_uid==0 and not p.stat().st_mode&0o022
        return p
    old=secure(backup if backup.exists() else path).read_bytes()
    assert sha(old)=='dc3dea4d77da18718eba7d086f5bffdab3e927995e30debe7220fd0c151a5613'
    new=prepare(old.decode())
    cur=secure(path).read_bytes()
    assert cur in (old,new)
    print('CHECK emissor Sandbox',sha(cur)[:16],sha(new)[:16])
    code=secure(Path('/opt/imagine-conta21/api.py'))
    g=runpy.run_path(str(code))
    assert g['ENV56']=='dev' and not g['PROD56']
    def health():
        subprocess.run(['systemctl','is-active','--quiet','imagine-pix80.service'],check=True)
        assert g['gateway80'](dict(op='health')).get('ok') is True
    def install(content):
        attrs=path.stat()
        with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
            f.write(content);f.flush()
            os.fchown(f.fileno(),attrs.st_uid,attrs.st_gid)
            os.fchmod(f.fileno(),stat.S_IMODE(attrs.st_mode));os.fsync(f.fileno())
        os.replace(f.name,path)
        assert path.read_bytes()==content
        subprocess.run(['systemctl','restart','imagine-pix80.service'],check=True)
        for i in range(8):
            time.sleep(1)
            try:health();return
            except Exception:
                if i==7:raise
    if mode=='plan':return health()
    if mode in ('apply','back'):
        target=old if mode=='back' else new
        if cur!=target:
            if not backup.exists():
                with backup.open('xb') as b:b.write(old);b.flush();os.fsync(b.fileno())
            assert secure(backup).read_bytes()==old
            try:install(target)
            except BaseException:
                install(cur);raise
        return health()
    assert cur==new
    if mode=='verify':return health()
    # Uma única empresa fictícia isolada. A repetição usa a mesma data e referência.
    date=work/'slip141.date'
    if not date.exists():
        with date.open('x') as f:f.write(g['day74']())
    today=secure(date).read_text()
    assert today==g['day74']()
    due=g['shift78'](today,10)
    key=g['stamp75']('simulacao141','metodos')
    assert key!=g['owner74']()
    req=dict(op='issue',mode141='monthly',tenant=key,due=due,id=g['stamp75']('mensal139',key,due),value=1000,payment=None)
    for op in ('issue','sync'):
        req['op']=op
        res=g['gateway80'](req)
        if not res.get('ok'):
            print('REVER Sandbox',sorted(res.keys())[:4]);return sys.exit(2)
        assert res['mode141']=='monthly' and res['status']=='PENDING' and res['value']==req['value'] and res['due']==due
        assert res.get('url') and res['ref']=='imagine80-pix-'+req['id'] and req['payment'] in (None,res['payment'])
        req['payment']=res['payment']
        print('CHECK',op,due,'pendente','boleto',bool(res.get('boleto141')),'copia',bool(res.get('payload')),'QR',bool(res.get('png')))
    print('CHECK mesma cobranca. Sem pagamento.')
if __name__=='__main__':
    try:main(sys.argv[1]);print('CHECK emissor',sys.argv[1],'OK')
    except Exception as e:
        print('REVER',type(e).__name__,[f.lineno for f in traceback.extract_tb(e.__traceback__)][-6:])
        if isinstance(e,ValueError) and str(e).startswith('base '):print(str(e))
        if isinstance(e,SyntaxError):print('syntax',e.lineno)
        sys.exit(1)

