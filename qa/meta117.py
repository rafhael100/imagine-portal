"""Homologação sem rede, apenas dados sintéticos. Não instala serviços.
Uso opcional com cópias privadas de conta.py, graph.py e três IDs locais no arquivo perfil.txt.
Sem esses arquivos, executa os testes independentes e indica os dois casos sem adaptadores.
"""
from pathlib import Path
import socket
def no_network(*args,**kwargs):
    raise AssertionError('Teste isolado')
socket.socket.connect=socket.create_connection=no_network


# rotacao
"""Protótipo offline. Só aceita identidades de sistema previamente cadastradas.
O componente não gera nem migra autorizações pessoais. O provedor de testes é injetado.
"""
from dataclasses import dataclass, field, replace
import re

DAY = 86400
WINDOW = 15 * DAY
MARGIN = 300

class Blocked(Exception):
    pass

def require(value):
    if not value:
        raise Blocked('Conferir o vínculo antes de continuar.')

@dataclass(frozen=True)
class Profile:
    product: str
    tenant: str
    slot: str
    app: str
    business: str
    system: str
    scopes: frozenset
    assets: frozenset  # pares exatos (tipo, identificador) verificados pelo conector

@dataclass(frozen=True)
class Link:
    profile: Profile
    raw: str = field(repr=False)
    until: int
    rev: str

def valid_time(n):
    return type(n) is int and n > 0

def validate(provider, link, now):
    # A associação do usuário ao negócio deve ser confirmada por fonte independente.
    p = link.profile
    require(p.product in ('performance', 'social') and p.tenant and p.slot and p.scopes and p.assets)
    require(all(re.fullmatch('[1-9][0-9]{3,24}', x) for x in (p.app,p.business,p.system)))
    require(not provider.denied(p))
    require(valid_time(link.until) and link.until > now + MARGIN)
    require(type(link.raw) is str and re.fullmatch('[A-Za-z0-9_.~+/=-]{30,3800}', link.raw))
    info = provider.inspect(p, link.raw)
    require(info['is_valid'] is True and info['type'] == 'SYSTEM_USER')
    require(info['app_id']==p.app and info['user_id']==p.system)
    require(isinstance(info['scopes'],list) and frozenset(info['scopes'])==p.scopes)
    require(valid_time(info['expires_at']))
    data_end = info['data_access_expires_at']
    require(type(data_end) is int and data_end >= 0)
    end = min(link.until, info['expires_at'], data_end or link.until)
    require(end > now + MARGIN)
    require(provider.membership(p,link.raw) == (p.business,p.system))
    require(provider.assets(p,link.raw) == p.assets)
    return end

def renew_batch(store, provider, profiles, clock):
    """Chamar apenas com perfis aprovados. Um lote por pedido ou espaço Social.
    store.commit aplica a troca em transação única e verifica as revisões originais.
    Nenhum segredo é incluído em retornos ou mensagens de erro.
    """
    attempted = False
    try:
        now = clock()
        require(1 <= len(profiles) <= 2)
        main = profiles[0]
        slots = [p.slot for p in profiles]
        require(slots in (['main'], ['main','aux']) and (len(slots)==1 or main.product=='social'))
        require(all((p.tenant,p.product,p.app,p.business)==(main.tenant,main.product,main.app,main.business)
                    for p in profiles))
        old = store.snapshot(profiles)
        require(tuple(l.profile for l in old) == tuple(profiles))
        require(len({l.raw for l in old})==len(old))
        ends = [validate(provider,l,now) for l in old]
        if min(ends) > now + WINDOW:
            return 'sem_troca' if ends == [l.until for l in old] else 'rever_prazo'
        new = []
        for link in old:
            start = clock()
            attempted = True
            response = provider.exchange(link.profile,link.raw)
            ttl = response['expires_in']
            raw = response['access_token']
            require(valid_time(ttl) and ttl <= 60 * DAY and response['token_type'].lower()=='bearer')
            require(all(raw!=other.raw for other in old+new))
            candidate = replace(link,raw=raw,until=start+ttl)
            end = validate(provider,candidate,clock())
            require(end > max(link.until,clock()+WINDOW))
            new.append(replace(candidate,until=end))
        require(min(ends)>clock()+MARGIN)
        require(not any(provider.denied(p) for p in profiles))
        require(store.commit(old,new,clock()) is True)
        return 'trocado_aguarda_verificacao'
    except (TimeoutError,ConnectionError):
        return 'conferir_emissao' if attempted else 'adiar'
    except Exception:
        return 'conferir_emissao' if attempted else 'bloqueado'

