"""Leitura no Imagine Admin Dev. Sem sessões, chaves ou cópias de mensagens no banco da Central."""
from contextlib import closing
from datetime import date, datetime, time as daytime
from pathlib import Path
from zoneinfo import ZoneInfo
import hashlib, json, os, sqlite3, time

PROJECTS = dict(agents="Agentes de IA", whatsapp="WhatsApp", crm="CRM", comercial="Comercial",
                portal="Portal", sites="Sites", performance="Performance", seo="SEO",
                universidade="Universidade", social="Social")
PROVIDERS = ["LinkedIn", "Google", "Meta", "Microsoft", "OpenAI", "ElevenLabs", "Imagine", "Outro"]
KINDS = dict(review="Acompanhar análise do aplicativo", docs="Conferir pedido de documentos",
             change="Revisar atualização da plataforma", account="Conferir acesso à conta",
             support="Acompanhar chamado", notice="Conferir comunicado")
ZONE = ZoneInfo("America/Sao_Paulo")
DBNAME = "central-avisos-dev.sqlite"

def stamp(*items):
    return hashlib.sha256(json.dumps(items, separators=(",", ":")).encode()).hexdigest()

def store(path):
    fd = os.open(path, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    os.close(fd)
    db = sqlite3.connect(path, timeout=3)
    db.row_factory = sqlite3.Row
    db.executescript("""
        CREATE TABLE IF NOT EXISTS alerts(
          ref TEXT PRIMARY KEY, project TEXT, provider TEXT, origin TEXT, kind TEXT, at INTEGER,
          due INTEGER, status TEXT DEFAULT 'open', rev INTEGER DEFAULT 1, actor TEXT);
        CREATE TABLE IF NOT EXISTS audit(
          id INTEGER PRIMARY KEY, ref TEXT, at INTEGER, action TEXT, actor TEXT);
        CREATE TABLE IF NOT EXISTS sources(
          id TEXT PRIMARY KEY, project TEXT, provider TEXT, validity INTEGER, cursor INTEGER,
          checked INTEGER DEFAULT 0, attempted INTEGER DEFAULT 0, state TEXT);
        CREATE INDEX IF NOT EXISTS audit_by_ref ON audit(ref,id);
    """)
    return db

def add(db, project, provider, origin, kind, key, now, due=0):
    if project not in PROJECTS or provider not in PROVIDERS or kind not in KINDS or origin not in ('manual','email'):
        raise ValueError("categoria")
    ref = stamp(project, provider, origin, key)
    if db.execute("INSERT OR IGNORE INTO alerts(ref,project,provider,origin,kind,at,due) VALUES(?,?,?,?,?,?,?)",
                  (ref, project, provider, origin, kind, now, due)).rowcount:
        db.execute("INSERT INTO audit(ref,at,action,actor) VALUES(?,?,?,?)",(ref,now,origin,origin))
    return ref

def allowed(env, u, project, edit=False):
    return project in PROJECTS and all(env['permits48'](u, project, k) for k in
        (['consultar','aprovar','editar'] if edit else ['consultar','aprovar']))

def change(db, env, u, body, now):
    actor = u['id']
    action = body.get('action')
    db.execute("BEGIN IMMEDIATE")
    if action == 'create':
        proj, kind, provider = (body.get(k) for k in ('project','kind','provider'))
        if not allowed(env,u,proj,True) or kind not in KINDS or provider not in PROVIDERS:
            raise ValueError()
        day = date.fromisoformat(body['day'])
        due = int(datetime.combine(day,daytime(23,59,59),tzinfo=ZONE).timestamp())
        if due < now or due > now + 731*86400:
            raise ValueError()
        return add(db,proj,provider,'manual',kind,(kind,due),now,due)
    ref = body['ref']
    row = db.execute("SELECT * FROM alerts WHERE ref=?",(ref,)).fetchone()
    if not row or not allowed(env,u,row['project'],True) or type(body.get('rev')) is not int or row['rev'] != body['rev']:
        raise ValueError()
    if action=='take' and row['status']=='open':
        state = 'doing'
    elif action=='finish' and row['status']=='doing' and row['actor']==actor:
        state = 'done'
    elif action=='reopen' and row['status']=='done':
        state = 'open'
    else:
        raise ValueError()
    db.execute("UPDATE alerts SET rev=rev+1,status=?,actor=? WHERE ref=?",(state,actor,ref))
    db.execute("INSERT INTO audit(ref,at,action,actor) VALUES(?,?,?,?)",(ref,now,action,actor))
    return ref

def internal(db, env, u, now, projects):
    rows = []
    for r in db.execute("SELECT * FROM alerts ORDER BY status='done', at DESC, ref"):
        if r['project'] not in projects: continue
        due = r['due']
        level = 'red' if (due and due <= now+86400) or r['kind']=='account' else 'amber'
        history = [list(x) for x in db.execute("SELECT at,action FROM audit WHERE ref=? ORDER BY id DESC LIMIT 8",(r['ref'],))]
        rows.append(dict(r, company="Imagine", level=level, edit=allowed(env,u,r['project'],True),
                         history=history, mine=r['actor']==u['id']))
        del rows[-1]['actor']
    sources = []
    for s in db.execute("SELECT * FROM sources ORDER BY project,provider"):
        if s['project'] not in projects: continue
        state = s['state']
        if state=='ok' and now-s['checked']>1800: state='stale'
        sources.append(dict(project=s['project'],name=s['provider']+" · E-mail",state=state,at=s['checked'],
                            text="Cabeçalhos da pasta dedicada. Confira a decisão no portal oficial."))
    if not sources:
        sources.append(dict(name="E-mail de integrações",state="off",at=0,
                            text="Nenhuma pasta habilitada neste acesso. Análises e chamados podem exigir consulta manual."))
    return rows, sources

def social(env, now):
    out = []
    # Extrair apenas os dados de controle. Nunca devolver o documento, tokens ou o pedido livre.
    with closing(env['con74']()) as db:
        db.execute('PRAGMA query_only=ON')
        for k,doc in db.execute("SELECT k,doc FROM spaces"):
            w = json.loads(doc)
            if not env['live74'](w): continue
            company = str((w.get('brand') or {}).get('name') or "Marca sem nome")[:80]
            def emit(provider,kind,level,due=0,at=0):
                out.append(dict(project='social',provider=provider,origin='local',kind=kind,company=company,
                    level=level,due=due,at=at,edit=False,ref=stamp('social',k,provider,kind,due,at),
                    status='doing' if kind=='checking' else 'open',history=[]))
            def expiry(provider, bound):
                exp = int(bound.get('exp') or 0)
                if bound.get('invalid') or exp<=0: emit(provider,'invalid','red')
                elif exp<=now: emit(provider,'expired','red',exp)
                elif exp<=now+7*86400: emit(provider,'soon','amber',exp)
            if w.get('meta'): expiry('Meta',w['meta'])
            for net,provider in [('linkedin','LinkedIn'),('google','Google')]:
                record = w.get('_valor',{}).get('channels24',{}).get(net,{})
                if record.get('bound'): expiry(provider,record['bound'])
                req = record.get('request') or {}
                if req.get('stage') in ('requested','correction','checking'):
                    emit(provider,req['stage'],'amber',at=int(req['at']))
    return out

def whatsapp(env, ctx, u):
    out = {}
    total = 0
    for page in range(4):
        feed = env['staff106'](ctx,u,dict(action='list',page=page,tab=0))
        total = feed['counts'][0]
        for r in feed['rows']:
            state = ('done' if r['done'] else 'doing' if r['assigned'] else 'open'
                     if r['level'] in ('red','amber') or r['helped'] else 'info')
            out[r['ref']] = dict(project='whatsapp',provider='Meta',origin='wa',ref=r['ref'],
                company=r['company'],kind=r['kind'],level=r['level'],at=r['at'],status=state,
                history=r['history'],state=r['state'],source=r['source'],edit=False)
        if len(out)>=total: break
    return list(out.values()), len(out)<total

def serve(env,ctx,u,b):
    must=env['must48']
    must(not env['PROD56'] and env['ENV56']=='dev')
    owner = u['id']=='titular'
    projects={p:PROJECTS[p] for p in PROJECTS if allowed(env,u,p) and (owner or p=='whatsapp')}
    must(bool(projects))
    now=int(time.time())
    path=Path(env['DB']).parent / DBNAME
    act=b.get('action','list')
    if act not in ('list','summary'):
        must(owner)
        try:
            with closing(store(path)) as db,db:
                return {'saved':change(db,env,u,b,now)}
        except (ValueError,TypeError,KeyError,sqlite3.Error,OSError):
            raise env['Deny48']("Confira seu acesso e a versão do aviso. Atualize a lista antes de tentar novamente.") from None
    rows, sources = [], []
    count_wa = 0
    if 'whatsapp' in projects:
        source=dict(name="WhatsApp · Meta",project="whatsapp",at=0,
                    text="Fila R106. Eventos recebidos, verificações locais e registros da equipe.")
        try:
            if act=='summary':
                count_wa=env['staff106'](ctx,u,dict(action='list',brief=True,page=0,tab=0))['counts'][1]
                partial=False
            else:
                data,partial=whatsapp(env,ctx,u)
                rows.extend(data)
            source.update(state='partial' if partial else 'ok',at=now)
            if partial: source['text']="Recorte de até 20 avisos recentes. Confira a lista completa no sino do WhatsApp."
        except Exception:
            source.update(state='error')
        sources.append(source)
    if owner and 'social' in projects:
        source=dict(name="Social · Meta, LinkedIn e Google",project='social',at=0,
                    text="Cadastro local de marcas ativas. Validades e pedidos de conexão. Sem consulta direta aos provedores.")
        try:
            rows.extend(social(env,now))
            source.update(state='local',at=now)
        except Exception:
            source.update(state='error')
        sources.append(source)
    if owner:
        try:
            with closing(store(path)) as db:
                data,emails=internal(db,env,u,now,projects)
                rows.extend(data)
                sources.extend(emails)
            sources.append(dict(name="Acompanhamentos internos",state='manual',at=now,
                                text="Prazos de revisão criados pelo titular. Sem confirmação automática de análise."))
        except Exception:
            sources.append(dict(name='Prazos e e-mails',state='error',at=0,text="Não foi possível consultar o armazenamento local."))
    if act=='summary':
        return dict(pending=count_wa+sum(r['status'] in ('open','doing') for r in rows),
                    warning=any(x['state'] in ('error','stale','partial','off') for x in sources))
    return dict(rows=rows,sources=sources,now=now,projects=projects,providers=PROVIDERS,kinds=KINDS,
                writable=[p for p in projects if owner and allowed(env,u,p,True)])
