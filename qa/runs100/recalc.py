"""Пересчёт xlsx в LibreOffice и сравнение с кэшем: recalc.py file..."""
import sys,subprocess,zipfile,re,tempfile,os,shutil,pathlib,html
NS=re.compile(r'<c r="([A-Z]+\d+)"([^>]*?)(?:/>|>(.*?)</c>)',re.S)
def load(p):
    z=zipfile.ZipFile(p); ss=[]
    if 'xl/sharedStrings.xml' in z.namelist():
        ss=[html.unescape(''.join(re.findall(r'<t[^>]*>([^<]*)</t>',x))) for x in re.findall(r'<si>(.*?)</si>',z.read('xl/sharedStrings.xml').decode(),re.S)]
    names=[html.unescape(n) for n in re.findall(r'<sheet [^>]*?name="([^"]*)"',z.read('xl/workbook.xml').decode())]
    out={}
    for i,n in enumerate(names,1):
        s=z.read(f'xl/worksheets/sheet{i}.xml').decode(); d={}
        for ref,at,body in NS.findall(s):
            body=body or ''
            f=re.search(r'<f[^>]*>([^<]*)</f>',body); v=re.search(r'<v>([^<]*)</v>',body); t=re.search(r't="(\w+)"',at)
            val=v.group(1) if v else html.unescape(''.join(re.findall(r'<t[^>]*>([^<]*)</t>',body)))
            if t and t.group(1)=='s' and v: val=ss[int(val)]
            d[ref]=(val,html.unescape(f.group(1)) if f else None,t.group(1) if t else 'n')
        out[n]=d
    return out
def recalc(files,outdir):
    # правим кэш, чтобы LibreOffice точно пересчитал: убираем <v> у формул
    src=pathlib.Path(tempfile.mkdtemp()); m=[]
    for i,f in enumerate(files):
        d=src/f'{i}.xlsx'; zi=zipfile.ZipFile(f); zo=zipfile.ZipFile(d,'w',zipfile.ZIP_DEFLATED)
        for n in zi.namelist():
            b=zi.read(n)
            if n.startswith('xl/worksheets/'): b=re.sub(r'(</f>)<v>[^<]*</v>',r'\1',b.decode()).encode()
            zo.writestr(n,b)
        zo.close(); m.append(d)
    os.makedirs(outdir,exist_ok=True)
    for k in range(0,len(m),60):
        subprocess.run([os.environ.get('SOFFICE') or shutil.which('soffice') or '/Applications/LibreOffice.app/Contents/MacOS/soffice','-env:UserInstallation=file://'+tempfile.gettempdir()+'/pfs_lo_profile','--headless','--convert-to','xlsx:Calc MS Excel 2007 XML','--outdir',outdir]+[str(x) for x in m[k:k+60]],capture_output=True,timeout=600)
    return [pathlib.Path(outdir)/x.name for x in m]
def compare(files):
    out=tempfile.mkdtemp(); res={}
    for f,r in zip(files,recalc(files,out)):
        bad=[]
        if not r.exists(): res[f]=['НЕ ОТКРЫЛСЯ']; continue
        a,b=load(f),load(r)
        for sh,cells in a.items():
            for ref,(v,fm,t) in cells.items():
                if fm is None: continue
                w=b.get(sh,{}).get(ref,('нет',None,'n'))
                try: ok=abs(float(v)-float(w[0]))<=max(0.6,abs(float(v))*0.006) if abs(float(v))>50 else abs(float(v)-float(w[0]))<=(0.0101 if abs(float(v))<10 else 0.06)
                except ValueError: ok=(v==w[0])
                if not ok: bad.append(f'{sh}!{ref} ={fm}: кэш {v}, пересчёт {w[0]} ({w[2]})')
        res[f]=bad
    return res
if __name__=='__main__':
    for f,b in compare(sys.argv[1:]).items(): print(len(b),f,*b[:6],sep='\n   ')
