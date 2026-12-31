"""Fila transacional do Portal. Chamadas externas ocorrem fora das transações."""
import threading as threads139
import time as time139


PATHS139={'inicio':'/','servicos':'/servicos/','contato':'/contato/'}
def hostname139(raw):
    if type(raw)!=str or not raw.isascii() or not 3<=len(raw)<=253:return ''
    host=raw.lower()
    if not _re137.fullmatch(r'(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}',host):return ''
    if host.endswith(('.local','.internal','.localhost','.arpa','.invalid','.onion')) or any(
        p.startswith('xn--') for p in host.split('.')):return ''
    return host

class Simulation139(Edge139):
    def __init__(self,host,proof):
        self.host,self.proof=host,proof
        self.control,self.target,self.key='controle.invalid','alvo.invalid',None
        self.posts=0
        self.stored={}
    def allowed(self,h):return h==self.host and h.endswith('.test')
    def dns(self,host,rr):
        if host=='_imagine.'+self.host and rr=='TXT':return {'imagine='+self.proof}
        if host==self.host and rr=='CNAME':return {self.target}
        return set()
    def provider(self,host,create):return self.allowed(host)
    def request(self,host,path,payload=None,token=None):
        if host!=self.control or path!='/releases' or token or not self.allowed(payload['host']):raise ValueError()
        self.posts+=1
        self.stored=dict(payload['pages'])
        return dict(host=self.host,stamp=payload['stamp'])
    def read(self,host,path):
        if not self.allowed(host):return None
        if path=='/.well-known/imagine-ready':return ('ready '+host).encode()
        return self.stored[path].encode()

