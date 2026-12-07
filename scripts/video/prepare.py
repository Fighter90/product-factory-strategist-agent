#!/usr/bin/env python3
"""Данные для сцен видео из реального прогона (stream-json Claude Code) и артефактов проекта.

python3 prepare.py --lang ru --run run.jsonl --project projects/<slug> --text text/ru.json --out build/data_ru.json
"""
import argparse, json, re, subprocess, sys
from datetime import datetime
from pathlib import Path

TAG = re.compile(r'\s*\[(?:C|S)\d{3}\](?:,\s*)?')

def clean(s): return re.sub(r'\s+', ' ', TAG.sub('', s or '')).strip()

def short(s, n):
    s = re.sub(r'-Users-[^-/\s]+-', '-', re.sub(r'/Users/[^/\s]+/', '~/', clean(s)))
    return s if len(s) <= n else s[:n - 1].rstrip(' ,.;:—') + '…'

def ts(x):
    try: return datetime.fromisoformat(x.replace('Z', '+00:00')).timestamp()
    except Exception: return None

def tool_label(name, inp, root):
    if name == 'Bash':
        full = inp.get('command', '').replace('python3 -m tools.pfs', 'pfs')
        full = re.sub(r'pf\(\)\s*\{[^}]*\}\s*;?', '', full)
        segs = [x.strip() for x in re.split(r'\n|&&|;', full) if x.strip()]
        segs = [re.sub(r'^pf\s', 'pfs ', x) for x in segs if not re.match(r'^(cd|P=|export|source)\b', x)]
        c = next((x for x in segs if x.startswith('pfs ')), segs[0] if segs else '')
        c = c.replace(str(root) + '/', '')
        c = re.sub(r'/Users/[^/\s]+/', '~/', c)
        return 'Bash', c
    if name in ('Write', 'Edit', 'Read'):
        p = inp.get('file_path', '')
        m = re.search(r'projects/[^/]+/(.+)$', p)
        return name, m.group(1) if m else Path(p).name
    if name == 'WebSearch': return 'WebSearch', inp.get('query', '')
    if name == 'WebFetch': return 'WebFetch', re.sub(r'^https?://', '', inp.get('url', ''))[:70]
    if name in ('Agent', 'Task'): return 'Agent', f"{inp.get('subagent_type', '')}: {inp.get('description', '')}"
    if name == 'Skill': return 'Skill', inp.get('skill', '')
    return None, None

def parse_run(path, prompt):
    rows = [json.loads(l) for l in open(path, encoding='utf-8') if l.strip()]
    root = ''
    for d in rows:
        if d.get('type') == 'system' and d.get('subtype') == 'init': root = d.get('cwd', '')
    ev = [{'kind': 'user', 'text': prompt, 'w': 6, 'time': None}]
    pend = {}
    t0 = None; last_t = None; idle = 0.0; raw_last = None
    for d in rows:
        t = ts(d.get('timestamp', '')) if d.get('timestamp') else None
        if t:
            if raw_last and t - raw_last > 1200: idle += t - raw_last  # пауза (лимит/ожидание) не считается временем работы
            raw_last = t; t -= idle
            t0 = t0 or t; last_t = t
        if d.get('type') == 'assistant':
            for c in d['message']['content']:
                if c['type'] == 'text' and c['text'].strip():
                    ln = c['text'].strip().split('\n')[0]
                    if re.search(r'на диске|места на диск|место освобожд|disk space|no space|disk is full|ENOSPC|лимит|rate limit', ln, re.I):
                        m = re.match(r'(\**(?:Шаг|Step) \d+/12\**\s*·\s*\w+)', ln)  # шаг сохраняем, служебный хвост убираем
                        if not m: continue
                        ln = m.group(1)
                    ev.append({'kind': 'ai', 'text': short(ln, 170), 'w': 4, 'time': last_t})
                elif c['type'] == 'tool_use':
                    tn, lab = tool_label(c['name'], c['input'], root)
                    if not tn: continue
                    keep = tn != 'Bash' or (lab.startswith('pfs ') and '--help' not in lab and '$' not in lab and '/tmp/' not in lab)
                    if tn == 'Bash': lab = re.sub(r'\s*\d?>&\d|\s*2>/dev/null', '', re.split(r'\s*(?:&&|\|\||;|\|)\s*', lab)[0])
                    if tn == 'Read': keep = False
                    if keep:
                        e = {'kind': 'tool', 'tool': tn, 'text': short(lab, 96), 'w': 1.2, 'time': last_t}
                        ev.append(e); pend[c['id']] = e
        elif d.get('type') == 'user':
            cont = d['message'].get('content')
            if not isinstance(cont, list): continue
            for c in cont:
                if c.get('type') != 'tool_result' or c.get('tool_use_id') not in pend: continue
                r = c.get('content'); r = r if isinstance(r, str) else ' '.join(x.get('text', '') for x in r if isinstance(x, dict))
                lines = [x for x in r.strip().split('\n') if x.strip() and not re.match(r'\s*[dl-][rwx-]{9}', x) and not x.lstrip().startswith(('[Subagent', 'Exit code', '{', '|', '```', 'Async agent', 'agentId', '<', 'Output too large'))]
                e = pend.pop(c['tool_use_id'])
                if re.search(r'ENOSPC|disk is full|/dev/disk|No space left', r):
                    if e in ev: ev.remove(e)
                    continue
                if lines and e['tool'] in ('Bash', 'Agent'):
                    ev.append({'kind': 'res', 'text': short(lines[0], 100), 'w': .7, 'time': t, 'raw': r})
    # counters & steps
    tot = sum(e['w'] for e in ev); acc = 0; src = cl = 0; marks = []; ctr = []
    for e in ev:
        e['at'] = round(acc / tot, 5); acc += e['w']
        m = re.search(r'(?:Шаг|Step) (\d+)/12', e['text'])
        if e['kind'] == 'ai' and m: marks.append({'at': e['at'], 'step': int(m.group(1))})
        raw = e.get('raw', '') if e['kind'] == 'res' else ''
        for s in re.findall(r'\bS(\d{3})\b', raw): src = max(src, int(s))
        for s in re.findall(r'\bC(\d{3})\b', raw): cl = max(cl, int(s))
        mins = int(((e['time'] or t0 or 0) - (t0 or 0)) / 60) if t0 else 0
        ctr.append({'at': e['at'], 'src': src, 'claims': cl, 'min': max(mins, 0)})
    if marks and marks[-1]['step'] < 12: marks.append({'at': 0.985, 'step': 12})
    total_min = int(((last_t or 0) - (t0 or 0)) / 60) if t0 else 0
    for e in ev: e.pop('raw', None); e.pop('time', None); e.pop('w', None)
    return {'events': ev, 'stepmarks': marks, 'counters': ctr, 'minutes': total_min,
            'title': 'claude — ' + (Path(root).name or 'product-factory-strategist-agent')}

