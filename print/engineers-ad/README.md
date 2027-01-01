# Engineers Syndicate guide ad, 150 x 120 mm

Half page, landscape. Build: `cd src && python3 build.py v1` (needs playwright, segno, pikepdf, pypdf, opencv, ghostscript, poppler).
Uses the fonts and logo in `../flyer-a5/src` and the tooth in `../company-brochure/assets-in`.
All copy is at the top of `src/build.py`. QR: landing page with `?src=engineers`.

Open: number of inks in the guide (the sample page looks like cyan + magenta only), bleed, landline (24471825 in the files, 24473794 on the clinic sign; left out).

v2: 3D artwork from `codex/generate.py` (prompts in `codex/prompts`, list in `codex/assets.json`). `build.py` picks up whatever is in `assets-in/`.
By hand: make the image in ChatGPT with the prompt plus `_style.txt` (`backdrop` needs no style file), save it as `codex/raw/<name>.png`, run `python generate.py --check`.

v2 as released: calm, flat decoration. Corner and wave are drawn in `build.py`, teal with one gold line; `corner`, `wave` and the two spheres (`accents-1`, `accents-2`) are not used.

v3 (1 Jan 2027, doctors' notes): larger and bolder type, teal two steps darker (#075260 / #01353D), third colour terracotta #C4572F, centred title, full name of Dr. Mohamed, team names replaced by one line, flexible prostheses, El Mearag numbers without 010 9241 9234, metro wall landmark, street numbers set apart.
`build.py` now builds v3 only; the v2 build is in commit b18ddd7.

v4 (1 Jan 2027): type another step larger (about +1 to +2 pt). Services now run along the rows, two long ones more on two lines; El Mearag El Sofly moved into the branch title; smaller logo, tooth and QR (module 0.44 mm, do not go smaller). `build.py` builds v4; v3 is in commit 464e5aa.

v5 (1 Jan 2027): services balanced, same 12.2 pt type: three evenly spaced columns, the three two-line services together in the last row (this changes the doctors' order). `build.py` builds v5; v4 is in commit 60718f0.

v6 (1 Jan 2027): hours per branch inside each card (El Mearag 10 to 10, Hadayek El Maadi 10 to 11 pm), days and "Friday by phone booking" in the bottom line, Instagram handle moved to the services line. `build.py` builds v6; v5 is in commit 56add7c.

v7 (1 Jan 2027): Friday line reads "تليفونيًا". `build.py` builds v7; v6 is in commit 8ce0058.

v8 (1 Jan 2027): handle without the @ sign. `build.py` builds v8; v7 is in commit d8cc243.

v9 (1 Jan 2027): Instagram handle removed altogether. `build.py` builds v9; v8 is in commit a1f04e5.
