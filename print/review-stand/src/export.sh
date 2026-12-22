set -e
S=ZoomDental_ReviewStand_A5_v14; mkdir -p out
cat > _ex.py <<'P'
import sys; sys.path.insert(0,'/home/claude/ip11/scripts')
from export_print import render_pdfs,to_cmyk
p=render_pdfs({'plain':'v14_plain.html','bleed':'v14_bleed.html'},(148,210),3,5,'out'); to_cmyk(p['bleed'],'out/_bleed_cmyk_raw.pdf')
P
python3 _ex.py; python3 finish.py $S
