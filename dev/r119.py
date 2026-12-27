"""Atualização incremental. Exclusiva para o ambiente Dev com a R118 instalada."""
from pathlib import Path
from textwrap import indent
import os,sys,hashlib,re,subprocess,inspect,fcntl,traceback,time
def build119(s,mod):
    change=mod['change'];once=mod['once']
    def cart(x):
        i=x.index("        if k=='agents':");j=x.index("        elif k=='performance':",i)
        x=x[:i]+"""        if k=='agents':
            price,info=price119(x,choices)
            add(k,name,price,info)
"""+x[j:]
        return once(x,"            c=choices[x];detail=c[0]","            c=choices[x];detail=c[0]+(' · Gestão mensal por domínio sem implantação' if k=='seo' else '')")
    def agentform(x):
        x=once(x,"'checkbox' if team or ad else 'radio'","'checkbox' if ad else 'radio'")
        x=once(x,'    options=\'\'','''    if team:intro='Escolha um plano. Os adicionais custam R$ 290 por mês cada. O consumo da OpenAI é pago pelo cliente.'
    options=\'\' ''')
        return once(x,'    return f\'\'\'<section class="pricing"',"""    if team:options+=formExtra119()
    return f'''<section class="pricing\"""")
    def cat(x):
        i=x.index('    return dict(')
        return x[:i]+x[i:].replace('    return dict(','    return catalog119(dict(',1).rstrip()+')\n'
    s=s.replace("Math.max(17000,Math.round(terms.media/5))","Math.max(19000,Math.round(terms.media/5))").replace('mínimo de R$ 170.', 'mínimo de R$ 190.')
    s=once(s,"    desc=OFFERS81[product]['short'] if product else", """    if product in ('social','seo') and 'id="choose"' not in body:
        caption='A contratação inclui o plano e a implantação única de R$ 790 por marca.' if product=='social' else 'Gestão de um domínio, sem implantação. A auditoria avulsa é separada.'
        section=form81(product,catalog80()).replace('id="planos"','id="mensal119"')
        body+='<section class="shell section"><h2>Adicionar o plano mensal ao pedido</h2><p>'+caption+' Selecione novamente o plano abaixo. Os adicionais da simulação ficam fora deste pedido.</p></section>'+section
    desc=OFFERS81[product]['short'] if product else""")
    s=change(s,'catalog80',cat)
    s=change(s,'cart80',cart)
    s=change(s,'form81',agentform)
    s=change(s,'extras81',lambda x:once(x,'def extras81(k,cat):',"""def extras81(k,cat):
    if k=='agents':return 'Licença mensal. Cada agente adicional custa R$ 290. O cliente paga o consumo de IA separadamente.'
    if k=='seo':return 'Mensalidade por domínio. Sem taxa de implantação.'"""))
    s=change(s,'work49',lambda x:once(x,"o['file']=files[0]","o['file']=preview119(files[0])"))
    s=once(s,'def catalog80():',RUNTIME+'\ndef catalog80():')
    s=once(s,'    panels118()\n','    panels118()\n    configure119()\n')
    return s

