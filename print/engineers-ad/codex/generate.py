#!/usr/bin/env python3
"""Generates the artwork of the Engineers Syndicate ad with the local Codex CLI (ChatGPT login, no API key) and checks it.

  python generate.py                 all missing assets
  python generate.py hero wave    only these (made again; the old file is kept as name_old1.png, ...)
  python generate.py --check         no generation: cut out and check what is in raw/

You can also save images made by hand in ChatGPT as raw/<name>.png and run --check.
Codex output -> raw/   Finished files -> ../assets-in/   Proof -> raw/_proof.png
"""
import json, os, re, shutil, subprocess, sys, pathlib, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
R = pathlib.Path(__file__).resolve().parent; RAW = R/'raw'; OUT = R.parent/'assets-in'
A = json.loads((R/'assets.json').read_text(encoding='utf-8'))
HOME = pathlib.Path(os.environ.get('CODEX_HOME', pathlib.Path.home()/'.codex'))/'generated_images'
EXT = {'.png', '.webp', '.jpg', '.jpeg'}
def stored(): return {p for p in HOME.rglob('*') if p.suffix.lower() in EXT} if HOME.exists() else set()

def generate(n):
    a = A[n]; cx = shutil.which('codex')
    if not cx: sys.exit('Codex CLI not found. Run: npm install -g @openai/codex   then: codex login')
    body = (R/f'prompts/{n}.txt').read_text(encoding='utf-8')
    if a['kind'] == 'cutout': body += '\n' + (R/'prompts/_style.txt').read_text(encoding='utf-8')
    dst = RAW/f'{n}.png'
    if dst.exists():
        k = 1
        while (RAW/f'{n}_old{k}.png').exists(): k += 1
        dst.rename(RAW/f'{n}_old{k}.png')
    msg = (f"$imagegen Generate exactly one image with the built-in image tool at the highest quality, about {a['size'][0]}x{a['size'][1]} px. "
           + ("Attached images are style references only: do not copy their text or logos. " if a['refs'] else '')
           + f"Save it as ./{n}.png in the current folder. Do not write code, do not draw the image with code, do not change other files.\n\n{body}")
    cmd = [cx, 'exec', '--skip-git-repo-check', '--sandbox', 'workspace-write']
    for r in a['refs']: cmd += ['-i', str(R/'refs'/r)]
    cmd += ['--', '-']                              # prompt on stdin: safe with line breaks on Windows too
    before = stored(); t = time.time(); print(f'[{n}] generating...', flush=True)
    with open(RAW/f'{n}.log', 'w', encoding='utf-8') as log:
        try: rc = subprocess.run(cmd, input=msg.encode('utf-8'), cwd=RAW, stdout=log, stderr=subprocess.STDOUT, timeout=900).returncode
        except subprocess.TimeoutExpired: rc = 'timeout'
    sid = re.search(r'session id: (\S+)', (RAW/f'{n}.log').read_text(encoding='utf-8', errors='replace'))
    new = sorted((p for p in stored() - before if sid and sid[1] in p.parts), key=lambda p: p.stat().st_mtime)   # own session only: several run at once
    if new: Image.open(new[-1]).save(dst)           # the untouched original beats a copy Codex may have resized
    ok = dst.exists(); print(f'[{n}]', f'done in {time.time()-t:.0f} s' if ok else f'FAILED (exit {rc}), see raw/{n}.log'); return ok

def cutout(im, touch=()):
    """Keep native alpha; otherwise remove the flat magenta key and its spill."""
    a = np.asarray(im.convert('RGBA')).astype(np.float32)
    if (a[..., 3] < 10).mean() > .05:
        a[..., 3] = np.clip((a[..., 3] - 16) / (250 - 16), 0, 1) * 255   # drop the faint veil around the subject
        return a, 'native alpha'
    side = {'top': a[:6, :, :3], 'bottom': a[-6:, :, :3], 'left': a[:, :6, :3], 'right': a[:, -6:, :3]}
    c = np.concatenate([v.reshape(-1, 3) for k, v in side.items() if k not in touch])   # edges the art runs off do not show the key
    key = np.median(c, 0)
    if not (key[0] > 180 and key[2] > 180 and key[1] < 90): return a, 'NO TRANSPARENCY'
    rgb = a[..., :3]; m = np.clip((np.minimum(rgb[..., 0], rgb[..., 2]) - rgb[..., 1]) / (min(key[0], key[2]) - key[1]), 0, 1)
    al = 1 - m; al = np.clip((al - .04) / .92, 0, 1)
    out = (rgb - (1 - al[..., None]) * key) / np.maximum(al[..., None], .05); a[..., :3] = np.clip(out, 0, 255); a[..., 3] = al * 255
    return a, 'magenta removed'

