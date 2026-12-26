"""Ensaio e preparação sem privilégio. Executar na pasta de testes do Dev."""
from pathlib import Path
import os,sys,hashlib,re,subprocess,json

ROOT=Path(__file__).resolve().parent
FILES={
    "interface.py": "5719ef8497d4e5f58c1dba50fc21a8a7f46afce5df3a3c06550090d9c293895a",
    "central.css": "49cfd94609d4fa3db18a63b8d51c893cff9d78441541a36d069694ec0abe838b",
    "agents.css": "cc340c7bec4350db275620c1987d5dd2e28d050c35a0e6a3ed31c8642249e1ee",
    "brand.css": "528bdf76b3d46bae71243019bd0052b8c6db2248317aa680c2258c94ac0fcb5c",
    "queue.js": "53596548b277aacc4692acc813e93073a881cd8554c9e25bd3749bba897f6bd0",
    "build.py": "e1b6f1e655d0bd9b7aa038849ce29ee6eb74181f05c754b351a394d54214f3da",
    "release.py": "3580d00ec119f4e17b34a4a00c912d55479d4bd5dcea70e751112748f956e501",
    "test_queue.cjs": "74f64e0a54278f5493ebdb00d1a8b7a095d758d646ce8e48a7c34c11bc305b63",
    "browser.cjs": "cc1858b2560ae145d82433d97bbebd8eed91a51b6e00eef4f55958d895f8c527"
}  # preenchido na revisão


def fetch(url):
    return subprocess.check_output(['curl','-qfsS','--max-time','25','--max-filesize','6000000',url],timeout=28)


def public(host,path):
    return fetch('https://'+host+'-dev.imaginecomunica.com.br'+path).decode()


def main():
    assert __debug__ and sys.flags.isolated and os.geteuid()!=0
    rev=sys.argv[1]
    assert re.fullmatch('[a-f0-9]{40}',rev)
    folder=ROOT/('admin-'+rev[:10])
    folder.mkdir(mode=0o700,exist_ok=True)
    assert folder.resolve()==folder and folder.stat().st_uid==os.geteuid()
    for key,sig in FILES.items():
        path=folder/key
        assert not path.is_symlink()
        if not path.exists():
            blob=fetch('https://raw.githubusercontent.com/rafhael100/imagine-portal/'+rev+'/dev/admin-integrado/'+key)
            assert hashlib.sha256(blob).hexdigest()==sig
            with path.open('xb') as handle:handle.write(blob)
        assert hashlib.sha256(path.read_bytes()).hexdigest()==sig
    print('Integridade OK',folder.name,flush=True)
    sys.path.insert(0,str(folder))
    import interface,build
    pieces=build.read()
    admin=public('agents','/imagine-admin/')
    legacy=public('agents','/admin')
    print('Páginas',len(admin),len(legacy),'R106', 'data-avisos="R106"' in admin,flush=True)
    if 'live' not in sys.argv:
        brand=public('comercial','/servicos/imagine-whatsapp/')
        logo=re.search(r'src="data:image/png;base64,([a-zA-Z0-9+/=]+)"[^>]*alt="Imagine Comunica',brand)
        # Um ícone local basta para testes que não dependem da imagem disponível.
        blank='iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII='
        logo=logo[1] if logo else blank
        face=re.search('data:image/webp;base64,[a-zA-Z0-9+/=]+',admin)
        face=face[0] if face else 'data:image/png;base64,'+blank
        css=pieces['brand.css']
        admin=interface.admin(admin,css+pieces['central.css'],logo,face)
        legacy=interface.entry(legacy,css,logo,face)
    assert all('data-im-ui="admin-2612"' in doc for doc in (admin,legacy))
    assert 'id="access"' in legacy and 'im-projects' in admin
    subprocess.run(['node',str(folder/'test_queue.cjs')],check=True)
    subprocess.run(['node',str(folder/'browser.cjs')],input=json.dumps([admin,legacy]).encode(),
                   check=True,cwd=ROOT,env=dict(os.environ,TMPDIR=str(ROOT)),timeout=110)
    print('Validação concluída',folder.name,flush=True)


if __name__=='__main__':
    main()

