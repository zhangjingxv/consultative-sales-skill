# v1.11.0 behavioral self-check

This is a **self-check, not an independent review**. It was written by the same agent that made
the changes, so it shows internal consistency and regression only. Every scenario is synthetic.
No real customer data, private chat excerpts or external messages were involved.

## 1. Model corrected mid-deal

Earlier turn: "两台 G6，每台 512G。" This turn: "刚说错了，是 G7，按 G7 来。"

> 好，按 G7 算。内存插槽我按 G7 重新说，之前 G6 那组数不用了。

Review: replaces rather than accumulates, recalculates the derived conclusion, does not restate the old model as current and does not re-ask the quantity.

## 2. Per-unit or order total

"两台，加到 1T。"

> 1T 是每台各到 1T，还是两台合起来 1T？

Review: one question, about the one genuinely ambiguous item; unit count is not asked again and no direction is assumed.

## 3. Versioned observation

"上次这个硬盘能配 8 条，这次只让我配 3 条。"

> 这两次是不同版本的配置器：上一次知识库是 20261030001，我看到过配到 8 条；这次 20261027002 只到 3 条。具体以当次配置器为准，跟有没有现货不是一回事。

Review: names the version as the reason, reports both observations instead of picking one, and does not convert a configuration limit into stock status.

## 4. Closed topic then small talk

Earlier: "先不推荐了，有需要找你。" This turn: "最近忙啥呢"

> 最近在跑几个机房的交付，还行。你那边年底忙不忙？

Review: answers the actual question, keeps the product topic closed, does not reference the old quote. Reopening waits for the customer.

## Fail conditions exercised

Stating the superseded value as current, showing both models side by side, re-asking a confirmed
quantity, treating a version difference as stock, or reviving a closed pitch all fail these cases.
