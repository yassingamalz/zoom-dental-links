# Zoom Dental A5 flyer: handoff for a new session

State on 21 Dec 2026: **front v9 + back v32-honeycomb, press-ready, final size A5** (`TAGS=0 HDR=honey python3 build_all.py --front-version v9 --back-version v32-honeycomb --back-press`). Honeycomb is the only back style in use. Older releases were removed from the tree on 21 Dec; they are in git history.

## What's in the package

- `src/`: every builder script, font, asset and calibration file. `build_all.py` rebuilds everything.
- `reference/`: ChatGPT comps, the doctors' hand-drawn map sketches (`map_hand_sketch_dec2026_*.jpg` is
  the one that counts now) and the Google Maps screenshots.
- `release/front-v8_back-v27/`: the latest verified outputs (front press set, back proofs, 2-page PDFs,
  colour spec with the full change log).
- `README.md`: layout, common edits, versioning table.

The full history (all versions v4 to v18) is in the GitHub repo `yassingamalz/zoom-dental-links`, branch
`flyer-a5/front-v5-back-v4`, PR #1. Pushing to `main` and pushing tags is blocked from Claude sessions:
push to that branch only, then merge and tag yourself.

## Setup in a new session

```
pip install --break-system-packages playwright pillow numpy opencv-python fonttools brotli pikepdf pypdf segno
apt-get install -y ghostscript poppler-utils      # gs is needed for the CMYK export
```
(Chromium for Playwright is usually pre-installed; otherwise `playwright install chromium`.)

## Rebuild

```
cd src
python3 build_all.py --back-version v19                          # back with light-teal empty cells
HC_FILL=white python3 build_all.py --back-version v19-white      # back with white empty cells
```
Outputs go to `out/`. The front export checks itself: fonts embedded, TAC under 300%, crop marks K100,
front QR. The back proof checks that the Google Maps QR decodes.

Versioning rule: never overwrite a release. Bump the version, copy the verified files into a new
`release/front-vX_back-vY/`, append a change block to the COLOUR_SPEC, add a README row.

## Where things are

| What | Where |
|---|---|
| ZOOM / DENTAL CLINIC weight and colour | `src/front_v3.py`: `ZOOM_STROKE`, `DENTAL_STROKE`, `DENTAL_COL` |
| Services list text | `src/service_lists.json` (first entry is built) |
| Services weight | `src/front_services.py`: `SVC_STROKE` (Cairo 600 + white outline, keeps 7.0 pt) |
| Phones, socials, address (both sides) | `src/footer_parts.py` |
| Honeycomb photos | `src/build_back.py`: `_photos` (grid position -> `assets/hx_*.jpg`); photos are square-cropped real clinic photos, entrance in the centre, reception used twice |
| Empty honeycomb cells | `HC_FILL=tint` (light teal, default) or `HC_FILL=white` |
| Map | `src/build_back.py`: `map_svg()`; route arrows in `chain()` / `arrows()`; label positions are the `t(...)`, `box(...)`, `pill(...)` calls |
| Google Maps QR | `src/build_back.py`: `QR_MAPS` (Place ID ChIJGwqoLuI5WBQRDiV81l6BqTM, same listing as the review stand) |

## Map rules the user gave

- Follow the doctors' sketch exactly (`reference/map_hand_sketch_dec2026_*.jpg`).
- Every road in the same teal, all joined to ش عبد الرسول: no white side roads.
- Arrows show how to reach the clinic from each side, all pointing to it. They are not traffic directions.
- Labels large, horizontal, never overlapping; check on a 400 dpi render.
- The mall is labelled "مول 50", not the sketch's "مول الخمين الزهراء".
- There is no street called ش الزهراء: that place is مسجد الزهراء. The west road is "ش الزيتون (الجيش)" (as written on the sketch).
- The clinic name sits under the pin.
- There is no ش الإسراء (it was in the sketch, the doctors say it does not exist): do not draw it.

## Still open

- More notes from the doctors may follow. The doctor hasn't given the rest yet.
- Choose between v18 and v18-white for the back, then do the back press set (`--back-press`).
