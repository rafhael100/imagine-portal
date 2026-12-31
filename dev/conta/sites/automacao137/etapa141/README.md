# Imagine Sites • publicação sem sessão de navegador

O piloto utiliza apenas um endereço de teste da Cloudflare. A autenticação do painel administrativo não participa da execução da fila. Não há modificação da zona DNS, do domínio principal, de servidores de nomes ou de registros de e-mail.

## Prévia temporária

O operador da homologação autoriza uma execução única em processo separado, sem privilégios administrativos, fora dos serviços ativos. Use a versão Dev 139 carregada no dicionário de teste, o módulo de fila da etapa 139, o exercício de compra e o Worker da etapa 140. O código de teste cria apenas um projeto de publicação, o Ateliê Ipê. As demais compras do exercício ficam em memória.

O adaptador em [preview.py](preview.py) espera o executável oficial Wrangler 4.102 ou superior da série 4, instalado em local confiável, com Node disponível no caminho do sistema. A programação do ensaio não liga um agendador no servidor. O parâmetro de autorização é exclusivo do executor, sem acesso pela página do cliente. A implantação externa depende da aceitação dos termos do provedor e da disponibilidade do ambiente de testes.

1. O processo prepara um diretório descartável, sem credenciais da conta permanente. Gera um par de chaves exclusivo do teste. Somente a chave pública chega ao Worker.
2. O Wrangler cria a prévia temporária e o armazenamento de teste. O endereço de posse e o token temporário não são exibidos. O teste deixa a conta temporária expirar. O diretório do Wrangler é removido ao terminar o provisionamento.
3. O Portal exige o nome exato da prévia, HTTPS e a identidade de publicação prevista. Verifica que as três páginas estão indisponíveis antes do aceite.
4. O cliente fictício aprova uma versão específica. A fila verifica o contrato e o pagamento, assina a versão e só registra sucesso depois de comparar as três páginas recebidas por HTTPS. O prazo local é de uma hora a partir da aprovação e a conta temporária pode expirar antes. A configuração anterior da etapa 140 conserva o limite de um dia.
5. Em caso de falha, não repetir a criação de contas automaticamente. Identificar a etapa e verificar a disponibilidade do serviço.

A prévia temporária não transfere acesso à conta da empresa e não pode ser usada em produção. O ensaio local não confirma criação de conta, distribuição da Cloudflare ou validade de certificado público.

## Integração permanente

O administrador entra uma vez no painel da própria empresa para configurar os recursos e conceder as permissões iniciais. Usar um token de conta por finalidade, com o menor escopo possível, período de validade e restrição de origem quando houver IP de saída estável. Não compartilhar o token por chat, Git, URL, arquivo de exemplo ou formulário público.

O adaptador [account.py](account.py) verifica o token de conta e consulta os metadados de um Worker específico. Recebe o segredo do cofre no servidor e só retorna estado e vencimento. Não grava credenciais, não escreve DNS e não faz alterações na Cloudflare. Um resultado de leitura bem-sucedida não comprova permissão de implantação. O cadastro administrativo no cofre e a verificação com a conta real continuam pendentes.

Para entregas recorrentes, separar a permissão de atualizar infraestrutura da autorização do cliente para publicar o conteúdo. A fila deve continuar usando autenticação própria entre os serviços. Para domínios externos, o cliente mantém o controle do DNS e faz o apontamento inicial. A integração só pode declarar a publicação pronta ao validar a titularidade, o destino, o certificado, o estado do hostname e as páginas publicadas. Operações de DNS exigem autorização própria quando houver necessidade de escrita. O piloto não as executa.

## Verificação independente

- Execute `python -B verify_bootstrap.py` para validar configuração e tratamento de erros sem rede. A resposta do Wrangler e a API de conta são simuladas.
- Em um processo de QA descartável, execute `exercise141(g, flow, verify)` de [local_preview.py](local_preview.py). O servidor HTTPS local usa certificado temporário confiado apenas pelo cliente de teste, armazenamento em memória e saída de rede limitada à interface de loopback.
- A prova externa exige uma URL real recebida do provedor. Nenhum resultado de teste local é reutilizado como evidência dessa prova.

Referências oficiais da Cloudflare para [prévias temporárias](https://developers.cloudflare.com/workers/platform/claim-deployments/), [credenciais de conta](https://developers.cloudflare.com/fundamentals/api/get-started/account-owned-tokens/) e [domínios de clientes](https://developers.cloudflare.com/cloudflare-for-platforms/cloudflare-for-saas/domain-support/hostname-validation/).
