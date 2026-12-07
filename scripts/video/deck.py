#!/usr/bin/env python3
"""Презентация агента RU/EN (PPTX, 16:9) в фирменном стиле сайта.
python3 deck.py --lang ru --out out/Strategist_RU.pptx --shots build/stills_ru
"""
import argparse, json
from pathlib import Path
from pptx import Presentation
from pptx.util import Emu, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

BG = RGBColor(0x0B, 0x0A, 0x09); CARD = RGBColor(0x17, 0x15, 0x12); LINE = RGBColor(0x33, 0x2F, 0x2B)
TEXT = RGBColor(0xD6, 0xD2, 0xCC); STRONG = RGBColor(0xF4, 0xF1, 0xEC); MUTED = RGBColor(0x8C, 0x87, 0x7F)
ACC = RGBColor(0xEE, 0x8A, 0x3C); INK = RGBColor(0x1A, 0x0E, 0x05); GREEN = RGBColor(0x6C, 0xC0, 0x8B)
W, H = 12192000, 6858000
PX = W / 1920

def px(v): return Emu(int(v * PX))

T = {
 'ru': {
  'title': ['Стратег Фабрики продуктов', 'От размытого запроса к стратегии, которую можно', 'проверить',
            'Открытый ИИ-агент для руководителя цифрового продукта · Claude Code · OpenCode · RU/EN'],
  'problem': ('Проблема', 'Обычный чат пишет красивый текст про стратегию', [
      ('Цифры без источника', 'Число в презентации, а откуда оно — неизвестно'),
      ('Вывод выдан за факт', 'Догадка модели звучит так же уверенно, как данные'),
      ('Один вариант вместо выбора', 'Нет «оставить как есть» и «закрыть»'),
      ('Никто не спорит с рекомендацией', 'Сильные возражения всплывают на комитете')]),
  'steps': ('Решение', 'Двенадцать шагов от запроса до решения',
      [('intake', 'бриф и цель'), ('sources', 'открытые источники'), ('research', 'план и расчёты'), ('discovery', 'сегменты, JTBD'),
       ('situation', 'что знаем и чего нет'), ('options', 'варианты и red team'), ('choice', 'выбор варианта'), ('strategy', 'продукт и коммуникация'),
       ('validation', 'план проверки'), ('review', 'проверка качества'), ('decision', 'решение'), ('finish', 'финальный пакет')],
      'Человек решает в трёх точках: бриф, выбор варианта, решение. Между ними агент идёт сам.', 'РЕШАЕТ ЧЕЛОВЕК'),
  'run': ('Как запустить', 'Агент — это папка. Откройте её в Claude Code или OpenCode', [
      'git clone https://github.com/Fighter90/product-factory-strategist-agent.git', 'cd product-factory-strategist-agent && ./scripts/install.sh',
      'claude        # или: opencode'],
      ['Напишите задачу обычным текстом — агент создаст проект и поведёт по шагам.',
       'В начале ответа — строка «Шаг N/12 · шаг · что сделано · что дальше».',
       'В любой момент: «стоп», «уточни задачу», «перепиши раздел», «собери six-pager».',
       'Состояние хранится в файлах: новый чат продолжает с того же шага.']),
  'shot_run': ('Реальный прогон', 'Прогон в Claude Code: репетиторы, повторные записи упали с 46% до 31%'),
  'shot_ev': ('Доказательства', 'Реестр утверждений: тип, сила A–D, источник'),
  'shot_opt': ('Варианты', 'Содержательно разные варианты и атака red team'),
  'gate': ('Six-pager', 'Документ комитета в форме 6 Pager защиты Gate 1', [
      ('Шапка и светофор', 'проект, фронтмен, гейт, дата ревью; готовность по проверкам'),
      ('Executive Summary', 'суть решения на половину страницы'),
      ('Press Release', 'как результат увидит пользователь'),
      ('FAQ 1–6', 'вопрос на английском и перевод; таблицы шаблона'),
      ('Прогноз Output / Input', 'по годам, с основаниями'),
      ('Blocking Risk и GATE2', 'риски, блокирующие запуск; дата следующей защиты через 60–120 дней')],
      'Линтер pfs check --six-pager проверяет структуру, таблицы, арифметику и язык.'),
  'pack': ('Финальный пакет', 'Одна команда pfs finish собирает всё для комитета', [
      ('PDF', 'Six-pager Gate 1, RU и EN'), ('XLSX', 'Юнит-экономика, рост, когорты, рынок'),
      ('DOCX', 'Отчёт со всеми приложениями'), ('HTML', 'Презентация 16:9')]),
  'nums': ('В цифрах', 'Что внутри агента', [('12', 'шагов'), ('3', 'точки решения человека'), ('102', 'навыка'), ('10', 'субагентов'),
      ('222', 'методические карты RU и EN'), ('5', 'хуков контроля'), ('999', 'автотестов'), ('0', 'внешних зависимостей')]),
  'reports': ('Отчёты', 'Готовые пакеты демо-прогонов на сайте', [
      ('Репетиторы онлайн', 'удержание: повторные записи 46% → 31% — прогон из видео'),
      ('Детская онлайн-школа', 'рост 2027: six-pager Gate 1 RU и EN, Excel'),
      ('Связь для близких', 'вывод на рынок: Gate 1 и прежняя форма FAQ')], 'strategyproduct.ru/#reports'),
  'end': ('Попробуйте', 'сами', ['strategyproduct.ru', 'github.com/Fighter90/product-factory-strategist-agent'],
          'Видео-обзор: strategyproduct.ru/assets/video/strategist-ru.mp4'),
 },
 'en': {
  'title': ['Product Factory Strategist', 'From a vague request to a strategy you can', 'verify',
            'An open-source AI agent for digital product leads · Claude Code · OpenCode · RU/EN'],
  'problem': ('The problem', 'A plain chat writes nice text about strategy', [
      ('Numbers without a source', 'A figure on a slide, and nobody knows where it came from'),
      ('Guesses passed off as facts', "A model's guess sounds as confident as data"),
      ('One option instead of a choice', 'No "keep as is" and no "shut it down"'),
      ('Nobody argues with the advice', 'Strong objections show up at the committee')]),
  'steps': ('The solution', 'Twelve steps from the request to the decision',
      [('intake', 'brief and goal'), ('sources', 'open sources'), ('research', 'plan and numbers'), ('discovery', 'segments, JTBD'),
       ('situation', 'known and unknown'), ('options', 'options and red team'), ('choice', 'pick an option'), ('strategy', 'product and comms'),
       ('validation', 'validation plan'), ('review', 'quality check'), ('decision', 'decision'), ('finish', 'final package')],
      'A person decides at three points: the brief, the option, the decision. In between the agent works on its own.', 'HUMAN DECIDES'),
  'run': ('How to run', 'The agent is a folder. Open it in Claude Code or OpenCode', [
      'git clone https://github.com/Fighter90/product-factory-strategist-agent.git', 'cd product-factory-strategist-agent && ./scripts/install.sh',
      'claude        # or: opencode'],
      ['Describe the task in plain words; the agent creates a project and guides you step by step.',
       'Every reply starts with "Step N/12 · step · what was done · what is next".',
       '"Stop", "refine the task", "rewrite section X", "build the six-pager" work at any time.',
       'State lives in files: a new chat resumes the same step.']),
  'shot_run': ('Real run', 'A run in Claude Code: tutors, repeat bookings fell from 46% to 31%'),
  'shot_ev': ('Evidence', 'Claims register: kind, grade A–D, source'),
  'shot_opt': ('Options', 'Genuinely different options and a red-team attack'),
  'gate': ('Six-pager', 'Committee document in the 6 Pager Gate 1 form', [
      ('Header and traffic light', 'project, front person, gate, review date; readiness from checks'),
      ('Executive Summary', 'the decision in half a page'),
      ('Press Release', 'how the user will see the result'),
      ('FAQ 1–6', 'English question with a translation; the template tables'),
      ('Output / Input forecast', 'by year, with the basis'),
      ('Blocking Risk and GATE2', 'risks that block the launch; next review in 60–120 days')],
      'The pfs check --six-pager linter checks structure, tables, arithmetic and language.'),
  'pack': ('Final package', 'One command, pfs finish, builds everything for the committee', [
      ('PDF', 'Six-pager Gate 1, RU and EN'), ('XLSX', 'Unit economics, growth, cohorts, market'),
      ('DOCX', 'Report with every appendix'), ('HTML', '16:9 presentation')]),
  'nums': ('By the numbers', 'What is inside the agent', [('12', 'steps'), ('3', 'human decision points'), ('102', 'skills'), ('10', 'subagents'),
      ('222', 'method cards in RU and EN'), ('5', 'control hooks'), ('999', 'automated tests'), ('0', 'external dependencies')]),
  'reports': ('Reports', 'Finished demo packages on the site', [
      ('Online tutors', 'retention: repeat bookings 46% → 31% — the run from the video'),
      ('Kids coding school', 'growth 2027: six-pager Gate 1 RU and EN, Excel'),
      ('Connection for family', 'market entry: Gate 1 and the earlier FAQ form')], 'strategyproduct.ru/en/#reports'),
  'end': ('Try it', 'yourself', ['strategyproduct.ru/en', 'github.com/Fighter90/product-factory-strategist-agent'],
          'Video overview: strategyproduct.ru/assets/video/strategist-en.mp4'),
 }}

