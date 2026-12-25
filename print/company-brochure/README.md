# Company brochure (A5, 20 pages, Arabic + English)

Sent to companies to propose a collaboration. Saddle stitched, bound on the right. Arabic runs from page 1,
English from page 20 inwards; both meet on the shared centre spread (10-11).

Current version: v6, in the look of the approved A5 flyer. Brief and decisions in `BRIEF.md`, artwork through `codex/generate.py`.

- `src/content.py`: all the copy
- `src/build.py`: layout. Fonts, photos, logo, map and icons come from `../flyer-a5/src`
- `src/flyer.py`: logo lockup, corner, wave, hexagon and icons with the flyer's own measurements
- `src/art.py`: generated artwork (`assets-in/`) at printed size, with soft shadows
- `src/assets/pay/`: InstaPay and Visa marks, from the InstaPay stand
- `src/tv_on_lobby.py`: switches on the TV in the lobby photo (montage)
- `src/tile_retouch.py`: removes the "Kitchen Classe" tile lettering from the sterilisation photo
- `src/export.py v1`: approval PDF, press PDF (CMYK, 3 mm bleed, K100 marks), checks
- `src/spec.py`: Arabic sheet for the print shop

Setup: `pip install -r requirements.txt`, plus Chrome, Ghostscript and Poppler.

Rebuild: `cd src && python3 tile_retouch.py && python3 tv_on_wide.py && python3 grade.py && python3 build.py && python3 export.py v6 && python3 spec.py`

Services wording: doctors' list, Oct 2026. Landline left out of the text (02 2447 1825 vs 24473794 on the sign, not confirmed).
No prices, discounts or opening hours: not approved or not confirmed.
PDFs are written to `out/`; copy them to `release/<version>/`.

Status: v6, proof. Needs the doctors' approval before printing.

| Version | What changed |
|---|---|
| v6 | New art direction: cream paper, light titles, every opening drawn as one composition (`Spread` in `src/build.py`), one large photo across the fold, one tapering curve from the ring of the logo, all photos matched in light and colour (`src/grade.py`) |
| v5 | Clinic album: the full 4:3 originals instead of the flyer's square crops (TVs on through `src/tv_on_wide.py`), entrance as wide as the page, one page-wide photo ending in a curve plus a second photo with round corners, a title and one line on pages 5-7 and 14-16. The three check-up steps page made room for it |
| v4 | One strict grid for every page, teal rail from the flyer's corner, one curve across each open spread and across the two covers, hexagons for services and steps |
| v3 | The clinic comes first: every inside photo whole with the room name underneath, entrance and sterilisation room as large as the page, no illustrated people, honeycomb decoration, all TVs on |
| v2 | Flyer look, stacked logo, full-width photos, illustrated team and dentist, services as a 3 x 4 grid of objects, three-step cards, payment marks, entrance in the hexagon |
| v1 | First proof |
