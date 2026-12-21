# Semana 2 · Módulo 2 — Reembolsos parciais, seguros contra clique duplo

> **NovaPay: Reembolsos Parciais com Testes Primeiro e Idempotência na AWS conduzidos com Agentes de IA**

[⬅ Semana 1](semana-01-bug-de-um-centavo.md) · [Voltar ao portfólio](../README.md)

**Papel:** Software Engineer (Dev & QA) · **Stack:** Python · AWS Lambda · API Gateway · DynamoDB · S3 · CloudFront ·
pytest · Claude Code (agentes e skills) · Git/GitHub

![Capa do estudo de caso](../docs/images/semana-02/cover.png)

![Arquitetura da solução](../docs/images/semana-02/architecture.png)

## O problema

Ticket **#112** (Alex Rivera, Product Manager): a Bean & Bloom Coffee queria devolver **parte** de um pagamento, mas a
API só sabia reembolsar o valor inteiro. E a regra da Mei Chen (Engineering Manager, Payments):

> "Um clique duplo nunca pode reembolsar duas vezes."

O ticket completo, com as checagens *Done when*, está em [`specs/refunds-ticket.md`](../specs/refunds-ticket.md).

## O que eu fiz (dirigindo um time de agentes de IA)

- **Ticket primeiro:** o `backend-developer` baixou o ticket para `specs/` e o `qa-engineer` acrescentou a seção
  *Done when (our checks)*, uma checagem por linha, com os valores exatos em centavos (1059, 300, 759, 760).
- **Novas regras no `CLAUDE.md`**, cada uma com o seu *Por quê*: ticket em `specs/` antes do código, e "todo reembolso
  leva um request id, e o mesmo request id nunca reembolsa duas vezes".
- **Testes primeiro (vermelhos):** o `qa-engineer` escreveu 4 testes em `app/tests/test_refunds.py` usando a skill
  `money-test`, incluindo dois testes de **corrida** (duas requisições ao mesmo tempo com `threading.Barrier` e um store
  lento). Resultado antes da correção: **4 failed, 8 passed**, cada falha pelo motivo certo.
- **Correção sem mexer nos testes:** o `backend-developer` implementou reembolso parcial com **idempotência** (request
  id) e **escrita condicional** no banco, sem transações e sem delete. Resultado: **12 passed**.
- **Página `/refunds`:** colunas *Paid* e *Left*, campo de valor em dólares convertido para centavos sem float, e um
  clique duplo reaproveita o mesmo request id.
- **Cópia local, revisão e deploy:** conferi o caso do ticket na cópia local (`novapay dev`), o `code-reviewer` revisou
  na ordem regra do dinheiro → request id → testes, fiz o deploy com `novapay deploy` e conferi no app no ar.
- **Pull request honesto:** seções *What changed*, *Why*, *How it was tested* e *Review verdict*, fiéis ao que
  aconteceu. Aprovei e fiz o merge.
- **Skill nova:** transformei o fluxo inteiro numa skill reutilizável, `/ticket-to-pr`
  ([`.claude/skills/ticket-to-pr/SKILL.md`](../.claude/skills/ticket-to-pr/SKILL.md)): 16 passos, cada um com dono e
  checagem.

## Resultados

- **Reembolso parcial:** pagamento de **$10.59** (1059), reembolso de **$3.00** (300), sobram **$7.59** (759).
- **Nunca mais do que foi pago:** com 759 sobrando, um pedido de 760 é recusado (`409 more_than_left`) e nada muda.
- **Clique duplo = um reembolso:** o mesmo `request_id` mandado duas vezes (inclusive no mesmo instante) gera um
  único reembolso; `refunded_cents` fica 300, não 600.
- **Valores inválidos recusados:** `0`, `-300` e `"3.00"` recebem `400 invalid_amount`.
- **Testes:** 4 vermelhos antes → **12 passed** depois (8 antigos + 4 novos).
- **Todas as checagens *Done when*** marcadas, provadas por teste ou no app.

## Como funciona a proteção contra clique duplo

1. O id do reembolso é derivado do pagamento + request id (`sha256(payment_id:request_id)`). O mesmo pedido gera sempre
   o mesmo id; se ele já existe, a API devolve o reembolso salvo.
2. A soma do valor reembolsado é uma **única escrita condicional**: só soma se ainda sobra dinheiro **e** o request id
   ainda não foi anotado. No DynamoDB:

