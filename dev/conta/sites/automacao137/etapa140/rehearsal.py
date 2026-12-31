"""Somente em processo descartável com uma compra de exemplo. Não instala rotas no Portal."""
import time
from threading import Event

def isolated140(g,flow,verify,channel,allowed_peer):
    if not __debug__ or g['ENV56']!='dev' or g['PROD56']:raise ValueError('Homologação apenas')
    # O único destino elegível é o do ensaio. O nome exato entra no resumo aprovado.
    def once(s,before,after):
        if s.count(before)!=1:raise ValueError('Versão incompatível')
        return s.replace(before,after)
    flow=once(flow,"b.get('host139')=='' or host.endswith('.test')","host==self.channel.host")
    flow=once(flow,'            if self.dev():\n                self.need(t',"""            if self.dev() and t['host']==self.channel.host:
                result=self.channel.release(t,stamp,pages,verify)
                self.need(result=='publicado')
            elif self.dev():
                self.need(t""")
    local=dict(g)
    exec(flow,local)
    class Showcase(local['Sites139']):
        def build(self,r,v,i):
            docs=super().build(r,v,i)
            for p,s in docs.items():
                docs[p]=s.replace('<body>', '<body><div class="notice140">Imagine Sites · Demonstração fictícia</div>').replace(
                    '<style>', '<style>.notice140{padding:10px 6%;background:#25231f;color:#fff;font-size:14px;text-align:center}'+
                    '.action{margin-block:8px}#inicio{background:linear-gradient(110deg,#f8f2e2 60%,#f4dfbb);border-bottom:4px solid #ac562a}')
            return docs
        def artifact(self,d,r,t):
            _,pages=super().artifact(d,r,t)
            for path,s in pages.items():
                pages[path]=s.replace('href="mailto:contato@example.test"','href="#exemplo"').replace(
                    '<footer>','<footer><p id="exemplo">Esta loja é fictícia. O exemplo não coleta nem envia mensagens.</p>').replace(
                    'O botão abre seu aplicativo de e-mail. Nenhuma mensagem é enviada automaticamente.',
                    'Os endereços desta demonstração são fictícios.')
            return self.digest([r['pid'],r['ver'],r['hash'],t['host'],pages]),pages
    engine=Showcase(g)
    engine.channel=channel
    g['sites137']=engine
    def run(buy,deny,anchor,visit):
        user,rows=buy('pilotoipeteste')
        assert user['demo'] and engine.dev()
        num,=[item['num'] for item in rows if item['offer']=='site']
        def status():return g['client83'](user,dict(action='detail',num=num))
        def act(op,x,**kw):
            project=x['site137']
            body=dict(action=op,num=num,rev=x['rev'],host139=channel.host,ver137=project['ver'],
                      hash137=project['hash'],manifest139=project.get('manifest'),ai139=False)
            return g['client83'](user,dict(body,**kw))
        values=['Ateliê Ipê','Cadernos do Ateliê Ipê','Criamos cadernos, agendas e blocos de notas em pequenas coleções artesanais.',
             'Cadernos com costura manual\nAgendas sem data\nBlocos para anotações','Sobre este exemplo','contato@example.test',
             'Ateliê Ipê','dados@example.test','Este exemplo fictício não recebe pedidos. Nenhuma mensagem é armazenada ou compartilhada.','#ac562a']
        a=act('brief',status(),values=values)
        values[1]='Papel para ideias que merecem ficar'
        b=act('revise',a,values=values)
        assert b['stage']=='review' and b['site137']['ver']==2
        for link in b['site137']['pages'].values():assert 'Ateliê Ipê' in visit(user,link)
        yes=dict(confirmed=True,publish139=True)
        deny(act,'approve',a,**yes)
        deny(act,'approve',b,host139='outro.test',**yes)
        deny(act,'approve',b,manifest139='0'*64,**yes)
        deny(act,'approve',b,confirmed=True,publish139=False)
        assert not anchor.execute('select count(*) from entregas137').fetchone()[0]
        channel.closed()
        print('QA140 3 rotas privadas antes do aceite. Quatro confirmações inválidas recusadas.',flush=True)
        engine.start139()
        # Aceite explícito do comprador fictício. A partir daqui aguardamos, sem disparar a fila.
        ack=act('approve',b,**yes)
        assert ack['stage']=='done'
        deny(act,'approve',b,**yes)
        limit=time.monotonic()+142
        while time.monotonic()<limit:
            time.sleep(1)
            with g['transaction80']() as db:
                current=engine.task(db,engine.get(db,num,user['k']))
                if current['estado']=='publicado':break
        else:raise TimeoutError('Não foi possível confirmar as três páginas')
        assert len(channel.evidence)==3 and channel.signer is None
        assert anchor.execute('select count(*) from entregas137').fetchone()[0]==1
        print('QA140 1 aceite, 1 entrega, 3 páginas idênticas. Fim UTC',current['consent']+channel.ttl,flush=True)
        for path,h in channel.evidence.items():print('QA140',path,h,flush=True)
    script=verify.split('    first,second=buy(')[0]
    if 'def buy(login)' not in script:raise ValueError()
    script=once(script,"        if event in ('socket.connect'", """        if event=='socket.connect' and allowed_peer(args[1]):return
        if event in ('socket.connect'""")
    env={'allowed_peer':allowed_peer,'run':run}
    exec(script+'    run(buy,deny,anchor,visit)\n    anchor.close()\n',env)
    env['exercise'](g)
