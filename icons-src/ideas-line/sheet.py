import sys,importlib,os
sys.path.insert(0,os.path.dirname(__file__))
from lib import svg
def load(mods):
    I={}
    for m in mods:
        I.update(importlib.import_module(m).I)
    return I
if __name__=="__main__":
    mods=sys.argv[2].split(',')
    I=load(mods)
    lo,hi=map(int,sys.argv[3].split('-'))
    cells=''
    for k in sorted(I):
        if lo<=k<=hi:
            cells+=f'<div class="c"><div class="i">{svg(I[k])}</div><div class="n">{k}</div></div>'
    html=f'<!doctype html><meta charset=utf-8><style>body{{margin:0;background:#fffaf0;font:12px sans-serif}}.g{{display:grid;grid-template-columns:repeat(10,1fr);gap:6px;padding:8px}}.c{{border:1px solid #ddd;text-align:center}}.i svg{{width:120px;height:120px;display:block;margin:auto}}</style><div class=g>{cells}</div>'
    open(sys.argv[1],'w').write(html)
