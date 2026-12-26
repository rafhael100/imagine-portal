# Imagine Social 2.1 no Dev

Complemento para a instalação privada do Social 1.0 na Imagine Conta. Mantém a vitrine comercial já instalada, a Central de Avisos, as permissões e os contratos vigentes. A aplicação pública não contém as bases de homologação da empresa, as artes, os identificadores da conta nem o arquivo de conferência.

## Operação

- A visão geral prioriza decisões pendentes, entregas a conferir e próximas peças. Uma peça distribuída em duas redes utiliza uma vaga de conteúdo. Cada rede tem sua própria comprovação.
- A busca em Relatórios aceita título, código da peça, situação e rede. O mês organiza as conversas por entrada. O funil mostra as taxas entre etapas, a comparação mensal e o total por canal. O CSV inclui os links e as perdas. Os filtros restringem a lista em tela. O CSV preserva o mês inteiro.
- A leitura da Meta usa o conector existente. Os botões de publicação exigem comprovação da rede. Stories arquivados podem abrir o comprovante do Business Suite, sujeito à permissão na Meta. A projeção privada de comprovantes da primeira entrega é vinculada às versões conferidas e preserva os registros originais.
- O titular abre a peça em Relatórios e gera um código por rede, com valor de teste opcional. A primeira mensagem elegível por conversa determina a origem. Empate de origens no mesmo segundo fica sem crédito. O acompanhamento dura até 30 dias da ativação e respeita a vigência e os bloqueios. A atualização ocorre a cada 90 segundos. O CRM mantém o avanço das etapas. A conversão e os valores de homologação são separados da receita. As 20 vagas de oportunidade do ambiente são compartilhadas.
- Em Aprovações o cliente indica o WhatsApp de teste com DDD e confirma pelo mesmo celular, enviando uma mensagem com código de uso único, válido por dez minutos. O sistema conserva uma impressão digital do identificador para limitar as consultas ao celular vinculado. O vínculo não aprova conteúdo. Removê-lo encerra também os códigos de origem do CRM. Nenhuma lista de disparos é alterada.
- No detalhe de uma versão em aprovação, o titular abre a prévia e prepara o pedido. A ação de compartilhar usa o seletor do aparelho. Escolha o WhatsApp e confirme as artes, a mensagem e o destinatário. Se o navegador não suportar arquivos ou o aplicativo omitir o texto, utilize os botões para baixar e copiar. Não há disparo automático pela API. Um compartilhamento não comprova entrega.
- O cliente envia a resposta preenchida com APROVADO e o código pelo próprio WhatsApp. Para pedir alterações usa AJUSTES e o código. Com uma única peça em análise, pode iniciar com REVISAR e o código e então escrever APROVADO em até dez minutos. Silêncio ou uma palavra sem contexto não autorizam nada. O pedido expira em 24 horas ou na data da peça, o que chegar primeiro. Mudanças de mídia, canais, destino, versão, horário ou legenda invalidam a decisão pendente. A decisão usa a fila de simulação da homologação. Não publica na Meta.

## Instalação

Somente pelo console autorizado da VPS Dev com a base privada do Social 1.0 e o Comercial da tarefa 838 conferidos. Os parâmetros são o modo, a raiz local do commit da vitrine, o arquivo privado de conferência e a opção do piloto. Compare o SHA-256 dos manifestos com os registros de entrega antes de executar.

```sh
sha256sum -c SHA256SUMS
python3 -IB release.py plan "$COMERCIAL" "$CONFERENCIA" --piloto-imagine
python3 -IB release.py apply "$COMERCIAL" "$CONFERENCIA" --piloto-imagine
python3 -IB release.py verify "$COMERCIAL" "$CONFERENCIA" --piloto-imagine
```

O instalador compara as bases, exige Dev e trava simultânea, testa o serviço como usuário da aplicação e guarda cópias privadas antes da troca. A sonda das pontes não recebe códigos nem cria oportunidades. Apenas a Conta Dev é reiniciada. Há restauração em falha e modo back para a base reconhecida. Dados do Social e do CRM permanecem preservados. Não há rota nova no Nginx, alteração de credenciais ou migração do banco.

## Testes

A suíte depende das bases privadas já existentes em laboratório descartável. Os testes deste diretório complementam os ensaios de integração do Social 2.0. Monte o candidato com build21.parts e patch.assemble2, gravando em qa/pilot.py e qa/bridge.php do laboratório. Injete apenas os valores fictícios do piloto e gere as duas páginas pelo render2. Execute test_review.py, test_install.py e test_sharing.cjs nesse ambiente. Carregue test_replies.php depois da criação das tabelas fictícias de test_db.php. Use SHA-256 dos números de teste na lista permitida e confirme o vínculo antes de rodar o funil. As consultas precisam do PostgreSQL temporário de run_db.sh. Nunca execute as massas de teste na VPS.

Os ensaios locais cobrem cliente, editor e titular, integridade de arquivos, situação da rede, origem por conversa, duplicação, perda da resposta após a inserção, supressão, edição, conflito, prazo, decisão e restauração. Não atestam o recebimento de uma mensagem real.