def pick_claims(pdir, n=6):
    cs = [json.loads(l) for l in open(pdir / 'claims.jsonl', encoding='utf-8') if l.strip()]
    cs = [c for c in cs if c.get('status', 'active') == 'active' and len(c.get('text', '')) < 150
          and not re.search(r'авито|avito|мегафон|megafon|вшэ|hse|ниу', c.get('text', ''), re.I)]
    want = ['fact', 'fact', 'hypothesis', 'inference', 'forecast', 'assumption']
    out = []
    for k in want:
        pool = [c for c in cs if c['kind'] == k and c not in out]
        if k == 'fact': pool.sort(key=lambda c: (c.get('grade') or 'Z'))
        if pool: out.append(pool[0])
    for c in cs:
        if len(out) >= n: break
        if c not in out: out.append(c)
    return [{'id': c['id'], 'kind': c['kind'], 'grade': c.get('grade'), 'text': short(c['text'], 120),
             'src': ','.join(c.get('sources') or []) or ','.join((c.get('derived_from') or [])[:2])} for c in out[:n]]

def parse_options(pdir):
    md = (pdir / 'outputs' / '03_options.md').read_text(encoding='utf-8')
    opts = []
    for m in re.finditer(r'^## (?:Вариант|Option) ([A-H])[:.]?\s*(?:—\s*)?(.+?)\n(.*?)(?=^## )', md + '\n## ', re.S | re.M):
        body = m.group(3)
        first = next((l for l in body.split('\n') if l.startswith('**')), '')
        desc = re.sub(r'^\*\*[^*]+\*\*\s*', '', first)
        opts.append({'label': m.group(1), 'title': short(m.group(2), 60), 'desc': short(desc, 110)})
    rec = re.search(r'^## (?:Рекомендация|Recommendation)\s*\n+(.+)', md, re.M)
    r = rec.group(1) if rec else ''
    mm = re.search(r'(?:[Вв]ариант|[Oo]ption) ([A-H])\b', r)
    for o in opts: o['rec'] = bool(mm and o['label'] == mm.group(1))
    rt = re.search(r'^## [^\n]*red[ -]team[^\n]*\n+- (.+)', md, re.M | re.I)
    if len(opts) > 4:  # оставить рекомендованный, «как есть», «закрыть» и до двух других
        keep = [o for o in opts if o['rec'] or o['label'] == 'A' or re.search(r'Закрыть|Свернуть|Shut|Close|Wind', o['title'], re.I)]
        rest = [o for o in opts if o not in keep][:max(0, 4 - len(keep))]
        opts = sorted(keep + rest, key=lambda o: o['label'])
    return opts, short(re.sub(r'\*\*|\s*\[[CS]\d{3}\]', '', rt.group(1)) if rt else '', 230)

