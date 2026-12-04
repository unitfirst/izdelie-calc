#!/bin/zsh
# Точечная установка: рендеры нескольких предметов → icons/obj3d/<имя>.webp и копии для идей из ideas_map.json → icons/idea3d.
# То же кодирование, что в install.sh (cwebp -q 96); если файл тяжелее прежнего больше чем на 10%, качество снижается ступенями.
# Запуск: icons-src/ideas3d/install_names.sh <папка рендера> имя [имя...]
set -e
R=$1; shift; H=${0:A:h}; SITE=$H/../..
for n in $@; do
  dst=$SITE/icons/obj3d/$n.webp
  old=0; [[ -f $dst ]] && old=$(stat -f %z $dst)
  for q in 96 92 88 84 80 76 72 68 64; do
    cwebp -quiet -q $q -alpha_q 100 -sharp_yuv -m 6 $R/$n.png -o $dst
    sz=$(stat -f %z $dst)
    (( old == 0 || sz * 10 <= old * 11 )) && break
  done
  echo "$n: $old -> $sz (q$q)"
done
python3 - $H $SITE $@ <<'PY'
import json, os, shutil, sys
H, SITE, names = sys.argv[1], sys.argv[2], set(sys.argv[3:])
m = json.load(open(os.path.join(H, "ideas_map.json")))
k = 0
for slug, obj in m.items():
    if obj in names:
        shutil.copyfile(os.path.join(SITE, "icons/obj3d", obj + ".webp"), os.path.join(SITE, "icons/idea3d", slug + ".webp")); k += 1
print("копий идей обновлено:", k)
PY
