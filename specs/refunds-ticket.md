# Issue #112 · Reembolso parcial, seguro contra clique duplo

**De:** Alex Rivera, Product Manager · **Para:** o time de Dev & QA da NovaPay
A NovaPay é uma empresa fictícia criada para o AI Agents Bootcamp da The Cloud Bootcamp.

> Alex: "A Bean & Bloom quer reembolsar parte de um pagamento, não o pedido inteiro."
> Mei Chen: "E um clique duplo nunca pode reembolsar duas vezes."

## Hoje
- A página de reembolsos (`/refunds`) tem um botão por pagamento: "Refund", o valor inteiro.
- A API, `POST /api/refunds` com `{"payment_id": "pay_..."}`, sempre reembolsa o pagamento **inteiro**. Aí o
  pagamento aparece como `refunded`, o `refunded_cents` dele fica igual ao `amount_cents`, o ledger ganha uma linha
  negativa e sai um evento `RefundIssued`.
- Um segundo reembolso do mesmo pagamento é recusado: `409 already_refunded`.
- Não tem como devolver só uma parte do dinheiro.

## O que a gente quer
1. **Reembolsar qualquer valor até o que sobrou.** O que sobrou = `amount_cents - refunded_cents`.
2. **Nunca mais do que foi pago.** Um valor maior do que o que sobrou é recusado, e nada muda.
3. **O mesmo pedido mandado duas vezes é um reembolso só.** Cada pedido de reembolso leva um request id (uma
   idempotency key), por exemplo `{"payment_id": "pay_...", "amount_cents": 300, "request_id": "..."}`. Se esse id
   já foi usado, a API responde com o reembolso que ela já fez e não faz um novo.
4. **A página de reembolsos pergunta o valor.** Ela começa com o que sobrou, e a pessoa pode digitar menos. Um
   reembolso = um request id: um clique duplo manda o mesmo id duas vezes, nunca dois ids diferentes.
5. **Dinheiro em centavos inteiros.** O `amount_cents` é um número inteiro: $3.00 é `300`. "3.00", 0 e valores
   negativos são recusados. A página transforma o que foi digitado em centavos sem usar float.
6. **Sem valor = reembolsa o que sobrou**, assim o reembolso inteiro de hoje continua funcionando. Quando não sobra
   nada, o pagamento aparece como `refunded`, igual hoje.

## Exemplo
Um pagamento de **$10.59** (1059 centavos). Reembolso de **$3.00** (300). Sobra: **$7.59** (759). O dashboard mostra
$3.00 em reembolsos, e o payout daquela noite fica $3.00 menor.

## Feito quando
- [ ] Os testes são escritos primeiro e falham antes da mudança.
- [ ] Reembolsar 300 de 1059: um reembolso de 300, `refunded_cents` 300, sobram 759.
- [ ] Reembolsar 800 quando sobram 759: recusado, nada muda.
- [ ] O mesmo `request_id` mandado duas vezes: um reembolso só no `GET /api/refunds`, `refunded_cents` 300, não 600.
- [ ] 0, um valor negativo ou "3.00": recusado.
- [ ] Reembolsar 300, depois 759: o pagamento aparece como `refunded`; mais um reembolso recebe `409`.
- [ ] Verde na cópia local (memória) e no DynamoDB.
- [ ] Na página: reembolsar $3.00 com um clique duplo e ver exatamente um reembolso.
- [ ] Um code review conferiu a regra do dinheiro: centavos inteiros em todo lugar, nunca float.

## Done when (our checks)
- [x] Pagamento de 1059, reembolso de 300: `GET /api/refunds` mostra um único reembolso de 300, o pagamento fica com `refunded_cents` 300 e sobram 759.
- [x] Com 759 sobrando, um reembolso de 760 é recusado e `refunded_cents` continua 300.
- [x] O mesmo `request_id` com 300 mandado duas vezes: um reembolso só, `refunded_cents` 300, não 600.
- [x] `amount_cents` igual a 0, -300 ou "3.00" é recusado e `refunded_cents` continua 0.
- [x] Reembolso de 300 e depois de 759: o pagamento fica `refunded` com `refunded_cents` 1059, e mais um reembolso recebe `409`.
- [x] Na página `/refunds`, o valor começa em $10.59; um clique duplo em $3.00 cria exatamente um reembolso de 300, e a página mostra $7.59 sobrando.
