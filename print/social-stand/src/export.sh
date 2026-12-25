set -e
S=ZoomDental_SocialStand_A5_v1b; P=${1:-/home/claude/st/print/instapay-stand/scripts}; F=${2:-/home/claude/st/print/review-stand/src/finish.py}
python3 build.py; mkdir -p out
python3 -c "
import sys; sys.path.insert(0,'$P')
from export_print import render_pdfs,to_cmyk
p=render_pdfs({'plain':'plain.html','bleed':'bleed.html'},(148,210),3,5,'out'); to_cmyk(p['bleed'],'out/_bleed_cmyk_raw.pdf')"
sed "s#/home/claude/ip11/scripts#$P#" $F > _finish.py; python3 _finish.py $S
