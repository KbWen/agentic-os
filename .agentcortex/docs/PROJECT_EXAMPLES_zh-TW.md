# 實際範例：一個功能，從頭到尾

[English](PROJECT_EXAMPLES.md) | 繁體中文

你打什麼、AI 回什麼、做完後專案裡多了什麼。這個專案是一家小商店，用 Python 寫，訂單只有 `place()`（下單）和 `find()`（查詢）。方框裡的內容都取自 2027-01-02 的實際執行結果，只有刪短，不是為了這一頁編的。當時用英文進行；你用中文說，AI 就用中文回。你的 AI 用詞會不一樣。

## 1. 日常工作：直接說

你打一句話，不用指令（「客人想自己取消訂單。下單後 30 分鐘內可以，之後就不行。請幫我做。」）：

```text
Customers want to cancel an order themselves. That works for 30 minutes after
they placed it, later no more. Please build it.
```

AI 先把規則寫下來，再寫程式和測試，一次做完。它的回答：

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

別人的訂單怎麼辦、剛好 30 分鐘算不算，你都沒說。AI 先選一個預設值，並且告訴你，你現在就能反對，不用等出事才發現。

**做完後你有：** 三個檔案。程式、測試，還有一頁規則：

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

接著你說「好，commit」。AI 會跑測試、檢查檔案裡有沒有帳密或金鑰、把規格改成 `shipped`，然後 commit。commit 訊息會寫明哪些步驟沒做：

```text
Let customers cancel their own order within 30 minutes

Spec: docs/specs/orders.md
Phases not run: bootstrap, plan, review, handoff, ship
```

## 2. 之後，在全新的對話裡

AI 完全不記得上次的事。你說「客人覺得 30 分鐘太短，改成 60」：

```text
Customers say 30 minutes is too short. Make it 60.
```

它找到那一頁，先改規則，再改程式和測試。那一頁就是為了這個存在：其他規則（例如「只能取消自己的訂單」）繼續有效，下一個對話也知道為什麼是 60。

```diff
-1. A customer can cancel an order for 30 minutes after they placed it; later no more. Exactly 30 minutes still works.
+1. A customer can cancel an order for 60 minutes after they placed it; later no more. Exactly 60 minutes still works. (changed 2027-01-02: customers said 30 minutes is too short)
```

它還會說出你可能沒想到的事：新的時限也適用於既有訂單，所以 45 分鐘前下的單又可以取消了。

## 3. 完整流程：給比較重要的工作

同一個功能，前面加上指令：

```text
/bootstrap Customers want to cancel an order themselves. That works for 30 minutes
after they placed it, later no more. Please build it.
```

有三點不同：

1. **寫程式之前會先停下來**問你：這份規格可以照做嗎？回一句「OK」就是接受上面所有預設值。
2. 你說 OK 之後，它會計畫、實作、**審查並試著攻擊自己寫的東西**、測試，中間不再問你。到 commit 之前停下來。
3. `/ship` 會 commit，並把紀錄留在 `.agentcortex/context/archive/`。紀錄節錄：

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

這次的審查是同一個 AI 做的。只有改動架構，或你要求時，才會由沒寫這段程式的另一個 agent 來看。

## 該用哪一種？

| | 直接說 | 完整流程 |
|---|---|---|
| 你要說什麼 | 任務、「commit」 | 任務、`OK`、`/ship` |
| 規則有寫下來 | 有 | 有，而且寫程式前由你同意 |
| 測試 | 有 | 有，也測攻擊和奇怪的輸入 |
| 審查 | 沒有，commit 訊息會註明 | 有 |
| 證據留在哪 | commit | 封存的紀錄檔 |
| 適合 | 大部分工作 | 付款、登入、不能遺失的資料、別人必須能查核的東西 |

## 延伸閱讀

- [非線性情境（切換模型、對話中斷、混亂的流程）](./NONLINEAR_SCENARIOS_zh-TW.md)
- [導入既有專案](./guides/migration_zh-TW.md)
- [Token 治理指南](./guides/token-governance_zh-TW.md)
