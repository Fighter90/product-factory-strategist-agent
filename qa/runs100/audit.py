import os,tempfile,json,re,sys,pathlib,zipfile,html,subprocess,hashlib
sys.path.insert(0,str(pathlib.Path(__file__).parent)); import recalc
W=pathlib.Path(os.environ.get('RUNS100_DIR',tempfile.gettempdir()+'/pfs-runs100'))/'w'; ns=re.compile(r'<[^>]+>')
JUNK=[(r'(?<![\w\'"])None(?![\w\'"])','None'),(r'\bnan\b','nan'),(r'undefined','undefined'),(r'Traceback','Traceback'),(r'<!--(?! no-tag)','html-комментарий'),(r'\{\w+\}','неподставленный {…}'),(r'EN draft — pending','EN draft'),(r'Слот \(заполните\)','слот'),(r'проставьте теги|put \[C###\] tags','нет источников'),(r'[  ]{3,}\S+\ufffd|\ufffd','битый символ')]
def dtext(p):
    z=zipfile.ZipFile(p); x=z.read('word/document.xml').decode(); import xml.dom.minidom as m; m.parseString(x.encode())
    for n in z.namelist():
        if n.endswith('.xml') or n.endswith('.rels'): m.parseString(z.read(n))
    paras=[html.unescape(''.join(re.findall(r'<w:t(?: [^>]*)?>([^<]*)</w:t>',q))) for q in re.findall(r'<w:p[ >].*?</w:p>',x,re.S)]
    return x,paras
norm=lambda s:re.sub(r'[\W_]+','',s,flags=re.U).lower()
def mdplain(t):
    t=re.sub(r'<!--.*?-->','',t,flags=re.S); t=re.sub(r'\[([^\]]+)\]\((?:[^)]+)\)',r'\1',t); t=re.sub(r'^\s*\|?[-:| ]+\|\s*$','',t,flags=re.M); return re.sub(r'[*`_>#|~]',' ',t)
def tables(md):
    out=[];cur=[]
    code=False
    for i,l in enumerate(md.splitlines(),1):
        if l.startswith('```'): code=not code
        if not code and l.lstrip().startswith('|'): cur.append((i,l))
        elif cur: out.append(cur);cur=[]
    if cur: out.append(cur)
    return out
