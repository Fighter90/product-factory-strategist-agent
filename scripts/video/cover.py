#!/usr/bin/env python3
"""Обложка видео 1280×720 (и 2560×1440 для превью). python3 cover.py --lang ru --shot build/stills/run.png --out out/cover-ru.jpg"""
import argparse, os
from pathlib import Path
from playwright.sync_api import sync_playwright
C = {'ru': {'name': 'Стратег Фабрики продуктов', 'h': 'Стратегия,<br>которую можно<br><span class="hl">проверить</span>',
            'sub': 'Реальный прогон ИИ-агента в Claude Code', 'url': 'strategyproduct.ru', 'badge': 'Six-pager Gate 1'},
     'en': {'name': 'Product Factory Strategist', 'h': 'A strategy<br>you can<br><span class="hl">verify</span>',
            'sub': 'A real AI agent run in Claude Code', 'url': 'strategyproduct.ru', 'badge': 'Six-pager Gate 1'}}
ap = argparse.ArgumentParser(); ap.add_argument('--lang'); ap.add_argument('--shot'); ap.add_argument('--out'); ap.add_argument('--scale', type=float, default=1)
a = ap.parse_args(); c = dict(C[a.lang]); c['shot'] = Path(a.shot).resolve().as_uri()
with sync_playwright() as p:
    br = p.chromium.launch(executable_path=os.environ.get('CHROME', '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome'))
    pg = br.new_page(viewport={'width': 1280, 'height': 720}, device_scale_factor=a.scale)
    pg.goto((Path(__file__).resolve().parent / 'cover.html').as_uri()); pg.evaluate('c=>setCover(c)', c); pg.wait_for_timeout(200)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    pg.screenshot(path=a.out, type='jpeg', quality=92); br.close()
print('ok', a.out)
