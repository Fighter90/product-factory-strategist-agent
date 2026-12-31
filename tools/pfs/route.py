"""Маршрутизация запроса: сценарий работы → методические карты → модели по шагам.

Детерминированный классификатор по взвешенным сигналам (бесплатно и воспроизводимо): каждый сигнал —
регулярное выражение с границами слов, поэтому «просто» не считается за «рост», а «цену» находится
так же, как «цена». Запрос без сигналов получает сценарий unclear, а не «рост» по умолчанию. Если
уверенность низкая — сценарий по смыслу запроса выбирает сам агент (или субагент router) и закрепляет через
--override: на новых формулировках словарь узнаёт примерно треть запросов, языковая модель — почти все.
Качество меряет qa/queries/run_queries.py на qa/queries/queries.json.
Ошибочный выбор исправляется: pfs route --override <сценарий> (фиксируется в журнале).
"""
from __future__ import annotations

import re
from pathlib import Path

from . import core, models

SCENARIOS = {
    "retention": {
        "title": "Падает удержание / растёт отток",
        "title_en": "Retention drops / churn grows",
        "signals": [
            (r"\bудерж", 3), (r"\bотток", 3), (r"\bотпис", 3), (r"\bретеншн|\bчерн\b", 3), (r"\bкогорт", 2),
            (r"\b(?:не )?возвраща(?!ть деньги)\w*", 2), (r"\bвернуть (?:люд|клиент|пользоват|подписч)", 3),
            (r"\bне продл(?:ева|ил|я)|\bпродлени|\bпродлева(?!ть\?)", 3), (r"\bподписчик", 1),
            (r"\bуходят\b|\bуход(?:а|ом)? (?:клиент|пользоват)|\bушли\b|\bуезжа(?:ют|ет)\b|\bсвалива", 2),
            (r"\bтеря(?:ет|ем|ют) (?:\w+ )?(?:клиент|подписч|пользоват|абонент|аудитор)", 3),
            (r"\bбросают\b|\bзабрасыва|\bпропада|\bпропали\b|\bисчез|\bне появля|\bотключа(?:ют|ет)\b", 3),
            (r"\b(?:абонемент|товар|заказ)?\w* ?больше не (?:покупа|заказыва|появля|приход|заход)", 2),
            (r"\bповторн\w+ (?:покуп|заказ|запис|визит)", 3), (r"\bреактивац", 3),
            (r"\bперестал\w* (?:\w+ )?(?:покупать|пользоваться|заходить|платить|возвращ)", 3),
            (r"\bchurn", 3), (r"\bretention\b|\bretain", 3), (r"\bwin.?back\b", 3), (r"\brenewals?\b|\bnot renew", 2),
            (r"\bcancel(?:s|led|ling|lation\w*)?\b", 2), (r"\b(?:are|keep) leaving\b|\bleave after\b|\bquit(?:s|ting)?\b", 2),
            (r"\b(?:never|not|don\W?t|stop(?:ped)?) (?:come|coming|came) back\b", 3), (r"\bkeep (?:them|users|customers|subscribers)\b", 2), (r"\brepeat (?:purchase|order)", 3),
            (r"\bперестал\w* (?:[\w-]+ ){0,2}(?:открыва|чита|ходить|играть)", 3), (r"\bреже (?:\w+ )?(?:заход|покупа|пользу|открыва|заказыва)", 3),
            (r"\bудаля(?:ют|ет) (?:\w+ )?приложени", 3), (r"(?<!где )\bтеря(?:ет|ем|ют)\b", 2), (r"\bуходит\b", 2),
            (r"\bостаются с нами\b|\bдол\w+ (?:тех, кто оста|оставшихся)", 3), (r"\bбаза (?:тает|сокраща)", 3),
            (r"\b(?:usage|activity|engagement) (?:\w+ )?(?:falls|fell|drops|dropped|is down|declin\w+)", 5), (r"\bdisappear|\bstop(?:s|ped)? using\b", 3),
            (r"\bактивн\w+ (?:\w+ )?столько же\b", 3),
        ],
        "cards": ["M-metric-drop-diagnosis", "M-retention-curves", "M-retention-winback", "M-involuntary-churn", "M-product-metrics", "M-success-metrics", "M-problem-design", "M-jtbd", "M-cjm", "M-in-depth-interviews", "M-quant-methods", "M-unit-economics", "M-goals-drivers-bets"],
        "decision_questions": ["Где в пути пользователя теряется ценность (когорты, шаги воронки)?",
                               "Это продукт, цена, конкуренты или внешний фактор?",
                               "Какие сегменты уходят, а какие остаются, и чем они отличаются?"],
        "decision_questions_en": ["Where in the user journey is value lost (cohorts, funnel steps)?",
                               "Is it the product, the price, competitors, or an external factor?",
                               "Which segments leave, which stay, and how do they differ?"],
    },
    "go_to_market": {
        "title": "Кому и как продавать новый сервис",
        "title_en": "Who to sell the new service to, and how",
        "signals": [
            (r"\bкому (?:и как )?(?:его |её |ее |это )?(?:продавать|продать|предлож)", 4),
            (r"\bс (?:кого|чего) начать", 2), (r"\bвывод\w* (?:\w+ ){0,2}на (?:\w+ )?рынок|\bвывести (?:\w+ ){0,3}на (?:\w+ )?рынок", 4),
            (r"\bвыйти (?:\w+ ){0,5}(?:на рынок|в (?!ноль|плюс|топ)\w+)", 3), (r"\bвыход\w* на (?:\w+ )?рын", 3),
            (r"\bзапус(?:к|т)", 2), (r"\bперв\w+ (?:клиент|покупател|пользовател|заказчик|посетител)", 3), (r"\bпривлечь\b", 1), (r"\b(?:мы )?открыли\b", 1), (r"\bпервым купит", 3),
            (r"\bкто (?:наш|будет|первый|купит)", 2), (r"\bканал\w* продаж|\bкаки\w+ канал", 2), (r"\bпилот", 2),
            (r"\bсегмент", 2), (r"\bцелев\w+ аудитори", 2), (r"\bпродажи и через\b|\bначать продаж", 2),
            (r"\bнов\w+ (?:сервис|продукт|услуг)", 1), (r"\bпрототип|\bразработали\b|\bсделали\b", 1),
            (r"\bgo-to-market\b|\bgtm\b", 4), (r"\bto market\b", 3), (r"\blaunch", 2),
            (r"\bwho (?:should|do|can) we (?:sell|target)|\bsell (?:\w+ ){0,7}(?:first|to)\b", 4), (r"\btarget (?:\w+ )?first\b", 3),
            (r"\b(?:enter|expand (?:in)?to) (?:\w+ ){0,3}(?:market|country)\b", 4), (r"\bsegment", 2), (r"\bfirst (?:customer|buyer)", 3),
            (r"\bкто первый\b|\bдля (?:какой|кого|какого)\b", 3), (r"\b(?:идти|зайти|пойти|заходить) (?:\w+ ){0,3}в\b", 3), (r"\bкак запускать\b", 3),
            (r"\bbeachhead\b|\bearly adopter", 4), (r"\bexpand (?:\w+ ){0,4}(?:to|into)\b", 4), (r"\bgo to market\b", 4),
        ],
        "cards": ["M-customers", "M-audience-research", "M-market-sizing", "M-competitors", "M-acquisition-channels", "M-jtbd", "M-business-models", "M-gtm-launch", "M-b2b-sales-funnel", "M-crossing-chasm", "M-gtm-market-entry", "M-mvp-pilots", "M-monetization", "M-growth-frameworks"],
        "decision_questions": ["Какой сегмент имеет самую острую задачу и доступен через наши каналы?",
                               "Каков реалистичный SOM, а не TAM?", "Чем нас заменяют сейчас (альтернативы по JTBD)?"],
        "decision_questions_en": ["Which segment has the sharpest job and is reachable through our channels?",
                               "What is the realistic SOM, rather than TAM?",
                               "What replaces us today (JTBD alternatives)?"],
    },
    "messaging": {
        "title": "Что сказать аудитории, чтобы она поняла ценность",
        "title_en": "What to tell the audience so it understands the value",
        "signals": [
            (r"\bчто (?:\w+ ){0,2}(?:сказать|говорить|написать|ответить)", 3), (r"\bкак (?:\w+ ){0,5}(?:говорить|сказать|объяснить|рассказать|сообщить)", 4),
            (r"\bобъясни", 2), (r"\bдонести\b", 4), (r"\bсообщени|\bкоммуникац|\bмесседж", 3), (r"\bпозиционир|\bотстроит", 4),
            (r"\bценност", 2), (r"\bне понима(?:ют|ет)|\bне поня", 3), (r"\bутп\b|\busp\b", 3), (r"\bбренд|\bреклам", 2),
            (r"\bпутают с\b", 2), (r"\bслоган|\bлендинг|\bглавн\w+ страниц", 2), (r"\bдовер", 1), (r"\bнавязан", 2),
            (r"\bmessag(?:e|ing)\b", 3), (r"\bpositioning\b", 4), (r"\bcommunicat", 3), (r"\bannounce", 4),
            (r"\bexplain\b", 3), (r"\bwhat (?:should|do) we (?:say|tell)|\bsay to\b|\btell (?:our )?(?:users|customers)", 3),
            (r"\bdon'?t (?:get|understand)\b|\bconfus", 3), (r"\bupsetting\b", 1),
            (r"\bкак назвать\b|\bподать (?:\w+ )?(?:нов|функц|продукт)", 4), (r"\b(?:люди|клиенты|все|пользователи|они) (?:думают|считают|уверены|путают)", 3),
            (r"\bvalue proposition\b|\btagline\b|\bcopy\b", 4), (r"\bposition (?:a|an|our|the|it|ourselves)\b", 4),
        ],
        "cards": ["M-message-house", "M-positioning-dunford", "M-usp", "M-product-communication", "M-jtbd", "M-audience-research", "M-marketing-research",
                  "M-competitors", "M-cjm", "M-loyalty-metrics"],
        "decision_questions": ["Какой барьер мешает: непонимание, недоверие, цена, привычка?",
                               "Какое обещание продукт реально выполняет (подтверждения)?",
                               "В какой ситуации человек принимает решение и через какой канал?"],
        "decision_questions_en": ["Which barrier is at work: confusion, distrust, price, habit?",
                               "Which promise does the product actually keep (with proof)?",
                               "In which situation does the person decide, and through which channel?"],
    },
    "monetization": {
        "title": "Цена, тарифы, модель монетизации",
        "title_en": "Price, plans, monetization model",
        "signals": [
            (r"\bцен(?:а|у|ы|е|ой|ам|ами|ах|ник\w*)?\b|\bценообраз", 3), (r"\bтариф", 3), (r"\bмонетиз", 4), (r"\bзарабатыва", 3),
            (r"\bподписк", 1), (r"\bплатн", 1), (r"\bбесплатн", 1), (r"\barpu\b|\bltv\b|\bcac\b", 2), (r"\bсредн\w+ чек", 3),
            (r"\bюнит-?экономик|\bмарж", 3), (r"\bскидк", 2), (r"\bсколько (?:брать|стоить|просить)", 4),
            (r"\b(?:повысить|поднять|повыша|увеличить) (?:цен|стоимост|тариф)", 3), (r"\bминимальн\w+ сумм", 3),
            (r"\bразов\w+ покупк", 3), (r"\bденег (?:\w+ ){0,3}(?:нет|не приносит)|\bне приносит (?:\w+ )?(?:денег|доход)", 3), (r"\bвыручк", 1), (r"\bпривлечение дороже", 3),
            (r"\bpric(?:e|es|ing)\b", 3), (r"\bmonetiz", 4), (r"\bmake money\b|\brevenue model\b", 4),
            (r"\bper.seat\b|\busage.based\b|\bfreemium\b|\bpaywall", 3), (r"\bdiscount", 1),
            (r"\b(?:пакет|план)\w* (?:подороже|дешевле)|\bдеш[её]в\w+ (?:пакет|план|вариант)", 3), (r"\bпробн\w+ период\w* платн", 5),
            (r"\bhow much (?:should|do|can|to) (?:\w+ )?charge|\bcharge (?:for|more)\b", 4), (r"\bpay (?:\w+ )?for\b|\bwillingness to pay\b", 3),
        ],
        "cards": ["M-monetization", "M-pricing-ladder", "M-price-change", "M-unit-economics", "M-van-westendorp", "M-traction-model", "M-benchmarking", "M-competitors", "M-quant-methods"],
        "decision_questions": ["Какая value metric связана с ценностью для клиента?", "Сойдётся ли юнит-экономика (LTV/CAC)?",
                               "Что произойдёт с каннибализацией и оттоком?"],
        "decision_questions_en": ["Which value metric is tied to customer value?",
                               "Will the unit economics hold (LTV/CAC)?",
                               "What happens to cannibalization and churn?"],
    },
    "activation": {
        "title": "Новые пользователи не доходят до ценности или оплаты",
        "title_en": "New users do not reach value or payment",
        "signals": [
            (r"\bконверси", 3), (r"\bтриал|\bпробн\w+ (?:период|верси)", 3), (r"\bактивац", 4), (r"\bонбординг|\bonboarding\b", 4),
            (r"\bрегистр(?:иру|аци)", 3), (r"\bне (?:делают|совершают|доходят до|создают|завершают|покупают) (?:\w+ )?(?:перв|покупк|оплат|заказ)", 4), (r"\bтак и не (?:подключ|настро|начал|создал|запусти)", 4),
            (r"\bдоход\w+ до (?:\w+ )?(?:покупк|оплат|заказ)", 4), (r"\bна (?:шаге|экране|этапе)\b", 3), (r"\bотвалива", 2),
            (r"\bворонк", 3), (r"\bбросают (?:корзин|регистрац|оформлени|анкет)", 4), (r"\bскачавш|\bскачал", 2),
            (r"\bconversion\b", 3), (r"\btrial\b|\btrial-to-paid\b", 3), (r"\bactivation\b", 4), (r"\bsign.?up (?:flow|form)\b|\bfunnel\b", 3),
            (r"\bnever (?:finish|create|complete|reach|make)", 4), (r"\bnew users\b", 1), (r"\binstall (?:the|our) app\b", 2),
            (r"\bпосле пробн\w+ (?:урок|заняти)", 3), (r"\bпервый заказ\b|\bпервую покупку\b", 1),
        ],
        "cards": ["M-activation-onboarding", "M-metric-drop-diagnosis", "M-cjm", "M-ux-heuristics", "M-jtbd", "M-product-metrics", "M-quant-methods", "M-ab-testing", "M-monetization"],
        "decision_questions": ["На каком шаге пути новые пользователи останавливаются и что было до падения?",
                               "Изменился состав пришедших или их поведение (каналы, когорты)?",
                               "Успевает ли человек получить первую пользу до просьбы заплатить или зарегистрироваться?"],
        "decision_questions_en": ["At which step do new users stop, and what changed before the drop?",
                               "Did the mix of newcomers change, or their behaviour (channels, cohorts)?",
                               "Does a person get the first value before being asked to pay or register?"],
    },
    "growth": {
        "title": "Продукт не растёт / стратегия роста",
        "title_en": "Product is not growing / growth strategy",
        "signals": [
            (r"\b(?:не )?рас(?:тёт|тет|тут|ти)\b", 2), (r"\bперестал\w* расти\b", 3), (r"\bвырасти\b", 3), (r"\bрост(?:а|у|ом|е)?\b", 3), (r"\bстратеги", 2),
            (r"\bразвити[яе]\b", 2), (r"\bдрайвер", 3), (r"\bnorth star\b|\bnsm\b|\bokr\b", 3), (r"\bмасштабир", 3),
            (r"\bроадмап|\bдорожн\w+ карт|\broadmap", 3), (r"\bприорит|\bбэклог|\bbacklog\b|\bprioriti[sz]", 3), (r"\bставк[иу]\b", 3),
            (r"\bстои?т на месте|\bзастр(?:ял|ева)|\bупёрл|\bуперл|\bпотол(?:ок|к)|\bстагнац|\bбольше не увелич", 4),
            (r"\bкуда (?:двигаться|развиваться|расти|идти)", 3), (r"\bчто делать первым\b", 3),
            (r"\bстоимост\w+ привлечени", 2), (r"\bgrowth\b|\bgrow(?:ing)?\b", 3), (r"\bscal(?:e|ing)\b", 2), (r"\bstrategy\b", 2),
            (r"\bflat\b|\bstall|\bplateau", 3),
            (r"\bцел\w+ и ключевы\w+ результат|\bgoals for\b|\byearly goals\b|\bкак удвоить\b|\bудвоить\b|\bdouble\b", 3),
            (r"\bimprove the\b|\bулучшить\b", 2), (r"\bкуда (?:\w+ )?развивать\b", 3), (r"\bmarketplace\b", 1),
        ],
        "cards": ["M-strategy-growth", "M-success-metrics", "M-goals-drivers-bets", "M-growth-frameworks", "M-acquisition-channels", "M-external-environment", "M-competitors", "M-outcome-roadmap", "M-referral-loops", "M-prioritization-ricews", "M-risks", "M-pmf-scaling"],
        "decision_questions": ["Какой драйвер роста даёт наибольший вклад в NSM?", "Есть ли PMF в ключевом сегменте?",
                               "Какие внешние факторы меняют потолок рынка?"],
        "decision_questions_en": ["Which growth driver contributes most to the NSM?",
                               "Is there PMF in the key segment?",
                               "Which external factors move the market ceiling?"],
    },
    "keep_or_kill": {
        "title": "Развивать, оставить или закрыть направление",
        "title_en": "Grow, keep, or shut the direction down",
        "signals": [
            (r"\bзакры(?:ть|вать|ваем|тие|тии|тия)\b", 4), (r"\bсверну|\bсворачива", 4), (r"\bпрекрат", 4), (r"\bубрать\b", 2), (r"\bоставить\b", 2),
            (r"\bпродолжать ли\b|\bстоит ли продолжать|\bпродолжать (?:вклад|развив|инвест|поддерж)", 4),
            (r"\bразвивать (?:\w+ )?(?:дальше|или)\b", 3), (r"\bне окупа|\bокупает", 2), (r"\bубыт(?:очн|к)", 4), (r"\bсократить\b", 1),
            (r"\b(?:почти )?никто не (?:пользуется|покупает)|\bникому не нуж", 3), (r"\bвыключить\b", 2), (r"\bотказаться от\b", 3),
            (r"\bkill\b", 4), (r"\bshut (?:\w+ )?down\b|\bclose (?:our|the|down)\b|\bsunset\b|\bretire\b|\bdiscontinue", 4),
            (r"\bkeep investing\b", 4), (r"\bloss-making\b|\bunprofitable\b", 3),
            (r"\bпродолжать (?:\w+ )?финансиров|\bесть ли смысл|\bстоит ли (?:\w+ )?(?:дальше|продолжать|вкладыват)", 4), (r"\bвкладываться\b", 1),
            (r"\bпользуются \d+ человек|\bподдержка стоит\b", 3), (r"\bloses? money\b|\bclose it\b|\bstop supporting\b", 4),
            (r"\bworth (?:continuing|keeping)\b", 4), (r"\bcosts us\b", 1),
        ],
        "cards": ["M-sunset-decision", "M-unit-economics", "M-pnl-product-finance", "M-product-lifecycle-strategy", "M-traction-model", "M-pmf-scaling", "M-risks", "M-strategy-growth", "M-decision-daci"],
        "decision_questions": ["Какой вклад направления в выручку/удержание ядра (включая косвенный)?",
                               "Что потеряем при закрытии и как это измерить?", "Какие условия сделали бы продолжение оправданным?"],
        "decision_questions_en": ["What is the direction's contribution to core revenue/retention (including indirect)?",
                               "What do we lose by shutting it down, and how do we measure that?",
                               "What conditions would justify continuing?"],
    },
}

