from base_dev import g,api  # fixture R106 do laboratório, somente endereços .example.test
from install import integrate
from playwright.sync_api import sync_playwright
from urllib.parse import urlsplit
import os,re
exec(integrate(api),g)
s=g['Access']()
origins=g['ORIGIN']
wa=origins['whatsapp']
for dest in ['portal','crm']:
    path='entrar/'+dest
    def page(body='',origin=origins[dest],method='POST'):
        return s.page('whatsapp',path,method,origin,'',body,'')
    def fresh():
        html=s.page(dest,'entrar','GET','','','','')[0]
        key=re.search('name="chave" value="([0-9a-f]{64})"',html)[1]
        return 'chave='+key
    body=fresh()
    for foreign in ('https://other.example.test', ''):
        try:page(body,foreign)
        except PermissionError: pass
        else:raise AssertionError('origin')
    doc,nonce,cc=page(body)
    assert 'id="signin"' in doc and 'expired677' in doc and cc and nonce
    for h,n,c in [page(body),page(method='GET'),page('chave='+'1'*64)]:
        assert c is None and 'data-entry677' in h and not s.active and 'name="chave"' not in h
        assert origins[dest]+'/via-conta/entrar' in h and '<script' not in h
    expired=fresh()
    s.pending.clear()
    assert 'data-entry677' in page(expired)[0]
    print('OK',dest,'entrada, origem, recarga GET/POST, expiração, sem sessão concedida')
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.environ['CHROMIUM'])
    for width in (390,1440):
        p=browser.new_page(viewport=dict(width=width,height=900),reduced_motion='reduce')
        p.set_default_timeout(3800)
        invalid=[]
        pending=True
        def handler(route):
            req=route.request
            url=urlsplit(req.url)
            if url.path=='/via-conta/entrar/crm':
                return route.fulfill(body=doc,content_type='text/html')
            if url.path=='/atendimento/session':return route.fulfill(json=dict(mfa_required=pending,csrf='fake'))
            if url.path=='/atendimento/mfa/challenge':
                invalid.append(1)
                return route.fulfill(status=422,json={'message':'rejected'})
            if url.path=='/via-conta/entrar':return route.fulfill(content_type='text/html',body='<h1>Nova entrada</h1>')
            route.abort()
        p.route('**/*',handler)
        p.goto(wa+'/via-conta/entrar/crm')
        otp=p.locator('#code91')
        for index in [1,2]:
            otp.fill('000000')
            p.locator('#signin .go91').click()
            p.get_by_text('Código não aceito' if pending else 'A verificação expirou',exact=False).wait_for()
            assert len(invalid)==index and not s.active and otp.input_value()==''
            if pending:assert otp.is_visible()
            pending=False
        p.locator('#retry91').click()
        p.wait_for_url(origins['crm']+'/via-conta/entrar')
        p.set_content(h)
        assert p.locator('[data-entry677]').is_visible() and p.evaluate('document.documentElement.scrollWidth<=innerWidth')
        p.screenshot(path='reinicio-'+str(width)+'.png')
        p.close()
        print('OK',width,'2FA recusado, 2FA expirado, sem reenvio automático, novo início')
    browser.close()
