import sys,re,pikepdf,subprocess
sys.path.insert(0,'/home/claude/st/print/instapay-stand/scripts')
from export_print import to_cmyk,press_file,MM
src=open('/home/claude/so/_finish.py').read()
defs=src[src.index('def is_rich_black'):src.index("n=force_k(")]
exec("import pikepdf,re,subprocess\n"+defs)
S='out/ZoomDental_Prescription_A5'
import os; os.makedirs('out',exist_ok=True)
to_cmyk('bleed.pdf','out/_raw.pdf'); print('K100',force_k('out/_raw.pdf',S+'_bleed_CMYK.pdf'))
set_boxes(S+'_bleed_CMYK.pdf',154,216,3,(148,210))
subprocess.run(['cp','plain.pdf',S+'_plain.pdf']); set_boxes(S+'_plain.pdf',148,210)
press_file(S+'_bleed_CMYK.pdf',S+'_PRESS_cropmarks_CMYK.pdf',(148,210),3,5); set_boxes(S+'_PRESS_cropmarks_CMYK.pdf',164,226,8,(148,210))