def exchange_request(profile, current, secret, get):
    """O adaptador get deve aceitar somente o endpoint fixo no conector protegido.
    O transporte real está desativado nesta prova. Nunca registrar parâmetros ou URLs.
    """
    return get('/v27.0/oauth/access_token',dict(
        grant_type='fb_exchange_token',client_id=profile.app,client_secret=secret,
        set_token_expires_in_60_days='true',fb_exchange_token=current))


# piloto
"""Primeiro vínculo em memória e separado dos acessos usados no Dev.
Não inclui rotas públicas nem ativação. URL de autorização apenas para o mock de testes.
"""
from dataclasses import dataclass
from hashlib import sha256
import secrets, threading
from urllib.parse import urlencode


_ids = ['5555555555', '5555555556', '5555555557']
if Path('perfil.txt').is_file():
    _ids=Path('perfil.txt').read_text('ascii').split()
    require(len(_ids)==3 and all(re.fullmatch('[1-9][0-9]{3,24}',x) for x in _ids))
APP = _ids[0]
CONFIG = {
    'performance': (_ids[1],'https://ads.example.invalid/cliente-performance/meta/retorno',
                    'ads_management ads_read business_management pages_read_engagement pages_show_list'),
    'social': (_ids[2],'https://portal.example.invalid/social/retorno',
               'instagram_basic instagram_manage_comments instagram_manage_insights pages_read_engagement pages_read_user_content pages_show_list read_insights')
}
@dataclass(frozen=True)
class Context:
    product: str
    tenant: str
    owner: str
    destination: str
    revision: str
    session_digest: str
    environment: str = 'dev'

class Pilot:
    def __init__(self,clock,authorized):
        self.pending = {}
        self.clock, self.authorized = clock,authorized
        self.lock = threading.Lock()

    def check(self, ctx):
        require(ctx.environment == 'dev' and ctx.product in CONFIG)
        require(all(isinstance(s,str) and s.strip() for s in vars(ctx).values()))
        require(self.authorized(ctx) is True)
        return CONFIG[ctx.product]

    def start(self,ctx,consent):
        require(consent is True)
        config,redirect,_=self.check(ctx)
        nonce=secrets.token_urlsafe(32)
        key=sha256(nonce.encode()).digest()
        with self.lock:
            self.pending={k:v for k,v in self.pending.items() if v[1]>self.clock() and v[0]!=ctx}
            require(len(self.pending)<100)
            self.pending[key]=(ctx,self.clock()+600)
        return 'https://www.facebook.com/v27.0/dialog/oauth?'+urlencode(dict(
            client_id=APP, config_id=config, redirect_uri=redirect, state=nonce,
            response_type='code', override_default_response_type='true'))

    def verify(self,ctx,state,code,provider):
        config,redirect,required=self.check(ctx)
        require(type(state)==str and 32<=len(state)<=128)
        key=sha256(state.encode()).digest()
        with self.lock:
            row=self.pending.get(key)
            require(row and row[0]==ctx)
            del self.pending[key]
        require(row[1]>self.clock() and type(code)==str and 5<=len(code)<=4096)
        start=self.clock()
        # Só o adaptador privado recebe o código. O perfil deve vir de uma
        # conferência independente da identidade e da seleção permitida pelo titular.
        reply=provider.redeem(ctx,config,redirect,code)
        p=provider.approved_profile(ctx,config)
        require((p.tenant,p.product,p.app,p.slot)==(ctx.tenant,ctx.product,APP,'main'))
        require(p.scopes==frozenset(required.split()))
        kinds=[k for k,v in p.assets]
        require(sorted(kinds)==(['account','page'] if ctx.product=='performance' else ['ig','page']))
        require(all(isinstance(v,str) and v.isdecimal() and v.isascii() for k,v in p.assets))
        ttl=reply['expires_in']
        require(valid_time(ttl) and ttl<=60*DAY)
        link=Link(p,reply['access_token'],start+ttl,ctx.revision)
        end=validate(provider,link,self.clock())
        self.check(ctx)
        return replace(link,until=end)

