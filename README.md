# NovaPay — Correção de Bug e Testes de Regressão na AWS conduzidos com Agentes de IA

**Papel:** Software Engineer (Dev & QA) · **Contexto:** projeto prático baseado em um cenário real de fintech, plataforma de
pagamentos implantada na minha própria conta AWS · **Stack:** Python · AWS Lambda · API Gateway · DynamoDB · S3 ·
CloudFront · pytest · Claude Code · Git/GitHub

![Capa do estudo de caso](docs/images/cover.png)

![Arquitetura da solução](docs/images/architecture.png)

## O problema

Um lojista reportou uma diferença numa compra de $10.59: o recibo dizia **$10.59**, o dashboard registrou **$10.58**.
Numa plataforma de pagamentos, um centavo a menos é um defeito de precisão financeira. A regra do time para dinheiro:
todo valor é um número inteiro de centavos, nunca um float.

## O que eu fiz (dirigindo um time de agentes de IA)

- Montei um time de agentes de função no Claude Code (`qa-engineer` e `backend-developer`, definidos como arquivos em
  `.claude/agents/`) e um `CLAUDE.md` que diz a regra do dinheiro.
- Reproduzi o defeito com o carrinho exato: $4.85 + $3.55 + $2.19.
- Pedi ao agente `qa-engineer` que provasse o defeito com um teste de regressão que falhou (vermelho) antes de qualquer
  correção.
- Pedi ao agente `backend-developer` a análise de causa raiz e a correção da conta do dinheiro, numa branch só dele
  (`fix/one-cent-rounding`).
- Revisei cada plano antes de dizer go, revisei o pull request eu mesma e fiz o merge.
- A minha parte, com as minhas palavras: passei uma tarefa clara de cada vez para cada agente e pedi primeiro um plano,
  com um formato de resposta fixo (linhas com rótulo, "Muda algum arquivo: sim/não"). Os passos só de leitura vieram
  antes de qualquer mudança. Conferi que cada plano mexia só nos arquivos certos, que nenhum segredo aparecia, e li o
  diff antes de aprovar o pull request.

## Resultados

- **Causa raiz encontrada:** o Python soma 4.85 + 3.55 + 2.19 como `10.589999999999998`, e o `int(price * 100)` cortou
  para 1058 centavos.
- **Correção:** dinheiro contado em centavos inteiros desde o início (`Decimal` com `ROUND_HALF_UP` explícito), no
  `app/api/novapay_api.py`.
- **Teste de regressão:** `1 failed` (`assert 1058 == 1059`) antes da correção, **8 passed** depois.
- **Validado de ponta a ponta no deploy no ar:** deploy com `novapay deploy`, mesma compra de novo: **$10.59** no
  recibo e no dashboard.
- **Entregue com revisão:** um pull request com a descrição em palavras simples, revisado e com merge feito.

## O teste

~~~python
@pytest.mark.parametrize("item_ids, expected_cents", [
    # Oat Milk Latte 485 + Blueberry Muffin 355 + Chocolate Chip Cookie 219: the cart totals 1059 cents
    (("oat-latte", "blueberry-muffin", "choc-cookie"), 1059),
    # Oat Milk Latte "4.85" alone: 485 cents
    (("oat-latte",), 485),
    # Chai Latte 425 + Blueberry Muffin 355: the cart totals 780 cents
    (("chai", "blueberry-muffin"), 780),
])
def test_cart_total_is_exact_in_cents(item_ids, expected_cents):
    app, payment, _ = buy(*item_ids)
    stored = app.store.get("payments", payment["id"])
    assert payment["amount_cents"] == expected_cents
    assert stored["amount_cents"] == expected_cents
~~~

E a correção:

