# Imagine Conta Dev · Retomar a verificação

Na entrada de Agentes, abrir novamente a URL do login depois de usar a chave de início levava ao texto de acesso indisponível. A correção usa o mesmo componente de recuperação da Conta já utilizado pelo Portal e pelo CRM. O botão **Iniciar nova verificação** solicita uma chave nova ao produto de origem. Se o usuário já usou um código, a tela orienta aguardar o próximo.

A recuperação por GET e a reapresentação de uma chave consumida ou expirada não criam sessão. O formulário do segundo fator diferencia código recusado e verificação expirada com uma consulta de estado. A resposta não envia o código novamente. O tratamento visual também cobre a recarga com origem ausente ou nula, mantendo a resposta 403 sem cookie em caso de recusa. Só se aplica ao host e caminho exatos do início da entrada. A confirmação, o segundo fator e as permissões permanecem com as regras existentes.

## Validação local

- `python3 -B test_deploy.py` testa escopo explícito, alteração concorrente, instalação simulada, reversão em três pontos de falha e verificações HTTPS com respostas fictícias.
- `python3 -B qa.py` requer o laboratório privado de homologação com `base_dev` no caminho de módulos, Playwright e a variável `CHROMIUM`. Utiliza empresas e endereços fictícios. Reproduz o problema antes da mudança. Exercita entrada, expiração, reutilização da chave, origem, bloqueio fora de Dev e recusa HTTP nos dois escopos. No navegador, simula as respostas do segundo fator e verifica a navegação por teclado a 320, 390, 768 e 1440 px.

## Operação

Instalação manual somente mediante autorização no Dev. Conferir o commit e o SHA-256 do instalador em diretório privado do administrador. O procedimento exige a versão anterior da entrada, o laboratório de Agentes e as primitivas locais verificadas da Conta.

Usar `python3 -IB install.py AÇÃO ESCOPO`. O escopo `agents` acrescenta Agentes à recuperação de Portal e CRM. O escopo `products` acrescenta também Sites, SEO, Universidade e Performance. A seleção é explícita e deve ser a mesma nas quatro ações.

1. `plan` confere o ambiente e ensaia o candidato como usuário do serviço.
2. `apply` preserva a base em cópia privativa, confere o conteúdo e troca somente o código da Conta Dev. O reinício pode encerrar sessões. Em falha de saúde ou da verificação HTTPS após a troca, tenta restaurar a base e validar a recuperação.
3. `verify` confirma o código instalado e exercita inícios fictícios sem login de usuário.
4. `back` recompõe o código anterior se não houve outra instalação. Recusar a reversão se a versão ativa divergir da base e do candidato. Não há alteração de banco, credenciais ou configuração de rede.
