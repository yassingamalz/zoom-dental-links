# Zoom Dental Clinic: A5 flyer, front and back

Print source for the two-sided A5 flyer (148 × 210 mm, 3 mm bleed, CMYK).
Everything here rebuilds from source with one command.

## Current version

| Side | Version | Status |
|---|---|---|
| Front | v8 | **Press-ready.** ZOOM larger, wordmark and tagline bolder, services 8.0 pt, small text heavier (v7: ZOOM bolder, DENTAL CLINIC darker and bolder, services bolder; doctors' 12-line services list (7.0 pt), social row (Instagram, Facebook, TikTok, @handle)) |
| Back | v27 | **Proof only.** Framed photo gallery (entrance left at full height, 5 landscape photos with room captions, no headline); sterilisation photo in the care section; map corrected against the doctors' sketch (west road ش الزيتون (الجيش), clinic name under the pin, no ش الإسراء) |

Final files: `release/front-v9_back-v32/` (front v9 + back v32-honeycomb, A5 press). Earlier releases (front-v5_back-v4 … front-v8_back-v30) are in git history only.

| File | Use |
|---|---|
| `ZoomDental_Flyer_A5_v7_PRESS_cropmarks_CMYK.pdf` | front, send to the printer |
| `ZoomDental_Flyer_A5_v7_bleed_CMYK.pdf` | front, bleed only |
| `ZoomDental_Flyer_A5_v7_plain.pdf` / `_300dpi.png` | front, screen proof |
| `ZoomDental_Flyer_A5_BACK_v18_PROOF.pdf`, `..._v18-white_PROOF.pdf` / `_300dpi.png` | back, two honeycomb variants, approval proof |
| `Zoom_Dental_Flyer_A5_Front_Back_v7_v18.pdf`, `..._v7_v18-white.pdf` | both sides, for WhatsApp approval |
| `COLOUR_SPEC_v7.txt` | printer spec and change log |

## Layout

```
src/
  build_all.py          one command: front press set + back proof + 2-page approval PDF
  front_base_v2.html    front v2, self-contained (fonts and art embedded); the front starts from this
  front_v3.py           swaps in the shared footer, builds the front bleed by edge extension
  front_services.py     fits the services list into the column (font size solved from line count)
  service_lists.json    the services list. First entry is the one that gets built
  footer_parts.py       phone pill + social row + address, shared by both sides
  build_back.py         the back, built from scratch (header, gallery, care section, map, band)
  fs.json, off.json, targets.json, icon_off.json   calibrated font sizes and offsets for the back
  align.py, align_icons.py   re-solve the back's text and icon positions after a change
  render.py             renders the back next to the ChatGPT comp for a visual diff
  assets/               corner wedge, sparkles, logo SVGs, placeholder photos (ph_*.png)
  fonts/                Cairo 400–900, Montserrat 500/600, Questrial (WOFF2)
  skill_scripts/        export + verification (CMYK, K-only crop marks, TAC, QR decode)
reference/              the ChatGPT comps both sides were measured against
release/<version>/      verified outputs, committed
out/                    build output (not committed)
```

## Rebuild

Needs Python 3 with `playwright` (Chromium), `pillow`, `numpy`, `opencv-python`, `fonttools`,
`brotli`, `pikepdf`, `pypdf`, plus `ghostscript` and `poppler-utils` on the system.

```
cd src
python3 build_all.py                                       # front press set + back proof
python3 build_all.py --front-version v7 --back-version v5  # name a new version
```

The front export runs the verification table automatically. All of these must PASS:
fonts embedded, ink TAC under 300%, crop marks K100 only, QR decodes to
`…workers.dev/?src=flyer`.

## Common edits

- **Services list:** edit the first entry in `src/service_lists.json`, rebuild. Size and spacing
  re-solve themselves; the list never gets wider than its column.
- **Phone numbers, handle, address:** `src/footer_parts.py`. Changes both sides.
- **Back text:** in `src/build_back.py`. After moving or resizing text, run `python3 align.py`
  then `python3 align_icons.py` so icons stay centred on their text.
- **Honeycomb empty cells:** `HC_FILL=tint` (light teal, default) or `HC_FILL=white`, e.g.
  `HC_FILL=white python3 build_all.py --back-version v13-white`.
- **Wordmark / services weight:** `ZOOM_STROKE`, `DENTAL_STROKE`, `DENTAL_COL` in `src/front_v3.py`;
  `SVC_STROKE` in `src/front_services.py`.
- **Back header layout:** `HDR` in `build_back.py` (`shift` = approved white header).

## Finishing the back

One thing stops the back from going to print (the Google Maps QR is in since v14):

1. **Photos:** the scanner photo (`ph_scan.png`) is approved as is. Replace the honeycomb photos in `src/assets/` with real clinic photos, same file
   names, square, at least 1200 × 1200 px: `hx_entrance.jpg` (centre), `hx_reception.jpg`,
   `hx_treatment.jpg`, `hx_doctor.jpg`, `hx_equipment.jpg`, `hx_waiting.jpg`,
   `hx_sterilisation.jpg`.

**QR:** `QR_MAPS` in `build_back.py` opens the clinic on Google Maps (Place ID ChIJGwqoLuI5WBQRDiV81l6BqTM,
same listing as the review stand). `build_all.py` decodes it on every build.

The map (`map_svg()` in `build_back.py`) takes its geometry from Google Maps (`reference/google_maps_*.jpg`)
and its landmarks from the clinic's hand sketch: ش عبد الرسول from the Autostrad side (via ش الزهراء), clinic
at the bend opposite ماركت الفتح, then south-east past سور الجيش to the Carrefour El-Daery / مول 50 (Hub 50) road.
Schematic, not to scale. After moving a label, run `python3 check_map_labels.py` (lists overlaps; Cairo's
tall line box makes it flag near-misses too, so confirm on the render).

Then set `TAGS=0` (removes the PLACEHOLDER labels) and run
`python3 build_all.py --back-press --back-version v15`.

## Versioning

Never overwrite a released version. Bump the version, rebuild, copy the verified files into
a new `release/front-vX_back-vY/` folder, add a "changes in this version" block to the colour
spec, commit, and tag `flyer-a5/front-vX_back-vY`.

| Tag | Front | Back | Notes |
|---|---|---|---|
| `flyer-a5/front-v5_back-v4` | v5 | v4 | 11 services; back white header, taller gallery |
| `flyer-a5/front-v6_back-v5` | v6 | v5 | doctors' 12 services; honeycomb gallery |
| `flyer-a5/front-v6_back-v6` | v6 | v6 | route map redrawn from the clinic's hand sketch |
| `flyer-a5/front-v6_back-v7` | v6 | v7 | same map in the original map style |
| `flyer-a5/front-v6_back-v8` | v6 | v8 | map in the v4 composition: ش عبد الرسول, أمام أسواق الفتح |
| `flyer-a5/front-v6_back-v9` | v6 | v9 | map follows the hand sketch exactly, every landmark |
| `flyer-a5/front-v6_back-v10` | v6 | v10 | map geometry from Google Maps, landmarks from the sketch |
| `flyer-a5/front-v6_back-v11` | v6 | v11 | map labels larger, horizontal, no overlaps |
| `flyer-a5/front-v6_back-v12` | v6 | v12 | mall label مول 50, mall corner cleaned up |
| `flyer-a5/front-v6_back-v13` | v6 | v13, v13-white | scanner photo final (tag removed); honeycomb empty cells light teal or white |
| `flyer-a5/front-v6_back-v14` | v6 | v14, v14-white | Google Maps QR (same Place ID as the review stand) |
| `flyer-a5/front-v7_back-v14` | v7 | v14, v14-white | front: ZOOM bolder, DENTAL CLINIC darker/bolder, services bolder |
| `flyer-a5/front-v7_back-v15` | v7 | v15, v15-white | real clinic photos in the honeycomb, entrance in the centre, reception twice |
| `flyer-a5/front-v7_back-v16` | v7 | v16, v16-white | map redrawn exactly from the doctors' new sketch (Dec 2026) |
| `flyer-a5/front-v7_back-v17` | v7 | v17, v17-white | map: traffic arrows exactly as in the sketch |
| `flyer-a5/front-v7_back-v18` | v7 | v18, v18-white | map: all roads teal and joined; route arrows towards the clinic |
| `flyer-a5/front-v8_back-v18` | v8 | v18, v18-white | front: ZOOM larger, wordmark + tagline bolder, services 8.0 pt, small text heavier |
| `flyer-a5/front-v8_back-v19` | v8 | v19 | back: framed photo gallery with room captions instead of honeycomb, no headline |
| `flyer-a5/front-v8_back-v20` | v8 | v20 | back: entrance full height, sterilisation replaces scanner, office = مكتب الاستقبال |
| `flyer-a5/front-v8_back-v21` | v8 | v21A, v21B | back: landscape photos right of the entrance; A = 5 photos, B = 4 |
| `flyer-a5/front-v8_back-v22` | v8 | v22A, v22B | back: entrance shown whole; right column of 3 (A) or 4 (B) landscape photos |
| `flyer-a5/front-v8_back-v23` | v8 | v23A, v23B | back: v21 layout, entrance photo whole on a blurred copy of itself |
| `flyer-a5/front-v8_back-v22` | v8 | v22A, v22S | back: entrance re-framed (A slid, S whole photo square) |
| `flyer-a5/front-v8_back-v23` | v8 | v23 | back: entrance photo moved left in its frame (ENT_POS 30%) |
| `flyer-a5/front-v8_back-v24` | v8 | v24 | back: map corrected against the doctors sketch |
| `flyer-a5/front-v8_back-v25` | v8 | v25 | back map: no ش الزهراء (road = الشارع الرئيسي), clinic name under the pin |
| `flyer-a5/front-v8_back-v26` | v8 | v26 | back map: west road ش الزيتون (الجيش) |
| `flyer-a5/front-v8_back-v27` | v8 | v27 | back map: ش الإسراء removed (does not exist) |
| `flyer-a5/front-v8_back-v28` | v8 | v28 | back: west road شارع الزهراء الرئيسي; clinic name under the pin |
| `flyer-a5/front-v8_back-v29` | v8 | v29 | back: ش الإسراء restored as in the sketch |
| `flyer-a5/front-v8_back-v30` | v8 | v30, v30-honeycomb | back PRESS: final map, framed gallery and honeycomb versions |
| `flyer-a5/front-v9_back-v32` | v9 | v32-honeycomb | PRESS: honeycomb only, wider legible map, icons aligned, sterilisation photo, address spacing |
| `flyer-a5/front-v11_back-v34` | v11 | v34-honeycomb | PROOF: landline in the phone bar, waiting room photo with TV on |
| `flyer-a5/front-v11_back-v35` | v11 | v35-honeycomb | PROOF: three dark TVs switched on (montage), no highlight around the sterilisation photo |
| `flyer-a5/front-v11_back-v36` | v11 | v36-honeycomb | PROOF: map, مسجد الصديق on the west road before the junction |
| `flyer-a5/front-v11_back-v37` | v11 | v37-honeycomb | PROOF: map roads and junctions redrawn, labels spread out |
| `flyer-a5/front-v11_back-v38` | v11 | v38-honeycomb | PROOF: map, wider west strip, places clearly separated |
| `flyer-a5/front-v11_back-v39` | v11 | v39-honeycomb | PROOF: doctor map changes of 25 Dec |
| `flyer-a5/front-v11_back-v40` | v11 | v40-honeycomb | Map arrows continue down the west road, two-way below the junction |
