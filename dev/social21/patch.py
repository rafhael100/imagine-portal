def once2(s,t,x):
    if s.count(t)!=1:raise ValueError('Base diferente em '+t[:42])
    return s.replace(t,x,1)
def section21(s,start,end,new):
    before,token,after=s.partition(start)
    if not token or start in after or end not in after:raise ValueError(start)
    return before+new+end+after.partition(end)[2]
def render2(s,js,css):
    s=once2(s,'data-valor="1.0"','data-valor="2.1" data-social-panel')
    s=once2(s,'Dev · R74.2<br>Simulador do Portal · registros da Meta em Relatórios','Social 2.1 · Dev<br>Horários de Brasília')
    s=s.replace('#1f293b','#22211f',1)
    s=s.replace('</style>',css+'\n</style>',1)
    s=section21(s,'function home(){','function render(){',js+'\n')
    s=once2(s,'${btn(\'reload\',\'Atualizar\')}','${tab==="home"?monthField21():""}${btn(\'reload\',\'Atualizar\')}')
    s=once2(s,"${link('#post-'+p.id,'Ver publicação '+icon('arrow'))}","${destinations21(p)}${link('#post-'+p.id,'Ver detalhes '+icon('arrow'))}")
    s=section21(s,"(r.url?'<a target=","+link('#post-'+r.post","external21(r)")
    s=once2(s,"'<section class=\"svblock\"><h3>Histórico mensal compartilhado", "labPanel2()+labGuide21()+'<section class=\"svblock\"><h3>Histórico mensal compartilhado")
    s=once2(s,'<section class="svblock"><h3>Da conversa à venda</h3>',"'+guide21()+'<section class=\"svblock\"><h3>Conversão por etapa e metas</h3>")
    s=section21(s,"+list(z.rows.slice()", "+'</section>'", "+filters21()")
    s=once2(s,"+svDetail(p)+", "+queue21(p)+svDetail(p)+labDetail2(p)+")
    s=once2(s," case 'svExport':return svExport();"," case 'waPreview':return waPreview21(id);\n case 'clear21':term21='';pick21=status21='Todas';return render();\n case 'svLink':case 'svStop':return labForm2(op,id);\n case 'lvCopy':return copyLab2(id);\n case 'svExport':return svExport();")
    s=once2(s," if(get(id))x.version=get(id).rev;"," if(op==='svLink')x.amount=svAmount(x.amount);\n if(get(id))x.version=get(id).rev;")
    s=once2(s,"'Publicada em','Conversas'","'Publicada em','Link confirmado','Conversas'")
    s=once2(s,"r.published||'',f?.total","r.published||'',url21(r),f?.total")
    s=once2(s,"'Propostas','Vendas',...", "'Propostas','Perdidas','Vendas',...")
    s=once2(s,"f?.proposal,f?.won,...", "f?.proposal,f?.lost,f?.won,...")
    s=once2(s,"'Simuladas',del.length","'Simulações no Portal',del.length")
    s=once2(s,"'Receita confirmada',realized","'Receita atribuída',realized")
    s=once2(s,"review:()=>posts(","review:()=>pair21()+posts(")
    s=once2(s," case 'waPreview':"," case 'waPair':case 'waUnlink':return bindForm21(op);\n case 'waShare':case 'waCopy':return share21(op,id);\n case 'waPreview':")
    s=once2(s," const d=await api(op,x);"," const d=await api(op,x);\n if(op==='waReview'){finish('Pedido preparado. Confira os arquivos.');return waPreview21(id)}")
    s=once2(s,'Link sem parâmetros • obrigatório se publicada','Link da publicação • mantenha os identificadores do Facebook')
    return s
def assemble2(raw,bridge,parts,enabled=False):
    assert type(enabled)==bool
    s=raw.decode()
    ext=parts['helpers']+'\nenabledV2='+repr(enabled)+'\n'+parts['flow']+'\nPAGE74=render2(PAGE74,'+repr(parts['js'])+','+repr(parts['css'])+')\n'
    s=once2(s,'class Endpoint(BaseHTTPRequestHandler):',"if not PROD56 and ENV56=='dev':\n"+'\n'.join('    '+z for z in ext.splitlines())+'\nclass Endpoint(BaseHTTPRequestHandler):')
    # A Conta Dev inicializa os dois módulos no mesmo bloco antes dos workers.
    startup='    if not PROD56:\n        init74();init75()\n'
    if '        timerV2()\n' in s:raise ValueError('Rotina do piloto já instalada')
    s=once2(s,startup,startup+'        timerV2()\n')
    compile(s,'social2.py','exec')
    a=bridge.decode()
    if enabled:
        anchor="if($op==='admin48.notices106'){"
        a=once2(a,anchor,parts['data'].removeprefix('<?php')+'\n'+parts['bridge'].removeprefix('<?php')+'\n '+anchor)
    return s.encode(),a.encode()