# Запрос без единого сигнала: сценарий не угадываем — сначала вопрос руководителю.
UNCLEAR = {
    "title": "Сценарий по словам не определён — выбирает агент",
    "title_en": "Wording gives no scenario — the agent picks it",
    "cards": ["M-brief-hypotheses", "M-problem-design", "M-product-frameworks"],
    "decision_questions": ["О каком продукте речь и для кого он?",
                           "Что изменилось или беспокоит: люди уходят, не платят, не понимают, не растём?",
                           "Какое решение нужно принять и к какому сроку?"],
    "decision_questions_en": ["Which product is this about, and who is it for?",
                              "What changed or worries you: people leave, do not pay, do not understand, no growth?",
                              "Which decision has to be made, and by when?"],
}

STEP_TASKS = [("intake", "intake"), ("sources", "desk_research"), ("research", "desk_research"),
              ("situation", "situation"), ("options", "options"), ("options (red team)", "red_team"),
              ("strategy", "strategy"), ("validation", "validation_plan"), ("review", "judge")]


def classify(request: str) -> list[tuple[str, int]]:
    """Сценарии с суммой весов сработавших сигналов, по убыванию; пусто — запрос не распознан."""
    low = re.sub(r"\s+", " ", (request or "").lower())
    scores = []
    for sid, sc in SCENARIOS.items():
        score = sum(w for rx, w in sc["signals"] if re.search(rx, low))
        if score:
            scores.append((sid, score))
    return sorted(scores, key=lambda x: -x[1])