if Path('origens.txt').is_file():
    _origins=Path('origens.txt').read_text('ascii').split()
    require(len(_origins)==2)
    for _key,_domain in zip(('performance','social'),_origins):
        require(re.fullmatch('[a-z0-9.-]+',_domain) and '-dev.' in _domain)
        _cid,_uri,_scopes=CONFIG[_key]
        CONFIG[_key]=(_cid,'https://'+_domain+'/'+_uri.split('/',3)[3],_scopes)


# canal
"""Contrato proposto do conector interno. O transporte é injetado e isolado.
O módulo não abre soquetes. Somente a porta privada do Dev deve poder chamá-lo.
"""
from urllib.parse import urlencode
import re



def troca_dev(profile,current,secret,eligible,transport):
    def send(path,params):
        require(path=='/v27.0/oauth/access_token')
        require(set(params)=={'grant_type','client_id','client_secret','fb_exchange_token','set_token_expires_in_60_days'})
        try:
            status,data=transport('GET','graph.facebook.com',path+'?'+urlencode(params),
                                  timeout=9,redirects=False,logs=False)
        except Exception:
            raise TimeoutError('Confirmar emissão antes de nova tentativa.') from None
        require(status==200 and type(data) is dict and 'error' not in data)
        ttl=data.get('expires_in')
        require(valid_time(ttl) and ttl<=60*DAY and str(data.get('token_type','')).lower()=='bearer')
        raw=data.get('access_token')
        require(type(raw) is str and raw!=current and re.fullmatch('[A-Za-z0-9_.~+/=-]{30,3800}',raw))
        return dict(access_token=raw,token_type='bearer',expires_in=ttl)
    require(profile.app==APP and profile.product in CONFIG)
    require(profile.scopes==frozenset(CONFIG[profile.product][2].split()))
    require(type(secret) is str and re.fullmatch('[A-Za-z0-9_-]{24,128}',secret))
    require(type(current) is str and re.fullmatch('[A-Za-z0-9_.~+/=-]{30,3800}',current))
    require(eligible(profile,current) is True)
    return exchange_request(profile,current,secret,send)


# agenda
"""Controle local de uma execução por vínculo. Sem serviço instalado.
SQLite deve ser privado. Direitos, ativos e segredos pertencem ao provedor e ao cofre.
"""
import re

def initialize(conn):
    conn.execute('create table if not exists jobs(scope text primary key,step text,due integer,tries integer)')
    conn.commit()

def tick(conn,key,store,provider,profiles,clock):
    require(type(key) is str and re.fullmatch(r'[a-f0-9]{64}',key))
    now=clock()
    with conn:
        conn.execute('begin immediate')
        conn.execute("insert or ignore into jobs values(?,'wait',?,0)",(key,now))
        step,due,tries=conn.execute("select step,due,tries from jobs where scope=?",(key,)).fetchone()
        if step!='wait':return step
        if due>now:return 'aguardar'
        conn.execute("update jobs set step='inflight' where scope=?",(key,))
    # Execução interrompida não é repetida sem conciliar o que o provedor emitiu.
    result=renew_batch(store,provider,profiles,clock)
    step,due=result,0
    if result=='sem_troca':
        step,due,tries='wait',clock()+DAY,0
    if result=='adiar' and tries<4:
        step,due,tries='wait',clock()+[900,3600,10800,21600][tries],tries+1
    with conn:
        conn.execute("update jobs set step=?,due=?,tries=? where scope=? and step='inflight'",
                     (step,due,tries,key))
    return result

def acknowledge(conn,key,clock,verified,retired):
    # Requer comprovação do uso da nova credencial e da retirada da anterior.
    require(verified is True and retired is True)
    with conn:
        require(conn.execute("update jobs set step='wait',due=?,tries=0 where scope=? and step='trocado_aguarda_verificacao'",
                             (clock()+DAY,key)).rowcount==1)


# test_rotacao
"""Executar em Python 3.10+ no diretório deste arquivo, sem rede ou chaves reais."""
import unittest
from dataclasses import replace


T = 1800000000
def profile(kind='social',slot='main'):
    assets = [('account','91001'),('page','91300')] if kind=='performance' else [('page','91300'),('ig','91200')]
    scopes = ['ads_read'] if kind=='performance' else ['pages_read_engagement','instagram_basic']
    return Profile(kind,'fixture',slot,'10000','20000','30000' if slot=='main' else '30001',
                   frozenset(scopes),frozenset(assets))
def original(p):
    return Link(p,'test_orig_'+p.slot+'x'*32,T+5*DAY,'r1')

