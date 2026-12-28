"""Executar com uma cópia local da página do Portal Dev, sem sessão e sem rede."""
from pathlib import Path
from urllib.parse import urlsplit
import json,sys,os
from playwright.sync_api import sync_playwright

def check(browser,html,steps):
    page=browser.new_page(viewport={'width':1366,'height':900})
    issues=[]
    page.on('pageerror',lambda e:issues.append(str(e)))
    page.set_default_timeout(4000)
    mode='empty'
    def fake(route):
        request=route.request
        u=urlsplit(request.url)
        if u.netloc=='portal.example.test' and request.method=='GET' and u.path=='/contratar/':
            return route.fulfill(body=html,content_type='text/html')
        if u.netloc=='portal.example.test' and request.method=='POST' and u.path in ('/contratar/api','/financeiro/api'):
            msg=request.post_data_json
            op=msg['op']
            if u.path=='/financeiro/api' and op=='init':
                return route.fulfill(json=dict(k='example',mode='shop',a={'admin':False},rows=[],warnings=[],today='2026-12-28'))
            if op=='init':
                entry=dict(k='example',name='Empresa de exemplo',demo=True,csrf='test',canBuy=mode!='reader')
                cat={k:dict(title=v[0],choices={'sample':['Plano de teste',12000]},type='mensal') for k,v in steps.items() if k not in ('universidade','growth')}
                return route.fulfill(json=dict(account=entry,day=15,orders=[],area='portal',catalog=cat,portal='https://portal.example.test',sales='https://comercial.example.test'))
            if op=='overview90':
                rows=[] if mode!='mixed' else [dict(offer=k,title=steps[k][0],stage=stage,access=state,ref='teste',label=state,num='IMD-2026-000000'+str(n)) for n,(k,stage,state) in enumerate([('whatsapp','done','Ativo'),('site','brief','Ativo'),('social','done','Suspenso')])]
                return route.fulfill(json=dict(rows=rows,links={},implants=[],orders=[],warnings=[],memory=False,ratings=0,pending=[],today='2026-12-28',current=0,future=0,day=15))
            if op=='tourFaisca' and msg['event'] in ('open','start','explore','step','interact','complete','plans'):
                return route.fulfill(json={'ok':True})
        issues.append((u.hostname,u.path))
        route.abort()
    page.route('**/*',fake)
    loc=page.locator
    def action(key):return loc('#fcTour [data-tour="'+key+'"]')
    def open_product(k):loc('[data-product="'+k+'"] [data-tour="open-'+k+'"]').click()
    def fit():
        assert not issues,issues
        assert page.evaluate('''document.documentElement.scrollWidth<=innerWidth+1 &&
         Array.from(document.querySelectorAll(".fcHeader,.fcFoot,.fcScroll")).every(el=>el.getBoundingClientRect().bottom<=innerHeight+1 && el.scrollWidth<=el.clientWidth+1)''')
    for mode in ('mixed','reader','empty'):
        page.goto('about:blank')
        page.goto('https://portal.example.test/contratar/#inicio')
        loc('.fcTile').first.wait_for()
        assert loc('.fcTile').count()==len(steps)
        fit()
        if mode=='mixed':
            assert 'já atende pelo WhatsApp' in loc('.fcIntro').inner_text()
            for k,caption in [('whatsapp','Acessar sistema'),('site','Acompanhar implantação'),('social','Regularizar acesso')]:
                assert caption in loc('[data-product="'+k+'"]').inner_text()
            open_product('crm');action('free').click();action('step-4').click();action('guide').click()
            page.keyboard.press('Escape')
            assert loc('#fcTour').count()==0
        elif mode=='reader':
            open_product('crm');action('plans').click()
            assert not action('continue').count()
            assert 'responsável' in loc('.fcOffer').inner_text()
            action('close').click()
        else:
            for width in (1366,390,320):
                page.set_viewport_size({'width':width,'height':568 if width==320 else 850})
                for key,(_,_,items) in steps.items():
                    open_product(key);action('start').click()
                    for step in items:
                        assert action('plans').inner_text()=='Contratar agora'
                        fit();action('try').click();fit()
                        assert loc('.fcResult b').inner_text().split()==step[4].split()
                        action('next').click()
                    assert 'O que faz sentido' in loc('#fcTour h2').inner_text()
                    action('plans').click()
                    assert bool(action('continue').count())==(key not in ('universidade','growth'))
                    action('close').click()
    assert not issues,issues
    page.close()
    print('Interface, 3 perfis, 3 larguras e 42 ações sem rede OK')

if __name__=='__main__':
    root=Path(__file__).resolve().parent
    with sync_playwright() as w:
        br=w.chromium.launch(executable_path=os.environ.get('CHROMIUM'))
        check(br,Path(sys.argv[1]).read_text(),json.loads((root/'roteiros.json').read_text()))
        br.close()
