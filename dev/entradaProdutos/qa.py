"""Testes com a referência privada e identidades descartáveis do laboratório da Conta Dev."""
import os
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright
from install import integrate, allowed
from base_dev import g, api

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from entrada677.install import integrate as previous

# Na referência sintética o transporte HTTP não existe. Simular o bloco de
# resposta, verificando o código e os dados que chegam à escrita dos headers.
fixture = b"""class Endpoint(BaseHTTPRequestHandler):
    def denied(self):
        code=403
        result,mode,cc='negado',token(),None
        self.send_response(303 if mode=='redirect' else code)
        return result,mode,cc
"""
marker = b'class Endpoint(BaseHTTPRequestHandler):pass'
assert api.count(marker) == 1
base = previous(api.replace(marker,fixture))
exec(base,g)
origins = g['ORIGIN']
wa = origins['whatsapp']
host = urlsplit(wa).netloc
service = g['Access']()
try:
    service.page('whatsapp','entrar/agents','GET','','','','')
except PermissionError:
    print('Reproduzido antes do ajuste')
else:
    raise AssertionError('Base errada')

for scope in ('agents','products'):
    candidate = integrate(base, scope)
    for bad in (candidate, base.replace(b'def restartEntry677', b'def unexpected')):
        try:
            integrate(bad, scope)
        except (ValueError,RuntimeError):
            pass
        else:
            raise AssertionError('A revisão divergente deveria bloquear a instalação')
    exec(candidate, g)
    assert g['ENTRY_PRODUCTS_DEV']==allowed(scope)
    service = g['Access']()
    for dest in allowed('products'):
        path='entrar/'+dest
        url='/via-conta/'+path

        def page(body='',origin=origins[dest],method='POST',query=''):
            return service.page('whatsapp',path,method,origin,'',body,query)

        def fresh():
            doc=service.page(dest,'entrar','GET','','','','')[0]
            return 'chave='+re.search('name="chave" value="([0-9a-f]{64})"',doc)[1]

        def denied(origin=host,target=url):
            endpoint=object.__new__(g['Endpoint'])
            endpoint.path=target
            endpoint.command='POST'
            endpoint.headers={'Host':origin}
            status=[]
            endpoint.send_response=status.append
            content,nonce,cookie=endpoint.denied()
            assert status==[403] and nonce and not cookie
            return content

        if dest not in allowed(scope):
            assert denied()=='negado' and 'expired677' not in g['login'](dest,'f'*64)[0]
            continue
        body=fresh()
        before=service.pending.copy()
        for args in ({'origin':''},{'origin':'null'},{'origin':'https://other.example.test'},
                     {'query':'next=out'},{'body':'chave=malformada'}):
            try:
                page(**({'body':body}|args))
            except PermissionError:
                pass
            else:
                raise AssertionError('origem, formato ou parâmetros')
            assert not service.active and service.pending==before
        assert denied(origin='other.example.test')=='negado'
        for suffix in ('?a=1','/../','/','%00'):
            assert denied(target=url+suffix)=='negado'
        assert denied(target='/via-conta/confirmar')=='negado'
        doc,nonce,cc=page(body)
        assert 'id="signin"' in doc and 'expired677' in doc and cc and nonce
        before=service.pending.copy()
        assert len(before)==1
        for html,n,c in [page(body),page(method='GET'),page('chave='+'1'*64),(denied(),True,None)]:
            assert not c and n and not service.active and service.pending==before
            assert 'data-entry677' in html and 'name="chave"' not in html
            assert origins[dest]+'/via-conta/entrar' in html and '<script' not in html
            assert body[6:] not in html and 'id="signin"' not in html
            assert '@@' not in html
            if dest not in ('portal','crm'):
                assert 'Imagine '+g['name91'](dest) in html and 'Portal do cliente' not in doc
        expired=fresh()
        service.pending.clear()
        assert 'data-entry677' in page(expired)[0] and not service.active
        if dest=='agents':
            agent_form=doc
            agent_screen=html
        print('OK',scope,dest,'chave, origem, recarga GET/POST, expiração, 403')
    for flag,test in (('PROD56',True),('ENV56','prod')):
        save=g[flag]
        g[flag]=test
        try:
            assert g['deniedEntryDev'](host,'/via-conta/entrar/agents') is None
            try:
                g['restartEntry677']('agents')
            except PermissionError:
                pass
            else:
                raise AssertionError('fora do Dev')
        finally:
            g[flag]=save

with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.environ['CHROMIUM'])
    for width in (320,390,768,1440):
        p=browser.new_page(viewport=dict(width=width,height=820),reduced_motion='reduce')
        p.set_default_timeout(4000)
        invalid=[]
        pending=True

        def handler(route):
            req=route.request
            url=urlsplit(req.url)
            if url.path=='/via-conta/entrar/agents':
                return route.fulfill(body=agent_form,content_type='text/html')
            if url.path=='/atendimento/session':
                return route.fulfill(json=dict(mfa_required=pending,csrf='fake'))
            if url.path=='/atendimento/mfa/challenge':
                invalid.append(1)
                return route.fulfill(status=422,json={'message':'rejected'})
            if url.path=='/via-conta/entrar':
                return route.fulfill(content_type='text/html',body='<h1>Nova entrada</h1>')
            route.abort()

        p.route('**/*',handler)
        p.goto(wa+'/via-conta/entrar/agents')
        otp=p.locator('#code91')
        for index in (1,2):
            otp.fill('000000')
            p.locator('#signin .go91').click()
            p.get_by_text('Código não aceito' if pending else 'A verificação expirou',exact=False).wait_for()
            assert len(invalid)==index and not service.active and otp.input_value()==''
            if pending:
                assert otp.is_visible()
            pending=False
        p.locator('#retry91').click()
        restart=origins['agents']+'/via-conta/entrar'
        p.wait_for_url(restart)
        p.set_content(agent_screen)
        button=p.locator('[data-entry677]')
        assert button.is_visible() and p.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert button.get_attribute('href')==restart and p.locator('a').count()==1
        if os.getenv('PREVIEW_DIR'):
            p.screenshot(path=Path(os.environ['PREVIEW_DIR'])/f'entrada-{width}.png',full_page=True)
        p.keyboard.press('Tab')
        assert button.evaluate('el=>el===document.activeElement')
        p.keyboard.press('Enter')
        p.get_by_text('Nova entrada').wait_for()
        assert len(invalid)==2
        p.close()
        print('OK', width, '2FA recusado, expirado, sem repetição, retorno por teclado')
    browser.close()
