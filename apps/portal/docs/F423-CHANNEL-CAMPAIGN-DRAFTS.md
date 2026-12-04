# F423 — rascunhos internos por canal após a aprovação do plano

## Resultado

O comprador pode abrir uma prévia do rascunho de Google Ads e de Meta Ads a partir da tela dos planos. Cada canal avança somente depois da aprovação de seu próprio plano. Aprovar Google permite preparar o rascunho Google enquanto Meta continua aguardando aprovação.

A prévia usa o conteúdo do briefing efetivamente aprovado: negócio, objetivo, público e materiais. Ela apresenta nome, grupo ou conjunto, título, texto e chamada para ação. Destino, rastreamento e configurações específicas do canal ficam identificados como pendências. O orçamento corresponde ao valor total contratado para aquele canal; nenhuma periodicidade é inventada.

Este incremento opera no ambiente descartável de CI, com compra e dados sintéticos. O rascunho é um modelo interno para revisão, não um objeto de API de publicidade. Sua criação não aprova o anúncio, publica uma campanha, conecta uma conta ou gera cobrança. Não há botão de publicação ou nova aprovação de rascunho nesta entrega.

## Fluxo implementado

1. O comprador aprova o briefing da revisão atual e o plano específico do canal.
2. O worker isolado faz uma leitura HTTP autenticada da mesma compra persistida.
3. O gerador `F423ChannelCampaignDraft` do Performance valida revisão, conteúdo, decisão, orçamento e aprovação daquele plano.
4. O worker envia o rascunho ao Portal por HTTP autenticado.
5. O Portal recompõe o conteúdo esperado a partir do briefing gravado e verifica todas as vinculações em uma única transação, com bloqueio do pedido.
6. O registro imutável é inserido e relido. Repetir a execução conserva o mesmo conteúdo e a mesma identidade.
7. A tela do comprador mostra o rascunho e suas pendências; outro comprador recebe 404.

Rotas exclusivas do preview de CI:

| Uso | Método e caminho |
| --- | --- |
| Prévia do comprador | `GET /_preview/portal/shop/orders/{id}/channel-drafts` |
| Persistência do worker | `POST /_preview/portal/lab-s2s/orders/{id}/channel-drafts` |

A rota do comprador usa a sessão existente. A rota do worker usa o protocolo HMAC efêmero já adotado no laboratório, sem sessão do navegador. O novo POST admite até 16.384 bytes; os limites dos endpoints anteriores permanecem os mesmos. O worker envia Unicode sem escape e não recebe credenciais SQL.

Invocação dentro da composição de CI:

```sh
docker compose -f compose.yaml -f compose.ci.yaml run --rm -T performance-lab \
  /lab/channel-draft-worker.php COMPANY ORDER google_ads
docker compose -f compose.yaml -f compose.ci.yaml run --rm -T performance-lab \
  /lab/channel-draft-worker.php COMPANY ORDER meta_ads
```

`COMPANY` e `ORDER` são os identificadores sintéticos da compra existente. Cada comando trata um único canal. O worker retorna código diferente de zero quando a aprovação está ausente, a revisão mudou ou a releitura diverge. O diagnóstico é fixo e não expõe o briefing ou a chave.

## Contrato e histórico

O snapshot acrescenta:

- `approved_briefing`: os quatro campos originais da revisão aprovada; `null` antes da aprovação.
- `channel_campaign_drafts`: mapa dos rascunhos atualmente válidos por canal.
- `channel_campaign_drafts_count`: quantidade desse mapa.
- `campaign_draft_created=true` na projeção do plano e `campaign_state=internal_draft_unpublished` no canal quando seu rascunho é relido com sucesso.

O campo global `campaign_drafts_created` conta canais distintos entre o mapa novo e o rascunho Google anterior. Os campos do fluxo Google anterior conservam sua própria semântica. A coluna imutável do plano continua `campaign_draft_created=false`; o avanço é uma projeção do registro separado de rascunho.

O payload `f423_channel_campaign_draft_ci_v1` contém 24 campos. Inclui comprador, pedido, revisão, briefing, canal, decisão, plano e seu aprovador, versões, orçamento, definição, identidades do conteúdo e cinco indicadores estritamente falsos: `published`, `ads_connected`, `operational_enabled`, `ads_write_enabled` e `billable`.

`plan_approved_by` identifica quem aprovou o plano. Não representa aprovação do novo rascunho. A definição tem 13 campos conhecidos; destino e referência de arquivo são `null`. Campos extras, valores com tipo diferente, conteúdo alterado ou orçamento divergente são rejeitados.

A identidade original do briefing continua usando `SHA256(json_encode(briefing, JSON_THROW_ON_ERROR))`, preservando a ordem retornada do armazenamento existente. A identidade da definição usa outra regra: ordenar recursivamente chaves de objetos, preservar listas e codificar JSON sem escape de Unicode ou barras, precedido de `f423-channel-definition-v1` e NUL. A identidade do rascunho vincula essa definição aos campos de origem pelo protocolo `f423-channel-draft-v1`.

O novo registro PostgreSQL `purchase_rehearsal.f423_channel_internal_drafts`:

- usa FORCE RLS e permite ao runtime somente SELECT e INSERT;
- possui chave estrangeira completa para comprador, pedido, revisão, canal, versão, briefing, plano e aprovador;
- reconstrói a definição esperada na política de inserção, além da validação independente no PHP;
- mantém o histórico, mas o store oculta registros sem compra válida, sob retenção de pagamento ou vinculados a revisão anterior;
- usa `FOR UPDATE` na persistência e `FOR SHARE` na leitura, sem transações aninhadas.

A criação do schema é precedida pela verificação do Laravel efetivo e do PostgreSQL 18 descartável com login sem privilégios administrativos. O checkout do gerador no workflow é fixado em um commit revisado.

## Validação

O teste do motor cobre geração independente por canal, Unicode, limites dos quatro campos, vinculação do briefing e do plano, alteração de orçamento ou conteúdo, tipos estritos e repetição após o armazenamento JSONB. A matriz do motor executa o teste em PHP 8.3 e 8.4.

O teste de navegador existente `test_f423_channel_plans.py` acompanha a mesma compra do início ao fim: nenhum plano aprovado, aprovação somente Google, rascunho somente Google, aprovação Meta, dois rascunhos, repetição, reinício do PostgreSQL/aplicação e revisão obsoleta. Também envia candidatos assinados porém inválidos para confirmar rejeição por conteúdo, orçamento, canal e aprovação. O briefing sintético deste cenário inclui HTML literal para verificar o escape no Blade.

As capturas `channel-drafts-desktop.png`, `channel-drafts-mobile.png` e `channel-drafts-approved.png` acompanham as três capturas dos planos no artefato `imagine-performance-channel-plans-and-drafts`. A versão móvel usa largura de 375 pixels e verifica ausência de rolagem horizontal.

As evidências de execução e os links dos resultados de CI são registrados no PR deste incremento. O avanço funcional seguinte é a revisão e complementação dessas pendências antes de qualquer integração operacional com os provedores.
