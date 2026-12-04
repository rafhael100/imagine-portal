# Performance AI — planos e aprovação por canal

## Entrega

A jornada de homologação passa a apresentar planos independentes de Google Ads e Meta Ads no mesmo pedido. Cada plano utiliza a revisão e o briefing aprovados daquele comprador, o orçamento persistido daquele canal e a decisão já gravada pelo motor. A aprovação de um plano não aprova o outro canal.

O motor continua independente do Portal. `F423ChannelDiagnosticPlan` gera um contrato imutável de diagnóstico por canal. O Portal recebe esse contrato pela rota S2S existente, revalida compra, revisão, briefing, decisão e orçamento dentro de uma transação, e guarda o plano com seu identificador de integridade. A tela permite aprovar cada versão separadamente e recuperar seu estado depois.

## Referências de implementação

- Base Performance: `33f3e86cdf5d7378ed17f9877addc407fe41db17` (PR #458).
- Motor desta entrega: `b34ed8f1b44fcc57ffa1021b2cfbe8ba2c1bddb3`.
- Base Portal: `020b8383a64d2eece260edfd528e6d967e87642a` (PR #1067, jornada de compra).
- Branch nos dois repositórios: `feat/performance-channel-workflow-20261203`.
- O ramo de mandatos da PR #1086 é uma frente distinta e não foi usado para substituir a jornada de compra.

## Rotas

| Operação | Rota de homologação |
|---|---|
| Ver planos do comprador | `GET /_preview/portal/shop/orders/{id}/channel-plans` |
| Aprovar um plano | `POST /_preview/portal/shop/orders/{id}/channel-plans/{provider}/approve` |
| Gravar contrato do motor | `POST /_preview/portal/lab-s2s/orders/{id}/channel-plans` |

As rotas seguem os controles do laboratório F423. A primeira camada usa a sessão do comprador; a gravação entre serviços usa a assinatura temporária do laboratório. Todos os dados usados nesta entrega são sintéticos.

## Persistência e interface

As tabelas `f423_channel_plans` e `f423_channel_plan_approvals` usam FORCE RLS e permissões de leitura/inserção. Chaves estrangeiras compostas vinculam empresa, pedido, revisão, briefing, canal, decisão, orçamento e comprador. Reenvios idênticos não duplicam registros; alterações de revisão ou contrato são recusadas.

O snapshot acrescenta `channel_plans`, `approved_channel_plans_count` e `channel_plans_approved`. A jornada Google-only anterior mantém seus campos próprios. A página apresenta o estado de cada canal, orçamento, proposta, amostra demonstrativa e confirmação específica. Hashes permanecem nos campos internos do formulário, fora do texto visível.

## Verificação

- PHP 8.3.29 compilado de fonte oficial no ambiente local: 53 verificações do gerador aprovadas.
- Sintaxe PHP dos 8 arquivos novos/alterados do Portal: aprovada.
- SQL novo: 20 instruções aceitas pelo parser PostgreSQL; isso não é execução de DDL nem prova de RLS em banco.
- Python de teste e YAML de workflow/Compose: análise sintática aprovada.
- A view foi compilada com o Laravel `13.40.0` exato do `composer.lock` e renderizada em quatro estados sintéticos: ambos pendentes, aprovação parcial, ambos aprovados e nenhum canal. O HTML confirmou contagem e formulários independentes, com hashes fora do texto visível.
- Revisão independente: integração, vínculo por canal e consistência dos contratos revisados; corrigidos provisionamento do schema no workflow e rótulo do botão Meta no teste.
- `test_f423_channel_plans.py` cobre HTTP, PostgreSQL18, aprovações independentes, isolamento, reenvio e reinício em Chromium. Seus resultados e capturas são associados à revisão exata na [PR #1119](https://github.com/rafhael100/imagine-portal/pull/1119).
- A [primeira integração remota](https://github.com/rafhael100/imagine-portal/actions/runs/47250562723) confirmou schema, jornada anterior e dois planos persistidos sem duplicação. Parou antes das aprovações por uma comparação do teste com texto transformado em maiúsculas pelo CSS. A asserção foi corrigida para conferir os dois rótulos pelo conteúdo do DOM, preservando a interface.
- A inspeção HTML local usa a versão inicial Laravel 13.40.0; a compilação Blade e o navegador na versão atualizada são verificados pelo CI da PR.

## Correção de dependências identificada no CI

A [auditoria inicial](https://github.com/rafhael100/imagine-portal/actions/runs/47250562915) encontrou 21 avisos em quatro pacotes do lock herdado, interrompendo a matriz Laravel antes dos testes. O Composer 2.11.3, igual ao usado no CI, atualiza apenas os cinco pacotes abaixo; `http-foundation` é exigido pela correção de `http-kernel`.

| Pacote | Versão anterior | Versão corrigida |
|---|---|---|
| `laravel/framework` | 13.40.0 | 13.44.1 |
| `symfony/http-foundation` | 7.4.23 | 7.4.24 |
| `symfony/http-kernel` | 7.4.23 | 7.4.24 |
| `symfony/mailer` | 7.4.22 | 7.4.24 |
| `symfony/routing` | 7.4.23 | 7.4.24 |

A correção conserva as restrições do `composer.json` e a auditoria obrigatória. A atualização focal informou zero avisos, confirmados pela matriz remota em PHP 8.3 e 8.4.

Essa matriz expôs também uma incompatibilidade das fixtures de apresentação com o novo teardown do Laravel: mocks sem `getConnections()` configurado retornavam `null`, interrompiam a limpeza e deixavam caches de componentes entre testes. O helper `Tests\TestCase::forbidDatabaseConnections()` usa um mock parcial apenas de `connection()`, preservando `connection()->never()` e o getter real de conexões. Isso mantém a lista vazia mesmo depois de o PHPUnit limpar os handlers dos mocks antes do teardown. A sequência `__phpunit_verify(true)` seguida de `getConnections()` foi reproduzida localmente com Laravel 13.44.1 e PHPUnit 12.5.43: o mock completo perde o retorno configurado; o parcial conserva a lista vazia e a chamada de conexão continua proibida. As 14 classes de apresentação compartilham essa configuração, sem alterar asserções ou bootstrap de produção. A causa e o diff foram revisados independentemente e os 15 arquivos passaram no lint; o resultado da suíte corrigida está nos checks da PR.

## Estado de publicação

O usuário autorizou explicitamente a publicação nos dois repositórios públicos, a abertura de PRs em rascunho e a execução do CI. O motor está publicado na [PR #459](https://github.com/rafhael100/imagine-performance-ai/pull/459), com a mesma árvore Git validada localmente. A publicação pela conexão GitHub alterou os metadados do commit; o workflow do Portal fixa a SHA publicada acima.

A [PR #1119 do Portal](https://github.com/rafhael100/imagine-portal/pull/1119) usa a base #1067 e executa a integração completa em ambiente descartável. As descrições e os checks das PRs registram os resultados por revisão. Esta etapa não inclui merge, instalação na VPS, ativação de anúncios ou cobranças.
