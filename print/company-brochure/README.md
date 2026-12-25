# Company brochure (A5, 20 pages, Arabic + English)

Sent to companies to propose a collaboration. Saddle stitched, bound on the right. Arabic runs from page 1,
English from page 20 inwards; both meet on the shared centre spread (10-11).

v2 in progress: see `BRIEF.md`, artwork through `codex/generate.py`, start with `CLAUDE_CODE_PROMPT.md`.

- `src/content.py`: all the copy
- `src/build.py`: layout. Fonts, photos, logo, map and icons come from `../flyer-a5/src`
- `src/tile_retouch.py`: removes the "Kitchen Classe" tile lettering from the sterilisation photo
- `src/export.py v1`: approval PDF, press PDF (CMYK, 3 mm bleed, K100 marks), checks
- `src/spec.py`: Arabic sheet for the print shop

Setup: `pip install -r requirements.txt`, plus Chrome, Ghostscript and Poppler.

Rebuild: `cd src && python3 tile_retouch.py && python3 build.py && python3 export.py v2`

Services wording: doctors' list, Oct 2026. Landline left out of the text (02 2447 1825 vs 24473794 on the sign, not confirmed).
No prices, discounts or opening hours: not approved or not confirmed.
PDFs are written to `out/`; copy them to `release/<version>/`.

Status: v1, proof. Needs the doctors' approval before printing.
