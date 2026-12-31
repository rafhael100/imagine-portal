# Publicação automática de um único exemplo de homologação

O projeto deste ensaio é uma papelaria fictícia. O pagamento, a identidade e a aprovação são de teste. O ensaio não altera o serviço de pedidos, a configuração de DNS ou a conta de clientes.

## Como verificar em ambiente isolado

Com o módulo Dev 139 já carregado em um dicionário Python chamado `g`, execute em um processo descartável. O teste instala restrições de acesso a arquivos, bancos e rede até o encerramento do processo. Requer Python com cryptography, OpenSSL e Node.js 24.

```python
from pathlib import Path
import sys
root = Path('dev/conta/sites/automacao137')
sys.path.insert(0,str(root/'etapa140'))
from local import exercise140
exercise140(g,(root/'etapa139/flow.py').read_text(),(root/'verify.py').read_text())
```

O servidor de laboratório escuta somente em 127.0.0.1 com certificado temporário validado. O teste executa o mesmo módulo JavaScript do Worker, com um armazenamento de demonstração em memória. O nome de teste nunca é consultado na internet.

## Publicação no endereço de testes da Cloudflare

O Worker requer associação KV própria `PILOT`, nome exato `PILOT_HOST` e chave **pública** Ed25519 `PUBLIC_KEY` em Base64. A chave privada de uso único fica no processo descartável de origem. Não cadastrar segredos de administração da Cloudflare no projeto. Usar apenas o endereço escolhido para o teste em workers.dev, sem domínio personalizado e sem rotas adicionais. Não reutilizar o armazenamento de outros serviços.

O transporte verifica a identidade configurada e exige resposta 404 das três páginas antes do aceite. O gerador recusa versão antiga, endereço diferente, conteúdo divergente e falta de autorização para publicar. A fila revalida o pagamento e o aceite e assina uma única versão. O destino rejeita assinaturas inválidas, outros endereços, conteúdo fora da demonstração e novas gravações depois da janela de quatro minutos. A repetição de um envio idêntico é idempotente.

A leitura pública consulta a versão assinada e confere o prazo em cada pedido. Todas as páginas usam noindex e no-store. A validade é de 24 horas a partir da aprovação e inclui expiração automática no armazenamento. O sistema aguarda a propagação e só registra o sucesso após comparar os bytes de cada página por HTTPS. O piloto exige uma execução externa para confirmar de fato o serviço de DNS, o certificado público, o armazenamento e a publicação na Cloudflare. O resultado local comprova apenas o fluxo de laboratório.
