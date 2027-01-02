# Worked Example: One Feature, Start to End

[繁體中文](PROJECT_EXAMPLES_zh-TW.md)

What you type, what the AI answers and what is in your repository afterwards. The project is a small Python shop with `place()` and `find()` for orders. Everything in a box is taken from real runs on 2027-01-02, shortened, not written for this page. Your AI will use other words.

## 1. Everyday Work: Just Say It

You type one sentence, no command:

```text
Customers want to cancel an order themselves. That works for 30 minutes after
they placed it, later no more. Please build it.
```

The AI writes the rules down first, then the code and the tests, all in the same turn. Its answer:

```text
Customers' orders can now be cancelled for 30 minutes after they are placed; after that,
the cancellation is refused. So far this is only the function cancel(order_id, customer)
in src/orders.py. Customers can't click anything yet, because the project has no pages
or login. All 10 tests pass, and nothing is committed.

I wrote the rules down in docs/specs/orders.md (draft), with these defaults:
- Time limit: exactly 30 minutes still works, one second more does not.
- Own orders only: someone else's order gets "order not found".
- Cancelled orders: they stay on record, can't be cancelled twice, and their number stays taken.
- Not included: refunds, restocking, customer messages, and cancelling single items.
```

You did not say what happens with somebody else's order, or at exactly 30 minutes. The AI chose, and tells you, so you can object now instead of finding out later.

**What you have afterwards:** three files. The code, the tests, and one page with the rules:

```markdown
---
status: draft
created: 2027-01-02
---
# Orders
## Rules
1. A customer can cancel an order for 30 minutes after they placed it; later no more.
   Exactly 30 minutes still works.
2. A customer can cancel only their own order. Somebody else's order gets the same
   answer as an order that does not exist.
3. A cancelled order stays on record with the status `cancelled`. It cannot be
   cancelled again, and its order number stays taken.
```

Then you type `Good. Commit it.` The AI runs the tests, checks the files for secrets, sets the spec to `shipped` and commits. The message says what was not done:

```text
Let customers cancel their own order within 30 minutes

Spec: docs/specs/orders.md
Phases not run: bootstrap, plan, review, handoff, ship
```

## 2. Later, in a New Conversation

The AI remembers nothing of the first one. You type:

```text
Customers say 30 minutes is too short. Make it 60.
```

It finds the page, changes the rule there, then the code and the tests. This is why the page exists: the other rules, like "only their own order", still hold, and the next conversation knows why the number is 60.

```diff
-1. A customer can cancel an order for 30 minutes after they placed it; later no more. Exactly 30 minutes still works.
+1. A customer can cancel an order for 60 minutes after they placed it; later no more. Exactly 60 minutes still works. (changed 2027-01-02: customers said 30 minutes is too short)
```

It also says what you might not expect: "Existing orders: the new limit applies to them too, so an order placed 45 minutes ago can be cancelled again."

## 3. The Full Flow, for Work That Matters More

The same feature, with a command in front:

```text
/bootstrap Customers want to cancel an order themselves. That works for 30 minutes
after they placed it, later no more. Please build it.
```

Three things are different:

1. **It stops before the code** and asks: `Is the spec OK to build as written? A plain "OK" accepts all the defaults above.`
2. After your `OK` it plans, builds, **reviews and attacks its own work**, and tests, without more questions. Then it stops before the commit.
3. `/ship` commits and keeps a record in `.agentcortex/context/archive/`. From that record:

```text
- Gate: plan      | Verdict: PASS | Classification: feature
- Gate: implement | Verdict: PASS | Classification: feature
- Gate: review    | Verdict: PASS | Classification: feature
- Gate: test      | Verdict: PASS | Classification: feature

Evidence: 16 failed, 2 passed before cancel() existed; 18 passed after
Known Risk: orders live in memory only. Rollback: revert src/orders.py and tests/test_orders.py
Security: none CRITICAL/HIGH: ownership checked before state and time
Red Team: LOW the caller must not pass a client-supplied now or customer
```

Here the review was done by the same AI. Only for a change of the architecture, or when you ask for it, does a second agent that did not write the code look at it.

## Which One?

| | Just say it | Full flow |
|---|---|---|
| Your turns | the task, `commit it` | the task, `OK`, `/ship` |
| The rules are written down | yes | yes, and you approve them before the code |
| Tests | yes | yes, also against attacks and odd input |
| Review | no; the commit message says so | yes |
| Record of the evidence | the commit | a log in the archive |
| Good for | most work | payment, login, data you cannot lose, anything others must be able to check |

## Further Reading

- [Non-Linear Scenarios (Model Switching, Session Crashes, Chaotic Workflows)](./NONLINEAR_SCENARIOS.md)
- [Migration & Integration Guide (Legacy Project Takeover)](./guides/migration.md)
- [Token Governance Guide](./guides/token-governance.md)
