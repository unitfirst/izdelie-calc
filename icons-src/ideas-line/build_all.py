import sys,json,re,os
sys.path.insert(0,'.')
from sheet import load
from lib import svg
import b6
I=load(['b1','b2','b3','b4','b5']); I.update(b6.J)
REPO=os.path.expanduser('~/Desktop/code/izdelie-calc')
SP='..'
js=open(REPO+'/ideas.js',encoding='utf-8').read()
old=json.loads(js[js.index('=')+1:js.rindex(';')])[:247]
extra=[
 ['p',1,'Ключница-собачка у двери','PLA, 80 г, шурупы, три крючка'],
 ['p',1,'Мини-лабиринт-брелок с шариком','PLA, 15 г, мелкий стальной шарик или бусина, прозрачная крышка из PETG'],
 ['p',1,'Подставка для кистей в виде кактуса','PLA зелёный, 60 г, без поддержек'],
 ['p',1,'Планер-самолётик, запускаемый рукой','PLA, 20 г, проверка центровки, груз-пластилин'],
 ['p',1,'Футляр для маникюрных инструментов','PLA, 80 г, ячейки, защёлка'],
 ['pe',2,'Датчик протечки с сиреной (корпус)','PETG, 40 г, готовый датчик и зуммер, батарейки'],
 ['pk',2,'Рождественский носок: печатный подвес и вязаный носок','PLA, 10 г, пряжа красная, крючок 3 мм'],
 ['pe',3,'Автополив для комнатных растений на таймере','PETG, 120 г, мини-помпа 5 В, ESP32, трубка, влагозащита'],
]
new=[]
for l in open(SP+'/ideas-new.txt',encoding='utf-8'):
    l=l.rstrip('\n')
    if l.strip():
        k,lv,t,n=l.split('|',3); new.append([k,int(lv),t,n])
allr=[o[:4] for o in old]+new+extra
assert len(allr)==400,len(allr)
toP=[110,111,112,113,115,116,117,118,123,124,125,132,133,134,138,139,141,147,148,149,150,152,153,154,156,157,159,160,246]
for i in toP:
    assert allr[i][0]=='pk',(i,allr[i])
    allr[i][0]='p'
assert len(I)>=400 and all(i in I for i in range(400)),[i for i in range(400) if i not in I]
names=[]
def short(t):
    t=re.sub(r'\s*\(.*?\)','',t).strip()
    if len(t)<=38: return t
    cut=t[:38]; cut=cut[:cut.rfind(' ')] if ' ' in cut else cut
    w=cut.split(' ')
    while len(w)>1 and len(w[-1])<=3: w.pop()
    return ' '.join(w).rstrip(' ,-')+'…'
out=[]
for i,x in enumerate(allr):
    ic='idea-%03d'%(i+1)
    open(f'{REPO}/icons/line/{ic}.svg','w',encoding='utf-8').write(svg(I[i]))
    out.append(x+[ic]); names.append((ic,short(x[2]),x[0]))
open(REPO+'/ideas.js','w',encoding='utf-8').write('window.IDEAS='+json.dumps(out,ensure_ascii=False,separators=(',',':'))+';\n')
cats={'p':[],'pk':[],'pe':[]}
for ic,n,k in names: cats[k].append(ic)
sn='const IDEA_ICONS='+json.dumps([[a,b] for a,b,_ in names],ensure_ascii=False,separators=(',',':'))+';\nIDEA_ICONS.forEach(([n,ru])=>{LOGO_RU["line/"+n]=ru+" (идея)";LOGOS.push("line/"+n);});\nconst IDEA_CAT_IDS='+json.dumps(cats,separators=(',',':'))+';\n'
p=REPO+'/index.html'; s=open(p,encoding='utf-8').read()
a=s.index('const IDEA_ICONS='); b=s.index('const IDEA_CAT_IDS=')
b=s.index('\n',b)+1
s=s[:a]+sn+s[b:]
open(p,'w',encoding='utf-8').write(s)
from collections import Counter
print(len(out),Counter(x[0] for x in out),Counter(x[1] for x in out))