def _confidence(ranked: list[tuple[str, int]]) -> str:
    """high — сильный сигнал и заметный отрыв от второго сценария; low — слабый сигнал или ничья."""
    top = ranked[0][1]
    second = ranked[1][1] if len(ranked) > 1 else 0
    if top < 3 or top == second:  # одно слабое слово («пилот», «выручка») — тема, а не намерение
        return "low"
    return "high" if top >= 3 and top >= second * 1.5 else "medium"


def route(request: str, override: str | None = None, economy: bool = False, pdir: Path | None = None) -> dict:
    ranked = classify(request)
    if override:
        if override not in SCENARIOS:
            raise core.PfsError(f"Сценарий: {', '.join(SCENARIOS)}")
        primary, confidence = override, "override"
        if pdir:
            core.log(pdir, "route", f"Сценарий исправлен вручную: {ranked[0][0] if ranked else '—'} → {override}")
    elif not ranked:
        primary, confidence = "unclear", "low"
    else:
        primary, confidence = ranked[0][0], _confidence(ranked)
    meta = SCENARIOS.get(primary, UNCLEAR)
    secondary = [s for s, _ in ranked if s != primary][:2]
    cards: list[str] = []  # основной сценарий целиком + по 3 карты смежных
    for s in [primary] + secondary:
        for c in (meta["cards"] if s == primary else SCENARIOS[s]["cards"][:3]):
            if c not in cards:
                cards.append(c)
    plan = []
    for step, task in STEP_TASKS:
        m = models.pick(task, economy=economy)
        plan.append({"step": step, "task": task, "model": m["model"], "effort": m["effort"]})
    res = {"scenario": primary, "title": meta["title"], "confidence": confidence,
           "secondary": secondary, "cards": cards, "decision_questions": meta["decision_questions"],
           "title_en": meta["title_en"],
           "decision_questions_en": meta["decision_questions_en"],
           "model_plan": plan}
    if pdir and confidence != "low":  # закрепляем: pfs kb search поднимает карты этого сценария
        meta_p = core.read_json(pdir / "project.json", {})
        if meta_p and (override or meta_p.get("scenario") is None):
            meta_p["scenario"] = primary
            core.write_json(pdir / "project.json", meta_p)
    if pdir:
        core.log(pdir, "route", f"Сценарий: {primary} ({confidence}); доп.: {', '.join(secondary) or '—'}")
    return res


def route_text(res: dict, lang: str = "ru") -> str:
    from . import i18n  # локальный импорт: i18n не зависит от route

    en = lang == "en"
    title = res.get("title_en") if en else res["title"]
    questions = res.get("decision_questions_en") if en else res["decision_questions"]
    out = [i18n.t(lang, "route_scenario", scenario=res["scenario"], title=title, confidence=res["confidence"])]
    if res["secondary"]:
        out.append(i18n.t(lang, "route_secondary", secondary=", ".join(res["secondary"])))
    if res["confidence"] == "low":
        if res["scenario"] == "unclear":
            out[0] = i18n.t(lang, "route_unclear")
        out.append(i18n.t(lang, "route_low_conf"))
        out += [f"  {sid} — {sc['title_en'] if lang == 'en' else sc['title']}" for sid, sc in SCENARIOS.items()]
    out.append(i18n.t(lang, "route_cards", cards=", ".join(res["cards"])))
    out.append(i18n.t(lang, "route_questions"))
    out += [f"  - {q}" for q in questions]
    out.append(i18n.t(lang, "route_models"))
    out += [f"  {p['step']:<20} {p['model']:<20} effort={p['effort']}" for p in res["model_plan"]]
    return "\n".join(out)
