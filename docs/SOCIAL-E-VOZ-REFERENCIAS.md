# Imagine Social e Operador de Voz — referências de integração

**Data:** 23/12/2026.  
**Versão documental:** 1.0.  
**Finalidade:** permitir ao Work localizar as decisões dos produtos e integrar Conta, Portal e Central Financeira aos fluxos autorizados.

## Documentos de referência

| Documento | Local |
|---|---|
| Definição comercial do Social | [Planos e operação](https://github.com/rafhael100/imagine-comercial/blob/main/docs/social/Imagine-Social-Definicao-Comercial-v1.0.md) |
| Integração LinkedIn e Google | [Especificação para implementação pelo Work](https://github.com/rafhael100/imagine-comercial/blob/main/docs/social/Imagine-Social-LinkedIn-Google-Implementacao-Work-v1.0.md) |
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

## Complemento de integração — LinkedIn e Google (23/12/2026)

A especificação acima é a referência completa para os novos canais. O Portal deve usar a Imagine Conta para identificar quem pode conectar a empresa, selecionar Páginas/unidades e aprovar publicações. A conexão do provedor, os destinos permitidos e os registros de aprovação ficam vinculados à empresa e à marca, com autorização conferida no backend.

O cliente acessa os botões **Conectar LinkedIn** e **Conectar Perfil da Empresa no Google**, autoriza no ambiente do provedor e escolhe os destinos no Imagine. A seleção interna limita o uso do sistema, mas não reduz por si só os escopos concedidos no OAuth. O Faísca orienta conexão, revisão e reconexão sem solicitar senhas ou tokens no chat.

Antes do aceite, o sistema mostra as versões por canal, com mídia, texto, links, destino e programação. A mesma ação pode aprovar versões exibidas em lote ou somente parte delas. Alterar o escopo aprovado exige novo aceite para a parte afetada. A agenda e a fila devem exibir resultados e evidências separados por destino, incluindo falhas, processamento e resultado ainda desconhecido.

O Work deve distinguir aprovação do aplicativo pela plataforma, consentimento OAuth e aprovação editorial. A rotina será online e conduzida por agentes de IA; liberar o aplicativo ou conectar a conta não autoriza qualquer publicação futura. Os critérios técnicos, dependências externas e casos de aceite ficam no documento canônico, evitando duplicação neste índice.

## Regras comerciais a preservar

O Social tem mensalidades de **R$ 890 / R$ 1.490 / R$ 2.290** e implantação de **R$ 490 por marca**, com os detalhes e limites definidos no catálogo correspondente. A implantação e a primeira mensalidade antecedem a produção; a referência de planejamento de 90 dias não cria carência nem fidelidade. Condições antigas do Onepage não devem ser aplicadas automaticamente ao Social.

A expansão para LinkedIn e Google é uma orientação técnica. Os preços e as entregas dos planos Social v1.0 permanecem preservados; inclusão dos canais, limites de Páginas/unidades e adicionais comerciais exigem definição própria antes da oferta.

Os preços e franquias da voz permanecem pendentes. O sistema deve manter esse estado explícito, sem convertê-lo em zero, gratuidade ou autorização automática de contratação.

## Estado desta publicação

O usuário autorizou registrar a documentação no GitHub. Esta alteração acrescenta referências e requisitos de integração; não modifica o código do Portal, o catálogo em produção, o banco, o gateway, o servidor ou as integrações externas. O Work deve verificar o estado atual de cada componente antes de executar a implementação autorizada em uma etapa própria.
