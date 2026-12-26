# Imagine Social 2.4 · Redes sociais

Extensão da área do cliente e da administração no Imagine Portal Dev. Base de instalação do Social 2.3 no ramo `dev/social-21-painel-aprovacoes`, revisão `82b5598ad47ada6d71d8e8ccbdd40b31178123b9`. A extensão reaproveita o aplicativo, a API, as sessões e a base do Social. O endereço do cliente é [Redes sociais](https://portal-dev.imaginecomunica.com.br/social/#nets).

## O que o cliente encontra

- O Faísca indica a ação seguinte. A tela diferencia a validade do acesso, o horário da última leitura e o estado de cada canal. Os horários seguem Brasília.
- Em Facebook e Instagram, a seleção atual aparece primeiro. Os identificadores ajudam a distinguir páginas com nomes iguais. O Instagram profissional acompanha a página escolhida.
- **Ver resultados** separa confirmações, agendamentos e pendências do mês para a página e a rede selecionadas. Somente links de registros confirmados e aceitos pelo validador existente ficam disponíveis. **Abrir relatório mensal** seleciona a rede no filtro de entregas da marca.
- O cliente indica uma página de organização do LinkedIn ou uma unidade do Perfil da Empresa no Google e acompanha o pedido dentro do Social. A equipe com permissão para aprovar pode registrar a análise e pedir uma correção. O cliente pode corrigir ou retirar o pedido.
- Os pedidos não enviam mensagens, não alteram o contrato nem criam uma cobrança. Nenhuma publicação é habilitada por esta versão.

## Homologação dos novos canais

Sem configuração privada válida, a interface permite solicitar análise e não inicia OAuth. A seleção de um recurso só é habilitada depois de autorizar o aplicativo e conferir as permissões no provedor. Os testes usam respostas fictícias. Para cada canal ainda são necessárias a confirmação comercial do plano, a liberação do provedor, a validação dos retornos e dos registros de acesso sem códigos em logs, a configuração aprovada por marca e a homologação com ativos autorizados.

O arquivo privado fica fora do repositório. O contrato de configuração está em `config24` e a URL exata de retorno em `callback24`. A versão da API do LinkedIn deve ser suportada pelo aplicativo. A lista de destinos contém o identificador da organização ou o par conta/unidade do Google. A lista limita quais destinos podem ser escolhidos no projeto. O cliente confirma um destino por provedor. Se o acesso expirar, será preciso autorizar novamente. A desconexão é local. A revogação no provedor é independente.

O fluxo de homologação verifica páginas e unidades. O código não possui operação de publicação para os novos canais. O vínculo não constitui aceite de conteúdo. Publicação, verificação de entrega e métricas reais para LinkedIn e Google precisam de outra etapa.

## Validação local

No repositório, executar na pasta `dev/social24` com as versões 2.1, 2.2 e 2.3 intactas nas pastas vizinhas. A validação visual usa os arquivos `client.html` e `admin.html` montados com o Social do laboratório na pasta informada, Chromium em `CHROMIUM` e Playwright. Todas as chamadas do navegador são interceptadas.

```sh
sha256sum -c SHA256SUMS
python3 test_service.py
python3 test_install.py
node test_ui.cjs "$DIRETORIO_HTML_QA"
```

O instalador depende da base privada do Dev. Os modos `plan`, `apply`, `verify` e `back` verificam a versão instalada. A aplicação exige autorização para o Dev, backup e conferência de integridade. Se a versão divergir, a instalação é interrompida. O ensaio local de instalação usa arquivos temporários e simula o reinício e a reversão.