RUNTIME=r'''
# Só no Dev. Novos itens recebem o catálogo de licenças. O acervo anterior usa os valores já gravados.
from html.parser import HTMLParser as Parser119
from html import escape as escape119
class Reading119(Parser119):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.text=[]
        self.skip=[]
    def handle_starttag(self,tag,attrs):
        if tag in {'script','style','template','title','noscript','svg','canvas','iframe','object','textarea'}:
            self.skip.append(tag)
        if not self.skip and tag in {'article','section','main','p','br','li','div','h1','h2','h3','h4','h5','h6','header','footer','nav','hr','tr'}:
            self.text.append('\n')
    def handle_endtag(self,tag):
        if self.skip and self.skip[-1]==tag:self.skip.pop()
    def handle_data(self,s):
        if not self.skip and s.strip():self.text.append(' '.join(s.split())+' ')
def preview119(f):
    # A prévia de entrega leva texto visível e nenhuma estrutura, estilo ou script do original.
    doc=Reading119()
    doc.feed(f['body']);doc.close()
    lines=[x.strip() for x in ''.join(doc.text).splitlines() if x.strip()]
    content=''.join('<p>'+escape119(v)+'</p>' for v in lines)
    return dict(rev=f['rev'],sha=f['sha'],body=content or '<p>Prévia textual indisponível.</p>')
def site119(h):
    h=h.replace("+(exp?move('savefile','Baixar HTML','primary'):'')","")
    h=h.replace("move('preview','Ver página')","move('preview','Ver prévia do conteúdo')")
    h=h.replace('Prévia estática. Baixe o HTML para testar as interações da página.','Prévia de texto. O código da página é proprietário da Imagine.')
    h=h.replace(".replace('id=html','data-do=\"html49\"')","")
    h=re.sub(r"(?m)^ *if\(a==='(?:savefile49|html49)'\)return download49\([^\n]*","",h)
    if any(v in h for v in ('Baixar HTML','Baixe o HTML','savefile49',"'site.html'")):raise ValueError('entrega')
    return h
def price119(x,choices):
    need80(type(x)==list and len(x)==3,'Selecione novamente o plano de licenças.')
    key,extra,counts=x
    need80(type(key)==str and key in choices and type(extra)==int and extra>=0,'Revise o plano e os adicionais.')
    name,rate,slots=choices[key]
    need80(type(counts)==list and len(counts)==4 and all(type(n)==int and 0<=n<=slots+extra for n in counts) and sum(counts)<=slots+extra,'As funções excedem o número de licenças.')
    total=rate+extra*29000
    need80(total<=2000000*31,'Revise o limite do pagamento de teste.')
    info=[name,'Base de '+str(slots)+' por '+value82(rate)]
    if extra:info.append(str(extra)+' adicionais a '+value82(29000)+' cada')
    info.append('Licenças contratadas '+str(slots+extra))
    for title,num in zip(('Atendimento','Vendas','Agendamento','Pós-venda'),counts):
        if num:info.append(title+' '+str(num))
    if slots+extra>sum(counts):info.append('A definir '+str(slots+extra-sum(counts)))
    info.append('Consumo de IA pago pelo cliente com a própria chave')
    return total,' · '.join(info)
def catalog119(cat):
    cat['agents']=dict(title='Agentes de IA',type='mensal',description='Escolha a quantidade de licenças. Cada agente adicional custa R$ 290 por mês. A conta e o consumo da OpenAI são do cliente.',
        choices={'individual':['Individual · 1 agente',39000,1],'equipe':['Equipe · 3 agentes',97000,3],'operacao':['Operação maior · 5 agentes',149000,5],'escalando':['Escalando · 7 agentes',189000,7]},extra119=29000)
    cat['seo']=dict(title='SEO',type='mensal',description='Gestão mensal por domínio, sem taxa de implantação.',choices={'essencial':['Essencial',39900],'growth':['Growth',89900],'autoridade':['Autoridade',159000]})
    return cat
def formExtra119():
    return '<div class="option"><label class="budget">Agentes adicionais · R$ 290 por mês cada<input type="number" inputmode="numeric" min="0" step="1" name="extra119" value="0" required></label><p>Distribua as licenças ou deixe as funções para a ativação.</p>'+''.join('<label class="budget">'+label+'<input name="role119" type="number" inputmode="numeric" min="0" step="1" value="0" required></label>' for label in ('Atendimento','Vendas','Agendamento','Pós-venda'))+'</div>'
def configure119():
    global ADMIN79,HTML48,JS81,PAGE80
    ADMIN79=site119(ADMIN79).replace('data-dev-patch="118"','data-dev-patch="118" data-catalog="119"',1)
    HTML48=site119(HTML48)
    a=OFFERS81['agents']
    a['packages']=['Uma licença','Três licenças','Cinco licenças','Sete licenças']
    a['qa']=[('Como é calculada a mensalidade?','O preço corresponde ao plano e a R$ 290 por agente adicional. As funções podem se repetir. O consumo de IA é pago pelo cliente diretamente à OpenAI.')]+list(a['qa'][1:])
    a['lead']='Escolha a quantidade de agentes e distribua as funções. Configure o tom de voz, os limites e a transferência para a equipe.'
    # JS de seleção. As opções entram em uma única linha mensal e são revalidadas no servidor.
    rates={k:catalog80()[k] for k in ('seo','social')}
    s=once(JS81,'product=cat[k];','product=('+json.dumps(rates,ensure_ascii=True)+')[k]||cat[k];')
    s=once(s,"Array.isArray(x)&&x.includes(b.value)","Array.isArray(x)&&x[0]===b.value")
    s=once(s," let x=cart[k];",""" let x=cart[k];
 if(isTeam&&Array.isArray(x)&&x.length===3&&Array.isArray(x[2])&&Object.hasOwn(product.choices,x[0])){
   form.elements.extra119.value=x[1];all('[name=role119]').forEach((el,i)=>el.value=x[2][i]||0)
 }else if(isTeam)x=undefined;""")
    s=once(s,'isTeam?codes:isAd?',"""isTeam?[codes[0],Number(form.elements.extra119.value),all('[name=role119]').map(el=>Number(el.value))]:isAd?""")
    i=s.index(' }else if(isTeam){');j=s.index(' }else if(o[val])',i)
    s=s[:i]+""" }else if(isTeam){
  const [key,num,slots]=val,[title,fee,n]=o[key],used=slots.reduce((a,b)=>a+b,0);
  if(!form.checkValidity()||used>n+num){
   out.innerHTML='<p role="alert">Revise os números. Distribua até '+(n+num)+' licenças.</p>';$('#buy').disabled=true;return
  }
  lines=[[title,fmt(fee)],['Adicionais · '+num,fmt(num*29000)],['Licenças disponíveis',n+num],['Funções a definir',n+num-used],['Mensalidade',fmt(fee+num*29000)]]
"""+s[j:]
    JS81=s
    p=PAGE80
    p=once(p,"multi=ad||k==='agents'","multi=ad")
    p=once(p,"multi?x.includes(code):x===code","k==='agents'?x[0]===code:x===code")
    i=p.index("k==='agents'?'<p>Escolha um ou mais agentes.")
    j=p.index(":k==='whatsapp'?",i)
    p=p[:i]+"""k==='agents'?"""+json.dumps(formExtra119(),ensure_ascii=False)+"""+'<p id="license119" aria-live="polite"></p>':k==='social'?'<p>Implantação única de R$ 790.</p>'"""+p[j:]
    i=p.index('dlg.showModal()',p.index('function config(k){'))
    p=p[:i]+"""if(k==='agents'){
   const form=dlg.querySelector('form'),fields=[...form.querySelectorAll('[name=role119]')];
   if(Array.isArray(x)&&Object.hasOwn(c.choices,x[0])&&Array.isArray(x[2])){
    form.elements.extra119.value=x[1];fields.forEach((f,i)=>f.value=x[2][i]||0)
   }
   const calc=()=>{
    const chosen=c.choices[form.elements.choice.value],qty=Number(form.elements.extra119.value),used=fields.reduce((a,f)=>a+Number(f.value),0);
    const over=!chosen||used>chosen[2]+qty;
    form.querySelector('[type=submit]').disabled=over;
    dlg.querySelector('#license119').textContent=over?'Revise as funções e a quantidade de licenças.':(chosen[2]+qty)+' licenças · '+money(chosen[1]+qty*29000)+'/mês'
   };form.oninput=calc;calc()
  }
  """+p[i:]
    p=once(p,"k==='agents'?opts:opts[0]","k==='agents'?[opts[0],Number(b.get('extra119')),b.getAll('role119').map(Number)]:opts[0]")
    PAGE80=p

'''
"""R118. Provas isoladas sobre a versão instalada no Dev. Não reinicia serviços."""
from pathlib import Path
import subprocess,sys,hashlib,re,os,inspect,json
def synthetic(g):
    import json,sqlite3,time,tempfile,re
    from pathlib import Path
    from contextlib import closing
    from datetime import datetime,timezone,timedelta
    from types import SimpleNamespace
    assert not g['PROD56'] and g['ENV56']=='dev'
    assert 'data-dev-patch="118"' in g['ADMIN79']
    assert g['configProjeto111'].__code__.co_varnames[:2]==('a','b')
    # Apenas contagens e prazos dos vínculos, sem leitura de tokens.
    for area,path,sql in [('ads',g['DB'].parent/'admin48.sqlite','select until from meta53 where link is not null and until>?'),
                           ('social',g['DB74'],'select exp from links74 where exp>? and k not like ?')]:
        if not Path(path).is_file():continue
        args=[int(time.time())]
        if area=='social':args.append('%:%:%')
        with closing(sqlite3.connect(Path(path).resolve().as_uri()+'?mode=ro',uri=True)) as c:
            dates=[datetime.fromtimestamp(x[0],timezone(timedelta(hours=-3))).strftime('%d/%m %H:%M') for x in c.execute(sql,args)]
            print('CHECK janelas locais',area,len(dates),sorted(dates)[:3])
    for screen in ['PAGE74','PAGE75','PAGE76','PAGE80','ADMIN79','HTML48','JS81']:
        s=g.get(screen,'')
        if s:print('CHECK tela',screen,'preco antigo',s.count('R$ 170'),'regra antiga',s.count('17000'),'exportar site',s.count('Baixar HTML'))
    with tempfile.TemporaryDirectory() as t:
        g.update(DB=Path(t)/'qa',DB74=Path(t)/'social.sqlite',O='qa',P='estudante')
        lab=g['openPanel24']
        marks=[]
        g['extra48']=lambda *a:marks.append(1)
        g['init48']()
        ctx=SimpleNamespace(app='universidade',actor='qa',log=lambda *a,**kw:None)
        def save(data):
            with closing(g['db48']()) as db,db:
                assert Path(db.execute('pragma database_list').fetchone()[2]).parent==Path(t)
                return g['admin49'](db,ctx,dict(id=g['ROOT48'],email='qa@example.test'),None,dict(op='course',**data))
        course=dict(title='Exemplo',id='',v='0',number='')
        for j in '012':
            for key,val in dict(topic='Aula',material='Teste de exemplo',quiz='Correto?',a='Sim',b='Não',correct='0').items():
                course[key+j]=val
        cid=save(course)['id']
        with closing(g['db48']()) as d:i=g['list49'](d,'universidade')[cid]['number']
        scope=('qa','estudante','universidade')
        def get(lesson):
            with closing(lab()) as p:
                assert Path(p.execute('pragma database_list').fetchone()[2]).parent==Path(t)
                rows=g['all24'](p,scope)
                obj=rows.get(i,(0,0,{}))[2]
                return g['study24'](rows,i,obj,dict(lesson=lesson),lambda a,b,c:c,lambda *a:'')
        def version(j):
            return re.search('name=version118 value="(.*?)"',get(j)).group(1)
        def change(j,v,ans,proof):
            with closing(lab()) as p:
                g['change24'](p,scope,dict(i=i,op='quiz',v=str(v),lesson=j,answer=ans,version118=proof))
        for j in '012':change(j,int(j),'0',version(j))
        assert 'Trilha concluída' in get('0')
        prev=version('0')
        course.update(id=cid,v='1',number=i,correct0='1',material1='Explicação alterada')
        save(course)
        assert '2 DE 3' in get('0') and 'Trilha concluída' not in get('0')
        try:change('0',3,'0',prev)
        except (ValueError,PermissionError):pass
        else:raise AssertionError('obsoleta')
        change('0',3,'1',version('0'))
        assert 'Trilha concluída' in get('0')
        print('CHECK cursos 3 2 3 e recusa de aula desatualizada OK')
        scope=('qa','estudante','sites')
        for kind in ('Onepage','Landing page'):
            values=dict(name='Teste',kind=kind,brief='Fictício',headline='Exemplo',copy='Revisão',benefits='Apoio',cta='Saiba mais',url='https://example.test',color='#F9941D')
            with closing(lab()) as p:
                ident=''
                for n,op in enumerate(('edit','review','ok')):
                    ident=g['change24'](p,scope,dict(i=ident,v=str(n),op=op,**values))
                    content=g['workspace24'](p,scope,dict(i=ident),lambda k,v,op,label,h:h)
                    screen=g['box24']('sites',content)[0]
                    assert 'Baixar HTML' not in screen and 'pagina.html' not in screen and 'id=width' in screen
        print('CHECK sites 2 formatos x 3 estados sem download OK')
        quote=g['cart80'](dict(social='Escala',performance=dict(meta_ads=70000)),10,'2026-12-27')
        assert quote['fixed']==128000 and quote['fee']==19000 and quote['monthly']==149000
        print('CHECK carrinho misto e parcelas OK')
        # Verifica a ligação do botão e a seleção do modelo no pedido fictício.
        from urllib.parse import urlparse,parse_qs
        cfg=dict(app=g['PROFILE118'][0],config='55555555',rev='qa')
        g['cfg53']=lambda db:dict(cfg)
        oid='TEST-'+'a'*32
        g['orders49']=lambda *a:[dict(id=oid,payment='approved',state='completed')]
        g['rpc49']=lambda *a:dict(offer_snapshot=dict(media_by_channel_cents=dict(meta_ads=70000)))
        ctx.app='performance';ctx.device='test'
        with closing(g['db48']()) as db,db:
            def start(mode):
                b=dict(op='metaStart53',id=oid,consent='yes',mode118=mode,rev='')
                uri=g['request53op'](db,ctx,b,dict(owner=True),'test',False)['url']
                assert urlparse(uri).hostname=='www.facebook.com'
                return parse_qs(urlparse(uri).query)['config_id'][0]
            assert start('personal')==cfg['config'] and start('business')==g['PROFILE118'][1]
        print('CHECK Performance modo pessoal e empresarial separados OK')
