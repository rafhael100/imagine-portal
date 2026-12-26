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

## Painéis de Sites, SEO, Universidade e Performance

O erro 403 após o login tinha duas causas no servidor. Uma rotina do Social substituía a função de abertura dos dados dos painéis. Depois dessa etapa, a página tentava obter o endereço do Comercial no conjunto de origens de autenticação.

O histórico abaixo conserva os instaladores exatos das duas etapas de homologação. Cada etapa confere a versão da qual depende e guarda uma cópia independente. O código comercial, a lista de origens de autenticação e a assinatura de quatro parâmetros do Social permanecem inalterados.

| Ordem | Instalador | Resultado |
|---|---|---|
| 1 | `install.py` | Recuperação da entrada dos produtos e validação por HTTPS. |
| 2 | `painel.py` | Separa a rotina de abertura dos painéis em `openPanel24()` e mantém a rotina do Social em `store24`. |
| 3 | `links.py` | Obtém o endereço do Comercial em `ORIGINS56` para o link “Conheça o Social”. Renderiza os quatro painéis com dados fictícios no ensaio. |

Para essa sequência foi usado o escopo `products`. Com uma versão já instalada, verifique somente a etapa ativa. Os instaladores anteriores rejeitam as alterações posteriores. Para o estado final, use `python3 -IB links.py verify products` no ambiente Dev autorizado. O comando de verificação confere o código e as entradas HTTPS. Para validar o acesso autenticado, use o navegador com o titular de teste e confira o título de cada painel e os links para a Central Financeira e o Social.

Uma reversão requer a etapa ativa e a ação `back`. Se for preciso desfazer mais de uma etapa, siga a ordem inversa e confirme o estado a cada troca. Não force o retorno sobre uma revisão diferente. A reversão pode reintroduzir as falhas de acesso.

### Testes sem acesso à VPS

Na pasta deste documento, execute `python3 -B -m unittest -v test_deploy reproduzir test_paineis`. Os testes usam dados fictícios e simulam a troca de versão sem acessar serviços externos. O arquivo `SHA256SUMS` permite conferir os instaladores com `sha256sum -c SHA256SUMS`.
