# Review stand (رأيك يهمنا), A5 148 x 210 mm

- `ZoomDental_ReviewStand_A5_v14_source.html`: current source, self-contained (fonts and images embedded).
- `src/ZoomDental_ReviewStand_140x210_v12_source.html`: v12 (10 Oct 2026, 140 x 210), the base of every later version.
- `src/build_v14.py`: v12 -> v13 (values of 3 Dec 2026) -> v14. Run from `src/` (paths inside point to /home/claude/rv; adjust).
- `src/export.sh` + `finish.py`: PDF, CMYK, K100, crop marks. They use the instapay-stand `scripts/export_print.py`.
- `final/`: delivered v14 files.

v14 (21 Dec 2026): DENTAL CLINIC 11.8 -> 13.8 pt and heavier (doctor's voice note 5 at 1:15, photo WA0024);
page widened to A5, content centred, frame and band widened.
Known: CMYK files hold one luminosity soft mask (gradient under يهمنا) that the iPhone preview may draw grey; print is fine.