cells=lambda l:len(re.split(r'(?<!\\)\|',l.strip().strip('|')))
def audit(d):
    M=json.load(open(d/'meta.json')); L=M['lang']; en=L=='en'; pd=d/'p'/M['slug']; O=pd/'outputs'; I=[]; B=lambda k,v:I.append((k,v))
    title=M['title']
    need=['00_brief.md','REPORT.md','REPORT.docx','SIX_PAGER.md','SIX_PAGER.docx','SIX_PAGER.pdf','six_pager_pack.json','six_pager_pack.md','08_audit.md','08_audit.json','presentations/deck.html','attachments/unit_economics.xlsx','attachments/options_scoring.xlsx']+([] if en else ['SIX_PAGER_EN.md','SIX_PAGER_EN.docx'])
    for f in need:
        if not (O/f).exists(): B('нет файла',f)
        elif (O/f).stat().st_size<200: B('пустой файл',f)
    cl={c['id']:c for c in map(json.loads,open(pd/'claims.jsonl'))}; src={s['id'] for s in map(json.loads,open(pd/'sources.jsonl'))}
    for f in O.rglob('*.md'):
        t=f.read_text(); r=f.name
        for l in tables(t):
            w=cells(l[0][1])
            if len(l)<2 or not re.match(r'^\s*\|?[\s:|-]+\|?\s*$',l[1][1]): B('таблица без разделителя',f'{r}:{l[0][0]} {l[0][1][:80]}')
            for i,x in l[1:]:
                if cells(x)!=w: B('таблица: число столбцов',f'{r}:{i} {cells(x)}≠{w} {x[:110]}'); break
        for c in set(re.findall(r'\[(C\d{3})\]',t)):
            if c not in cl: B('тег без утверждения',f'{r} {c}')
            elif cl[c]['status']!='active' and r not in('REPORT.md',): B('тег на отозванное',f'{r} {c}')
        for s in set(re.findall(r'\[(S\d{3})\]',t)):
            if s not in src: B('тег без источника',f'{r} {s}')
        u=set(re.findall(r'\[\^(\d+)\](?!:)',t)); df=re.findall(r'^\[\^(\d+)\]:',t,re.M)
        if u-set(df): B('сноска без источника',f'{r} {sorted(u-set(df))}')
        if set(df)-u: B('источник без сноски',f'{r} {sorted(set(df)-u)}')
        if len(df)!=len(set(df)): B('сноски повторяются',f'{r}')
        if r in('SIX_PAGER.md','REPORT.md','08_audit.md','options_scoring.md','six_pager_pack.md') or (r=='SIX_PAGER_EN.md' and en):
            for p,n in JUNK:
                m=re.search(p,t)
                if m: B('мусор в md',f'{r}: {n}: …{t[max(0,m.start()-60):m.end()+40]!r}')
        if en or r=='SIX_PAGER_EN.md':
            for ln in t.splitlines():
                x=ln.replace(title,'').replace(title.replace('|','/'),'').replace(M['slug'],'')
                if re.search('[А-Яа-яЁё]',x): B('русский в EN-файле',f'{r}: {ln.strip()[:120]}'); break
    for f in O.glob('*.docx'):
        try: x,ps=dtext(f)
        except Exception as e: B('docx не читается',f'{f.name} {e}'); continue
        tx='\n'.join(ps)
        for p,n in JUNK[:9]:
            m=re.search(p,tx)
            if m and not (f.name=='SIX_PAGER_EN.docx' and not en): B('мусор в docx',f'{f.name}: {n}: …{tx[max(0,m.start()-50):m.end()+40]!r}')
        if '**' in tx: i=tx.index('**'); B('разметка в docx',f'{f.name}: {tx[max(0,i-40):i+40]!r}')
        if re.search(r'(^|\n)#{1,5} ',tx): B('решётка в docx',f.name)
        md=f.with_suffix('.md').read_text(); a=norm(mdplain(md)); b=norm(tx); miss=[]
        for ln in mdplain(re.sub(r'^>.*$','',re.sub(r'^\[\^\d+\]:.*$','',md,flags=re.M),flags=re.M)).splitlines():
            for w in re.split(r'\[\^?\w+\]| {2,}',ln):
                k=norm(w)
                if len(k)>12 and k not in b: miss.append(w.strip()[:90])
        if miss: B('текст потерян в docx',f'{f.name}: {len(miss)}: {miss[:2]}')
        rows=re.findall(r'<w:tbl>.*?</w:tbl>',x,re.S)
        for tb in rows:
            w={len(re.findall(r'<w:tc>|<w:tc ',r)) for r in re.findall(r'<w:tr[ >].*?</w:tr>',tb,re.S)}
            if len(w)>1 and 'gridSpan' not in tb: B('таблица docx кривая',f'{f.name} {w}')
    for f in O.glob('*.pdf'):
        r=subprocess.run(['osascript','-l','JavaScript',str(pathlib.Path(__file__).with_name('pdf_text.js')),str(f)],capture_output=True,text=True).stdout
        if len(r)<500: B('pdf пуст',f.name); continue
        k=norm(r)
        for h in re.findall(r'^## (.+)$',f.with_suffix('.md').read_text(),re.M):
            if norm(h)[:40] not in k: B('заголовок не в pdf',f'{f.name}: {h[:70]}')
        pages=r.count('\f'); m=re.search(r'(\d+)\s*(?:с\.|pages|стр)',f.with_suffix('.md').read_text())
        blank=[i+1 for i,p in enumerate(r.split('\f')[:-1]) if len(norm(p))<15]
        if blank: B('пустые страницы pdf',f'{f.name}: {blank} из {pages}')
        if re.search(r'\*\*|<!--|\bNone\b',r): B('мусор в pdf',f.name)
    dk=O/'presentations/deck.html'
    if dk.exists():
        t=dk.read_text(); body=re.sub(r'<(style|script).*?</\1>','',t,flags=re.S); tx=html.unescape(ns.sub(' ',body))
        for p,n in JUNK:
            m=re.search(p,tx)
            if m: B('мусор в презентации',f'{n}: …{tx[max(0,m.start()-60):m.end()+40]!r}')
        if '**' in tx: B('разметка в презентации',tx[max(0,tx.index("**")-40):tx.index("**")+40])
        for tg in('section','table','div','ul','li','td','tr'):
            if len(re.findall(f'<{tg}[ >]',body))!=len(re.findall(f'</{tg}>',body)): B('html не закрыт',tg)
        if en and re.search('[А-Яа-я]',tx.replace(title,'')): m=re.search('[А-Яа-я].*',tx.replace(title,'')); B('русский в EN-презентации',m.group(0)[:100])
        if M['title'] not in tx: B('нет названия в презентации',M['title'])
    spt=(O/'SIX_PAGER.md').read_text() if (O/'SIX_PAGER.md').exists() else ''
    if M['cac'] and '**LTV = ' not in spt: B('нет таблицы расчёта в приложении А','SIX_PAGER.md')
    if M['cac'] and M['n']%5!=2:
        ltv=M['arpu']*(1-M['vc']/100)/(M['ch']/100); w=f"{ltv:,.2f}" if en else f"{ltv:.2f}".replace('.',',')
        if f'**LTV = {w}**' not in spt: B('LTV в документе неверен',w)
    # Excel
    for f in O.rglob('*.xlsx'):
        for sh,cs in recalc.load(f).items():
            for ref,(v,fm,t) in cs.items():
                if en and re.search('[А-Яа-я]',v+(fm or '')) and title not in v: B('русский в EN-Excel',f'{f.name} {sh}!{ref} {v[:70]}'); break
                if re.search(r'\bNone\b|\bnan\b',v): B('мусор в Excel',f'{f.name} {sh}!{ref}')
    cj=json.load(open(pd/'calcs.json')); ue=cj['unit_econ']; x=O/'attachments/unit_economics.xlsx'
    if x.exists():
        s=list(recalc.load(x).values())[1]; arpu=ue['arpu'] if not ue.get('tiers') else sum(t['price']*t['share'] for t in ue['tiers']); cm=arpu*(1-ue['vc_share']); ltv=cm/ue['churn_month']; cac=ue['cac'] and (ue['cac']/ue['cr_free_paid'] if ue.get('cr_free_paid') else ue['cac'])
        for ref,w in (('B2',cm),('B3',1/ue['churn_month']),('B4',ltv),('B5',cac and ltv/cac),('B6',cac and cac/cm)):
            v=s[ref][0]
            if w is None:
                if v not in('нет данных','no data'): B('юнит-экономика',f'{ref}: нет CAC, а в книге {v}')
            elif abs(float(v)-w)>max(.011,abs(w)*.002): B('юнит-экономика',f'{ref}: ждали {w:.2f}, в книге {v}')
    rm=list(O.glob('roadmap-*.xlsx'))
    if not rm: B('нет файла','roadmap')
    else:
        s=recalc.load(rm[0]); s=list(s.values())[0]; hdr={re.sub(r'\d','',k):v[0] for k,v in s.items() if re.fullmatch(r'[A-Z]+1',k)}
        for i,(a,b) in enumerate(M['yq']):
            sd=s.get(f'D{i+2}',('',))[0]; ed=s.get(f'E{i+2}',('',))[0]; w1=f'2027-{a*3-2:02d}-01'; w2=f'2027-{b*3:02d}-{"31" if b in(1,4) else "30"}'
            if (sd,ed)!=(w1,w2): B('даты роудмапа',f'инициатива {i+1}: ждали {w1}…{w2}, в файле {sd}…{ed}')
    rep=(O/'REPORT.md').read_text() if (O/'REPORT.md').exists() else ''
    for c in cl.values():
        if c['status']=='active' and c['id'] not in rep: B('утверждение не в отчёте',c['id'])
    if M['claims']['old'] in (O/'SIX_PAGER.md').read_text(): B('отозванное в six-pager','')
    js=json.load(open(O/'six_pager_pack.json')); ids={c['id'] for c in js['claims']}
    if ids!={c for c in cl if cl[c]['status']=='active'}: B('пакет данных неполон',str(ids))
    st=json.load(open(pd/'state.json')); 
    return I