def checkUnits():
    for k in ('imagine-conta21.service','imagine-graph531.socket'):
        info=subprocess.check_output(['systemctl','show',k,'-p','ActiveState,UnitFileState,Restart','--value'],text=True).splitlines()
        print('CHECK servico',k,*info)
    data=subprocess.check_output(['docker','ps','-a','--format','{{.Names}}'],text=True).splitlines()
    for name in sorted(n for n in data if 'crm' in n and 'prod' not in n and re.fullmatch('[a-z0-9_.-]+',n)):
        info=subprocess.check_output(['docker','inspect','--format','{{.State.Status}} {{.HostConfig.RestartPolicy.Name}}',name],text=True)
        print('CHECK CRM','anterior' if 'f64' in name else 'outro',name.split('-')[-2][:15],info.strip())
def qa119(g):
    from pathlib import Path
    from contextlib import closing
    assert 'data-catalog="119"' in g['ADMIN79']
    assert g['ENV56']=='dev' and not g['PROD56']
    assert 'role119' in g['PAGE80'] and 'role119' in g['JS81']
    assert not any('Baixar HTML' in g[n] or 'savefile49' in g[n] for n in ('ADMIN79','HTML48'))
    p=g['preview119'](dict(rev=1,sha='qa',body='<!doctype html><html><head><style>proprietario</style></head><body><h1 id="interno">Revisão</h1><script>proprietario</script></body></html>'))
    assert p['body']=='<p>Revisão</p>'
    print('CHECK entrega privada sem arquivo original OK')
    for k in ('PAGE75','PAGE76'):
        assert 'Math.max(17000,Math.round(terms.media/5))' not in g.get(k,'') and 'mínimo de R$ 170.' not in g.get(k,'')
    cat=g['catalog80']()
    if 'SOCIAL838' in g:
        for code in ('agents','seo','social'):
            page=g['site81'](g['path81'](code),'local')
            print('CHECK via',code,page.count('id="choose"'),page.count('id="buy"'),page.count('id="added"'),'role119' in page)
            assert page.count('id="choose"')==page.count('id="buy"')==1 and 'id="added"' in page and 'role119' in page
    form=g['form81']('agents',cat)
    assert form.count('name="choice"')==4 and form.count('name="role119"')==4 and '10% de desconto' not in form
    quote=lambda **d:g['cart80'](d,10,'2026-12-27')
    for key,amount in [('essencial',39900),('growth',89900),('autoridade',159000)]:
        q=quote(seo=key)
        assert q['monthly']==amount and not q['fixed']
    for key,n,rate in [('individual',1,39000),('equipe',3,97000),('operacao',5,149000),('escalando',7,189000)]:
        for count in (0,1,2,5):
            q=quote(agents=[key,count,[0,n+count,0,0]])
            assert q['monthly']==rate+count*29000 and q['fixed']==0 and 'Licenças contratadas' in q['items'][0]['detail']
    for d in [dict(agents=['atendimento']),dict(agents=['individual',0,[1,1,0,0]]),dict(agents=['equipe',True,[0,0,0,0]]),dict(agents=['equipe',-1,[0,0,0,0]]),dict(agents=['equipe',0,[1,-1,0,0]]),dict(seo='organic')]:
        try:quote(**d)
        except g['Invalid80']:pass
        else:raise AssertionError('entrada')
    q=quote(agents=['equipe',1,[0,4,0,0]],seo='growth',social='Essencial',performance=dict(meta_ads=70000))
    assert q['monthly']==265800 and q['fixed']==128000 and q['fee']==19000
    print('CHECK 16 escolhas de licencas, SEO, 6 recusas e carrinho misto OK')
    assert g['relay531'](['version118'])=={'dev':118}
    print('CHECK conector R118 OK')
