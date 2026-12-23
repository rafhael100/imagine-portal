# Imagine Social e Operador de Voz — referências de integração

**Data:** 23/12/2026.  
**Versão documental:** 1.0.  
**Finalidade:** permitir ao Work localizar as decisões dos produtos e integrar Conta, Portal e Central Financeira aos fluxos autorizados.

## Documentos de referência

| Documento | Local |
|---|---|
| Definição comercial do Social | [Planos e operação](https://github.com/rafhael100/imagine-comercial/blob/main/docs/social/Imagine-Social-Definicao-Comercial-v1.0.md) |
| Catálogo do Social | [Valores e regras em JSON](https://github.com/rafhael100/imagine-comercial/blob/main/docs/social/Imagine-Social-Catalogo-v1.0.json) |
| Atendimento por voz | [Especificação do Operador de Voz](https://github.com/rafhael100/imagine-ai-agents/blob/main/docs/operador-de-voz/Imagine-Operador-de-Voz-Especificacao-Work-v1.0.md) |
| Continuidade pelo Work | [Guia mestre consolidado](https://github.com/rafhael100/imagine-comercial/blob/main/docs/work/Imagine-Work-Guia-Mestre-v1.0.md) |

Os documentos completos ficam nos repositórios Comercial e AI Agents. Este índice evita uma nova cópia das definições. A localização dos arquivos não redefine a autoridade operacional dos serviços existentes.

## Responsabilidades do Portal e serviços relacionados

- Vincular usuário, empresa, contrato e produto por identidade e permissões verificadas no backend.
- Preservar a versão comercial aceita e as condições de contratos vigentes.
- Apresentar briefing, materiais, calendário, aprovações e solicitações pelo sistema, com apoio do Faísca e sem reuniões humanas obrigatórias.
- Registrar a aprovação da versão exata do conteúdo e do escopo de publicação. Alterações posteriores seguem a autorização correspondente.
- Permitir que ferramentas de voz consultem somente projetos e dados autorizados e registrem solicitações com resultado verificável.
- Exigir confirmação no ambiente autenticado quando a ação assim requerer; a voz ou o número do chamador, isoladamente, não autentica uma operação sensível.
- Distinguir pedido registrado, execução pendente e ação concluída. Uma tarefa não confirma por si só pagamento ou publicação.
- Integrar contratos, planos, franquias e consumo com a Central Financeira, preservando segregação por empresa e prevenção de cobranças duplicadas.

## Regras comerciais a preservar

O Social tem mensalidades de **R$ 890 / R$ 1.490 / R$ 2.290** e implantação de **R$ 490 por marca**, com os detalhes e limites definidos no catálogo correspondente. A implantação e a primeira mensalidade antecedem a produção; a referência de planejamento de 90 dias não cria carência nem fidelidade. Condições antigas do Onepage não devem ser aplicadas automaticamente ao Social.

Os preços e franquias da voz permanecem pendentes. O sistema deve manter esse estado explícito, sem convertê-lo em zero, gratuidade ou autorização automática de contratação.

## Estado desta publicação

O usuário autorizou registrar a documentação no GitHub. Esta alteração acrescenta referências e requisitos de integração; não modifica o código do Portal, o catálogo em produção, o banco, o gateway, o servidor ou as integrações externas. O Work deve verificar o estado atual de cada componente antes de executar a implementação autorizada em uma etapa própria.