class Fixture:
    def __init__(self, profiles, fault=''):
        self.old = [original(p) for p in profiles]
        self.fault, self.calls, self.commits = fault,0,0
    def snapshot(self,profiles):
        return list(self.old)
    def commit(self,old,new,now):
        if self.fault=='conflict' or old!=self.old: return False
        self.old = [replace(link,rev='r2') for link in new]
        self.commits+=1
        return True
    def denied(self,p):
        return self.fault=='disabled' or self.fault=='disconnect' and self.calls>0
    def inspect(self,p,raw):
        if self.fault=='timeout':raise TimeoutError()
        candidate = raw.startswith('test_new_')
        d = dict(app_id=p.app,user_id=p.system,type='SYSTEM_USER',scopes=list(p.scopes),
                 expires_at=T+60*DAY,data_access_expires_at=0,is_valid=True)
        if candidate:
            if self.fault=='aux' and p.slot=='aux':d.update(is_valid=False)
            d.update({'app':dict(app_id='99999'),'user':dict(user_id='88888'),
                      'invalid':dict(is_valid=False),'plus':dict(scopes=['pages_manage_posts']+d['scopes']),
                      'minus':dict(scopes=[]),'short':dict(expires_at=T+DAY),
                      'until':dict(data_access_expires_at=T+35*DAY),'early':dict(data_access_expires_at=T+DAY),
                      'bad_date':dict(expires_at=None),'forever':dict(expires_at=0),
                      'no_system':dict(type='USER')}.get(self.fault,{}))
        elif self.fault=='personal':d.update(type='USER')
        elif self.fault=='revoked':d.update(is_valid=False)
        return d
    def membership(self,p,raw):
        return ('99999' if self.fault=='portfolio' else p.business,p.system)
    def assets(self,p,raw):
        if raw.startswith('test_new_') and self.fault=='assets':return frozenset([('page','99999')])
        return p.assets
    def exchange(self,p,raw):
        self.calls+=1
        def mock_get(path,kwargs):
            assert path=='/v27.0/oauth/access_token' and kwargs==dict(
                client_id=p.app, client_secret='dummy', fb_exchange_token=raw,
                grant_type='fb_exchange_token',set_token_expires_in_60_days='true')
            if self.fault=='timeout_after':raise TimeoutError()
            new='test_new_'+p.slot+'y'*32
            if self.fault=='duplicate':new='test_new_main'+'y'*32
            if self.fault=='equal':new=raw
            if self.fault=='empty':new=''
            return dict(access_token=new,expires_in=61*DAY if self.fault=='over' else 60*DAY,token_type='bearer')
        return exchange_request(p,raw,'dummy',mock_get)

class Test(unittest.TestCase):
    def test_success(self):
        for prof in [[profile('performance')],[profile()],[profile(),profile(slot='aux')]]:
            with self.subTest(product=prof[0].product,links=len(prof)):
                f=Fixture(prof)
                self.assertEqual(renew_batch(f,f,prof,lambda:T),'trocado_aguarda_verificacao')
                self.assertEqual((f.commits,f.calls),(1,len(prof)))
                self.assertTrue(all(l.until==T+60*DAY and l.raw not in repr(l) for l in f.old))
                self.assertEqual(renew_batch(f,f,prof,lambda:T),'sem_troca')
                self.assertEqual(f.calls,len(prof))
    def test_cutoff(self):
        for delta,expected in [(WINDOW+1,'sem_troca'),(WINDOW,'trocado_aguarda_verificacao'),
                               (0,'bloqueado'),(-1,'bloqueado'),(300,'bloqueado')]:
            ps=[profile()]
            f=Fixture(ps)
            f.old[0]=replace(f.old[0],until=T+delta)
            self.assertEqual(renew_batch(f,f,ps,lambda:T),expected)
    def test_data(self):
        ps=[profile()]
        f=Fixture(ps,'until')
        self.assertEqual(renew_batch(f,f,ps,lambda:T),'trocado_aguarda_verificacao')
        self.assertEqual(f.old[0].until,T+35*DAY)
    def test_reject(self):
        ps=[profile(),profile(slot='aux')]
        for fault in ('personal revoked disabled portfolio timeout app user invalid plus minus short early bad_date '
                      'forever no_system assets aux timeout_after equal empty over duplicate conflict disconnect').split():
            with self.subTest(fault=fault):
                f=Fixture(ps,fault)
                old=list(f.old)
                expected='adiar' if fault=='timeout' else ('bloqueado' if fault in ['personal','revoked','disabled','portfolio'] else 'conferir_emissao')
                self.assertEqual(renew_batch(f,f,ps,lambda:T),expected)
                self.assertEqual(f.old,old)
                self.assertEqual(f.commits,0)
                if expected!='conferir_emissao':self.assertEqual(f.calls,0)
    def test_isolation(self):
        p=profile()
        for change in [dict(tenant='another'),dict(app='11111'),dict(business='99000'),dict(product='performance'),dict(slot='main')]:
            ps=[p,replace(profile(slot='aux'),**change)]
            f=Fixture(ps)
            self.assertEqual(renew_batch(f,f,ps,lambda:T),'bloqueado')
            self.assertEqual(f.calls,0)



