import sys,json,re,os
sys.path.insert(0,'.')
from sheet import load
from lib import svg
I=load(['b1','b2','b3','b4','b5'])
REPO=os.path.expanduser('~/Desktop/code/izdelie-calc')
js=open(REPO+'/ideas.js',encoding='utf-8').read()
ideas=json.loads(js[js.index('=')+1:js.rindex(';')])
assert len(ideas)==len(I)==247
def short(t):
    t=re.sub(r'\s*\(.*?\)','',t).strip()
    if len(t)<=38: return t
    cut=t[:38]
    cut=cut[:cut.rfind(' ')] if ' ' in cut else cut
    w=cut.split(' ')
    while len(w)>1 and len(w[-1])<=3: w.pop()
    return ' '.join(w).rstrip(' ,-')+'…'
names=[]
for i,x in enumerate(ideas):
    ic='idea-%03d'%(i+1)
    open(f'{REPO}/icons/line/{ic}.svg','w',encoding='utf-8').write(svg(I[i]))
    x2=x[:4]+[ic]
    ideas[i]=x2
    names.append((ic,short(x[2]),x[0]))
open(REPO+'/ideas.js','w',encoding='utf-8').write('window.IDEAS='+json.dumps(ideas,ensure_ascii=False,separators=(',',':'))+';\n')
cats={'p':[],'pk':[],'pe':[]}
for ic,n,k in names: cats[k].append(ic)
snip='const IDEA_ICONS='+json.dumps([[a,b] for a,b,_ in names],ensure_ascii=False,separators=(',',':'))+';\nIDEA_ICONS.forEach(([n,ru])=>{LOGO_RU["line/"+n]=ru+" (идея)";LOGOS.push("line/"+n);});\nconst IDEA_CATS={p:IDEA_ICONS.filter((_,i)=>ideasKind[i]==="p").map(([n])=>"line/"+n)};'
# проще: категории строим по спискам идентификаторов
cat_js='const IDEA_CAT_IDS='+json.dumps(cats,separators=(',',':'))+';'
open('snippet.js','w',encoding='utf-8').write('const IDEA_ICONS='+json.dumps([[a,b] for a,b,_ in names],ensure_ascii=False,separators=(',',':'))+';\nIDEA_ICONS.forEach(([n,ru])=>{LOGO_RU["line/"+n]=ru+" (идея)";LOGOS.push("line/"+n);});\n'+cat_js+'\n')
print(len(names), len(open('snippet.js',encoding='utf-8').read()),'байт сниппет')
print(names[:5],names[-3:])
