# Imagine Sites • aprovação do cliente e domínio na homologação

A contratação com aceite e pagamento confirmado abre um projeto por item. Os dados da empresa e a autorização dos textos vêm do titular. Em homologação, o Portal permite um teste integrado com fichas fictícias fechadas. O botão de exemplo preenche os campos, mas mantém a autorização da IA desmarcada. Com a autorização, o Portal envia à Central apenas o identificador aleatório do projeto, o número da versão e o formato que seleciona a ficha. Campos livres seguem a montagem local. A IA não aprova entregas.

O Portal registra o trabalho na transação do briefing. O processo em segundo plano revalida o contrato e o pagamento, realiza a chamada fora da transação e confirma a versão sob reserva temporária. O redator e o revisor podem fazer uma rodada adicional. O custo confirmado e as reservas contam para o mesmo limite de US$ 1 por projeto em todas as revisões. A homologação tem ainda o teto global original de US$ 1. Um resultado incerto conserva a reserva. O Portal identifica uma prévia local quando os agentes não entregam texto aprovado.

A aprovação liga a conta, o contrato, a versão, o conteúdo das páginas e o endereço exato. Para entrega privada, deixe o domínio em branco. Para simular a publicação, use um nome terminado em `.test` e confirme também o endereço. A navegação restrita na prévia é convertida em caminhos locais no pacote de saída antes de calcular o resumo submetido à aprovação. O registro da entrega privada e o estado da publicação são independentes. Uma publicação simulada não comprova disponibilidade na internet.

## Integração preparada e desativada

`Edge139` exige uma configuração confiável de zona, destino, serviço de publicação e credenciais separadas. Verifica um TXT em `_imagine.<domínio>` com valor `imagine=<desafio>`, o apontamento CNAME ou os endereços retornados para o domínio raiz, os estados do hostname e do certificado, a rota da plataforma e o conteúdo HTTPS de cada página. Em caso de divergência o estado permanece pendente. Não altera DNS ou registros de e-mail. O nome alternativo com ou sem www precisa de validação própria.

`edge.mjs` é uma proposta de Worker para uma zona isolada de homologação. O vínculo SITES aponta para o Durable Object Site139, CONTROL e TARGET são nomes técnicos distintos e DEPLOY_KEY é um segredo de implantação. A troca de versão é transacional por domínio e rejeita troca de projeto e versões anteriores. As páginas de homologação continuam com noindex.

Ainda é necessário validar a zona de homologação, o roteamento, o certificado, o vínculo do titular de produção e a autorização de tratamento dos textos. Integrar o painel de apontamento e o monitoramento de perda de titularidade, suspensão e retirada antes de liberar domínios de clientes. A montagem de desenvolvimento só aceita domínios de exemplo. Nenhum sinal do navegador libera provedores ou endereços reais.

## Testes isolados

- `suite.py` exercita o fluxo de compra e a fila com a base efêmera da versão anterior. Rodar em processo descartável. O ensaio normal usa um modelo simulado. O modo de IA conectada exige autorização específica.
- `python -B edge_test.py` verifica os bloqueios de DNS, certificado e pagamento e a leitura posterior à publicação usando um transporte em memória.
- `node edge_test.mjs` verifica o Worker com armazenamento local simulado, versões concorrentes e separação por domínio.