# test_piloto



from urllib.parse import urlparse,parse_qs
import unittest

class Mock(Fixture):
    def approved_profile(self,ctx,config):
        p=profile(ctx.product)
        names=CONFIG[ctx.product][2].split()
        if self.fault=='missing':names.pop()
        return replace(p,app=APP,tenant=ctx.tenant,scopes=frozenset(names))
    def redeem(self,ctx,config,redirect,code):
        self.calls+=1
        assert (config,redirect)==CONFIG[ctx.product][:2] and code=='test_code'
        return dict(access_token='candidate_'+'q'*45,expires_in=60*DAY)

class FirstConnection(unittest.TestCase):
    def setUp(self):
        self.now=T
        self.ok=True
        self.p=Pilot(lambda:self.now,lambda ctx:self.ok)
        self.ctx=Context('performance','fixture','owner','order','r1','proof')
        self.provider=Mock([])
    def start(self):
        r=urlparse(self.p.start(self.ctx,True))
        q=parse_qs(r.query)
        self.assertEqual(r.hostname,'www.facebook.com')
        self.assertEqual(q['client_id'],[APP])
        self.assertEqual(q['config_id'],[CONFIG[self.ctx.product][0]])
        self.assertEqual(q['redirect_uri'],[CONFIG[self.ctx.product][1]])
        self.assertEqual(set(q),{'state','client_id','config_id','redirect_uri','response_type','override_default_response_type'})
        return q['state'][0]
    def test_both(self):
        for product in CONFIG:
            self.ctx=replace(self.ctx,product=product)
            state=self.start()
            link=self.p.verify(self.ctx,state,'test_code',self.provider)
            self.assertEqual(link.until,T+60*DAY)
            self.assertNotIn(link.raw,repr(link))
            self.assertRaises(Blocked,self.p.verify,self.ctx,state,'test_code',self.provider)
        self.assertEqual(self.provider.calls,2)
    def test_bound(self):
        state=self.start()
        for changed in [dict(product='social'),dict(tenant='other'),dict(owner='other'),dict(destination='other'),
                        dict(revision='other'),dict(session_digest='other'),dict(environment='prod')]:
            self.assertRaises(Blocked,self.p.verify,replace(self.ctx,**changed),state,'test_code',self.provider)
        self.assertEqual(self.provider.calls,0)
    def test_consent(self):
        self.assertRaises(Blocked,self.p.start,self.ctx,False)
        self.assertRaises(Blocked,self.p.start,replace(self.ctx,environment='prod'),True)
        self.ok=False
        self.assertRaises(Blocked,self.p.start,self.ctx,True)
    def test_expiry(self):
        old=self.start()
        nxt=self.start()
        self.assertRaises(Blocked,self.p.verify,self.ctx,old,'test_code',self.provider)
        self.now+=600
        self.assertRaises(Blocked,self.p.verify,self.ctx,nxt,'test_code',self.provider)
        self.assertEqual(self.provider.calls,0)
    def test_missing(self):
        for fault in ['missing','personal','revoked','portfolio']:
            self.provider.fault=fault
            self.assertRaises(Blocked,self.p.verify,self.ctx,self.start(),'test_code',self.provider)


# test_agenda



import sqlite3,unittest
class Periodic(Fixture):
    now=T
    def inspect(self,p,raw):
        d=super().inspect(p,raw)
        d.update(expires_at=self.now+60*DAY)
        return d
    def exchange(self,p,raw):
        r=super().exchange(p,raw)
        r['access_token']+=str(self.calls)
        return r
