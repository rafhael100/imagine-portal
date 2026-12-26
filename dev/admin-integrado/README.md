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
