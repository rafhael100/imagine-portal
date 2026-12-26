# Imagine Admin · Entrada em duas etapas no Dev

A tela comum de administração usa o mesmo fluxo para o titular e para a equipe já cadastrada. Os projetos continuam usando o login integrado. Esta mudança não se aplica ao login do cliente, à vinculação inicial do titular, à ativação de convites, à recuperação ou ao acesso técnico separado dos Agentes.

1. A pessoa informa o e-mail e a senha. A Conta valida a credencial e o estado da conta antes de apresentar outro formulário. Uma senha recusada mantém a primeira tela.
2. O código do aplicativo autenticador aparece em um formulário próprio. O titular usa o mesmo autenticador da administração do WhatsApp. Somente a aprovação do segundo fator permite criar a sessão e voltar ao projeto solicitado.

A confirmação intermediária fica em memória por até três minutos. Exige o cookie temporário protegido, a mesma origem, endereço, navegador e versão da conta. A prova é de uso único. Cancelar, errar o código ou deixar o prazo vencer exige repetir a primeira etapa. O navegador não salva a senha entre os formulários. A tela preserva as opções de chave de acesso, convite e recuperação e o indicador de atividade do Faísca.

## Componentes

- `fatores.py` usa o controle de tentativas e os métodos de sessão da Conta. A senha de equipe é conferida pelo verificador existente. O segundo fator continua usando o autenticador cadastrado.
- `identidade.php` separa as duas verificações do titular no adaptador privado da Conta. Preserva o vínculo da Direção, o limite de tentativas, a versão da identidade, o controle de reutilização do código e o registro de login. Não expõe uma rota pública adicional nem cria contas.
- `etapas.js` e `etapas.css` organizam as duas telas dentro da interface aprovada. `montar.py` verifica os pontos de inserção e mantém a alteração restrita ao Dev. O conteúdo dos módulos dos projetos é preservado.

## Validação e instalação

A suíte `python3 -B -m unittest -v` usa `ADMIN_DEV_REFERENCE` para a referência privada da Conta em ambiente de teste. O ensaio cobre credenciais descartáveis, ausência de sessão parcial, confirmação do titular e da equipe, origem, vínculo, suspensão, cancelamento, expiração, tentativas e reversão. Nunca use o banco ativo para rodar os testes.

O preparador deve ser conferido contra o SHA-256 da revisão publicada e executado sem privilégios, em diretório privado de testes com Node, Playwright Core, Chromium e fontes locais. Use `python3 -IB preparar.py COMMIT`. A opção adicional `live` confere a interface já instalada. O Chromium usa a página real com operações de login interceptadas e perfis sintéticos em 1440, 1024, 768, 390 e 320 px. O teste PHP usa classes fictícias e não inicializa a aplicação.

Para a implantação autorizada no Dev, confira o instalador em pasta de operação privativa e copie apenas os componentes verificados do manifesto. A base esperada inclui o Imagine Admin integrado e a versão 3 de Profissionais do Imagine Agentes. Use `python3 -IB instalar.py` com cada ação.

- `plan` confere os arquivos, a base instalada, a origem do adaptador e a compatibilidade com a Conta. A simulação não requer credenciais reais.
- `apply` exige as mesmas verificações, guarda o código anterior da Conta e o adaptador em cópias separadas, aplica a atualização e reinicia somente a Conta Dev. Sessões podem expirar.
- `verify` confere os dois arquivos, as cópias e as páginas públicas. O teste autenticado pelo titular é separado.
- `back` restaura ambos os arquivos da base verificada enquanto não houver uma revisão posterior. Se a troca ou o retorno do serviço falhar, o instalador tenta desfazer as alterações sem sobrescrever mudanças concorrentes.

Não há mudança de senha, cadastro de autenticador, permissão, política comercial, configuração do Nginx ou migração de banco. Nenhum teste exige abrir conversas, disparar mensagens ou atuar em produção.
