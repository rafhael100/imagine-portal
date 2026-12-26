from playwright.sync_api import sync_playwright
from pathlib import Path
from urllib.parse import urlsplit
from tempfile import TemporaryDirectory
import json,os,shutil,sys
from patch_admin import panel,render,patch
from central import serve, PROJECTS
from fixture import build

def exercise(source):
 h,f=build(source)
 dummy="""def manage49(ctx,u,b):
    if b.get('op')=='notices106':return staff106(ctx,u,b)
class Endpoint(BaseHTTPRequestHandler):pass
"""
 raw=patch(dummy.encode())
 for prod in [True,False]:
    g=dict(ADMIN79=h,PROD56=prod,ENV56='prod' if prod else 'dev',BaseHTTPRequestHandler=object)
    exec(raw,g)
    assert (g['ADMIN79']==h)==prod
 assert g['ADMIN79']==render(h,panel())
 try:patch(raw)
 except ValueError:pass
 else:raise AssertionError('duplicação')
 print('Montagem R83–R106, proteção Dev e segunda instalação OK')
 with TemporaryDirectory() as tmp,sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM') or shutil.which('chromium'),args=['--no-sandbox'])
    for mode,width in [('admin',1366),('admin',375),('admin',320),('reader',375)]:
        page=browser.new_page(viewport=dict(width=width,height=930))
        page.set_default_timeout(3100)
        errs=[];calls=[]
        page.on('pageerror',lambda e:errs.append(str(e)))
        user=dict(id='titular' if mode=='admin' else 'reader',name='Teste',acl={x:['total'] if mode=='admin' else ['consultar'] for x in f['projects']},role='Teste',department='Admin')
        def must(v):
            if not v:raise ValueError()
        def feed(*args):
            r=dict(kind='channel',company='Teste <img src=teste>',source='local',level='red',state='EXPIRED',history=[[1788500000,'EXPIRED']],at=1788500000,ref='b'*64,rev=1,assigned=False,mine=False,helped=False,done=False,read=False)
            return dict(counts=[1,1,1],page=0,size=5,rows=[r],staff=True,edit=True)
        g.update(DB=Path(tmp)/'qa.sqlite',permits48=lambda u,p,k:'total' in u['acl'][p],must48=must,staff106=feed,Deny48=ValueError)
        def handle(route):
            req=route.request
            if urlsplit(req.url).hostname!='example.test':
                errs.append('fora do ensaio');return route.abort()
            if urlsplit(req.url).path=='/imagine-admin/':return route.fulfill(content_type='text/html',body=g['ADMIN79'])
            if req.method!='POST':return route.fulfill(status=404)
            q=req.post_data_json
            op=q.get('op',q.get('act'));calls.append(op)
            if op=='init':res=dict(app='portal',projects=f['projects'],home=f['home'],csrf='qa',user=user)
            elif op=='centralAvisos':res=g['manage49'](None,user,q)
            elif op=='notices106':res=feed()
            else:res=dict(orders=[],customers=[],shop80=[])
            return route.fulfill(json=res)
        page.route('**/*',handle)
        L=lambda q:page.locator('im-central '+q)
        click=lambda cmd:L('[data-cmd="'+cmd+'"]').first.click()
        def fits():
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
            assert L('main').evaluate('el=>el.scrollWidth<=el.clientWidth+1')
        def back():
            if width<=720:click('back')
        try:
            page.goto('https://example.test/imagine-admin/')
            if mode=='reader':
                page.locator('#delivery83').wait_for()
                assert not page.locator('im-central').count() and 'centralAvisos' not in calls and not errs
                print('Leitor sem acesso OK');continue
            if mode=='admin':click('launch')
            L('.item').first.wait_for();fits()
            if os.getenv('QA_DIR'):page.screenshot(path=os.environ['QA_DIR']+'/'+mode+str(width)+'.png')
            assert not L('.item img').count()
            click('sources');L('.map').wait_for();fits()
            click('new')
            L('input[name=day]').fill(L('input[name=day]').get_attribute('min'));L('button[type=submit]').click()
            L('.detail h2').get_by_text('Acompanhar análise do aplicativo').wait_for();fits()
            if mode=='admin':
                L('[data-ref="'+'b'*64+'"]').click() if width>720 else (back(),L('[data-ref="'+'b'*64+'"]').click())
                click('meta');page.locator('im-avisos106 dialog').wait_for()
                page.keyboard.press('Escape');click('launch');page.keyboard.press('Escape')
                assert not L('dialog').is_visible()
            assert not errs,errs
            print(mode,width,'OK')
        except Exception:
            print(mode,width,errs,calls[-8:],L('main').all_inner_texts()[0][:160] if L('main').count() else 'sem painel')
            raise
        finally:page.close()
    browser.close()
if __name__=='__main__':exercise(sys.argv[1])
