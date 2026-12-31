# Teste de agentes e publicação no Dev

A simulação usa um terceiro comprador temporário após as verificações de regressão. O pagamento simulado precisa estar conciliado e o contrato de cada item precisa estar ativo. Um redator trabalha em três fichas fictícias fechadas. Um auditor avalia o texto. Um pedido de ajuste permite uma nova versão até o limite de três rodadas.

O controle de uso é cumulativo e separado dos outros produtos. A chamada reserva o máximo antes de sair. A resposta com uso confirmado liquida o valor. Resultado incerto conserva a reserva e impede repetição. A mesma combinação de ficha, rodada e função usa o resultado anterior. O conector não aceita campos livres de clientes.

O processo isolado simula a aprovação do comprador fictício e usa o registro de entrega privada da versão anterior. A saída só é exportada se os campos corresponderem à ficha fechada e a versão aprovada for íntegra. O site público de teste se limita a uma cópia desses dados, com endereço aleatório, vencimento em sete dias, sem cookies de sessão ou integrações. A publicação é conferida por HTTPS em cada página. Um endereço desconhecido ou vencido deve falhar. O relógio do servidor determina o vencimento. Retirar o catálogo remove os endereços imediatamente.

A instalação no Dev pode aplicar as sugestões genéricas de botão e convite auditadas ao fluxo privado. O titular continua responsável pela aprovação. Nenhuma decisão de cliente real é simulada e a consulta pública não acessa o banco de clientes.

## Verificações

Em um processo descartável de desenvolvimento, use `checks138(agents138)` para testar custo, repetição, auditoria e interrupção. O ensaio integrado usa `prepare_lab138` com o exercício da versão anterior e o conector interno de testes. O observador exige correspondência do HTML depois de normalizar somente o nonce de estilo. O repositório não inclui a infraestrutura privada.
