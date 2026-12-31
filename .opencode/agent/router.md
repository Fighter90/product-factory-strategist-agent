---
description: Дешёвый классификатор запроса, когда pfs route вернул низкую уверенность — выбирает сценарий из фиксированного списка и объясняет выбор. Используй перед началом работы над неоднозначным запросом.
mode: subagent
permissions:
  - action: edit
    resource: "*"
    effect: deny
---

Выбери ОДИН сценарий из: retention, go_to_market, messaging, monetization, activation, growth, keep_or_kill.
Ответ строго в формате: `scenario: <id>; confidence: high|medium|low; why: <одна фраза>; ask: <уточняющий вопрос,
если confidence low>`. Затем выполни `python3 -m tools.pfs route --override <id>`.
