# NovaPay — Bug Fix and Regression Testing on AWS Driven by AI Agents

**Role:** Software Engineer (Dev & QA) · **Context:** hands-on project based on a real-world fintech scenario, a
payments platform deployed to my own AWS account · **Stack:** Python · AWS Lambda · API Gateway · DynamoDB · S3 ·
CloudFront · pytest · Claude Code · Git/GitHub

![Case study cover](docs/images/cover.png)

![Solution architecture](docs/images/architecture.png)

## The problem

A merchant reported a mismatch on a $10.59 purchase: the receipt said **$10.59**, but the dashboard recorded
**$10.58**. On a payments platform, a missing cent is a financial-precision defect. The team's money rule: every
amount is a whole number of cents, never a float.

## What I did (directing a team of AI agents)

- Set up a team of role-based agents in Claude Code (`qa-engineer` and `backend-developer`, defined as files in
  `.claude/agents/`) and a `CLAUDE.md` that states the money rule.
- Reproduced the defect with the exact cart: $4.85 + $3.55 + $2.19.
- Asked the `qa-engineer` agent to prove the defect with a regression test that failed (red) before any fix.
- Asked the `backend-developer` agent for the root-cause analysis and the fix to the money math, on its own branch
  (`fix/one-cent-rounding`).
- Reviewed every plan before saying "go", reviewed the pull request myself and merged it.
- My part, in my own words: I gave each agent one clear task at a time and asked for a plan first, with a fixed answer
  format (labelled lines, "Did any file change: yes/no"). Read-only steps came before any change. I checked that each
  plan touched only the files it should, that no secret was ever printed, and I read the diff before approving the
  pull request.

## Results

- **Root cause found:** Python adds 4.85 + 3.55 + 2.19 as `10.589999999999998`, and `int(price * 100)` truncated it
  to 1058 cents.
- **Fix:** money counted in whole cents from the start (`Decimal` with explicit `ROUND_HALF_UP`), in
  `app/api/novapay_api.py`.
- **Regression test:** `1 failed` (`assert 1058 == 1059`) before the fix, **8 passed** after.
- **Validated end to end on the live deployment:** deployed with `novapay deploy`, same purchase again: **$10.59** on
  the receipt and on the dashboard.
- **Delivered with review:** a pull request with a plain-language description, reviewed and merged.

## The test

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

And the fix:

~~~python
def price_to_cents(price):
    """Turns a text price like "4.85" into whole cents (485), with explicit half-up rounding."""
    return int((Decimal(str(price)) * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
~~~

## Evidence

| What it shows | Screenshot |
|---|---|
| The agent's plan and my "go" | ![plan](docs/images/01-plan-and-go.png) |
| The agent team available in the session | ![agents](docs/images/02-agent-team.png) |
| `CLAUDE.md` with the money rule | ![claude-md](docs/images/03-claude-md-money-rule.png) |
| The defect: receipt says $10.59… | ![receipt](docs/images/04-receipt-10-59.png) |
| …but the dashboard says $10.58 | ![bug](docs/images/05-dashboard-10-58-bug.png) |
| The regression test failing (red) | ![red](docs/images/06-regression-test-red.png) |
| Root cause: float sum and `int(price * 100)` | ![root cause](docs/images/07-root-cause.png) |
| The fix in the pull request diff | ![diff](docs/images/08-fix-diff.png) |
| Two more carts added, all 8 tests green | ![green](docs/images/09-tests-green.png) |
| Live app after deploy: receipt $10.59 | ![live receipt](docs/images/10-live-receipt-10-59.png) |
| Live app after deploy: dashboard $10.59 | ![live dashboard](docs/images/11-live-dashboard-10-59.png) |
| The merged pull request | ![pr](docs/images/12-pr-merged.png) |
| The Git history after the merge | ![history](docs/images/13-git-history.png) |

## How it works

1. Reproduce the defect with the exact cart in a local copy of the app.
2. Prove the defect with a failing test.
3. Fix the money math, run the tests until they pass, and deploy.
4. Buy the same cart again on the live app, then review and merge the pull request.

## What I learned

- Directing AI agents works best with small, explicit tasks: ask for a plan first, define the exact answer format, and
  only say "go" once the plan is clear.
- Reviewing an agent's work means checking its plan and its diff, not just its summary: which files change, whether
  anything is committed or deployed, and whether a secret could leak.
- Money is never a float: `10.59` cannot be stored exactly in binary, so convert text prices to whole cents first and
  do all the math with integers. A test that checks the exact cents is what keeps this bug from coming back.

## What is in this repo

| Path | What it is |
|---|---|
| `app/` | The NovaPay app: the API function (`app/api/`), the web pages (`app/web/`) and the tests (`app/tests/`) |
| `.claude/agents/` | The agent team: `backend-developer`, `qa-engineer`, `code-reviewer`, `upgrade-engineer` |
| `.claude/skills/` | Saved recipes: `novapay-cli` and `money-test` (how to test money the safe way) |
| `.claude/hooks/guard.py` | The guard that blocks the few commands an agent must never run |
| `CLAUDE.md` | The agents' memory of the project: how to run, test and deploy, and the money rule |
| `POLICY.md` | The rules every AI agent reads first |
| `docs/images/` | Cover, architecture diagram and evidence screenshots |

Run the tests: `python3 -m pytest app/tests`

---
Patricia Souza · [LinkedIn](https://www.linkedin.com/in/YOUR-PROFILE) · [GitHub](https://github.com/patricia-souza)

Built hands-on during the AI Agents Bootcamp (The Cloud Bootcamp).
