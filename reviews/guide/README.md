# Clinic guide (Arabic PDF)

`Zoom_Dental_دليل_صفحة_التقييم.pdf` explains the feedback page to the clinic: what the patient fills in, where the answers go, daily use, and tablet setup (Android and iPad).

## Rebuild

Needs Python 3 with `playwright` (Chromium), `pillow` and `segno`. Run from this folder:

```
python3 shots.py   # screenshots of ../index.html with sample data; nothing is sent to the Sheet
python3 build.py   # writes guide.html and the PDF
```

The text and the links are in `build.py`. Rerun `shots.py` after any change to the page.
