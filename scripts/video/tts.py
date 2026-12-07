#!/usr/bin/env python3
"""Озвучка сегментов на macOS (`say`) и тайм-лайн для render.py.
python3 tts.py --lang ru --narr narr/ru.json --vars build/vars.json --out build/aud_ru
→ build/aud_ru/NN.wav и build/aud_ru/timeline.json ([{scene, dur, audio, text}])
"""
import argparse, json, subprocess
from pathlib import Path
VOICE = {'ru': ('Milena', 172), 'en': ('Samantha', 178)}
PAD = {'intro': 1.2, 'outro': 1.6}
ap = argparse.ArgumentParser()
for k in ('lang', 'narr', 'vars', 'out'): ap.add_argument('--' + k)
a = ap.parse_args()
segs = json.load(open(a.narr, encoding='utf-8')); vs = json.load(open(a.vars, encoding='utf-8')) if a.vars else {}
out = Path(a.out); out.mkdir(parents=True, exist_ok=True); voice, rate = VOICE[a.lang]; tl = []
for i, (scene, text) in enumerate(segs):
    for k, v in vs.items(): text = text.replace('{' + k + '}', str(v))
    aiff = out / f'{i:02d}.aiff'; wav = out / f'{i:02d}.wav'
    subprocess.run(['say', '-v', voice, '-r', str(rate), '-o', str(aiff), text], check=True)
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', str(aiff), '-ar', '48000', str(wav)], check=True); aiff.unlink()
    d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(wav)],
                             capture_output=True, text=True).stdout)
    tl.append({'scene': scene, 'dur': round(d + PAD.get(scene, 0.7), 2), 'audio': wav.name, 'text': text})
(out / 'timeline.json').write_text(json.dumps(tl, ensure_ascii=False, indent=1), encoding='utf-8')
print('ok', len(tl), 'segments', round(sum(x['dur'] for x in tl), 1), 's')
