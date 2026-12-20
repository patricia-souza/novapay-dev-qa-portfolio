# CLAUDE.md · NovaPay Dev & QA

Este repo é o código real da NovaPay (a função Python `novapay-api`, as páginas e os testes). Leia o `POLICY.md` primeiro, sempre.

## A regra do dinheiro

- Todo valor de dinheiro é um número inteiro de centavos (`1059` = $10.59). Nunca um float.
- Nunca use `int(preco * 100)`.
- Primeiro transforme o texto "10.59" em 1059 centavos, depois faça a conta (só com números inteiros).
- Por quê: o computador não guarda a maioria dos decimais exatamente. `10.59` vira `10.5899999...`, o `int` corta o resto e um centavo some.
- Testes com dinheiro conferem os centavos exatos (veja a skill `money-test` em `.claude/skills/money-test/`).
- Qualquer mudança que mexe com dinheiro (pagamentos, reembolsos, payouts, ledger) precisa da aprovação de Mei Chen (Engineering Manager, Payments).

## Como rodar

- Na pasta do repo: `novapay dev`.
- Usa a porta 3000. Se estiver ocupada, pega a próxima livre e avisa qual. Para escolher: `novapay dev --port 5173`. Nunca a 8080 (o HQ já usa).
- Banco de dados em memória que começa vazio toda vez. Nada na AWS é tocado.
- Abra a porta que o comando mostrou no HQ Preview.
- O comando `novapay` fica em `~/.local/bin` (se der "not found": `export PATH="$HOME/.local/bin:$PATH"`).

## Como testar

- `python3 -m pytest app/tests` (8 testes, todos verdes).
- Nesta máquina do HQ o Python do sistema bloqueia o pip (PEP 668), então o pytest está num venv:
  `~/.venvs/novapay/bin/python -m pytest app/tests`

## Como fazer o deploy

- Na pasta do repo: `novapay deploy`, só depois do OK do humano e com os testes verdes.
- O deploy empacota `app/` e atualiza a função `novapay-api` e as páginas (o CDN atualiza em cerca de um minuto).
- Depois confira com `novapay status` e no app ao vivo (o endereço que o `novapay status` mostra).

## Regras do time

- Planeje primeiro e espere o OK. Ler é sempre permitido; mudar, nunca sem OK.
- Nunca mostre um segredo. Para conferir que existe, mostre só o nome.
- Só recursos da NovaPay (prefixo `novapay-` ou tag `project=novapay`), só na região `us-east-2`.
- Não mexa na stack `novapay`, na função `novapay-platform`, em IAM nem em billing.
- `novapay reset`, `novapay destroy` e `novapay handover` são digitados só pelo humano, com `!` na frente. O guard bloqueia esses comandos; nunca contorne um comando bloqueado. Explique e espere.
- Mudanças de código vão numa branch, com pull request.
- Um ticket vai para specs/ antes de qualquer código, e o trabalho está pronto quando todas as checagens Done when estiverem marcadas.
  - Por quê: o ticket em `specs/` guarda o que foi pedido, e as checagens Done when provam, com teste ou no app, que o trabalho acabou.
- Todo reembolso leva um request id, e o mesmo request id nunca reembolsa duas vezes.
  - Por quê: um clique duplo ou uma nova tentativa manda o mesmo pedido de novo, e sem o request id o cliente recebe o dinheiro de volta em dobro.
- Quem aprova o quê (POLICY, seção 6):
  - Código da aplicação e tudo que mexe com dinheiro: Mei Chen, Engineering Manager, Payments
  - Servidor legado de payouts, alarmes, logs, on-call: Priya Raman, Head of Infra & Operations
  - Código de infraestrutura e pipelines: Luis Ortega, Cloud & DevOps Lead
  - Segurança, acessos, qualquer coisa pública: Sam Okafor, Head of Security
  - Qualquer coisa que adiciona custo todo mês: Rachel Kim, CFO
  - Decisões de arquitetura e o que vai para o board: Dana Brooks, CTO
- Os agentes do time (em `.claude/agents/`): `backend-developer`, `qa-engineer`, `code-reviewer`, `upgrade-engineer`.
