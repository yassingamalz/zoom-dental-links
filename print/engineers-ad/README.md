# Engineers Syndicate guide ad, 150 x 120 mm

Half page, landscape. Build: `cd src && python3 build.py v1` (needs playwright, segno, pikepdf, pypdf, opencv, ghostscript, poppler).
Uses the fonts and logo in `../flyer-a5/src` and the tooth in `../company-brochure/assets-in`.
All copy is at the top of `src/build.py`. QR: landing page with `?src=engineers`.

Open: number of inks in the guide (the sample page looks like cyan + magenta only), bleed, landline (24471825 in the files, 24473794 on the clinic sign; left out).

v2: 3D artwork from `codex/generate.py` (prompts in `codex/prompts`, list in `codex/assets.json`). `build.py` picks up whatever is in `assets-in/`.
By hand: make the image in ChatGPT with the prompt plus `_style.txt` (`backdrop` needs no style file), save it as `codex/raw/<name>.png`, run `python generate.py --check`.

v2 as released: calm, flat decoration. Corner and wave are drawn in `build.py`, teal with one gold line; `corner`, `wave` and the two spheres (`accents-1`, `accents-2`) are not used.
