#!/bin/zsh
# Предметы → сайт. Рендеры предметов (a-*.png и ручные idea-NNN.png из make_ideas_hand.py) → icons/obj3d/*.webp (выбор в открытке),
# каждой идее — копия её предмета по ideas_map.json → icons/idea3d/idea-NNN.webp; obj3d.js — список предметов с подписями.
# Запуск: icons-src/ideas3d/install.sh <папка рендера предметов>
set -e
R=$1; H=${0:A:h}; SITE=$H/../..
mkdir -p $SITE/icons/obj3d $SITE/icons/idea3d
for f in $R/*.png; do
  n=${f:t:r}; [[ $n == _* ]] && continue
  cwebp -quiet -q 96 -alpha_q 100 -sharp_yuv -m 6 $f -o $SITE/icons/obj3d/$n.webp
done
python3 - $H $SITE <<'EOF'
import json, re, sys, glob, os, shutil
H, SITE = sys.argv[1], sys.argv[2]
m = json.load(open(os.path.join(H, "ideas_map.json")))
for slug, obj in m.items():
    shutil.copyfile(os.path.join(SITE, "icons/obj3d", obj + ".webp"), os.path.join(SITE, "icons/idea3d", slug + ".webp"))
names = {}   # arch_12.py переопределяет старые модели тем же именем: подпись берём последнюю, без дублей
for f in [os.path.join(H, "make_ideas_hand.py")] + sorted(glob.glob(os.path.join(H, "arch_*.py"))):
    for n, c in re.findall(r'@model\("([^"]+)"\)\s*#\s*([^\n]+)', open(f, encoding="utf-8").read()):
        if os.path.exists(os.path.join(SITE, "icons/obj3d", n + ".webp")):
            ru = re.split(r"\s*[/(:—]|\s+-\s+", c.strip())[0].strip()
            names[n] = ru[:1].upper() + ru[1:]
names = [[n, r] for n, r in names.items()]
open(os.path.join(SITE, "obj3d.js"), "w", encoding="utf-8").write(
    "/* 3D-предметы для открытки (icons/obj3d), генерирует icons-src/ideas3d/install.sh */\nwindow.OBJ3D=" + json.dumps(names, ensure_ascii=False) + ";\n")
print("идей:", len(m), "предметов:", len(names))
EOF
echo "obj3d: $(ls $SITE/icons/obj3d | wc -l | tr -d ' ') файлов, $(du -sh $SITE/icons/obj3d | cut -f1); idea3d: $(du -sh $SITE/icons/idea3d | cut -f1)"
