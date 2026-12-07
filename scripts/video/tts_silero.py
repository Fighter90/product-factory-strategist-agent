#!/usr/bin/env python3
"""Нейросетевая русская озвучка (Silero TTS v5, голос xenia): ударения и ё ставятся моделью, «+» перед гласной — ручное ударение.
python3 tts_silero.py --model v5_ru.pt --narr narr/ru_silero.json --vars build/vars_ru.json --out build/aud_ru --speaker xenia
Пишет NN.wav и timeline.json в том же формате, что tts.py ([{scene, dur, audio, text}])."""
import argparse, json, re
from pathlib import Path
import torch, soundfile as sf, numpy as np
PAD = {'intro': 1.2, 'outro': 1.6}
ap = argparse.ArgumentParser()
for k in ('model', 'narr', 'vars', 'out'): ap.add_argument('--' + k)
ap.add_argument('--speaker', default='xenia'); ap.add_argument('--rate', default='medium')
a = ap.parse_args()
m = torch.package.PackageImporter(a.model).load_pickle('tts_models', 'model'); m.to('cpu')
segs = json.load(open(a.narr, encoding='utf-8')); vs = json.load(open(a.vars, encoding='utf-8')) if a.vars else {}
out = Path(a.out); out.mkdir(parents=True, exist_ok=True); tl = []
for i, (scene, text) in enumerate(segs):
    for k, v in vs.items(): text = text.replace('{' + k + '}', str(v))
    parts = []  # по предложениям с паузами: естественнее интонация и нет обрезки длинных фраз
    for s in re.split(r'(?<=[.!?])\s+', text.strip()):
        audio = m.apply_tts(text=s, speaker=a.speaker, sample_rate=48000, put_accent=True, put_yo=True,
                            put_stress_homo=True, put_yo_homo=True).numpy()
        parts += [audio, np.zeros(int(48000 * 0.32), dtype=audio.dtype)]
    wav = out / f'{i:02d}.wav'; data = np.concatenate(parts[:-1]); sf.write(wav, data, 48000)
    d = len(data) / 48000
    tl.append({'scene': scene, 'dur': round(d + PAD.get(scene, 0.7), 2), 'audio': wav.name, 'text': text.replace('+', '')})
(out / 'timeline.json').write_text(json.dumps(tl, ensure_ascii=False, indent=1), encoding='utf-8')
print('ok', len(tl), 'segments', round(sum(x['dur'] for x in tl), 1), 's')
