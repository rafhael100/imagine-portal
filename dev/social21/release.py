"""Instalador complementar do Social Dev. Exige o commit verificado da vitrine 838."""
from pathlib import Path
import os,json,hashlib,re,fcntl,sys,time,traceback,subprocess as sp
if not __debug__ or not sys.flags.isolated or os.geteuid()!=0:raise RuntimeError('Python 3 isolado obrigatório')
os.umask(0o077)
D=Path('/var/lib/imagine-ops/valor21')
HERE=Path(__file__).resolve().parent
original=D.parent/'valor1/socialvalor.py'
def checked(path):
    assert path.resolve()==path and path.stat().st_uid==0 and not path.stat().st_mode&0o022
    return path
def digest21(path):
    return hashlib.sha256(checked(path).read_bytes()).hexdigest()
def verifyFiles21(folder,manifest):
    for line in checked(folder/manifest).read_text().splitlines():
        sha,path=line.split('  ')
        assert digest21(folder/path)==sha
def private21(v1,privatefile):
    # O manifesto privado não vai ao GitHub. Vinculação só ao piloto previamente conferido.
    assert digest21(privatefile)=='f47accc4d5183eedc348a0f987bc8c6307e2fa87eae8432f5ac7dbc680c7804c'
    phone,page,fp1,ig1,fp2,ig2,story=privatefile.read_text().splitlines()
    src=v1['partsV']['pilot']
    target=re.search(r"p\['target'\]=='(\d+)'",src).group(1)
    brand=re.search(r"w\['brand'\]\['name'\]=='([^']+)'",src).group(1)
    urls={}
    for code,facebook,instagram in [('F01',fp1,ig1),('F02',fp2,ig2)]:
        urls[(code,'Facebook')]='https://www.facebook.com/permalink.php?story_fbid='+facebook+'&id='+page
        urls[(code,'Instagram')]='https://www.instagram.com/p/'+instagram+'/'
    urls[('S01','Instagram')]='https://business.facebook.com/latest/insights/object_insights/?content_id='+story
    pins={}
    for q in v1['partsV']['evidence']:
        for (code,net),url in urls.items():
            if q['title'].startswith(code+' '):
                pins[q['id']+'-1-'+net]=dict(at=q['at'],title=q['title'],text=q['text'],url=url,archived=code=='S01',
                    proof='Publicação conferida na Meta em 25/12/2026 · '+net,checked=1798244160)
    assert len(pins)==5
    return dict(pilotPhone21=phone,pilotTarget21=target,pilotBrand21=brand,pinned21=pins)

if __name__=='__main__':
    assert len(sys.argv)==5 and sys.argv[4]=='--piloto-imagine'
    shop=checked(Path(sys.argv[2]).resolve())
    for p in [HERE,D.parent,original.parent]:checked(p)
    assert digest21(original)=='7022bcfd3bef97cbf85541ed7ac8a6a0cac6641b39f4752fdf67df7de33addbc'
    assert digest21(shop/'dev/comercial/social/SHA256SUMS')=='275c9a6f4f8682348b256983f38719d9656a77f78fce693126fb0cf6ca35b014'
    verifyFiles21(shop,'dev/comercial/social/SHA256SUMS')
    verifyFiles21(HERE,'SHA256SUMS')
    v1={'__name__':'valor1','__file__':str(original)}
    exec(original.read_text().rsplit("with (x.D/'lock').open",1)[0],v1)
    x=v1['x'];g=v1['g']
    v1['gateV']()
    sys.path[:0]=[str(HERE),str(shop/'dev/comercial/social')]
    from integrate import integrate
    from patch import assemble2
    from build21 import parts
    pV2=parts()
    pins=private21(v1,Path(sys.argv[3]).resolve())
    pV2['flow']=''.join(k+'='+repr(v)+'\n' for k,v in pins.items())+pV2['flow']
    D.mkdir(mode=0o700,exist_ok=True)
    checked(D)
    exec(compile((HERE/'deploy.py').read_text(),'deploy.py','exec'))