class Sites139(Sites137):
    def __init__(self,g):
        super().__init__(g)
        self.edge=None
        self.author=self.pilot
    def pilot(self,pid,ver,kind,facts):
        self.need(self.dev() and facts==FICHAS139[kind])
        return _j137.loads(self.g['private36']('bridge','/task',
             dict(kind='sites139',rid=_sec137.token_hex(16),role=pid,q=kind+'.'+str(ver))))
    def init139(self,d):
        d.execute("""create table if not exists pedidos139(
            pid text,ver integer,original text not null,host text not null,ai integer not null,
            estado text not null,created integer not null,until139 integer default 0,lease text,
            resultado text,manifest text,proof text,actor text,consent integer,
            primary key(pid,ver))""")
        d.execute("create index if not exists pendentes139 on pedidos139(estado,until139)")
    def task(self,d,r):
        if not d.execute("select 1 from sqlite_master where type='table' and name='pedidos139'").fetchone():return
        return d.execute("select * from pedidos139 where pid=? and ver=?",
              (r['pid'],r['ver']+int(r['state'] in ('ready','revise')))).fetchone()
    def build(self,r,ver,i):
        pages=super().build(r,ver,i)
        if i.get('_convite139'):
            default=_h137.escape(self.editorial.get(r['kind'],{}).get('convite','Ficou com alguma dúvida? Escreva para nós.'))
            for page,html in pages.items():
                pages[page]=html.replace('<h2>Contato</h2><p>'+default+'</p>','<h2>Contato</h2><p>'+_h137.escape(i['_convite139'])+'</p>').replace(
                    '<h1>Contato</h1><p>'+default+'</p>','<h1>Contato</h1><p>'+_h137.escape(i['_convite139'])+'</p>')
        if not i.get('_host139'):return pages
        for name,body in pages.items():
            pages[name]=body.replace('Esta versão de homologação usa a sessão do Portal para restringir o acesso. ',
                'O serviço de hospedagem processa dados técnicos de conexão para entregar e proteger as páginas. ').replace(
                'Somente o acesso autenticado é necessário.', 'Este site não instala cookies opcionais.')
        return pages
    def artifact(self,d,r,t):
        docs=self.read(d,r)
        i=_j137.loads(r['inputs'])
        self.need(t and t['host']==i.get('_host139') and t['ver']==r['ver'] and docs==self.build(r,r['ver'],i))
        out={}
        for name,s in docs.items():
            for p in docs:
                key='href="'+_h137.escape(self.url(r['pid'],r['ver'],p))+'"'
                s=s.replace(key,'href="'+PATHS139[p]+'"')
            c=Pagina137()
            c.feed(s)
            c.close()
            allowed={'mailto:'+i['contato']}| (set(PATHS139.values()) if len(docs)>1 else {'#'+p for p in PATHS139})
            self.need(not c.bad and set(c.links)==allowed and 'site137=' not in s and 'sessão do Portal' not in s)
            out[PATHS139[name]]=s
        stamp=self.digest([r['pid'],r['ver'],r['hash'],t['host'],out])
        return stamp,out
    def view(self,d,r,detail):
        if r['state'] in ('ready','revise'):
            self.authorize(d,r,detail)
            info=dict(pid=r['pid'],ver=r['ver'],hash=r['hash'],kind=self.formats[r['kind']],labels=[],values=[])
            detail.update(site137=info,moves={})
        else:info=super().view(d,r,detail)['site137']
        t=self.task(d,r)
        info.update(fixture=FICHAS139[r['kind']],testDomain='previa-'+r['pid'][:10]+'.test')
        if t:
            info.update(host=t['host'],flow=t['estado'],ai=t['resultado'],manifest=t['manifest'],useAI=bool(t['ai']))
            info['values']=[_j137.loads(t['original'])[key] for key in self.names]
            if t['manifest']:self.need(self.artifact(d,r,t)[0]==t['manifest'])
        return detail
    def work(self,d,b,k='',p='',who='',edit=False,money=False):
        act=b.get('action')
        r=self.get(d,b['num'],k) if k and not p and type(b.get('num'))==str else None
        if not r or act not in ('brief','revise','approve'):return super().work(d,b,k,p,who,edit,money)
        self.need(d.in_transaction and who,'Somente o titular pode confirmar esta etapa.',403)
        self.authorize(d,r,self.original(d,dict(action='detail',num=r['n']),k,who=who))
        t=self.task(d,r)
        if act in ('brief','revise'):
            # Compatibilidade com os projetos privados anteriores.
            if not t and 'host139' not in b and 'ai139' not in b:return super().work(d,b,k,p,who,edit,money)
            self.need(r['state']==('brief' if act=='brief' else 'review'))
            i=self.brief(b.get('values'),r['kind'])
            host=hostname139(b.get('host139'))
            self.need(b.get('host139')=='' or host.endswith('.test'),'No Dev, informe um endereço fictício terminado em .test.',422)
            ai=b.get('ai139') is True
            if ai:self.need([i[x] for x in ('marca','apresentacao','servicos')]==FICHAS139[r['kind']],
                     'A IA do Dev aceita somente a ficha de exemplo. Restaure o exemplo ou desmarque a IA.',422)
            if t:
                self.need(t['host']!=host or ai!=bool(t['ai']) or self.pack(i)!=t['original'],
                          'Altere os dados, o endereço ou a opção de IA antes de gerar outra versão.',422)
                d.execute("update pedidos139 set estado='substituido' where pid=? and ver=?",(r['pid'],r['ver']))
            self.init139(d)
            d.execute("""insert into pedidos139(pid,ver,original,host,ai,estado,created)
                         values(?,?,?,?,?,'fila',?)""",(r['pid'],r['ver']+1,self.pack(i),host,int(ai),self.g['now80']()))
            return super().work(d,b,k,p,who,edit,money)
        if t:
            self.need(t['estado']=='revisar')
            if t['host']:
                stamp,_=self.artifact(d,r,t)
                self.need(b.get('publish139') is True and b.get('host139')==t['host']
                    and b.get('manifest139')==stamp==t['manifest'],'Confirme a versão e o domínio desta prévia.',422)
            else:self.need(not b.get('publish139'))
            d.execute("""update pedidos139 set estado=?,actor=?,consent=? where pid=? and ver=?""",
                ('publicar' if t['host'] else 'privado',self.digest([k,who]),self.g['now80'](),r['pid'],r['ver']))
        else:self.need(not b.get('publish139'))
        return super().work(d,b,k,p,who,edit,money)
    def produce(self,d,r,inputs,revise):
        t=self.task(d,r)
        if not t:return super().produce(d,r,inputs,revise)
        if t['ai']:
            self.g['event83'](d,r['n'],'Faísca',r['state'],'Ficha fictícia recebida para redação e auditoria.')
            return
        self.finish(d,r,t,'local',None)
    def finish(self,d,r,t,result,draft):
        i=_j137.loads(t['original'])
        if result=='aprovado':
            self.need(validate138(draft))
            i.update(titulo=draft['titulo'],apresentacao=draft['texto'],acao=draft['botao'],_convite139=draft['convite'])
        i['_host139']=t['host']
        i['_source139']=self.digest([t['original'],bool(t['ai'])])
        super().produce(d,r,i,r['state']=='revise')
        r=self.get(d,r['n'],r['k'])
        stamp=self.artifact(d,r,t)[0] if t['host'] else None
        d.execute("""update pedidos139 set estado='revisar',resultado=?,manifest=?,proof=?,until139=0,lease=null
                     where pid=? and ver=?""",(result,stamp,_sec137.token_hex(20),r['pid'],r['ver']))
    def valid(self,d,t):
        r=d.execute('select * from projetos137 where pid=?',(t['pid'],)).fetchone()
        self.need(r)
        detail=self.original(d,dict(action='detail',num=r['n']),r['k'])
        self.authorize(d,r,detail)
        self.need(detail['stage']==r['state'])
        if t['estado']=='fila':
            self.need(r['state'] in ('ready','revise') and r['ver']+1==t['ver'] and t['ai'])
        else:
            self.need(r['state']=='done' and r['ver']==t['ver'] and t['actor'] and t['consent'] and
                      t['host'] and self.artifact(d,r,t)[0]==t['manifest'])
        return r
    def tick(self):
        now=self.g['now80']()
        lock=_sec137.token_hex(16)
        with self.g['transaction80']() as d:
            if not d.execute("select 1 from sqlite_master where type='table' and name='pedidos139'").fetchone():return False
            t=d.execute("""select * from pedidos139 where estado in ('fila','publicar','dns','https','verificar')
                and until139<=? order by until139,created,rowid limit 1""",(now,)).fetchone()
            if not t:return False
            key=(t['pid'],t['ver'])
            d.execute('update pedidos139 set lease=?,until139=? where pid=? and ver=?',(lock,now+360,*key))
            try:r=self.valid(d,t)
            except self.g['Invalid80']:
                d.execute('update pedidos139 set until139=? where pid=? and ver=?',(now+300,*key))
                return True
            if t['estado']!='fila':stamp,pages=self.artifact(d,r,t)
        def verify():
            with self.g['transaction80']() as d:
                current=d.execute("select * from pedidos139 where pid=? and ver=? and lease=? and until139>?",
                                  (*key,lock,self.g['now80']())).fetchone()
                self.need(current and current['manifest']==t['manifest'] and current['host']==t['host'])
                self.valid(d,current)
        if t['estado']=='fila':
            i=_j137.loads(t['original'])
            facts=[i[x] for x in ('marca','apresentacao','servicos')]
            verify()
            try:
                response=self.author(*key,r['kind'],facts)
                result=response['status']
                if result=='aprovado' and not validate138(response['draft']):result='ajustar'
                if result not in ('aprovado','limite','reserva','ajustar'):result='indisponivel'
            except Exception:result='indisponivel'
        else:
            if self.dev():
                self.need(t['host'].endswith('.test') and self.edge is None)
                verify()
                # Homologação local estrita. Não se conecta ao domínio solicitado.
                sample=Simulation139(t['host'],t['proof'])
                self.need(sample.release(t['host'],t['proof'],r['pid'],r['ver'],stamp,pages,verify)=='publicado')
                self.need(sample.stored==pages and sample.posts==1)
                result='simulado'
            else:
                self.need(self.edge and not t['host'].endswith('.test'))
                result=self.edge.release(t['host'],t['proof'],r['pid'],r['ver'],stamp,pages,verify)
                self.need(result in ('publicado','dns','https','verificar'))
        with self.g['transaction80']() as d:
            cur=d.execute('select * from pedidos139 where pid=? and ver=? and lease=?',(*key,lock)).fetchone()
            self.need(cur and cur['estado']==t['estado'] and cur['original']==t['original'] and cur['manifest']==t['manifest'])
            r=self.valid(d,cur)
            if t['estado']=='fila':self.finish(d,r,t,result,response['draft'] if result=='aprovado' else None)
            else:
                d.execute('update pedidos139 set estado=?,lease=null,until139=? where pid=? and ver=?',
                          (result,self.g['now80']()+90,*key))
                if result in ('publicado','simulado'):
                    self.g['event83'](d,r['n'],'Faísca','done',
                       ('Simulação concluída, sem publicação externa em ' if result=='simulado' else 'Publicação verificada em ')+t['host']+'.')
        return True
    def start139(self):
        def run():
            while True:
                time139.sleep(3)
                try:
                    # Nenhuma transação de escrita durante ociosidade.
                    from contextlib import closing
                    with closing(self.g['con74']()) as d:
                        if not d.execute("select 1 from sqlite_master where type='table' and name='pedidos139'").fetchone():continue
                        if not d.execute("""select 1 from pedidos139 where estado in ('fila','publicar','dns','https','verificar')
                                             and until139<=? limit 1""",(self.g['now80'](),)).fetchone():continue
                    self.tick()
                except Exception:
                    time139.sleep(12)
        threads139.Thread(target=run,daemon=True,name='sites139').start()
