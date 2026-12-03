#!/bin/bash
set -e
STEM=$1
python3 build.py
python3 - <<'P' 2>&1 | grep -vi warn || true
import sys; sys.path.insert(0,__import__('os').path.join(__import__('os').getcwd(),'..','scripts'))   # export_print.py lives in ../scripts
from export_print import render_pdfs, to_cmyk
p=render_pdfs({'plain':'stand_plain.html','bleed':'stand_bleed.html'},(148,210),3,5,'out')
to_cmyk(p['bleed'],'out/_bleed_cmyk_raw.pdf')
P
rm -f out/${STEM}_*.pdf out/${STEM}_*.png
python3 finish.py $STEM
pdftoppm -png -scale-to-x 1054 -scale-to-y 1492 -singlefile out/${STEM}_plain.pdf v2_ref
