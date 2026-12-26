"""Preparar sem sudo e testar a tela pública com autenticação sintética no Chromium."""
import hashlib,os,re,sys,subprocess
from pathlib import Path

ROOT=Path(__file__).resolve().parent
FILES={
    "montar.py": "dd792aeb2664858df6a511579edb3b8b8ff8dc74ea2da42e9c5fe0569964214d",
    "fatores.py": "6bdf7e8daf4b9b1d6bb885ceeb69bda5bcabf96dee2e49355e6523e7e03ebd2b",
    "etapas.css": "4862b177c9117e6931f27bd829522c470e09ba2013e11d4909bccc83c953f1e8",
    "etapas.js": "9a204037e2212ec0c1b6a4f36661a2bfbaa27b89b05c76e443a91f440f8fafbe",
    "identidade.php": "8ad9d7331d576d70ac74fbcf71e1edf156500c75768b93e56875f22ecdeadc4d",
    "test_etapas.py": "c855098a65ebf7230add1ad89e7e1dbfb5c05f8efba1a94f93548bc74c5729c4",
    "test_identidade.php": "c5c4960967eda98e071bdd518955a0dd439071bb730650461d1e056340355aa3",
    "instalar.py": "92323c214bae0094b816d1bd697633a7dc08e4781301f505b07a6ec172853f7d",
    "navegador.cjs": "ae32a72bae728ee312f0854ae7dfc4382cbca4ee16ec398079d3889a8764cfea"
}  # manifesto


def get(url):
    return subprocess.check_output(['curl','-qfsS','--max-time','25','--max-filesize','5000000',url],timeout=28)


def main():
    rev=sys.argv[1]
    assert sys.flags.isolated and __debug__ and os.geteuid()!=0 and re.fullmatch('[0-9a-f]{40}',rev)
    folder=ROOT/('etapas-'+rev[:10])
    folder.mkdir(mode=0o700,exist_ok=True)
    for path in (ROOT,folder):
        assert path.resolve()==path and path.stat().st_uid==os.geteuid() and not path.stat().st_mode&0o022
    for key,sha in FILES.items():
        path=folder/key
        assert not path.is_symlink()
        if not path.exists():
            data=get('https://raw.githubusercontent.com/rafhael100/imagine-portal/'+rev+'/dev/admin-etapas/'+key)
            assert hashlib.sha256(data).hexdigest()==sha
            with path.open('xb') as f:f.write(data)
        assert hashlib.sha256(path.read_bytes()).hexdigest()==sha
    print('Integridade OK',folder.name,flush=True)
    sys.path.insert(0,str(folder))
    import montar
    page=get('https://agents-dev.imaginecomunica.com.br/imagine-admin/').decode()
    assert 'data-avisos="R106"' in page
    if 'live' not in sys.argv:
        page=montar.formulario(page,(folder/'etapas.js').read_text(),(folder/'etapas.css').read_text())
    assert 'adminFormDev' in page and 'adminCodeDev' in page
    subprocess.run(['node',str(folder/'navegador.cjs')],input=page.encode(),check=True,
                   env=dict(os.environ,TMPDIR=str(ROOT)),cwd=ROOT,timeout=125)
    print('Ensaio concluído',flush=True)


if __name__=='__main__':main()
