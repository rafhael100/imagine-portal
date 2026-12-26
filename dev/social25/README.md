# Imagine Social 2.5 e Central de avisos no Admin Dev

O Atendimento em /social/#chat continua usando a conversa autenticada da empresa atual. O planejamento editorial passa a ter uma visualização resumida e uma pauta pesquisável por mês, código, tema e formato quando o texto da equipe segue o padrão reconhecido. A mensagem completa continua acessível. As previsões de entrega são da trilha do serviço e o histórico da conversa não equivale a um aceite.

As sugestões preenchem o campo, sem enviar. O rascunho fica em memória na sessão e é descartado ao trocar de empresa. O perfil de equipe precisa de edição para responder. O envio usa a operação thread anterior e não aciona publicações, redes sociais ou WhatsApp.

A Central do menu administrativo reúne a fila da R106, indicadores locais de conexões e pedidos do Social e acompanhamentos internos por projeto. O resumo é consultado ao montar o menu. Abra a Central ou use Atualizar para consultar novamente. O contador do WhatsApp vem da fila original, com até 20 itens recentes na lista agregada. A Central sinaliza recorte, erros e falta de configuração. O sino anterior mantém a fila completa.

A equipe segue as permissões da R106. Indicadores das marcas e registros internos são restritos ao titular com consultar e aprovar no produto. Criar e tratar acompanhamentos exige editar. Um acompanhamento manual é único por projeto, provedor, assunto e dia. O histórico guarda o operador e a revisão. A data termina no horário de Brasília. O registro não confirma decisões externas.

O banco central-avisos-dev.sqlite é criado no diretório privado de DB pelo processo da Conta na primeira consulta do titular. Sem alteração das tabelas dos produtos. Não há coletor de e-mail instalado, mudança nos canais ou sincronização automática de portais de suporte.

## Ensaios

Use Python 3.11 ou mais recente com base de fusos. test_core.py valida autorização, revisão, isolamento, validade, falhas e contagem. test_install.py simula a troca, a reversão e a recusa de uma versão divergente com as bases 2.1 a 2.4. test_admin.py usa as bases locais R83 a R106 recompostas, e test_ui.py usa as páginas geradas por render25 para as duas áreas. Os testes de navegador exigem Playwright e Chromium e usam dados inventados.

## Operação Dev

Requer a base verificada do Social 2.4 e o Admin com a R106. Conferir o commit e os manifestos de integridade. Em cópia privada do ramo, usar python3 -IBu dev/social25/release.py com os modos plan, apply, verify e back. O instalador compara os módulos das versões anteriores com os backups da instalação, confere os geradores de página e restringe a operação ao Dev. Uma revisão concorrente interrompe a troca. O modo apply mantém backup da Conta, reinicia o serviço e restaura o código anterior se as verificações falharem. A reversão preserva o banco independente. Nginx e produção ficam inalterados.
