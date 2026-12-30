# Imagine Sites · administração Dev R109

Extensão do painel interno da Conta Dev R108. A entrada continua em /imagine-admin/ no domínio de Sites, com a mesma autenticação, segundo fator, autorizações e registros. O painel do cliente conserva seu acesso. O escopo é a conta pareada do laboratório Dev. Nenhum dado de outro cliente é selecionado por parâmetro.

## Candidato de privacidade e montagem local

Este rascunho requer o painel do Comercial com a classe SitesPrivacy carregada antes da integração. A montagem recusa a base anterior sem esse recurso. O instalador histórico da R108 não instala a combinação nova. Reconciliar as duas bases e conferir o artefato final antes de uma eventual homologação.

Quando o painel salva um novo briefing próprio com domínio e perfil de privacidade completo, o Faísca monta uma prévia determinística de uma ou três páginas, conforme o formato. Se faltam dados, o trabalho aguarda o complemento do briefing. Não sobrescreve páginas existentes. A validação ocorre localmente antes de passar para revisão do cliente. O canal de privacidade e os campos do inventário ficam fora das entradas de IA.

A execução começa no painel de projetos. A geração a partir do pagamento, o vínculo contínuo com o plano, a publicação e a verificação de páginas públicas continuam fora deste protótipo. As prévias, inclusive a de formulário, são ilustrativas. Uma aprovação no painel não é uma autorização de publicação nem certifica conformidade jurídica.

## Abrangência

- Fila de projetos, busca, prazos, prioridade, manutenção, revisão, planejamento, notas privadas e histórico com comparação e restauração.
- Sete etapas do briefing à entrega. One Page, Landing Page e Site completo, marca, referências autorizadas, menu, edição, ordem, metadados e prévia. A montagem gera uma prévia editorial no Dev. O botão, o domínio e o formulário de demonstração não executam operações externas.
- Implantações pelo fluxo delivery83 existente do Portal, com permissões e histórico. Os pedidos anteriores continuam acessíveis. Não há aceite de contrato, publicação em domínio, edição de CMS ou pagamento por agente.
- O Faísca coordena uma fila persistente. Redator e auditor são duas funções separadas da mesma Central, via generate36. Estrutura, checagem de campos, classificação de solicitações e composição da prévia são regras locais. A primeira versão de um briefing livre usa somente os próprios campos. O painel permite gerar com a Central apenas quatro casos fictícios fechados e três formatos. Os agentes não recebem notas, endereços informados, nomes de clientes ou texto de tickets.
- Uma geração válida segue para conferência. A reprovação admite uma reescrita. Timeout ou resposta incerta ficam sem reenvio. Mudança de revisão ou arquivamento invalida o resultado. A prévia válida é gravada automaticamente, sem revisor interno. O estado Em revisão preserva a manifestação do cliente sobre a prévia, separada da auditoria por IA.
- As versões, notas, despesas reservadas e memória ficam em registros separados da tabela changes. A memória da escola guarda os resultados por cenário, erros tipificados e seleção de instruções previamente definidas. Não há ajuste dos pesos, incorporação de textos livres nem promessa de melhora contínua. As diretrizes são selecionadas por taxa de acerto com suavização. A exploração é limitada aos exercícios. Os dados de teste da escola são independentes dos projetos de clientes.

## Treinamento e orçamento

O serviço inicia o treinamento uma vez no primeiro ciclo do Dev. Quatro testes de escrita e oito controles do auditor, incluindo quatro promessas indevidas. Nos dias seguintes roda um caso rotativo com três provas. Um registro transacional por tentativa, antes de chamar a Central. A data segue Brasília. Os exercícios sem confirmação não contam como acerto. O painel exibe os resultados, a reserva e as lições.

O limite de reserva total é US$ 1,00 por dia, compartilhado entre treino e projetos do Sites Dev. Cada tentativa reserva US$ 0,01 sem estorno automático. A Central mantém o próprio limite e pode interromper antes. O primeiro ciclo reserva até US$ 0,12 e o ciclo diário seguinte até US$ 0,03. Custos de resposta são calculados com a medição da Central. A reserva não é comprovante de faturamento.

## Procedimento na VPS Dev

Utilizar exclusivamente o diretório privado conta109 de imagine-ops. Conferir o SHA-256 do instalador contra o commit da branch isolada. O comando `python3 -IB instalar.py plan COMMIT` obtém os arquivos pelo SHA completo e valida os hashes, as bases R107 e R108 e o serviço. Nenhum código baixado é executado antes da conferência. O ensaio qa.py em base temporária troca o provedor por respostas programadas. A validação da Conta cobre os sete retornos e o menu. Não interpretar o ensaio como uso real de IA.

Após o ensaio, `python3 -IB instalar.py apply` cria e verifica conta.before, troca o código, reinicia somente a Conta Dev e confere a saúde. Esta ação habilita as chamadas sintéticas automáticas. A consulta `python3 -IB instalar.py status` mostra os resultados efetivos sem iniciar novo treino. Conferir o painel autenticado, a fila, a memória e o segundo fator. Revalidar com `python3 -IB instalar.py verify`.

Em caso de falha da troca, a restauração automática só troca o arquivo se ele ainda corresponder à versão esperada. Para voltar manualmente, usar `python3 -IB instalar.py back` no mesmo diretório. A reversão preserva o histórico e as reservas. Não restaura o SQLite por cima do trabalho posterior, não cancela uma requisição já enviada e não publica em produção.

## Testes locais

Ensaio com componentes reais do Admin e do painel de Sites e uma conta fictícia. Verificação de campos, navegação, histórico, falha do auditor, fila, limite, mudança de dia, isolamento e escape de texto. Chromium em 1440, 1024, 768, 390 e 320 px. A autenticação, o Portal e o provedor foram simulados nesse ensaio local. A integração externa requer confirmação no Dev.
