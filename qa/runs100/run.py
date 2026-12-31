"""100 полных прогонов CLI: python3 qa/runs100/run.py [0-99] && python3 qa/runs100/audit.py. Нужен LibreOffice (или SOFFICE=путь).
Тексты документов собраны по шаблону, без языковой модели: проверяется конвейер и файлы, а не качество стратегии.
 запрос → проект → источники → утверждения → документы → расчёты → пакет; затем независимая проверка файлов."""
import tempfile,json,random,subprocess,os,sys,pathlib,re,shutil,statistics,math,time,datetime
from concurrent.futures import ThreadPoolExecutor
A=str(pathlib.Path(__file__).resolve().parents[2]); BASE=pathlib.Path(os.environ.get('RUNS100_DIR',tempfile.gettempdir()+'/pfs-runs100')); W=BASE/'w'
SOFFICE=os.environ.get('SOFFICE') or shutil.which('soffice') or '/Applications/LibreOffice.app/Contents/MacOS/soffice'
QS=json.load(open(A+'/qa/queries/queries.json'))['queries']
MONTH=datetime.date(2026,12,31)
class Fail(Exception): pass
def one(n,q,keep=True):
    rnd=random.Random(1000+n); L=q['lang']; en=L=='en'; d=W/f'{n:03d}'; shutil.rmtree(d,ignore_errors=True); (d/'bin').mkdir(parents=True); (d/'in').mkdir()
    (d/'bin/soffice').write_text(f'#!/bin/bash\nexec "{SOFFICE}" -env:UserInstallation=file://{d}/lo "$@"\n'); os.chmod(d/'bin/soffice',0o755)
    env=dict(os.environ,PFS_PROJECTS_DIR=str(d/'p'),PATH=f"{d}/bin:"+os.environ['PATH'],PYTHONPATH=A); env.pop('PFS_LANG',None)
    log=[]; iss=[]
    def P(*a,ok=True,rc=None):
        r=subprocess.run([sys.executable,'-m','tools.pfs',*map(str,a)],cwd=A,env=env,capture_output=True,text=True,timeout=400,stdin=subprocess.DEVNULL)
        o=r.stdout+r.stderr; log.append((' '.join(map(str,a))[:160],r.returncode,o))
        if 'Traceback' in o: iss.append(('трейсбек',' '.join(map(str,a))[:100]+' :: '+o.strip().splitlines()[-1]))
        elif ok is True and r.returncode!=0: iss.append(('команда упала',' '.join(map(str,a))[:80]+' :: '+o.strip()[-400:]))
        elif ok is False and r.returncode==0: iss.append(('должна была отказать',' '.join(map(str,a))[:100]))
        return o
    T=lambda r,e: e if en else r
    cur=rnd.choice(['₽','₽','$','€'] if not en else ['$','$','€','£'])
    def money(x): 
        s=f'{x:,}' if en else f'{x:,}'.replace(',',' ')
        return f'{cur}{s}' if en else f'{s} {cur}'
    pc=lambda v,k=0:(f'{v:.{k}f}' if en else f'{v:.{k}f}'.replace('.',','))+'%'
    spice=rnd.choice(['','R&D <b>','«Альфа & Ко»' if not en else '"Alpha & Co"','a|b' ,'100% *важно*' if not en else '100% *key*','=SUM(1,2)','C++ / C#','_x_y_'])
    title=(q['q'][:50].strip() or 'Проект')+(' '+spice if spice and n%3==0 else '')
    # параметры
    arpu=rnd.choice([199,350,699,1290,40,24]); vc=rnd.choice([10,15,20,25,35]); cac=rnd.choice([None,60,600,1500,2400]); ch=rnd.choice([3,5,8,12,15])
    mau=rnd.choice([12000,50000,250000]); gr=rnd.choice([2,4,8]); m1=rnd.choice([30,40,55]); m3=round(m1*.6); pam=rnd.choice([1.2,3.5,12])
    P('new','--lang',L,title,q['q'] or '?'); dirs=[x for x in (d/'p').iterdir() if x.is_dir()] if (d/'p').exists() else []
    if not dirs: return dict(n=n,id=q['id'],lang=L,issues=iss+[('проект не создан','')])
    pd=dirs[0]; O=pd/'outputs'; P('route',q['q'] or '?')
    F=[T(f'ARPU в 2026 году составил {money(arpu)} в месяц',f'ARPU in 2026 was {money(arpu)} per month'),
       T(f'Переменные затраты равны {vc}% выручки',f'Variable costs are {vc}% of revenue'),
       T(f'Месячный отток платящих — {ch}%',f'Monthly churn of paying users is {ch}%'),
       T(f'MAU на старте {mau} пользователей, рост {gr}% в месяц',f'MAU at start is {mau} users, growing {gr}% per month'),
       T(f'Удержание M1 {m1}%, M3 {m3}%',f'Retention M1 {m1}%, M3 {m3}%'),
       T(f'Рынок оценивается в {str(pam).replace(".",",")} млрд {cur} в год',f'The market is worth {cur}{pam} billion a year'),
       T(f'CAC составил {money(cac)}' if cac else 'Стоимость привлечения не измерялась',f'CAC was {money(cac)}' if cac else 'Acquisition cost was not measured')]
    for k in range(3):
        (d/f'in/s{k}.md').write_text(f'# {T("Отчёт","Report")} {k+1} {spice}\n\n'+'\n\n'.join(f'{f}.' for f in F[k*2:k*2+3])+'\n\n'+T('Опрос провели среди клиентов сервиса в декабре. ','The survey covered service customers in December. ')*4)
        P('source','add','--text-file',d/f'in/s{k}.md','--title',f'{T("Отчёт","Report")} {k+1} {spice}'.strip(),*(['--url',f'https://example.com/r{n}-{k}'] if k else []))
    ev=[]; steps=['visit','signup','pay']; users=rnd.randint(20,120)
    for u in range(users):
        base=datetime.date(2026,rnd.randint(1,6),rnd.randint(1,28))
        for j,s in enumerate(steps):
            if j==0 or rnd.random()<[1,.6,.4][j]: ev.append((f'u{u}',(base+datetime.timedelta(days=rnd.randint(0,40)*j)).isoformat(),s,rnd.choice([10,20,35.5,100])))
            else: break
    sep=rnd.choice([',',';']); (d/'in/e.csv').write_text(sep.join(['user','date','event','amount'])+'\n'+'\n'.join(sep.join(map(str,r)) for r in ev)+'\n',encoding=rnd.choice(['utf-8','utf-8-sig']))
    csv=d/'in/e.csv'; P('source','add',csv)
    P('data','profile',csv,'--save','profile'); fo=P('data','funnel',csv,'--steps','visit,signup,pay','--user','user','--save','funnel'); co=P('data','cohort',csv,'--user','user','--date','date','--save','cohorts'); so=P('data','stats',csv,'--col','amount')
    cnt=[len({r[0] for r in ev if r[2]==s}) for s in steps]
    rowsf=[re.sub(r'[*  ]','',x) for x in fo.splitlines() if x.startswith('|')]
    for s,c in zip(steps,cnt):
        if not any(f'|{s}|{c}|' in x for x in rowsf): iss.append(('воронка неверна',f'{s} ждали {c}: {rowsf}'))
    med=statistics.median([r[3] for r in ev]); mean=statistics.mean([r[3] for r in ev])
    nums=[float(x.replace(',','.')) for x in re.findall(r'\d+(?:[.,]\d+)?',so.replace(' ','').replace(' ',''))]
    if not any(abs(x-mean)<.06 for x in nums) or not any(abs(x-med)<.06 for x in nums): iss.append(('статистика неверна',f'mean {mean} med {med}: {so[:200]}'))
    first={}
    for r in ev: first[r[0]]=min(first.get(r[0],'9'),r[1])
    sz={}
    for u,f in first.items(): sz[f[:7]]=sz.get(f[:7],0)+1
    for m,c in sz.items():
        if not re.search(rf'\|\s*{m}\s*\|\s*{c}\s*\|',co): iss.append(('когорта неверна',f'{m} ждали {c}'))
    src=['S001','S001','S001','S002','S002','S003','S003']  # F[k*2:k*2+3]
    C=[]
    for f,s in zip(F,['S001','S001','S001','S002','S002','S003','S003']):
        o=P('claim','add',f,'--kind','fact','--source',s,'--grade','B','--quote',f); m=re.search(r'C\d{3}',o); C.append(m.group(0) if m else 'C000')
    def add(*a): 
        o=P('claim','add',*a); m=re.search(r'C\d{3}',o); return m.group(0) if m else 'C000'
    hyp=add(T('Подсказка в первую неделю поднимет удержание M1 на 5 процентных пунктов','A first-week prompt will lift M1 retention by 5 percentage points'),'--kind','hypothesis','--source','S002')
    inf=add(T('Главная потеря приходится на первый месяц','Most users are lost in the first month'),'--kind','inference','--from',f'{C[2]},{C[4]}')
    fc=add(T('Выручка вырастет на 8–15% за год при успехе проверки','Revenue will grow 8–15% in a year if the test succeeds'),'--kind','forecast','--from',f'{C[0]},{hyp}')
    old=add(T('Предварительная оценка доли довольных — 61%','Preliminary share of satisfied users is 61%'),'--kind','assumption')
    P('claim','retract','--id',old,'--reason',T('ошибка выборки','sampling error'))
    P('claim','add','x','--kind','fact',ok=False); P('claim','add','x','--kind','fact','--source','S999',ok=False)
    a,v,c_,g,r_,mk,ca=C; nopt=rnd.randint(3,6); nin=rnd.randint(2,5); yq=[(1,1),(1,2),(2,3),(3,4),(4,4)][:nin]
    brief=O/'00_brief.md'; t=brief.read_text(); 
    vals=iter([T('Что изменить в первый месяц?','What should change in the first month?'),T('Запускать ли проверку','Whether to run the test'),T('Удержание M1 выше на 5 п.п.','M1 retention up by 5 pp'),T('Комитет, шесть страниц','Committee, six pages'),T('До конца марта','By the end of March'),T('Выгрузка событий','Event export'),T('Выход в новые страны','New countries'),'2027-01-31'])
    t=re.sub(r'\| \? \|',lambda m:f'| {next(vals,"—")} |',t); brief.write_text(t)
    (O/'01_research_plan.md').write_text(T(f'''# План исследования

## Вопросы, которые могут изменить решение

| # | Вопрос | Метод | Статус |
|---|---|---|---|
| Q1 | Где теряем людей? | данные | отвечен [{r_}] |
| Q2 | Окупается ли привлечение? | расчёт | {"отвечен ["+ca+"]" if cac else "пробел"} |
''',f'''# Research plan

## Questions that could change the decision

| # | Question | Method | Status |
|---|---|---|---|
| Q1 | Where do we lose people? | data | answered [{r_}] |
| Q2 | Does acquisition pay back? | calculation | {"answered ["+ca+"]" if cac else "gap"} |
'''))
    (O/'02_situation.md').write_text(T(f'''# Картина ситуации

## Короткий ответ
Главная потеря — первый месяц [{inf}]. Уверенность средняя.

## Рынок
- {F[5]} [{mk}].

## Конкуренты
| Игрок | Преимущество | Слабость |
|---|---|---|
| Ничего не делать | бесплатно | нет результата |

## Сегменты
| Сегмент | Кто | Задача |
|---|---|---|
| Новые | первый месяц | быстро получить пользу |

## Что известно
- {F[4]} [{r_}, {inf}] (сила B)
- {F[2]} [{c_} — медиана]
- {F[3]} [{g},H1]

## Чего мы не знаем
| Пробел | Почему не знаем | Как узнать | Влияет на решение? |
|---|---|---|---|
| Причина ухода | не спрашивали | 8 интервью <!-- no-tag --> | да |

## Вопросы, которые могут изменить решение
1. Почему уходят в первый месяц?
''',f'''# Situation

## Short answer
Most users are lost in the first month [{inf}]. Confidence is medium.

## Market
- {F[5]} [{mk}].

## Competitors
| Player | Strength | Weakness |
|---|---|---|
| Do nothing | free | no result |

## Segments
| Segment | Who | Job |
|---|---|---|
| New | first month | get value fast |

## What we know
- {F[4]} [{r_},{inf}] (grade B)
- {F[2]} [{c_}]
- {F[3]} [{g}]

## What we don't know
| Gap | Why | How to find out | Affects the decision? |
|---|---|---|---|
| Reason for leaving | never asked | 8 interviews <!-- no-tag --> | yes |

## Questions that could change the decision
1. Why do people leave in the first month?
'''))
    ab='ABCDEFGH'; names=T(['Оставить как есть','Подсказки первой недели','Напоминания','Новый тариф','Партнёрский канал','Закрыть направление'],['Keep as is','First-week prompts','Reminders','New plan','Partner channel','Shut down the product'])
    names=names[:nopt-1]+[names[-1]]
    s=T('# Варианты\n\n','# Options\n\n')
    for i,nm in enumerate(names):
        s+=T(f'## Вариант {ab[i]}: {nm}\n**Суть.** {nm} [{r_}].\n**Эффект.** Диапазон роста 8–15% [{fc}].\n\n### Возражения\n- Причина ухода не проверена [{inf}].\n\n',f'## Option {ab[i]}: {nm}\n**Essence.** {nm} [{r_}].\n**Effect.** Growth range 8–15% [{fc}].\n\n### Objections\n- The reason for leaving is not verified [{inf}].\n\n')
    s+=T('## Сравнение\n','## Comparison\n')+'| '+T('Критерий','Criterion')+' | '+' | '.join(ab[:nopt])+' |\n|'+'---|'*(nopt+1)+'\n| '+T('Эффект','Effect')+' | '+' | '.join(['+']*nopt)+' |\n\n'
    s+=T(f'## Возражения red team, которые изменили варианты\n- Сначала измерить причину [{inf}].\n\n## Рекомендация\nВариант B, потому что потеря в первом месяце [{r_}].\n',f'## Red team objections that changed the options\n- Measure the reason first [{inf}].\n\n## Recommendation\nOption B, because the loss is in the first month [{r_}].\n')
    (O/'03_options.md').write_text(s)
    ini='\n'.join(T(f'- **Инициатива {i+1} — Шаг {i+1} (Q{x}{"–Q"+str(y) if y!=x else ""} 2027):** первая тактика {i+1}; вторая тактика {i+1}. **Результат к Q{y}:** проверен шаг {i+1}',f'- **Initiative {i+1} — Step {i+1} (Q{x}{"–Q"+str(y) if y!=x else ""} 2027):** tactic one {i+1}; tactic two {i+1}. **Outcome by Q{y}:** step {i+1} is verified') for i,(x,y) in enumerate(yq))
    econ=T(f'- ARPU {money(arpu)} в месяц [{a}]; переменные затраты {vc}% [{v}]; отток {ch}% в месяц [{c_}]'+(f'; CAC {money(cac)} [{ca}]' if cac else f'; стоимость привлечения не измерена [{ca}]')+f'.\n- MAU на старте {mau} [{g}]; рост MAU {gr}% в месяц [{g}].',
           f'- ARPU {money(arpu)} per month [{a}]; variable costs {vc}% [{v}]; churn {ch}% per month [{c_}]'+(f'; CAC {money(cac)} [{ca}]' if cac else f'; acquisition cost is not measured [{ca}]')+f'.\n- MAU at start {mau} [{g}]; MAU growth {gr}% per month [{g}].')
    (O/'04_product_strategy.md').write_text(T(f'''# Продуктовая стратегия

## Видение
- Человек получает пользу в первую неделю [{inf}].

## Аудитория и её задача
| Сегмент | Задача | Приоритет |
|---|---|---|
| Новые | «Когда начинаю, хочу быстро увидеть пользу» | первый |

## Альтернативы
| Чем решают сейчас | Слабость |
|---|---|
| Бросают | нет результата |

## Выбранное направление
- Ставка: первая неделя [{r_}].
{ini}

## Дорожная карта
| Квартал | Результат |
|---|---|
| Q1 | измерена причина ухода |

## Необходимые возможности
- Аналитик и разработчик.

## Осознанные отказы
- Не выходим в новые страны: нет данных.

## Экономика
{econ}

## Метрики
- Главная: удержание M1 [{r_}].

## Риски и митигация
| Риск | Митигация |
|---|---|
| Подсказки раздражают | отключение в один шаг |
''',f'''# Product strategy

## Vision
- People get value in the first week [{inf}].

## Audience and their job
| Segment | Job | Priority |
|---|---|---|
| New | "When I start, I want to see value fast" | first |

## Alternatives
| What they use now | Weakness |
|---|---|
| Quit | no result |

## Chosen direction
- Bet: the first week [{r_}].
{ini}

## Roadmap
| Quarter | Outcome |
|---|---|
| Q1 | reason for leaving is measured |

## Required capabilities
- An analyst and a developer.

## Conscious trade-offs
- We do not enter new countries: no data.

## Economics
{econ}

## Metrics
- Main: M1 retention [{r_}].

## Risks and mitigation
| Risk | Mitigation |
|---|---|
| Prompts annoy people | one-step opt-out |
'''))
    tp=pathlib.Path(A+'/knowledge/templates/'+('en/' if en else ''))
    def heads(f): return [h for h in re.findall(r'^#{2,3} .*$',(tp/f).read_text(),re.M)]
    s=T('# Коммуникационная стратегия\n\n','# Communication strategy\n\n')
    for h in heads('comms_strategy.md'):
        s+=h+'\n'
        if re.search('обещан|promise',h,re.I): s+=T(f'| Обещание | Чем подтверждено в продукте | Риск перепродать |\n|---|---|---|\n| Польза за неделю | подсказки первой недели [{hyp}] | не обещаем до проверки |\n\n',f'| Promise | Backed in the product by | Risk of overselling |\n|---|---|---|\n| Value in a week | first-week prompts [{hyp}] | no promise before the test |\n\n')
        else: s+=T(f'- Новые пользователи теряются в первый месяц [{r_}].\n\n',f'- New users are lost in the first month [{r_}].\n\n')
    (O/'05_comms_strategy.md').write_text(s)
    s=T('# План проверки\n\n## Гипотеза 1: подсказки поднимут удержание\n\n','# Validation plan\n\n## Hypothesis 1: prompts lift retention\n\n')
    for h in heads('validation_plan.md'):
        if re.match(r'^## ',h): continue
        s+=h+'\n'+(T(f'- Удержание M1 с {m1}% до {m1+5}% [{hyp}].\n\n',f'- Retention M1 from {m1}% to {m1+5}% [{hyp}].\n\n') if re.search('Ожидаем|Expected',h) else T(f'- Контрольная группа, шесть недель [{r_}].\n\n',f'- Control group, six weeks [{r_}].\n\n'))
    (O/'06_validation_plan.md').write_text(s)
    (O/'07_quality_review.md').write_text(T(f'# Контроль качества\n\n## Оценка по рубрике\n| Критерий | Балл | Обоснование |\n|---|---|---|\n| Источники | 2 | есть у каждого факта [{r_}] |\n',f'# Quality review\n\n## Rubric score\n| Criterion | Score | Reason |\n|---|---|---|\n| Sources | 2 | every fact has one [{r_}] |\n'))
    for st in ['intake','sources','research','discovery','situation','options','choice']: P('step',st,'done')
    P('ab','--hypothesis',hyp,'--metric',T('удержание M1','M1 retention'),'--baseline',m1/100,'--mde',.05,'--traffic',mau//30)
    abt=''.join(x.read_text() for x in pd.rglob('06_ab_design*.md')); zz=(statistics.NormalDist().inv_cdf(.975)+statistics.NormalDist().inv_cdf(.8))**2; vv=lambda p:p*(1-p)
    need=math.ceil(zz*(vv(m1/100)+max(vv(m1/100+.05),vv(m1/100-.05)))/.0025)
    if str(need) not in abt: iss.append(('выборка A/B',f'ждали {need}'))
    for st in ['strategy','validation','review']: P('step',st,'done')
    P('decision','add','--title','x','--decision','x','--owner','x','--grounds',r_,'--review','2027-02-31',ok=False)
    P('decision','add','--title',T('Проверить подсказки','Test the prompts'),'--decision',T('Запускаем проверку','Run the test'),'--owner','CPO','--grounds',f'{r_},{inf}','--metric',f'M1: {m1}% -> {m1+5}% @2027-06-30','--review','2027-04-01','--trigger',T('отток вырос','churn rises'),'--commit',T('Выгрузка | Аналитик | 2027-01-20','Export | Analyst | 2027-01-20'))
    P('question',T('Кто владелец?','Who owns it?'))
    P('calc','scaffold'); cj=json.load(open(pd/'calcs.json'))
    exp={('unit_econ','arpu'):arpu,('unit_econ','vc_share'):vc/100,('unit_econ','churn_month'):ch/100,('unit_econ','cac'):cac,('growth','mau_start'):mau,('growth','mau_growth_month'):gr/100,('market','pam'):pam*1e9}
    for (x,k),w in exp.items():
        got=(cj.get(x) or {}).get(k)
        if (w is None)!=(got is None) or (w is not None and abs(got-w)>1e-6*max(1,w)): iss.append(('каркас расчёта',f'{x}.{k}: ждали {w}, получили {got}'))
    rt=(cj['cohort'].get('retention') or [None]*4)
    if rt[1]!=(m1+5)/100: iss.append(('каркас расчёта',f'M1 ждали {(m1+5)/100}, получили {rt[1]}'))
    if n%2: cj['cohort']['sizes']=[rnd.randint(100,9000) for _ in range(rnd.randint(1,12))]
    if n%4==1: cj['growth'].update(conv_order=.04,orders_per_active=1.5,aov=30,take_rate=.12,margin=.7); cj['market'].update(tam_share=.5,sam_share=.3,som_share=.05); cj['funnel']={'steps':[{'name':s,'value':c} for s,c in zip(steps,cnt)]}
    if n%5==2: cj['unit_econ']['tiers']=[{'name':'A','price':arpu,'share':.7},{'name':'B','price':arpu*2,'share':.3}]; cj['unit_econ']['cr_free_paid']=.05; cj['unit_econ']['scenarios']={'pessimistic':{'churn_month':.2},'base':{},'optimistic':{'churn_month':.02}}
    json.dump(cj,open(pd/'calcs.json','w'),ensure_ascii=False,indent=1)
    P('calc','all'); P('calc','options'); P('roadmap')
    P('export','--six-pager')
    sp=O/'SIX_PAGER.md'
    def fill(t,E):
        yes=lambda r,e: e if E else r
        t=re.sub(r'^> \*\*(?:Слот|Slot)[^\n]*$',lambda m: yes(f'Новые пользователи теряются в первый месяц [{r_}]. Сначала измеряем причину, затем проверяем подсказки первой недели [{hyp}].',f'New users are lost in the first month [{r_}]. We measure the reason first and then test first-week prompts [{hyp}].'),t,flags=re.M)
        t=re.sub(r'^> EN draft[^\n]*$',f'New users are lost in the first month [{r_}]. We measure the reason first and then test first-week prompts [{hyp}].',t,flags=re.M)
        t=re.sub(r'^\|[^\n]*EN draft[^\n]*$',lambda m:'|'+' value |'*(m.group(0).count('|')-1),t,flags=re.M)
        t=re.sub(r'<!-- slot: Blocking[^>]*-->','Non blocking',t)
        k=[0]
        def sl(m): k[0]+=1; return yes(f'значение {k[0]}',f'value {k[0]}')
        return re.sub(r'<!-- slot.*?-->',sl,t)
    if sp.exists(): sp.write_text(fill(sp.read_text(),en))
    P('review','lock')
    fin=P('finish')
    if not en and (O/'SIX_PAGER_EN.md').exists():
        e=O/'SIX_PAGER_EN.md'
        t=re.sub(r'^.*(?:EN draft|EN-draft|DRAFT).*$','',e.read_text(),flags=re.M|re.I) if False else e.read_text()
        (d/'en_draft.md').write_text(t)
    snap=lambda:{f.name:re.sub(r'20\d\d-\d\d-\d\d[T ]\d\d:\d\d(:\d\d)?','',f.read_text()) for f in O.glob('*.md') if f.name!='08_audit.md'}
    s1=snap(); P('finish'); s2=snap(); df=[k for k in s1 if s1[k]!=s2.get(k)]
    if df:
        import difflib
        iss.append(('повторный finish меняет файл',str(df)+' '+' // '.join([x for x in difflib.unified_diff(s1[df[0]].splitlines(),s2[df[0]].splitlines(),lineterm='',n=0)][2:8])))
    P('review','lock'); P('audit'); st=P('status'); P('next'); P('doctor'); ck=P('check','--strict','--six-pager',ok=None); due=P('decision','due','--on','2027-04-02'); imp=P('impact','S002'); P('claim','list'); P('gap','list'); P('cost')
    if 'K1' not in due or 'D001' not in due: iss.append(('сроки решения',due[-200:]))
    if r_ not in imp or inf not in imp or 'D001' not in imp: iss.append(('impact неполон',imp[-300:]))
    json.dump(dict(n=n,id=q['id'],lang=L,slug=pd.name,title=title,cur=cur,arpu=arpu,vc=vc,cac=cac,ch=ch,claims=dict(facts=C,hyp=hyp,inf=inf,fc=fc,old=old),nin=nin,yq=yq,nopt=nopt,log=log,check=ck),open(d/'meta.json','w'),ensure_ascii=False,indent=1)
    if en:
        for c,rc,o in log:
            if c.startswith(('source show','new','route','kb')): continue
            for ln in o.splitlines():
                x=ln.replace(title,'').replace(q['q'],'').replace(str(pd),'').replace(pd.name,'')
                if re.search('[А-Яа-я]',x): iss.append(('русский текст в EN',c[:40]+' :: '+ln[:160])); break
    shutil.rmtree(d/'lo',ignore_errors=True)
    return dict(n=n,id=q['id'],lang=L,issues=iss)
if __name__=='__main__':
    ids=sys.argv[1] if len(sys.argv)>1 else '0-99'; lo,hi=map(int,ids.split('-')); t=time.time()
    pool=sorted(QS,key=lambda q:random.Random(q['id']).random())[:100]
    def go(n):
        try: return one(n,pool[n])
        except Exception as e:
            import traceback; return dict(n=n,id=pool[n]['id'],lang=pool[n]['lang'],issues=[('СТЕНД',traceback.format_exc()[-500:])])
    with ThreadPoolExecutor(8) as ex: res=list(ex.map(go,range(lo,hi+1)))
    json.dump(res,open(BASE/'res.json','w'),ensure_ascii=False,indent=1)
    from collections import Counter
    c=Counter(k for r in res for k in {i[0] for i in r['issues']}); print('прогонов',len(res),'чистых',sum(not r['issues'] for r in res),'сек',round(time.time()-t)); print(c.most_common())
    seen={}
    for r in res:
        for k,v in r['issues']:
            seen.setdefault(k,[]); 
            if len(seen[k])<4: seen[k].append((r['n'],r['lang'],v[:420]))
    for k,v in seen.items(): print('##',k); [print('  ',x) for x in v]
