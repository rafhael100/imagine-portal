# Imagine Admin · Acesso da equipe e implantação de Agentes

Alteração exclusiva da Conta Dev. O Imagine Admin é a entrada da equipe. A área do cliente permanece na Imagine Conta. A implementação usa os componentes existentes, a marca do Comercial e o Faísca do próprio serviço.

## O que muda

- No acesso dos Agentes, o botão principal abre a conta integrada. O formulário técnico anterior fica disponível em uma seção expansível. A autenticação continua a cargo do serviço existente.
- O seletor de dez projetos e a moldura administrativa compartilhada usam fundo claro, laranja institucional, busca e destaque de foco. Cada pessoa continua vendo somente projetos e ações autorizados. Páginas próprias fora dessa moldura não recebem alterações globais de CSS.
- No projeto Agentes, o titular pode abrir a fila diretamente. A ajuda diferencia a preparação de agentes, o acompanhamento por contrato e o laboratório de Profissionais.
- A fila destaca a etapa atual. As orientações consideram a situação e a presença de responsável. O cliente continua com a visualização anterior. O comentário da equipe é identificado como visível para o cliente antes do envio.

## Validação funcional anterior à mudança visual

Em 26/12/2026 o acesso integrado com segundo fator abriu a administração dos Agentes. O protocolo fictício coincidiu no Portal, no cliente e na fila administrativa. Conferimos filtros, busca, histórico, atualização de leitura e diferença entre campos da equipe e do cliente. O protocolo permaneceu aberto, sem atribuição de responsável nem alteração de prazo.

No laboratório de Profissionais, um pedido de ajuda fictício surgiu nos Controles. A equipe marcou o pedido em análise e o cliente recebeu a mesma situação após atualizar. Não houve cobrança, ativação real nem envio de mensagem.

## Testes e publicação

- `node test_queue.cjs` verifica oito estados na lista e no detalhe e três contagens de solicitações sem responsável.
- `stage.py` valida os arquivos da revisão e prepara o ensaio com a resposta pública. `browser.cjs` usa Chromium com interceptação local, identidades fictícias e dados sintéticos. Nenhuma senha é fornecida ao teste.
- A publicação manual exige a versão verificada da vitrine WhatsApp e uma pasta privada com os seis componentes conferidos por hash e `release.py`. O modo `plan` confere a base e ensaia a renderização. O modo `apply` confere o backup e reinicia somente a Conta Dev. O modo `verify` confirma a instalação. Se a saúde ou o HTTPS falhar, o instalador volta à base anterior. O modo `back` permite reversão enquanto a revisão ativa continuar idêntica. Não executar em produção.

## Resultado em 26/12/2026

A [revisão c4c0cc1](https://github.com/rafhael100/imagine-portal/commit/c4c0cc10f387a8c02d3f597e3b08591e1ddd8214) foi instalada na [central Dev](https://agents-dev.imaginecomunica.com.br/imagine-admin/). O primeiro ensaio distinguiu o menu do cliente de Sites do menu da equipe. Na primeira execução de `plan`, o carregamento de dois módulos com o nome `build` interrompeu a operação antes de alterar o serviço. A revisão instalada carrega o montador verificado de forma isolada.

A segunda execução passou por preparação, conferência da base, ensaio, backup, instalação e verificação. A Conta Dev ficou ativa. As verificações HTTPS passaram no Admin, nos Agentes e nas vitrines de WhatsApp, CRM, Social e Performance.

### Teste com a conta integrada e segundo fator após a instalação

| Área | Resultado observado |
| --- | --- |
| Entrada e projetos | O botão principal abriu a administração. O seletor exibiu dez projetos. Busca por SEO e Agentes, estado vazio e retorno ao seletor funcionaram. |
| Sites, SEO, Universidade, Performance, Comercial, CRM e Portal | As sete entradas exibiram a marca, os atalhos e o retorno à central sem repetir o login. A largura do documento ficou dentro da janela no computador. |
| Social | A visão geral abriu e voltou para Projetos. O menu próprio foi preservado. |
| Projeto Agentes | A explicação e o atalho da fila funcionaram. A consulta por contrato exibiu uma implantação aguardando briefing. |
| [Fila dos Agentes](https://agents-dev.imaginecomunica.com.br/admin/implantacoes) | O guia do Faísca e os contadores abriram. O filtro de concluídas mostrou o estado vazio e o de abertas restaurou a solicitação. A busca pelo protocolo fictício, a indicação da próxima etapa e a abertura de Acompanhar funcionaram. |
| Detalhe | Histórico, responsável, prazo e aviso sobre o comentário visível ao cliente estavam presentes. A atualização da leitura e o retorno à fila preservaram os dados. |
| Profissionais | A seção Controles identificou a empresa de teste e mostrou o pedido fictício anterior em análise. |

As verificações autenticadas acima foram feitas em computador. O ensaio em Chromium usou as páginas de entrada servidas pelo Dev e respostas simuladas da API em 1440, 1024, 768, 390 e 320 pixels. Login, acesso técnico, seletor, busca, atalhos e consulta restrita passaram sem rolagem horizontal do documento. Os testes de orientação da fila cobriram oito cenários na lista e no detalhe e três contagens de pedidos sem responsável.

O teste após a instalação foi de leitura. Não houve atribuição, mudança de prazo, comentário, entrega nem aceite. O painel operacional do WhatsApp e as conversas ficaram fora do teste. As capturas autenticadas foram mantidas fora do repositório.
