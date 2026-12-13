#!/usr/bin/env bash
# Разворачивает конвейер в пути, которые жестко прописаны в скриптах (/tmp/s3, /tmp/s2, /tmp/s, /tmp/b1, /tmp/b2, /tmp/fonts).
# ROOT — папка, куда скопирована «Сборка»; FONTS — папка со шрифтами ITC New Baskerville (Book, Bold, Italic, .otf).
set -e
ROOT="${ROOT:-$(cd "$(dirname "$0")" && pwd)}"
FONTS="${FONTS:-$ROOT/fonts}"
ln -sfn "$ROOT/pipeline" /tmp/s3
ln -sfn "$ROOT/legacy"   /tmp/s2
ln -sfn "$ROOT/tools"    /tmp/s
ln -sfn "$ROOT/prep"     /tmp/par
ln -sfn "$ROOT/data/b1"  /tmp/b1
ln -sfn "$ROOT/data/b2"  /tmp/b2
ln -sfn "$FONTS"         /tmp/fonts
mkdir -p /tmp/t22 /tmp/acc
pip install pymupdf pdfplumber openpyxl pymorphy3 pymorphy3-dicts-ru lxml
echo "Готово: /tmp/s3 -> $ROOT/pipeline и т. д."