def bg(slide):
    f = slide.background.fill; f.solid(); f.fore_color.rgb = BG
    g = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, W, px(8))
    g.fill.solid(); g.fill.fore_color.rgb = ACC; g.line.fill.background(); g.shadow.inherit = False

def tb(slide, x, y, w, h, text, size, color=TEXT, bold=False, font='Inter', align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    s = slide.shapes.add_textbox(px(x), px(y), px(w), px(h)); tf = s.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0; tf.vertical_anchor = anchor
    lines = text if isinstance(text, list) else [text]
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph(); p.alignment = align
        r = p.add_run(); r.text = ln; r.font.size = Pt(size); r.font.color.rgb = color; r.font.bold = bold; r.font.name = font
    return s

def card(slide, x, y, w, h, fill=CARD, line=LINE):
    c = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, px(x), px(y), px(w), px(h))
    c.adjustments[0] = 0.08; c.fill.solid(); c.fill.fore_color.rgb = fill; c.line.color.rgb = line; c.line.width = Pt(0.75)
    c.shadow.inherit = False
    return c

def head(slide, ch, title, n, total):
    tb(slide, 110, 80, 1500, 40, ch.upper(), 14, ACC, True)
    tb(slide, 110, 125, 1700, 160, title, 36, STRONG, True, 'Inter Display')
    tb(slide, 1700, 1010, 120, 30, f'{n} / {total}', 11, MUTED, align=PP_ALIGN.RIGHT)
    tb(slide, 110, 1010, 900, 30, 'strategyproduct.ru', 11, MUTED)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--lang', default='ru'); ap.add_argument('--out'); ap.add_argument('--shots')
    a = ap.parse_args(); L = T[a.lang]; shots = Path(a.shots) if a.shots else None
    prs = Presentation(); prs.slide_width = W; prs.slide_height = H; blank = prs.slide_layouts[6]
    total = 12; n = 0
    def new():
        nonlocal n; n += 1; s = prs.slides.add_slide(blank); bg(s); return s
    # 1 title
    s = new(); t = L['title']
    tb(s, 110, 90, 1200, 50, t[0], 20, STRONG, True)
    tb(s, 110, 260, 1500, 300, t[1], 54, STRONG, True, 'Inter Display')
    hl = card(s, 110, 590, 100 + 62 * len(t[2]), 130, ACC, ACC)
    tf = hl.text_frame; tf.margin_left = px(24); p = tf.paragraphs[0]; r = p.add_run(); r.text = t[2]
    r.font.size = Pt(54); r.font.bold = True; r.font.color.rgb = INK; r.font.name = 'Inter Display'
    tb(s, 110, 790, 1600, 60, t[3], 20, TEXT)
    # 2 problem
    ch, title, items = L['problem']; s = new(); head(s, ch, title, n, total)
    for i, (a1, b1) in enumerate(items):
        x = 110 + (i % 2) * 860; y = 340 + (i // 2) * 270; card(s, x, y, 820, 230)
        x1 = card(s, x + 36, y + 40, 70, 70, RGBColor(0x3A, 0x1D, 0x18), RGBColor(0x3A, 0x1D, 0x18))
        tb(s, x + 36, y + 40, 70, 70, '✕', 26, RGBColor(0xE0, 0x6C, 0x5C), True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        tb(s, x + 140, y + 38, 650, 60, a1, 18, STRONG, True); tb(s, x + 140, y + 110, 650, 100, b1, 16, MUTED)
    # 3 steps
    ch, title, steps, note, human = L['steps']; s = new(); head(s, ch, title, n, total)
    for i, (nm, ds) in enumerate(steps):
        x = 110 + (i % 6) * 287; y = 330 + (i // 6) * 260; hum = i in (0, 6, 10)
        card(s, x, y, 262, 220, RGBColor(0x24, 0x1A, 0x12) if hum else CARD, ACC if hum else LINE)
        tb(s, x + 24, y + 22, 100, 60, str(i + 1), 30, ACC if hum else MUTED, True, 'Inter Display')
        tb(s, x + 24, y + 92, 230, 40, nm, 19, STRONG, True); tb(s, x + 24, y + 134, 220, 70, ds, 14, MUTED)
        if hum: tb(s, x + 120, y + 30, 130, 30, human, 9, ACC, True, align=PP_ALIGN.RIGHT)
    tb(s, 110, 900, 1700, 60, note, 18, TEXT)
    # 4 how to run
    ch, title, cmds, tips = L['run']; s = new(); head(s, ch, title, n, total)
    card(s, 110, 320, 1700, 250, RGBColor(0x10, 0x0F, 0x0E))
    tb(s, 150, 350, 1640, 200, ['$ ' + c for c in cmds], 18, STRONG, False, 'JetBrains Mono')
    for i, tip in enumerate(tips):
        y = 620 + i * 86; card(s, 110, y + 6, 18, 18, ACC, ACC); tb(s, 150, y, 1650, 60, tip, 19, TEXT)
    # 5-7 screenshots from the video
    for key, still in (('shot_run', 'run'), ('shot_ev', 'evidence'), ('shot_opt', 'options')):
        ch, title = L[key]; s = new(); head(s, ch, title, n, total)
        img = shots / f'{still}.png' if shots else None
        if img and img.exists():
            from PIL import Image
            im = Image.open(img); top = 0 if still == 'run' else 300
            crop = img.with_name(img.stem + '_crop.png'); im.crop((0, top, 1920, 1080)).save(crop)
            hh = 1500 * (1080 - top) / 1920
            s.shapes.add_picture(str(crop), px(210), px(300), px(1500), px(hh))
    # 8 gate
    ch, title, items, note = L['gate']; s = new(); head(s, ch, title, n, total)
    for i, (a1, b1) in enumerate(items):
        x = 110 + (i % 3) * 573; y = 320 + (i // 3) * 270; card(s, x, y, 548, 240)
        tb(s, x + 30, y + 26, 490, 50, a1, 19, ACC, True); tb(s, x + 30, y + 104, 490, 120, b1, 16, TEXT)
    tb(s, 110, 900, 1700, 50, note, 17, MUTED)
    # 9 package
    ch, title, items = L['pack']; s = new(); head(s, ch, title, n, total)
    cols = [ACC, GREEN, RGBColor(0x7F, 0xA7, 0xE8), RGBColor(0xA7, 0x8B, 0xFA)]
    for i, (ext, d) in enumerate(items):
        x = 110 + i * 430; card(s, x, 340, 400, 420)
        e = card(s, x + 36, 380, 130, 130, cols[i], cols[i])
        tb(s, x + 36, 380, 130, 130, ext, 22, INK, True, 'JetBrains Mono', PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
        tb(s, x + 36, 560, 340, 160, d, 21, STRONG, True)
    # 10 numbers
    ch, title, items = L['nums']; s = new(); head(s, ch, title, n, total)
    for i, (v, k) in enumerate(items):
        x = 110 + (i % 4) * 430; y = 320 + (i // 4) * 300; card(s, x, y, 400, 270)
        tb(s, x + 34, y + 30, 340, 120, v, 54, ACC if i < 2 else STRONG, True, 'Inter Display'); tb(s, x + 34, y + 170, 340, 80, k, 17, MUTED)
    # 11 reports
    ch, title, items, link = L['reports']; s = new(); head(s, ch, title, n, total)
    for i, (a1, b1) in enumerate(items):
        y = 320 + i * 190; card(s, 110, y, 1700, 160)
        tb(s, 150, y + 30, 600, 50, a1, 24, STRONG, True); tb(s, 150, y + 86, 1600, 50, b1, 18, MUTED)
    tb(s, 110, 900, 1700, 50, link, 20, ACC, True)
    # 12 end
    ch, word, links, video = L['end']; s = new()
    tb(s, 110, 90, 1200, 50, L['title'][0], 20, STRONG, True)
    tb(s, 110, 300, 900, 140, ch, 64, STRONG, True, 'Inter Display')
    hl = card(s, 110, 450, 100 + 66 * len(word), 140, ACC, ACC)
    tf = hl.text_frame; p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER; r = p.add_run(); r.text = word
    r.font.size = Pt(60); r.font.bold = True; r.font.color.rgb = INK; r.font.name = 'Inter Display'
    tb(s, 110, 650, 1700, 140, links, 26, ACC, True)
    tb(s, 110, 830, 1700, 50, video, 18, MUTED)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True); prs.save(a.out); print('ok', a.out, n, 'slides')

if __name__ == '__main__':
    main()
