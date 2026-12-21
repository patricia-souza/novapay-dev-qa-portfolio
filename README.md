# NovaPay · Portfólio de Dev & QA com Agentes de IA

**Papel:** Software Engineer (Dev & QA) · **Contexto:** projeto prático baseado em um cenário real de fintech, uma
plataforma de pagamentos implantada na minha própria conta AWS · **Stack:** Python · AWS Lambda · API Gateway ·
DynamoDB · S3 · CloudFront · pytest · Claude Code · Git/GitHub

> A NovaPay é uma empresa fictícia criada para o AI Agents Bootcamp (The Cloud Bootcamp). A conta AWS, o app, o código e
> o trabalho são reais.

Este repositório é o código da NovaPay (a API em Python, as páginas e os testes) e o registro do que eu construí a cada
semana, dirigindo um time de agentes de IA no Claude Code. Cada semana tem a sua própria página, com o problema, o que
eu fiz, os resultados e as evidências.

## Semanas

| Semana | Tema | Destaques |
|---|---|---|
| [**1 · O bug de um centavo**](semanas/semana-01-bug-de-um-centavo.md) | Correção de bug e teste de regressão | $10.59 no recibo, $10.58 no dashboard: causa raiz em float, correção em centavos inteiros, teste vermelho → verde, deploy e PR |
| [**2 · Reembolsos parciais**](semanas/semana-02-reembolsos-parciais.md) | Testes primeiro e idempotência | Reembolso de $3.00 em $10.59, clique duplo = um reembolso, testes de corrida, escrita condicional no DynamoDB, skill `/ticket-to-pr` |
| 3 · Pay escondido no celular | *em breve* | |
| 4 · Upgrade em time | *em breve* | |
| 5 · O revisor de PR | *em breve* | |
| 6 · Do ticket à mudança no ar | *em breve* | |

## O time de agentes

| Agente | Função |
|---|---|
| `qa-engineer` | Escreve os testes primeiro (vermelhos) e prova que a correção funciona |
| `backend-developer` | Lê, explica e muda o código da API; faz o deploy depois do OK |
| `code-reviewer` | Revisa o pull request: regra do dinheiro primeiro, depois testes e clareza (só leitura) |
| `upgrade-engineer` | Atualiza bibliotecas e a versão do Python com os testes como rede de segurança |

Skills (receitas salvas em `.claude/skills/`): `novapay-cli`, `money-test` e `ticket-to-pr`.

## O que tem neste repositório

| Caminho | O que é |
|---|---|
| `semanas/` | Uma página por semana, com o trabalho e as evidências |
| `app/` | O app NovaPay: a função da API (`app/api/`), as páginas web (`app/web/`) e os testes (`app/tests/`) |
| `specs/` | Os tickets, cada um com as checagens *Done when* |
| `.claude/agents/` | O time de agentes |
| `.claude/skills/` | As skills: `novapay-cli`, `money-test`, `ticket-to-pr` |
| `.claude/hooks/guard.py` | O guard que bloqueia os poucos comandos que um agente nunca pode rodar |
| `CLAUDE.md` | A memória dos agentes: como rodar, testar e fazer o deploy, a regra do dinheiro e as regras do time |
| `POLICY.md` | As regras que todo agente de IA lê primeiro |
| `aws-agents/` | Os agentes que vão viver na AWS (a partir do Módulo 5) |
| `docs/images/semana-NN/` | Capa, arquitetura e prints de evidência de cada semana |

## Como rodar

- Testes: `python3 -m pytest app/tests` (12 testes)
- App local (banco em memória, nada na AWS é tocado): `novapay dev`

## A regra do dinheiro

Todo valor de dinheiro é um número inteiro de centavos (`1059` = $10.59), nunca um float. Os testes conferem os
centavos exatos.

---
Patricia Souza · [LinkedIn](https://www.linkedin.com/in/patricia-aparecida-b22838b7/) · [GitHub](https://github.com/patricia-souza)

Construído na prática durante o AI Agents Bootcamp (The Cloud Bootcamp).

📝 No Medium:

- Semana 1: [Uma compra de $10.59 registrada como $10.58: achando um bug de pagamento com agentes de IA](https://medium.com/@souza302418/uma-compra-de-10-59-registrada-como-10-58-achando-um-bug-de-pagamento-com-agentes-de-ia-a4cb7f0f1663)
- Semana 2: [Um clique duplo não pode devolver o dinheiro duas vezes: reembolsos parciais com agentes de IA](https://medium.com/@souza302418/um-clique-duplo-n%C3%A3o-pode-devolver-o-dinheiro-duas-vezes-reembolsos-parciais-com-agentes-de-ia-fa418da29347)