if __name__=='__main__':
    from collections import Counter
    ds=sorted(p.parent for p in W.glob('*/meta.json')); al={}
    from concurrent.futures import ThreadPoolExecutor
    def g(d):
        try: return audit(d)
        except Exception as e:
            import traceback; return [('СТЕНД',traceback.format_exc()[-600:])]
    with ThreadPoolExecutor(8) as ex: al=dict(zip(ds,ex.map(g,ds)))
    fs=[f for d in ds for f in (d/'p').rglob('outputs/**/*.xlsx')]; rc=recalc.compare(fs)
    for f,b in rc.items():
        if b: al[pathlib.Path(*f.parts[:5])].append(('пересчёт Excel',f'{f.name}: {len(b)}: {b[0]}'))
    nfiles=sum(1 for d in ds for f in (d/'p').rglob('outputs/**/*') if f.is_file())
    print('проектов',len(ds),'файлов',nfiles,'книг Excel',len(fs),'чистых',sum(not v for v in al.values()))
    c=Counter(k for v in al.values() for k in {i[0] for i in v}); print(c.most_common()); seen={}
    for d,v in al.items():
        for k,x in v:
            seen.setdefault(k,[])
            if len(seen[k])<5: seen[k].append((d.name,x[:330]))
    for k,v in seen.items(): print('##',k); [print('  ',*y) for y in v]