~~~python
def price_to_cents(price):
    """Turns a text price like "4.85" into whole cents (485), with explicit half-up rounding."""
    return int((Decimal(str(price)) * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
~~~

## Evidências

| O que mostra | Print |
|---|---|
| O plano do agente e o meu "go" | ![plano](docs/images/01-plan-and-go.png) |
| O time de agentes disponível na sessão | ![agentes](docs/images/02-agent-team.png) |
| O `CLAUDE.md` com a regra do dinheiro | ![claude-md](docs/images/03-claude-md-money-rule.png) |
| O defeito: o recibo diz $10.59… | ![recibo](docs/images/04-receipt-10-59.png) |
| …mas o dashboard diz $10.58 | ![bug](docs/images/05-dashboard-10-58-bug.png) |
| O teste de regressão falhando (vermelho) | ![vermelho](docs/images/06-regression-test-red.png) |
| Causa raiz: soma em float e `int(price * 100)` | ![causa raiz](docs/images/07-root-cause.png) |
| A correção no diff do pull request | ![diff](docs/images/08-fix-diff.png) |
| Mais dois carrinhos no teste, os 8 testes verdes | ![verde](docs/images/09-tests-green.png) |
| App no ar depois do deploy: recibo com $10.59 | ![recibo no ar](docs/images/10-live-receipt-10-59.png) |
| App no ar depois do deploy: dashboard com $10.59 | ![dashboard no ar](docs/images/11-live-dashboard-10-59.png) |
| O pull request com merge | ![pr](docs/images/12-pr-merged.png) |
| O histórico do Git depois do merge | ![histórico](docs/images/13-git-history.png) |

## Como funciona

1. Reproduzir o defeito com o carrinho exato numa cópia do app.
2. Provar o defeito com um teste que falha.
3. Corrigir a conta do dinheiro, rodar os testes até passarem, e fazer o deploy.
4. Comprar o mesmo carrinho de novo no app no ar, depois revisar e fazer o merge do pull request.

## O que eu aprendi

- Dirigir agentes de IA funciona melhor com tarefas pequenas e explícitas: pedir um plano primeiro, definir o formato
  exato da resposta e só dizer "go" quando o plano estiver claro.
- Revisar o trabalho de um agente é conferir o plano e o diff, não só o resumo: quais arquivos mudam, se algo vai para
  commit ou deploy, e se algum segredo pode vazar.
- Dinheiro nunca é float: `10.59` não cabe exato em binário, então primeiro transforme o preço em texto em centavos
  inteiros e faça toda a conta com números inteiros. Um teste que confere os centavos exatos é o que impede esse bug de
  voltar.

## O que tem neste repositório

| Caminho | O que é |
|---|---|
| `app/` | O app NovaPay: a função da API (`app/api/`), as páginas web (`app/web/`) e os testes (`app/tests/`) |
| `.claude/agents/` | O time de agentes: `backend-developer`, `qa-engineer`, `code-reviewer`, `upgrade-engineer` |
| `.claude/skills/` | Receitas salvas: `novapay-cli` e `money-test` (como testar dinheiro do jeito seguro) |
| `.claude/hooks/guard.py` | O guard que bloqueia os poucos comandos que um agente nunca pode rodar |
| `CLAUDE.md` | A memória dos agentes sobre o projeto: como rodar, testar e fazer o deploy, e a regra do dinheiro |
| `POLICY.md` | As regras que todo agente de IA lê primeiro |
| `docs/images/` | Capa, diagrama de arquitetura e prints de evidência |

Rodar os testes: `python3 -m pytest app/tests`

---
Patricia Souza · [LinkedIn](https://www.linkedin.com/in/patricia-aparecida-b22838b7/) · [GitHub](https://github.com/patricia-souza)

Construído na prática durante o AI Agents Bootcamp (The Cloud Bootcamp).

📝 A história completa no Medium: [Uma compra de $10.59 registrada como $10.58: achando um bug de pagamento com agentes de IA](https://medium.com/@souza302418/uma-compra-de-10-59-registrada-como-10-58-achando-um-bug-de-pagamento-com-agentes-de-ia-a4cb7f0f1663)
