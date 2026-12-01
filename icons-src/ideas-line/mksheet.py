import sys,importlib
sys.path.insert(0,'.')
from lib import svg
mod=importlib.import_module(sys.argv[1]); D=getattr(mod,sys.argv[2])
ks=sorted(D); n=int(sys.argv[3]) if len(sys.argv)>3 else 80
def sheet(sub,name):
    cells=''.join(f'<div class="c"><div class="i">{svg(D[k])}</div><div class="n">{k}</div></div>' for k in sub)
    open(name,'w').write(f'<!doctype html><meta charset=utf-8><style>body{{margin:0;background:#fffaf0;font:12px sans-serif}}.g{{display:grid;grid-template-columns:repeat(10,1fr);gap:6px;padding:8px}}.c{{border:1px solid #ddd;text-align:center}}.i svg{{width:118px;height:118px;display:block;margin:auto}}</style><div class=g>{cells}</div>')
print(len(ks))
for j in range(0,len(ks),n): sheet(ks[j:j+n],f'{sys.argv[1]}_{j//n}.html')
