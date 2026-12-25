# Stand social media A5: brief per la v2

La base è la v1b (`final/`, `src/build.py`), con la disposizione corretta il 25 dicembre 2026. La v2 tiene la stessa struttura e le stesse posizioni e sostituisce le due illustrazioni con asset 3D generati in ChatGPT.

## Cosa resta uguale
- Formato A5, 148 x 210 mm, abbondanza 3 mm. Cornice, logo, fascia teal, font, testi e posizioni della v1b.
- QR: https://zoom-dental-links.zoomdentalcliniccairo.workers.dev/?src=stand
- Loghi social, scritte e marchio Zoom sono vettoriali: non vanno mai generati.
- Colori: teal #0A7183, teal scuro #01525A, oro #BD8634.

## Asset da generare (salvarli in `assets-in/`)

### 1. `phone.png` (telefono, a destra del QR)
```
A 3D rendered smartphone, soft glossy plastic style, rounded edges, body in teal #0A7183,
seen from the front and tilted about 8 degrees clockwise. The screen is plain white with one
empty teal circle near the top and four empty rounded rectangle buttons stacked below it:
the first three pale teal #DDECEF, the last one solid teal #0A7183. The circle and the
buttons are completely blank: no icons, no letters, no logos.
Soft studio light from the upper left, small soft contact shadow under the phone.
Portrait canvas 1024x1536, object centred, whole object visible.
Output a PNG with a real alpha channel. No background, no text, no lettering, no watermark,
no border, no frame. Do not add any element that is not described above.
```

### 2. `social-bubbles.png` (gruppo a sinistra del QR)
```
A small cluster of three 3D objects, soft glossy plastic style: a large teal #0A7183 speech
bubble with a white heart on it, a smaller white speech bubble with three teal dots, and a
small gold #BD8634 heart floating above them. Friendly, clean, rounded shapes.
Same soft studio light from the upper left, small soft contact shadow below.
Square canvas 1024x1024, group centred, whole group visible.
Output a PNG with a real alpha channel. No background, no text, no lettering, no logos,
no watermark, no border, no frame. Do not add any element that is not described above.
```

## Controlli quando arrivano
- Trasparenza vera (provarli su fondo teal), nessuna scritta, nessun logo inventato.
- Spazio a disposizione: telefono circa 30 x 45 mm, gruppo circa 30 x 28 mm. Servono almeno 330 x 530 px e 330 x 310 px.

## Lavoro da fare
1. In `src/build.py` sostituire `phone()` con `phone.png` e disegnarci sopra, in vettoriale, marchio Zoom e icone Instagram, Facebook, TikTok, WhatsApp (`src/icons/`).
2. Sostituire l'immagine `bubble` con `social-bubbles.png`.
3. Niente ombre CSS e niente maschere SVG: in anteprima sul telefono possono uscire grigie.
4. Esportare come `ZoomDental_SocialStand_A5_v2` con `src/export.sh` (cambiare `S=`). Non sovrascrivere v1 e v1b.
5. Verificare sul PDF finale: QR leggibile, font incorporati, inchiostro sotto il 300%, segni di taglio solo K100.
6. Caricare sorgenti e `final/` nel branch `print/stands-sources`.
