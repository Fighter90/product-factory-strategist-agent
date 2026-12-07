# Видео-обзор агента

Конвейер собирает ролик из **реального прогона** агента в Claude Code. Всё на Python и HTML, сборка — ffmpeg.

```bash
# 1. прогон (macOS или Linux с Claude Code)
PFS_AUTOPILOT=1 claude -p "<задача>" --output-format stream-json --verbose > build/run_ru.jsonl
# 2. данные сцен: события прогона, утверждения, варианты, страницы six-pager
python3 scripts/video/prepare.py --lang ru --run build/run_ru.jsonl --project projects/<slug> \
  --text scripts/video/text/ru.json --numbers scripts/video/numbers.json --out build/data_ru.json --prompt "<задача>"
# 3. озвучка и тайм-лайн. RU — нейросетевой голос Silero v5 (ударения: «+» перед ударной гласной),
#    модель: curl -LO https://models.silero.ai/models/tts/ru/v5_ru.pt; pip install torch numpy soundfile omegaconf scipy
python3 scripts/video/tts_silero.py --model v5_ru.pt --narr scripts/video/narr/ru_silero.json --vars build/vars_ru.json \
  --out build/aud_ru --speaker xenia
#    EN — macOS say
python3 scripts/video/tts.py --lang en --narr scripts/video/narr/en.json --vars build/vars_en.json --out build/aud_en
# 4. кадры 1920×1080 в Chromium (Playwright) + звук → mp4 и субтитры .srt
python3 scripts/video/render.py --data build/data_ru.json --timeline build/aud_ru/timeline.json --out out/strategist-ru.mp4
# 5. обложка и презентация
python3 scripts/video/cover.py --lang ru --shot build/stills/run.png --out out/strategist-ru-cover.jpg
python3 scripts/video/deck.py --lang ru --shots build/stills --out docs/presentation/Strategist_RU.pptx
```

Сцены — `scenes.html` (интро, проблема, 12 шагов, прогон в терминале, доказательства, варианты, отчёты, цифры, финал),
тексты экранов — `text/{ru,en}.json`, озвучка — `narr/{ru,en}.json`. Фон интро — кадры `site/assets/hero-swarm-2.mp4`.
