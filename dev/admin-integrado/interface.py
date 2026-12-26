"""Camada de apresentação compilada no serviço Conta. Sem consultas ou escrita de dados."""


def once(text, old, new):
    if text.count(old) != 1:
        raise ValueError("Referência de interface divergente (%s): " % text.count(old) + old[:56])
    return text.replace(old, new, 1)


def theme(page, css):
    if 'data-im-ui=' in page or '</style' in css:
        raise ValueError('Revisão inesperada')
    page = once(page, '<html ', '<html data-im-ui="admin-2612" ')
    return once(page, '</head>', '<style>'+css+'</style></head>')


def brand(logo):
    return '<img class="im-logo" width="200" height="55" alt="Imagine Comunicação Digital" src="data:image/png;base64,' + logo + '">'


def guide(face, text):
    return ('<div class="im-guide"><img width="51" height="51" src="' + face +
            '" alt=""><div><strong>Faísca</strong><p>' + text + '</p></div></div>')


def admin(page, css, logo, face):
    # A navegação continua sendo montada pelos filtros de acesso do próprio Admin.
    page = theme(page, css)
    page = page.replace('name="theme-color" content="#18253a"', 'name="theme-color" content="#f9941d"')
    # Não tocar em mark.replace('ADMIN','SITES') da área de cliente.
    staff_mark = '<div class="mark">'+brand(logo)+'<span>Administração</span></div>'
    # Mantém o formulário, os desafios, o convite e a recuperação da versão instalada.
    start = page.index('<div class="left">${mark}')
    end = page.index('<section class="signin">', start)
    page = page[:start]+'<div class="left">'+staff_mark+'''<div class="intro">
      <span class="tiny">Equipe Imagine</span>
      <h1>Uma conta.<br>Todos os seus <em>projetos.</em></h1>
      <p>Acesse as ferramentas da sua equipe e acompanhe as entregas de cada projeto.</p>
      </div>'''+guide(face,'Use o acesso da equipe. Para acompanhar uma contratação como cliente, entre pelo Portal.')+'</div>'+page[end:]
    page = once(page,'Use sua conta da equipe Imagine. Para o titular, a senha e o autenticador são os da administração do WhatsApp.',
                'Use seu e-mail de equipe e o código de seis dígitos do autenticador. O titular usa os mesmos dados da administração do WhatsApp.')
    page = once(page,'Acesso anterior dos Agentes','Acesso técnico dos Agentes')
    page = once(page,'<div class="layout"><aside>${mark}',
                '''<div class="layout" data-admin-ui="${client49||review50?'preview':'staff'}"><aside>''' +
                """${client49||review50?mark:'""" + staff_mark + """'}""")
    # O painel, o seletor de projeto e os resumos de módulos têm a mesma origem.
    page = once(page, 'Escolha um projeto para administrar.',
                'Abra um projeto para consultar pendências e acompanhar a equipe.')
    page = once(page, '<div class="grid">${cards()}</div>',
                '<div class="grid im-projects">${cards()}</div>')
    page = once(page, 'Nenhum resultado para esta busca.', 'Nenhum resultado. Tente outro nome ou apague a busca.')
    # A gestão de um pedido é diferente de uma implantação por contrato.
    anchor = "if(project==='agents'&&owner())acts+="
    page = once(page,anchor, """if(project==='agents'&&owner())acts+=link('/admin/implantacoes','Fila dos Agentes');
 """ + anchor)
    # Esta descrição aparece no seletor e na página do projeto.
    page = once(page,"function frame(active,html){","""function frame(active,html){
 if(project==='agents' && active==='grid' && !client49 && !review50 && owner()){
  html+='<details class="im-explain"><summary>Onde acompanho cada implantação?</summary><p><b>Fila dos Agentes</b> reúne os protocolos de configuração, os responsáveis e as entregas. Em <b>Implantações por contrato</b>, acompanhe o briefing e as aprovações do serviço contratado.</p><p>Os pedidos fictícios do laboratório ficam em Profissionais, na aba Controles da administração dos Agentes.</p></details>';
 }""")
    return page


