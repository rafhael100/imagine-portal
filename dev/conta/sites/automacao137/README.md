# Imagine Sites no Portal Dev

Esta proposta atende novas contratações de Site completo, One Page e Landing Page. Cada contrato aceito e pago abre um projeto separado na mesma transação da implantação. O vínculo de Site completo usa o código `site`. A reserva anterior deixa de oferecer contratos já vinculados. Projetos antigos permanecem no fluxo anterior.

No Portal, abra Meus aplicativos e escolha Abrir serviço. O cliente informa os dados públicos do negócio e os contatos de atendimento e privacidade. A geração monta a navegação, a estrutura de uma ou três páginas e os textos de contato, confere os links e a privacidade e salva uma prévia versionada. O cliente pode ajustar os dados e aprovar a versão atual. Não há ação da equipe para iniciar, revisar ou disponibilizar a entrega privada. O serviço mantém o registro da aprovação e verifica o conteúdo em cada abertura. A transação é desfeita em caso de erro.

A prévia autenticada usa apenas recursos locais. Não há integração de marketing, medição, envio de mensagens, publicação externa ou alteração de domínio. O endereço de contato abre o aplicativo de e-mail do visitante. Não há serviço de formulário. A entrega de homologação não deve ser confundida com publicação comercial. Antes de disponibilizar uma versão pública, conferir as informações da empresa, as integrações e os requisitos aplicáveis à publicação.

## Montagem e teste

- `patch.integrate` recebe os bytes da versão compatível do Portal e os textos de `site.py` e `portal.js`. Compila o resultado em memória e recusa pontos de integração ambíguos. Não instala arquivos.
- `verify.exercise(g)` é exclusivo de um processo descartável com o módulo candidato carregado no dicionário g. Usa SQLite em memória, duas empresas fictícias e um gateway simulado. Bloqueia persistência e chamadas de saída durante o exercício. Verifica seis entregas, ajustes, isolamento, falha injetada, repetição dos eventos, retirada do pagamento e alteração de conteúdo.
- `editorial.serie` é um ensaio facultativo e separado, sujeito a autorização e orçamento. Recebe uma função de geração com limite por chamada e usa somente cenários fictícios fixos. Solicita uma redação e uma auditoria por formato. Os textos curtos aprovados podem ser incorporados como valores padrão. O caminho de compra e geração não envia o briefing do cliente a um modelo e não consome créditos.

Esta proposta é um rascunho de desenvolvimento. Não inclui configurações, dados operacionais, instalador de infraestrutura nem credenciais.