def render_pages(pdf, outdir, pages, labels):
    outdir.mkdir(parents=True, exist_ok=True); res = []
    for p, lab in zip(pages, labels):
        base = outdir / f'p{p}'
        subprocess.run(['pdftoppm', '-f', str(p), '-l', str(p), '-r', '110', '-png', '-singlefile', str(pdf), str(base)], check=True)
        res.append({'img': str(base) + '.png', 'label': lab})
    return res

def parse_install(log, lang):
    raw = [l.rstrip() for l in open(log, encoding='utf-8') if l.strip()]
    skip = ('warning:', 'HTTPS:', 'real', 'user', 'sys', 'usage:', '{new', 'Resolved', 'Prepared', 'Installed 1 package', 'Building', 'Built')
    lines = [l for l in raw if not l.strip().startswith(skip)]
    ev = [{'kind': 'cmd', 'text': 'git clone https://github.com/Fighter90/product-factory-strategist-agent.git', 'w': 5},
          {'kind': 'out', 'text': lines[0] if lines and lines[0].startswith('Cloning') else "Cloning into 'product-factory-strategist-agent'...", 'w': 1},
          {'kind': 'cmd', 'text': 'cd product-factory-strategist-agent && ./scripts/install.sh' + (' --lang en' if lang == 'en' else ''), 'w': 5}]
    for l in lines[1:]:
        if l.startswith(('Cloning', 'Готово', 'Done:')): continue
        ev.append({'kind': 'out', 'text': short(l.replace('/tmp/inst/', '~/'), 96), 'w': 1.6 if l.startswith(('→', '✓')) else 0.9})
    ev.append({'kind': 'cmd', 'text': 'claude', 'w': 4})
    tot = sum(e['w'] for e in ev); acc = 0; marks = []
    for e in ev:
        e['at'] = round(acc / tot, 5); acc += e.pop('w')
        m = re.match(r'→ (\d)/4', e['text'])
        if m: marks.append({'at': e['at'], 'step': int(m.group(1))})
    return {'events': ev, 'marks': marks}

def main():
    ap = argparse.ArgumentParser()
    for k in ('lang', 'run', 'project', 'text', 'out', 'prompt'): ap.add_argument('--' + k)
    ap.add_argument('--pages', default='1,2,3,5'); ap.add_argument('--labels', default='')
    ap.add_argument('--numbers', required=True); ap.add_argument('--install'); ap.add_argument('--example', default='1,2,3,4,5,6')
    a = ap.parse_args()
    pdir = Path(a.project); L = json.load(open(a.text, encoding='utf-8'))
    run = parse_run(a.run, a.prompt)
    if a.lang == 'en':  # EN-видео: строки CLI, напечатанные по-русски до исправления i18n, не показываем
        run['events'] = [e for e in run['events'] if not re.search(r'[А-Яа-яЁё]', e['text'])]
    claims = pick_claims(pdir); opts, rt = parse_options(pdir)
    pdf = pdir / 'outputs' / ('SIX_PAGER.pdf' if a.lang == 'ru' else 'SIX_PAGER_EN.pdf')
    if not pdf.exists(): pdf = pdir / 'outputs' / 'SIX_PAGER.pdf'
    pages = render_pages(pdf, Path(a.out).parent / f'pages_{a.lang}', [int(x) for x in a.pages.split(',')], a.labels.split('|'))
    nums = json.load(open(a.numbers, encoding='utf-8'))[a.lang]
    nums = [[str(v).replace('{MIN}', str(run['minutes'])), k] for v, k in nums]
    exd = Path(a.out).parent / f'example_{a.lang}'; exd.mkdir(parents=True, exist_ok=True); example = []
    for p in [int(x) for x in a.example.split(',')]:
        base = exd / f'e{p}'
        r = subprocess.run(['pdftoppm', '-f', str(p), '-l', str(p), '-r', '120', '-png', '-singlefile', str(pdf), str(base)])
        if r.returncode == 0 and Path(str(base) + '.png').exists(): example.append(str(base) + '.png')
    inst = parse_install(a.install, a.lang) if a.install else {'events': [], 'marks': []}
    data = {'install': inst, 'example': example, 'lang': a.lang, 'L': L, 'run': run, 'claims': claims, 'options': opts, 'redteam': rt, 'pages': pages, 'numbers': nums}
    Path(a.out).write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding='utf-8')
    print('events', len(run['events']), 'steps', run['stepmarks'][-1:] if run['stepmarks'] else None, 'claims', len(claims), 'options', len(opts), 'minutes', run['minutes'])

if __name__ == '__main__':
    main()