~~~python
t.update_item(
    Key={"id": payment_id},
    UpdateExpression="ADD refunded_cents :a, refund_requests :rids",
    ConditionExpression="attribute_exists(id) AND (attribute_not_exists(refunded_cents)"
                        " OR refunded_cents <= :max) AND NOT contains(refund_requests, :rid)",
    ...)
~~~

3. Registro do reembolso e linha do ledger são gravados com `attribute_not_exists(id)`: nunca sobrescrevem nada.

E um dos testes de corrida:

~~~python
def test_double_click_at_the_same_moment_is_one_refund():
    app, payment = pay_1059(SlowStore())
    pid = payment["id"]
    body = {"payment_id": pid, "amount_cents": 300, "request_id": "req_double_click_300"}
    run_together(lambda: app.create_refund(body), lambda: app.create_refund(body))
    assert [r["amount_cents"] for r in saved_refunds(app, pid)] == [300]
    assert app.store.get("payments", pid)["refunded_cents"] == 300
~~~

## Evidências

| O que mostra | Print |
|---|---|
| Testes novos vermelhos antes da correção (4 failed, 8 passed) | ![vermelho](../docs/images/semana-02/01-tests-red.png) |
| Depois da correção: 12 passed | ![verde](../docs/images/semana-02/02-tests-green.png) |
| Cópia local: reembolso de $3.00, sobram $7.59 | ![cópia local](../docs/images/semana-02/03-local-refund-7-59-left.png) |
| Veredito do agente `code-reviewer` | ![code review](../docs/images/semana-02/04-code-review.png) |
| App no ar depois do deploy: reembolsos registrados | ![no ar](../docs/images/semana-02/05-live-refunds.png) |
| Pull request aprovado | ![pr aprovado](../docs/images/semana-02/06-pr-approved.png) |
| Pull request com merge | ![pr merge](../docs/images/semana-02/07-pr-merged.png) |
| A skill `ticket-to-pr` no repositório | ![skill](../docs/images/semana-02/08-ticket-to-pr-skill.png) |

## Decisões e pontos de atenção

- **Revisão com "pedir mudanças":** o `code-reviewer` apontou um caso na página: depois de uma falha de rede ela mostra
  "Nothing changed." e um novo clique, passado 1,5 s, gera um request id novo. Decidi manter como sugestão (a API continua protegida pelo request id e pela escrita condicional) e registrei isso no
  PR.
- **Pontos levantados pelos próprios agentes para o futuro:** o mesmo request id com valores diferentes chegando juntos,
  e uma queda da função entre a soma e a gravação do ledger.
- **Região:** troquei `us-east-1` por `us-east-2` no `POLICY.md`, `CLAUDE.md` e na skill `novapay-cli`, porque é a região
  do meu deploy.
- **Os agentes não são determinísticos:** algumas respostas não saíram iguais às da aula; segui quando os passos
  principais foram conferidos.

## O que eu aprendi

- Um botão que mexe com dinheiro não se protege desativando o botão: quem garante "uma requisição, um efeito" é a API,
  com request id e escrita condicional.
- Teste de corrida só vale se ficar vermelho antes da correção.
- Testes em memória não provam o DynamoDB: isso precisa ser dito no PR até alguém testar no ar.
- Transformar um fluxo que funcionou numa skill (`/ticket-to-pr`) faz o próximo ticket começar do ponto certo.

## Arquivos desta semana

| Caminho | O que mudou |
|---|---|
| `specs/refunds-ticket.md` | Ticket #112 com as checagens *Done when* |
| `app/api/novapay_api.py` | `create_refund`: valor parcial, request id obrigatório, idempotência |
| `app/api/store.py` | `put_new` e `add_refunded` (memória com lock; DynamoDB com escrita condicional) |
| `app/web/refunds.html` | Colunas *Paid*/*Left*, campo de valor, mesmo request id no clique duplo |
| `app/tests/test_refunds.py` | 4 testes novos, incluindo 2 de corrida |
| `CLAUDE.md` | Regras do ticket em `specs/` e do request id; região `us-east-2` |
| `.claude/skills/ticket-to-pr/` | Skill nova: do ticket ao pull request |

📝 A história completa no Medium: [Um clique duplo não pode devolver o dinheiro duas vezes: reembolsos parciais com agentes de IA](https://medium.com/@souza302418/um-clique-duplo-n%C3%A3o-pode-devolver-o-dinheiro-duas-vezes-reembolsos-parciais-com-agentes-de-ia-fa418da29347)

---
[⬅ Semana 1](semana-01-bug-de-um-centavo.md) · [Voltar ao portfólio](../README.md)
