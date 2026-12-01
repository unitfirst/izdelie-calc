import sys,json,re,os,importlib
sys.path.insert(0,'.')
from sheet import load
from lib import svg
REPO=os.path.expanduser('~/Desktop/code/izdelie-calc')
SP='..'
MOD=['b1','b2','b3','b4','b5']
I=load(MOD)
import b6; I.update(b6.J)
N={}
for m in os.environ.get('NMODS','b7').split(','):
    N.update(importlib.import_module(m).N)
import u1,u2,u3,u4
UOV={}
for _m in (u1,u2,u3,u4): UOV.update(_m.U)
NEED={i for i,*_ in json.load(open('../shared.json',encoding='utf-8'))}
rows=json.load(open('base400.json',encoding='utf-8'))
rows=[r[:5] for r in rows]
src=[]   # (idx,motifKey) для новых
rounds=os.environ.get('ROUNDS','r1a,r1b').split(',')
own=set(); seen_new=set(); owner={}; alias={}
picker=[]
def short(t):
    t=re.sub(r'\s*\(.*?\)','',t).strip()
    if len(t)<=38: return t
    cut=t[:38]; cut=cut[:cut.rfind(' ')] if ' ' in cut else cut
    w=cut.split(' ')
    while len(w)>1 and len(w[-1])<=3: w.pop()
    return ' '.join(w).rstrip(' ,-')+'…'
bodies={i:I[i] for i in range(400)}
for r in rounds:
    for ln in open(f'{SP}/ideas-{r}.txt',encoding='utf-8'):
        ln=ln.rstrip('\n')
        if not ln.strip(): continue
        k,lv,t,n,ic=ln.split('|',4)
        idx=len(rows)
        if ic.startswith('n:'):
            key=ic[2:]
            body=N[key]
            first=key not in seen_new; seen_new.add(key)
            if first: owner[key]='idea-%03d'%(idx+1)
            else: alias.setdefault(owner[key],[]).append(t)
        else:
            body=I[int(ic)]; first=False
            alias.setdefault('idea-%03d'%(int(ic)+1),[]).append(t)
        if idx in NEED and idx in UOV: body=UOV[idx]; first=True
        slug='idea-%03d'%(idx+1)
        open(f'{REPO}/icons/line/{slug}.svg','w',encoding='utf-8').write(svg(body))
        rows.append([k,int(lv),t,n,slug])
        if first: picker.append((slug,short(t),k))
for i,x in enumerate(rows[:400]): pass
names=[(x[4],short(x[2]),x[0]) for x in rows[:400]]+picker
assert len(set(x[4] for x in rows))==len(rows)
EN=json.load(open('en.json',encoding='utf-8'))
rows=[r[:5]+[EN[str(i)]] for i,r in enumerate(rows)]
open(REPO+'/ideas.js','w',encoding='utf-8').write('window.IDEAS='+json.dumps(rows,ensure_ascii=False,separators=(',',':'))+';\n')
cats={'p':[],'pk':[],'pe':[]}
for ic,n,k in names: cats[k].append(ic)
al={}
sn='const IDEA_ALIAS='+json.dumps(al,ensure_ascii=False,separators=(',',':'))+';\nconst IDEA_ICONS='+json.dumps([[a,b] for a,b,_ in names],ensure_ascii=False,separators=(',',':'))+';\nIDEA_ICONS.forEach(([n,ru])=>{LOGO_RU["line/"+n]=ru+" (идея)";LOGOS.push("line/"+n);});\nconst IDEA_CAT_IDS='+json.dumps(cats,separators=(',',':'))+';\n'
p=REPO+'/index.html'; s=open(p,encoding='utf-8').read()
a=s.index('const IDEA_ALIAS=') if 'const IDEA_ALIAS=' in s else s.index('const IDEA_ICONS='); b=s.index('const IDEA_CAT_IDS='); b=s.index('\n',b)+1
s=s[:a]+sn+s[b:]
open(p,'w',encoding='utf-8').write(s)
from collections import Counter
print(len(rows),Counter(x[0] for x in rows),'в выборе значков:',len(names))