def agents(page, css, logo, face, script):
    page = theme(page, css)
    page = once(page, 'const staff26=!!BOOT.staff;', """const staff26=!!BOOT.staff;
if(staff26)document.documentElement.classList.add('im-ops');
""" + script)
    page = once(page,'<div class="mark40"><strong>imagine<span>.</span></strong><b>Agentes de IA</b></div>',
                """<div class="mark40">${staff26?'""" +brand(logo)+ """':'<strong>imagine<span>.</span></strong>'}<b>Agentes de IA</b></div>""")
    page = once(page, "staff26?'Painel da Imagine'", "staff26?'Visão geral dos Agentes'")
    page = once(page, 'Acompanhe pedidos e entregas da operação.',
                'Comece pelas pendências. Abra um protocolo para definir a próxima etapa.')
    page = once(page, 'Imagine · Prepare os agentes e acompanhe as entregas da empresa Imagine.',
                'Acompanhe a configuração dos agentes, do primeiro pedido ao aceite do cliente.')
    page = once(page, "el.innerHTML=filtered26(screen==='sources'?'source':'ticket');",
                "el.innerHTML=filtered26(screen==='sources'?'source':'ticket');imFilters();")
    page = once(page, """`<div class="stats26">${groups.map""",
                """`${staff26?imQueueGuide():''}<div class="stats26">${groups.map""")
    page = once(page, """</b>${label}`,'',key)).join('')}</div>""",
                """</b>${label}`,'',key,'aria-pressed="false"')).join('')}</div>""")
    page = once(page,"""${btn('ticket26','Acompanhar','outline',x.id)}""",
                """${staff26?imNext(x,true):''}${btn('ticket26','Acompanhar','outline',x.id)}""")
    page = once(page, '<div class="layout reverse"><section class="panel"><h2>Histórico</h2>',
                '''${staff26?imNext(x,false):''}<div class="layout reverse"><section class="panel"><h2>Histórico</h2>''')
    page = once(page,'<form data-work="assign">','<form data-work="assign"><h3>Organizar a entrega</h3>')
    page = once(page,'<form data-work="ticket">',
                '''<form data-work="ticket">${staff26?'<h3>Atualizar o cliente</h3><p class="im-note">O comentário fica visível para o cliente no histórico deste protocolo.</p>':''}''')
    page = once(page,"<h2>Empresa de teste</h2>",'<h2>Empresa de teste</h2><p class="im-note">Os pedidos de ajuda deste laboratório são fictícios. Para gerenciar uma entrega, abra Implantações no menu.</p>')
    page = once(page, '[[IM_GUIDE]]', guide(face, 'Filtre por etapa ou procure o número do protocolo. Em <b>Acompanhar</b>, confira o histórico antes de atualizar o cliente.'))
    return page


def entry(page, css, logo, face):
    # Formulário alternativo intacto, inclusive o botão desativado sem JavaScript.
    page = once(page, '<html ', '<html data-im-ui="admin-2612" ')
    page = once(page,'</style><main>',css+'</style><main class="im-entry">')
    page = once(page,'<b>imagine<span>.</span> Agentes de IA</b><small>AMBIENTE DEV</small><h1>Administração</h1>',
                brand(logo)+'<small>Agentes de IA · Homologação</small><h1>Administração</h1>')
    if 'id="access"' in page:
        page = once(page,'<a class="btn" href="/imagine-admin/">Entrar pelo Imagine Admin</a>',
                    '<p>Use sua conta integrada da equipe para acompanhar pedidos, configurar agentes e gerenciar implantações.</p>'
                    '<a class="im-enter" href="/imagine-admin/">Entrar pelo Imagine Admin <span aria-hidden="true">→</span></a>'+
                    guide(face,'Entre com o e-mail da equipe e confirme o código do autenticador. Depois, escolha Agentes de IA.'))
        page = once(page,'<p>Use o mesmo usuário e senha de desenvolvimento da Imagine. A sessão administrativa dura 15 minutos.</p>',
                    '<details><summary>Acesso técnico de desenvolvimento</summary><p>Use apenas se você já tem um usuário técnico. Esta sessão dura 15 minutos.</p>')
        page = once(page,'</noscript>','</noscript></details>')
    return page

