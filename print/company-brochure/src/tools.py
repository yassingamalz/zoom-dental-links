"""Finds Chrome, Ghostscript and Poppler on Linux, macOS and Windows."""
import os, shutil, sys, glob
def gs():
    g = next((p for p in (os.environ.get('GS'), shutil.which('gs'), shutil.which('gswin64c')) if p), None) or next(iter(sorted(glob.glob(r'C:\Program Files\gs\*\bin\gswin64c.exe'), reverse=True)), None)
    return g or sys.exit('Ghostscript not found: install it, or set GS to its full path')
def poppler(n): return shutil.which(n) or sys.exit(f'{n} not found: install Poppler and add it to PATH')
def browser(pw):
    for kw in ({'channel': 'chrome'}, {}, {'channel': 'msedge'}):
        try: return pw.chromium.launch(**kw)
        except Exception: pass
    sys.exit('No browser: run "playwright install chromium"')
