"""Somente respostas fictícias. O Chromium não alcança serviços reais."""
from playwright.sync_api import sync_playwright
from urllib.parse import urlsplit
from pathlib import Path
import json, os, sys, shutil
PLAN="""Estúdio Horizonte · Planejamento Premium
23/12/2026 a 20/01/2027 · Horário de Brasília
Objetivo do ciclo — Mostrar como uma ideia se transforma em um projeto.
F = feed ou carrossel. S = Story. R = Reel.
DEZEMBRO
23 · F01 e S01 • Bastidores do estúdio
24 · F02 e S02 • Mensagem de Natal
28 · S06, R01 e F04 • Iluminação em casa
JANEIRO
01 · S11 • Boas-vindas a 2027
02 · F07 e S12 • Metas do ano
08 · R05 e S17 • Como renovar a sala
Observação completa <img src=x onerror=alert(1)>"""
def mock(admin=False):
    return dict(k='demo',v=1,a=dict(admin=admin,acl=['editar'],actor='qa',name='Estúdio',csrf='mock'),companies=[dict(k='demo',name='Estúdio Horizonte'),dict(k='empty',name='Outra marca')],
        w=dict(active=True,enabled=True,plan='Premium',brand=dict(name='Estúdio Horizonte'),posts=[],ai=[],media=[],meta={},timeline22=[dict(key='2026-12-28',title='Ideias para renovar a casa',planned=False,preview='2026-12-29T10:00',request='2026-12-29T16:00',reply='2026-12-31T17:00',posts=[],count=0)],
        threads=[dict(at=1797990000,who='Imagine',text=PLAN),dict(at=1797990400,who='Cliente',text='Podemos incluir um exemplo de antes e depois?'),dict(at=1797990800,who='Imagine',text='Sim! Vamos incluir as fotos da sala na próxima pauta. Você pode enviá-las pela Biblioteca.')]))
def run(folder):
 with sync_playwright() as pw:
  browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM') or shutil.which('chromium'),args=['--no-sandbox'])
  for width,role in [(1440,'client'),(1024,'client'),(768,'client'),(390,'client'),(320,'client'),(1366,'admin'),(375,'reader')]:
   admin=role!='client'
   data=mock(admin)
   if role=='reader':data['a']['acl']=['consultar']
   calls=[];errors=[]
   p=browser.new_page(viewport=dict(width=width,height=940),timezone_id='America/Sao_Paulo')
   p.on('pageerror',lambda e:errors.append(str(e)));p.set_default_timeout(3400)
   p.clock.set_fixed_time('2026-12-26T15:05:00Z')
   def route(r):
    req=r.request
    u=urlsplit(req.url)
    assert u.hostname=='social.example.test'
    if u.path=='/social/':return r.fulfill(content_type='text/html',body=(folder/('admin.html' if admin else 'client.html')).read_text())
    if req.method!='POST':return r.fulfill(status=404)
    assert u.path=='/social/api'
    body=req.post_data_json;op=body['op'];calls.append(op)
    if op=='thread':
        assert body['k']=='demo' and body['csrf']=='mock' and body['v']==data['v']
        if body['text']=='falha':return r.fulfill(status=409,json=dict(error='Teste de versão'))
        data['w']['threads'].append(dict(at=1797990900,who='Imagine' if admin else 'Cliente',text=body['text']))
        data['v']+=1
    else:assert op=='init',op
    return r.fulfill(json=data)
   p.route('**/*',route)
   L=p.locator
   C=lambda k:L('[data-chat25='+k+']').first.click()
   def fits():
    assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
    assert L('.support25').evaluate('el=>el.scrollWidth<=el.clientWidth+1')
   try:
    p.goto('https://social.example.test/social/#chat')
    L('.pin25').wait_for();fits()
    assert L('.next25').get_by_text('Previsão a confirmar').count()==1
    if os.getenv('QA_DIR'):p.screenshot(path=os.environ['QA_DIR']+'/'+role+str(width)+'.png',full_page=True)
    C('search');L('.query25 input').fill('iluminacao');assert L('.message25').count()==1
    C('clear');C('plan')
    assert L('.part25').count()==6 and not L('.plan25 img').count()
    assert L('dialog').evaluate('e=>e.scrollWidth<=e.clientWidth+1')
    if os.getenv('QA_DIR'):p.screenshot(path=os.environ['QA_DIR']+'/pauta'+str(width)+'.png')
    L('#month25').select_option('janeiro');L('#type25').select_option('R');assert L('.part25').count()==1
    L('#term25').fill('R05');assert L('.part25').count()==1
    if role=='reader':
        assert not L('.compose25,[data-chat25=ask]').count() and not errors
        print('Leitura restrita OK');continue
    C('ask')
    box=L('.compose25 textarea')
    assert 'R05' in box.input_value() and calls==['init']
    L('[data-a=reload]').click()
    L('#toast').get_by_text('Dados atualizados.').wait_for()
    assert 'R05' in box.input_value()
    box.fill('  ');assert L('.compose25 .main').is_disabled()
    box.fill('falha');L('.compose25 .main').click()
    L('#toast').get_by_text('Envio não confirmado',exact=False).wait_for()
    assert box.input_value()=='falha'
    box.fill('');C('idea');L('.compose25 .main').click()
    L('#toast').get_by_text('Mensagem registrada na conversa do Portal.').wait_for()
    assert not box.input_value() and calls.count('thread')==2 and L('.message25').count()==4
    box.fill('rascunho da conta A')
    data['k']='empty';data['w'].update(threads=[],timeline22=[],brand=dict(name='Outra marca'))
    L('[data-a=reload]').click();L('.empty25').wait_for()
    assert not box.input_value() and not L('.pin25').count()
    fits()
    assert not errors,errors
    print(role,width,'OK')
   except Exception:
    print(role,width,errors,calls);raise
   finally:p.close()
  browser.close()
if __name__=='__main__':run(Path(sys.argv[1]))
