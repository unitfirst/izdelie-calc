#!/bin/zsh
# Нейтральные рендеры → сайт: идеи в WebP (icons/idea3d/), значки калькулятора и игрушки PNG поверх прежних (только существующие имена).
# Запуск: icons-src/ideas3d/install.sh <папка рендера с ideas/ icons/ toys/>
set -e
R=$1; SITE=${0:A:h}/../..
mkdir -p $SITE/icons/idea3d
for f in $R/ideas/*.png; do
  n=${f:t:r}; [[ $n == _* ]] && continue
  cwebp -quiet -q 96 -alpha_q 100 -sharp_yuv -m 6 $f -o $SITE/icons/idea3d/$n.webp
done
for d in icons icons/toys; do
  src=$R/${d#icons/}; [[ $d == icons ]] && src=$R/icons
  for f in $SITE/$d/*.png; do [[ -f $src/${f:t} ]] && cp $src/${f:t} $f; done
done
echo "idea3d: $(ls $SITE/icons/idea3d | wc -l | tr -d ' ') файлов, $(du -sh $SITE/icons/idea3d | cut -f1)"