class Schedule(unittest.TestCase):
    def setUp(self):
        self.db=sqlite3.connect(':memory:')
        initialize(self.db)
        self.ps=[profile(),profile(slot='aux')]
        self.f=Periodic(self.ps)
        self.f.old=[replace(x,until=T+60*DAY) for x in self.f.old]
        self.key='d'*64
        self.clock=lambda:self.f.now
    def tearDown(self):self.db.close()
    def runjob(self):
        return tick(self.db,self.key,self.f,self.f,self.ps,self.clock)
    def test_180_days(self):
        renewals=[]
        for i in range(181):
            self.f.now=T+DAY*i
            s=self.runjob()
            if s=='trocado_aguarda_verificacao':
                renewals.append(i)
                self.assertEqual(self.runjob(),s)
                self.assertRaises(Blocked,acknowledge,self.db,self.key,self.clock,True,False)
                acknowledge(self.db,self.key,self.clock,True,True)
            else:self.assertEqual(s,'sem_troca')
            self.assertEqual(self.runjob(),'aguardar')
        self.assertEqual(renewals,[45,90,135,180])
        self.assertEqual(self.f.commits,4)
        self.assertEqual(self.f.calls,8)
    def test_timeout(self):
        self.f.fault='timeout'
        for secs in (900,3600,10800,21600):
            self.assertEqual(self.runjob(),'adiar')
            self.f.now+=secs-1
            self.assertEqual(self.runjob(),'aguardar')
            self.f.now+=1
        self.assertEqual(self.runjob(),'adiar')
        self.assertEqual(self.f.calls,0)
        self.assertEqual(self.db.execute('select step from jobs').fetchone()[0],'adiar')
    def test_inflight(self):
        self.db.execute("insert into jobs values(?,'inflight',?,0)",(self.key,T))
        self.db.commit()
        self.assertEqual(self.runjob(),'inflight')
        self.assertEqual(self.f.calls,0)
    def test_unknown(self):
        self.f.now+=50*DAY
        self.f.fault='timeout_after'
        self.assertEqual(self.runjob(),'conferir_emissao')
        self.f.now+=DAY
        self.assertEqual(self.runjob(),'conferir_emissao')
        self.assertEqual(self.f.calls,1)
        self.assertEqual(self.f.commits,0)


# test_canal



from urllib.parse import urlsplit,parse_qs

class Channel(unittest.TestCase):
    secret='A'*32
    old='Z'*50+'+/='
    def send(self,method,host,path,timeout,redirects,logs):
        self.assertEqual((method,host,timeout,redirects,logs),('GET','graph.facebook.com',9,False,False))
        u=urlsplit(path)
        self.assertEqual(u.path,'/v27.0/oauth/access_token')
        self.assertEqual(parse_qs(u.query),dict(client_id=[APP],client_secret=[self.secret],
            fb_exchange_token=[self.old],grant_type=['fb_exchange_token'],set_token_expires_in_60_days=['true']))
        return 200,dict(access_token='B'*55,token_type='bearer',expires_in=60*DAY,extra='ignored')
    def setUp(self):
        self.p=replace(profile(),app=APP,scopes=frozenset(CONFIG['social'][2].split()))
    def attempt(self,transport,allow=True):
        return troca_dev(self.p,self.old,self.secret,lambda p,old:allow,transport)
    def test_valid(self):
        self.assertEqual(set(self.attempt(self.send)),{'access_token','expires_in','token_type'})
    def test_closed(self):
        self.assertRaises(Blocked,self.attempt,self.fail,False)
        self.p=replace(self.p,app='99123')
        self.assertRaises(Blocked,self.attempt,self.fail)
    def test_refusal(self):
        for n in [301,307,400,401,403,429,500]:
            self.assertRaises(Blocked,self.attempt,lambda *a,**k:(n,{}))
    def test_no_secret(self):
        def timeout(*a,**kw):raise OSError(str(a))
        with self.assertRaises(TimeoutError) as err:self.attempt(timeout)
        self.assertNotIn(self.old,str(err.exception))
        self.assertNotIn(self.secret,str(err.exception))


# test_dev
"""Exercita funções das cópias do Dev, sem importar serviços ou carregar credenciais."""
import ast, re, sqlite3, socket, unittest
from pathlib import Path
from urllib.parse import parse_qs,urlsplit




def offline(*a,**kw):
    raise AssertionError('Rede desativada')
socket.create_connection=socket.socket.connect=offline