def execute119(mode):
    import runpy
    assert sys.flags.isolated and __debug__ and os.geteuid()==0 and mode in ('plan','apply','back','verify')
    os.umask(0o077)
    cwd=Path.cwd()
    assert cwd==Path('/root/imagine-meta-dev-117')
    path=cwd/'r118.py'
    assert path.resolve()==path and path.stat().st_uid==0 and not path.stat().st_mode&0o022
    assert hashlib.sha256(path.read_bytes()).hexdigest()=='b3ee5cd79982f10d31382fdb11368c88924543a862d125455a6f5805a2090dca'
    m=runpy.run_path(str(path))
    private=m['trusted118'];rpc=m['call118'];write=m['atomic118']
    locks=[]
    for p in [cwd/'lock118',Path('/var/lib/imagine-ops/conta107/lock'),Path('/var/lib/imagine-ops/cliente52/qa/lock')]:
        fd=private(p).open('a')
        fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        locks.append(fd)
    code=private(Path('/opt/imagine-conta21/api.py'))
    ids=private(cwd/'perfil.txt').read_text().split()
    helper='\n'.join(inspect.getsource(m[k]) for k in ('check','once','idea'))
    source=m['source118'](private(cwd/'conta118.before').read_text(),ids,m['ROTATION'],m['SURFACES'],helper)
    graph=m['graph'](private(cwd/'graph118.before').read_text(),ids[0],m['RELAY'])
    assert graph.encode()==private(Path('/usr/local/lib/imagine-graph531.py')).read_bytes()
    candidate=build119(source,m)
    compile(candidate,'conta','exec')
    base=source.encode();new=candidate.encode()
    current=code.read_bytes()
    assert current in (base,new)
    print('CHECK base e alvo',*[hashlib.sha256(b).hexdigest()[:16] for b in [base,new]],flush=True)
    domain=private(cwd/'origens.txt').read_text().split()[0]
    assert re.fullmatch('[a-z0-9]+-dev[.][a-z0-9.]+',domain)
    host='admin-dev.'+domain.split('.',1)[1]
    def health(want):
        assert code.read_bytes()==want
        rpc('systemctl','is-active','--quiet','imagine-conta21.service')
        rpc('systemctl','is-active','--quiet','imagine-graph531.socket')
        for n in range(6):
            try:
                html=rpc('curl','-qfsS','--noproxy','*','--resolve',host+':443:127.0.0.1','--max-time','7','https://'+host+'/imagine-admin/')
                assert b'data-dev-patch="118"' in html and (b'data-catalog="119"' in html)==(want==new)
                print('CHECK painel e servicos OK',flush=True)
                return
            except (subprocess.CalledProcessError,AssertionError):
                if n==5:raise
                time.sleep(2)
    health(current)
    if mode!='back':
        test="g={'__name__':'qa'}\nexec(compile("+repr(new)+",'conta','exec'),g)\n"+inspect.getsource(qa119)+inspect.getsource(synthetic)+"\nqa119(g)\nsynthetic(g)\n"
        m['run118local'](test)
    checkUnits()
    if mode=='verify':assert current==new
    backup=cwd/'conta119.before'
    if current==new or mode=='apply':
        if not backup.exists() and current==base:
            with backup.open('xb') as b:
                b.write(base);b.flush();os.fsync(b.fileno())
        assert private(backup).read_bytes()==base
        print('CHECK backup OK',flush=True)
    target=base if mode=='back' else new
    if mode in ('apply','back') and target!=current:
        def restart(want):
            rpc('systemctl','restart','imagine-conta21.service')
            time.sleep(3)
            health(want)
        try:
            write(code,current,target)
            restart(target)
        except BaseException:
            if code.read_bytes()==target:
                write(code,target,current)
                restart(current)
                print('CHECK restaurado')
            raise
    print('R119',mode,'OK')
if __name__=='__main__':
    try:execute119(sys.argv[1])
    except BaseException as e:
        print('REVER',type(e).__name__,str(e)[:72] if isinstance(e,RuntimeError) else '',[f.lineno for f in traceback.extract_tb(e.__traceback__)][-7:])
        if isinstance(e,SyntaxError):print('linha',e.lineno)
        sys.exit(1)
