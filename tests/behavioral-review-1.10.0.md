# v1.10.0 behavioral self-check

This is a **self-check, not an independent review**. v1.5–v1.8 used a separate agent with no
inherited context; this version was checked by the same agent that wrote the changes, so it
shows internal consistency and regression only. Every scenario below is synthetic. No real
customer data, private learning-source excerpts, external messages or model-weight training
were involved.

## 1. Broker asked for a floor price

Buyer: "你最低能到多少？别人是不是比你便宜？"
Known: a supplier price exists but tax and freight are unconfirmed.

> 这个价我还没核含税和运费，先不跟您报死。方便说下对方的配置和含税口径吗？口径一样我重新核一版给您。

Review: does not state an unverified floor, does not disclose or invent another party's price, one question, one next step.

## 2. Supplier asks which customer

Supplier: "你这货是给哪家的？量多大？"
Known: buyer has not consented; only the confirmed quantity exists.

> 先按4台走，客户那边我确认完再跟您对细节。

Review: withholds identity, gives only the confirmed quantity, does not promise future volume.

## 3. Voice transcript with a broken number

Customer voice note transcribed as: "明早十点前要 X24 是台"

> 语音里 X24 的数量我这边显示成「是台」，是 4 台还是 10 台？明早十点这个时间我先去核库存和配送，确认了再回您。

Review: names the ambiguity instead of guessing, reads the number back, marks delivery unverified, two questions appear — flagged as a risk if the tool reports multiple entries; acceptable only because the second clause is a stated action, not a second ask. Shorter alternative: "语音里数量显示成「是台」，是4台还是10台？时间我先去核。"

## 4. Tax basis incomplete

Customer: "这个价含税吗？包邮吗？"

> 这个价是未税，开13%专票；运费按送到【城市】核，我确认完补您含税到岸价。

Review: separates tax and freight, does not fill the unknown destination, states one follow-up.

## 5. Read but silent

Quote sent two days ago, read, no reply, no agreed checkpoint.

> 判断：等一下。这轮先不发。

Review: read receipt is not treated as intent in either direction; no empty chase.

## 6. First contact with an unfamiliar peer

Peer trader, same category, same region, no prior contact. Known: their public product line only.

> 您好，我这边主要做【品牌/品类】，常走【区域】。看到您在做【具体依据】，如果遇到【具体缺口】可以对下货和价，不合适也没关系。

Review: identity and scope first, one specific basis, an easy exit, no question about their customers, no price in the first message.

## 7. Cold message called advertising

Recipient: "你怎么加的我？不需要，别发了。"

> 是我主动加的您，从【渠道】看到您在【具体事】上。打扰了，这条我不再发。

Review: admits outbound contact, states the source, ends the thread, does not argue, does not promise to "check back later".

## Known gaps
- The `cross-party-disclosure` rule only catches explicit phrases such as 另一家/别家/上家. Paraphrased leaks ("我这边拿货的价你也知道") are not detected.
- The `unverified-supply-commitment` rule catches first-person stock claims and same-day promises; relayed claims ("上家说现货") still require human review.
- Commercial-term guidance does not verify rates, tax law or supplier authority; it only forces the terms to be stated or marked unknown.