def functions(path,keys,ns):
    module=ast.parse(Path(path).read_text())
    selected=[f for f in module.body if isinstance(f,(ast.FunctionDef,ast.ClassDef)) and f.name in keys]
    assert {f.name for f in selected}==set(keys)
    exec(compile(ast.Module(selected,[]),path,'exec'),ns)
    return module

def suite():
    a=dict(now48=lambda:T,re=re,request53=offline)
    mod=functions('conta.py','Fail53 need53 grant53 grant74 audit53 audit74'.split(),a)
    a['M53_PERMS']=ast.literal_eval(next(n for n in mod.body if isinstance(n,ast.Assign) and getattr(n.targets[0],'id','')=='M53_PERMS').value)
    node=next(n for n in mod.body if isinstance(n,ast.Assign) and getattr(n.targets[0],'id','')=='SCOPES74').value
    a['SCOPES74']=ast.literal_eval(node.func.value).split()
    a.update(M53_BACK=CONFIG['performance'][1],BACK74=CONFIG['social'][1])
    g=dict(re=re,FIELDS={},PROD56=False,BACK=a['M53_BACK'],ORIGINS56={'portal':a['BACK74'].split('/social/')[0]})
    functions('graph.py','Fail53 need53 filter531'.split(),g)
    return a,g

class InMemory(Mock):
    def redeem(self,ctx,config,redirect,code):
        a,g=self.env
        args=dict(client_id=APP,client_secret='a'*32,redirect_uri=redirect,code=code)
        g['filter531']('oauth/access_token',args,'',True)
        return super().redeem(ctx,config,redirect,code)
    def exchange(self,p,raw):
        def transport(verb,host,url,**options):
            assert verb=='GET' and host=='graph.facebook.com' and options['redirects']==False
            params={k:v[0] for k,v in parse_qs(urlsplit(url).query).items()}
            try:self.env[1]['filter531']('oauth/access_token',params,'',False)
            except self.env[1]['Fail53']:self.checked=True
            return dict_status()
        def dict_status():
            return 200,dict(access_token='test_new_'+'W'*50,token_type='bearer',expires_in=60*DAY)
        return troca_dev(p,raw,'a'*32,lambda p,r:self.old[0].raw==r,transport)
    def inspect(self,p,raw):
        return dict(super().inspect(p,raw),expires_at=self.now+60*DAY)

@unittest.skipUnless(all(Path(x).is_file() for x in ('perfil.txt','conta.py','graph.py')), 'cópias privadas ausentes')
class Dev(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.env=suite()
    def exercise(self,product,suffix,scopes):
        a,g=self.env
        p=InMemory([])
        p.env=self.env
        p.now=T
        p.checked=False
        assert set(CONFIG[product][2].split())==set(a[scopes])
        a['request53']=lambda *x,**y:dict(access_token='X'*64,expires_in=60*DAY)
        auth=a['grant'+suffix](dict(app=APP,secret='a'*32),'testcode')
        self.assertEqual(auth['until'],T+7*DAY)
        a['request53']=lambda *x,**y:dict(data=dict(is_valid=True,app_id=APP,type='SYSTEM_USER',user_id='88888',scopes=list(a[scopes]),expires_at=T+60*DAY))
        self.assertRaises(a['Fail53'],a['audit'+suffix],dict(app=APP,secret='a'*32),auth)
        ctx=Context(product,'fixture','tester','mock','old','dummy')
        pilot=Pilot(lambda:p.now,lambda c:c==ctx)
        query=parse_qs(urlsplit(pilot.start(ctx,True)).query)
        self.assertEqual(query['config_id'],[CONFIG[product][0]])
        candidate=pilot.verify(ctx,query['state'][0],'test_code',p)
        p.old=[candidate]
        self.assertEqual(candidate.until,T+60*DAY)
        p.now+=45*DAY
        self.assertEqual(renew_batch(p,p,[candidate.profile],lambda:p.now),'trocado_aguarda_verificacao')
        self.assertTrue(p.checked)
        self.assertEqual(p.old[0].until,T+105*DAY)
        self.assertEqual(p.commits,1)
        self.assertEqual(renew_batch(p,p,[candidate.profile],lambda:p.now),'sem_troca')
    def test_performance(self):self.exercise('performance','53','M53_PERMS')
    def test_social(self):self.exercise('social','74','SCOPES74')

if __name__=="__main__":
    unittest.main()