def check(names):
    OUT.mkdir(exist_ok=True); rows, tiles, bad = [], [], 0
    for n in names:
        src, a = RAW/f'{n}.png', A[n]
        if not src.exists(): rows.append((n, '-', '-', 'MISSING')); bad += 1; continue
        im = Image.open(src); issues = []; how = 'opaque'
        if a['kind'] == 'cutout':
            arr, how = cutout(im, a.get('touch', ())); im = Image.fromarray(arr.astype(np.uint8), 'RGBA')
            if how == 'NO TRANSPARENCY': issues.append(how)
            else:
                al = arr[..., 3] > 40
                hit = {'top': al[:2], 'bottom': al[-2:], 'left': al[:, :2], 'right': al[:, -2:]}; t = a.get('touch', ())
                if any(v.any() for k, v in hit.items() if k not in t): issues.append('SUBJECT CUT AT THE EDGE')
                if any(not v.any() for k, v in hit.items() if k in t): issues.append('DOES NOT REACH ' + '/'.join(t))
        else: im = im.convert('RGB')
        dpi = min(im.width / a['placed_mm'][0], im.height / a['placed_mm'][1]) * 25.4
        if dpi < a.get('min_dpi', 250): issues.append(f"LOW RESOLUTION, needs {a.get('min_dpi', 250)} dpi")
        for old in OUT.glob(f'{n}*.png'): old.unlink()
        if not issues:
            if 'grid' in a:
                c, r = a['grid']; w, h = im.width / c, im.height / r
                for k in range(c * r):
                    x, y = k % c, k // c; cell = im.crop((round(x*w), round(y*h), round((x+1)*w), round((y+1)*h))); bb = cell.getchannel('A').point(lambda v: 255 * (v > 20)).getbbox()
                    if not bb: issues.append(f'EMPTY CELL {k+1}'); continue
                    if min(bb[0], bb[1]) < 2 or bb[2] > cell.width - 2 or bb[3] > cell.height - 2: issues.append(f'OBJECT {k+1} CROSSES ITS CELL')
                    cell.crop(bb).save(OUT/f'{n}-{k+1}.png')
            elif a['kind'] == 'cutout': im.crop(im.getchannel('A').point(lambda v: 255 * (v > 20)).getbbox()).save(OUT/f'{n}.png')
            else: im.point(lambda v: min(255, round(v * 255 / 252))).save(OUT/f'{n}.png')   # near white becomes bare paper: no tint dots under the text
        bad += bool(issues); rows.append((n, f'{im.width}x{im.height}', f'{dpi:.0f}', '; '.join(issues) or f'ok, {how}')); tiles.append(im)
    for r in rows: print('%-12s %-11s %5s dpi  %s' % r)
    if tiles:
        m = Image.new('RGB', (len(tiles) * 420, 840), 'white'); m.paste('#0A7183', (0, 420, m.width, 840))
        for i, t in enumerate(tiles):
            t = t.copy(); t.thumbnail((400, 400))
            for y in (10, 430): m.paste(t, (i*420 + 10, y), t if t.mode == 'RGBA' else None)
        m.save(RAW/'_proof.png'); print('Look at raw/_proof.png: hands, teeth, stray text, magenta edges, same light.')
    return bad

if __name__ == '__main__':
    arg = [x for x in sys.argv[1:] if not x.startswith('-')]; names = arg or list(A)
    if set(names) - set(A): sys.exit('Unknown: ' + ', '.join(set(names) - set(A)))
    RAW.mkdir(exist_ok=True)
    if '--check' not in sys.argv:
        with ThreadPoolExecutor(3) as ex: list(ex.map(generate, [n for n in names if arg or not (RAW/f'{n}.png').exists()]))
    sys.exit(1 if check(names) else 0)
