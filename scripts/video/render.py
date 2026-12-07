#!/usr/bin/env python3
"""Покадровый рендер сцен scenes.html в Chromium и сборка mp4.

python3 render.py --data build/data_ru.json --timeline build/timeline_ru.json --out out/strategist-ru.mp4 [--fps 30] [--only intro]
timeline: [{"scene":"intro","dur":7.2,"audio":"build/aud_ru/00.wav"}, ...]
Подряд идущие сегменты одной сцены рендерятся как одна сцена с непрерывным временем.
"""
import argparse, json, os, shutil, subprocess, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--data', required=True); ap.add_argument('--timeline', required=True)
    ap.add_argument('--out', required=True); ap.add_argument('--fps', type=int, default=30)
    ap.add_argument('--only'); ap.add_argument('--stills', help='папка для контрольных кадров (по одному на сцену)')
    ap.add_argument('--music', help='фоновая подложка wav')
    a = ap.parse_args()
    data = json.load(open(a.data)); tl = json.load(open(a.timeline))
    sw = HERE / 'swarm'
    if not sw.is_dir():  # фон интро и финала — кадры hero-видео сайта
        src = Path(os.environ.get('SWARM_VIDEO', HERE.parents[1] / 'site' / 'assets' / 'hero-swarm-2.mp4'))
        sw.mkdir(); subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', str(src), '-vf', 'fps=30,scale=1280:-2',
                                    '-q:v', '4', str(sw / 's_%04d.jpg')], check=True)
    # merge consecutive same-scene segments
    blocks = []
    for seg in tl:
        if blocks and blocks[-1]['scene'] == seg['scene']:
            blocks[-1]['dur'] += seg['dur']; blocks[-1]['segs'].append(seg)
        else:
            blocks.append({'scene': seg['scene'], 'dur': seg['dur'], 'segs': [seg]})
    if a.only: blocks = [b for b in blocks if b['scene'] == a.only]
    frames = Path(a.out).with_suffix('.frames'); shutil.rmtree(frames, ignore_errors=True); frames.mkdir(parents=True)
    n = 0
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path=os.environ.get('CHROME', '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome')); pg = br.new_page(viewport={'width': 1920, 'height': 1080})
        pg.goto((HERE / 'scenes.html').as_uri()); pg.evaluate('d=>init(d)', data)
        pg.wait_for_timeout(300)
        for b in blocks:
            nf = int(round(b['dur'] * a.fps))
            idxs = range(nf) if not a.stills else [int(nf * float(os.environ.get("STILL_AT", "0.85")))]
            for i in idxs:
                t = i / a.fps
                pg.evaluate('([id,t,d])=>setFrame(id,t,d)', [b['scene'], t, b['dur']])
                if a.stills:
                    pg.screenshot(path=str(Path(a.stills) / f"{b['scene']}.png")); continue
                pg.screenshot(path=str(frames / f'{n:06d}.jpg'), type='jpeg', quality=90); n += 1
        br.close()
    if a.stills: return
    # audio: concat segments with exact durations (pad/trim each)
    parts = []; filt = []
    for k, seg in enumerate([s for b in blocks for s in b['segs']]):
        ap_ = Path(seg['audio']); ap_ = ap_ if ap_.is_absolute() else Path(a.timeline).parent / ap_
        parts += ['-i', str(ap_)]
        filt.append(f"[{k+1}:a]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:{seg['dur']:.3f},asetpts=N/SR/TB[a{k}]")
    cnt = len(filt)
    fc = ';'.join(filt) + ';' + ''.join(f'[a{k}]' for k in range(cnt)) + f'concat=n={cnt}:v=0:a=1[voice]'
    inputs = ['-framerate', str(a.fps), '-i', str(frames / '%06d.jpg')] + parts
    if a.music:
        inputs += ['-stream_loop', '-1', '-i', a.music]
        fc += f';[{cnt+1}:a]volume=0.10,aresample=48000,afade=t=in:d=2[m];[voice][m]amix=inputs=2:duration=first:normalize=0,afade=t=out:st={max(0,sum(b["dur"] for b in blocks)-2.5):.2f}:d=2.5[aout]'
        amap = '[aout]'
    else:
        amap = '[voice]'
    cmd = ['ffmpeg', '-loglevel', 'error', '-y'] + inputs + ['-filter_complex', fc, '-map', '0:v', '-map', amap,
           '-c:v', 'libx264', '-preset', 'slow', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k',
           '-movflags', '+faststart', '-shortest', a.out]
    subprocess.run(cmd, check=True)
    shutil.rmtree(frames)
    # субтитры SRT по сегментам озвучки
    def ts(x):
        h, r = divmod(x, 3600); m, s_ = divmod(r, 60)
        return f"{int(h):02d}:{int(m):02d}:{int(s_):02d},{int((s_ % 1) * 1000):03d}"
    t0 = 0.0; srt = []
    for k, seg in enumerate([s for b in blocks for s in b['segs']], 1):
        if seg.get('text'):
            srt.append(f"{k}\n{ts(t0 + 0.2)} --> {ts(t0 + seg['dur'] - 0.3)}\n{seg['text']}\n")
        t0 += seg['dur']
    Path(a.out).with_suffix('.srt').write_text('\n'.join(srt), encoding='utf-8')
    print('ok', a.out, n, 'frames')

if __name__ == '__main__':
    main()
