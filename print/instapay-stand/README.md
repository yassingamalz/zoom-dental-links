# InstaPay stand, Zoom Dental Clinic

Inserto per l'espositore in acrilico con il QR InstaPay di Dr. Omar (`omaraboelyazeed250@instapay`). Prodotto da NovaVista Solutions.

Versione attuale: **v10**, 3 dicembre 2026. La v9 (12 ottobre 2026) resta in `final/` ed è riproducibile dal commit `19fd81c`.

Modifiche della v10, chieste dal dottore:
- ZOOM più grande del 9% e più marcato (contorno teal di 0,24 mm, perché Questrial non ha il bold); DENTAL CLINIC segue.
- Testi accanto al QR più grandi del 12% e in Bold; footer più grande del 10–13% e in ExtraBold/Bold.
- Riquadro IPA da 70,1 × 16,6 a 78,9 × 18,6 mm: la riga dell'indirizzo è alta 11,3 mm, così ci si può attaccare un'etichetta.
- Nuovo blocco pagamento con carta: pill con i marchi Visa e Mastercard a sinistra del portafoglio, con la parola "mastercard" accanto al simbolo; a destra "نقبل فيزا وماستركارد / WE ACCEPT VISA & MASTERCARD". Le due parti stanno sulla stessa linea centrale e dentro i margini del layout (88 e 935 px); il footer è sceso di 2 mm per far posto alla riga.

Le modifiche stanno in `buildkit/v10.py` (fattori di corpo, pesi, riquadro IPA) e in `buildkit/build.py` (`ipa_svg`, `cards_svg`, `cards_text`, `text_divs`). `buildkit/v9_boxes.json` contiene le scatole dei testi della v9, usate per tenere gli allineamenti. I marchi delle carte sono in `buildkit/assets/cards/` (Visa da Simple Icons 16.39.0, con licenza e disclaimer); il simbolo Mastercard è disegnato con i colori ufficiali. Se la banca o il fornitore del POS danno i file ufficiali dei marchi, vanno sostituiti.

Lo storico completo è nella sezione "CHANGES" di `ZoomDental_InstaPayStand_A5_v10_COLOUR_SPEC.txt`.

## Formato

| Misura | Valore |
|---|---|
| Rifilo | 148 × 210 mm (A5) |
| Abbondanza | 3 mm per lato, pagina 154 × 216 mm |
| Margine per i segni di taglio | 5 mm per lato, pagina 164 × 226 mm (464,882 × 640,63 pt) |
| Segni di taglio | lunghi 4 mm, a 4 mm dal rifilo, 0,25 pt, solo K100 |
| Box PDF | TrimBox e BleedBox impostati nei PDF bleed e PRESS |

Il build lavora sulla griglia del comp approvato, 1054 × 1492 px. Un pixel vale 148/1054 mm in orizzontale e 210/1492 mm in verticale (lo 0,2% in più).

## Contenuto della cartella

```
print/instapay-stand/
  README.md
  ZoomDental_InstaPayStand_A5_v9_source.html     sorgente autonomo: font, loghi e QR incorporati
  ZoomDental_InstaPayStand_A5_v9_buildkit.zip    build kit come consegnato
  ZoomDental_InstaPayStand_A5_v9_COLOUR_SPEC.txt colori, tipografia, QR, istruzioni per la tipografia
  final/
    ZoomDental_InstaPayStand_A5_v9_PRESS_cropmarks_CMYK.pdf   da mandare in stampa
    ZoomDental_InstaPayStand_A5_v9_bleed_CMYK.pdf             con abbondanza, CMYK
    ZoomDental_InstaPayStand_A5_v9_plain.pdf                  formato rifilato, RGB, per l'approvazione
    ZoomDental_InstaPayStand_A5_v9_300dpi.png                 prova a 300 dpi
  buildkit/      il build kit scompattato (5 righe corrette, vedi sotto)
  scripts/
    export_print.py    PDF con Playwright, CMYK con Ghostscript, segni di taglio con pikepdf, verifica
    export_assets.py   esporta gli asset vettoriali in SVG dai dati del build
  assets/
    raster/   instapay_wordmark.png, ipn_mark.png, ipn_mark_alpha.png (file ufficiali forniti)
    vector/   logo, QR, icone e decorazioni in SVG, a misura di stampa
  fonts/      tutti i font del build in woff2, istanze custom comprese
```

Gli SVG in `assets/vector/`:

| File | Cosa contiene |
|---|---|
| `logo_mark.svg` | marchio Zoom Dental, vettoriale ufficiale |
| `instapay_qr_modules.svg` | moduli del QR, K100 |
| `instapay_qr_as_printed.svg` | QR come stampato: moduli, alone bianco e logo IPN |
| `ipn_halo.svg` | alone bianco dietro il logo IPN, 0,6 mm attorno al contorno |
| `heart_left.svg`, `heart_right.svg` | i due cuori viola, con il tratto di luce |
| `footer_icon_heart.svg` | icona cuore del footer (nuova in v9) |
| `footer_icon_shield.svg`, `footer_icon_bolt.svg`, `footer_icon_phone.svg` | icone del footer, tracciate dal comp |
| `tooth_watermark.svg` | dente in filigrana, tracciato dal comp |

Le icone del footer e l'alone sono bianchi, come in stampa: su sfondo bianco non si vedono.

## Rigenerare i PDF da zero

Procedura provata il 3 dicembre 2026 su Ubuntu 24.04.5, in un ambiente pulito, partendo solo da questa cartella.

| Dipendenza | Versione usata |
|---|---|
| Python | 3.13.18 |
| Ghostscript | 10.02.1 |
| poppler-utils (pdftoppm, pdffonts, pdfinfo) | 24.02.0 |
| playwright (Python) | 1.63.0, con Chromium 158.0.8127.88 |
| pikepdf | 10.16.0 |
| segno | 1.6.6 |
| numpy | 2.5.3 |
| opencv-python-headless | 5.0.0.93 |
| scipy | 1.18.1 |
| scikit-image | 0.26.0 |
| pillow | 13.0.0.post1 |
| fonttools | 4.67.0 |
| brotli | 1.2.1 |
| zxing-cpp | 3.2.1 |
| potracer | 0.0.4 |

```bash
sudo apt-get install -y ghostscript poppler-utils
python3 -m pip install playwright==1.63.0 pikepdf==10.16.0 segno==1.6.6 numpy==2.5.3 \
  opencv-python-headless==5.0.0.93 scipy==1.18.1 scikit-image==0.26.0 pillow==13.0.0.post1 \
  fonttools==4.67.0 brotli==1.2.1 zxing-cpp==3.2.1 potracer==0.0.4
python3 -m playwright install chromium

cd print/instapay-stand/buildkit
./export_all.sh ZoomDental_InstaPayStand_A5_v10
```

Per riottenere la v9: `git checkout 19fd81c -- .` in questa cartella, poi lo stesso comando con `_v9`.

I quattro file finali escono in `buildkit/out/` in circa 10 secondi. `export_all.sh` fa questo:

1. `build.py` scrive `stand_plain.html` (rifilo) e `stand_bleed.html` (con abbondanza) dai dati in `params.json`, `svgtext.json`, `traced.json` e dagli altri JSON.
2. `export_print.render_pdfs` stampa i due HTML in PDF con Playwright e Chromium.
3. `export_print.to_cmyk` converte il PDF con abbondanza in CMYK con Ghostscript.
4. `finish.py` porta a K100 puro i riempimenti in nero ricco (testi neri e QR), imposta MediaBox, TrimBox e BleedBox, aggiunge con pikepdf i segni di taglio su un livello solo K e produce il PNG a 300 dpi.
5. `pdftoppm` crea `v2_ref.png`, un render alla scala del comp per i confronti.

Per controllare il file di stampa:

```bash
cd print/instapay-stand/buildkit
python3 -c "import sys; sys.path.insert(0,'../scripts'); from export_print import verify; verify('out/ZoomDental_InstaPayStand_A5_v9_PRESS_cropmarks_CMYK.pdf', qr_expect=open('real/payload.txt').read(), qr_window=(350,595,710,955), ref=(1054,1492), trim=(148,210), bleed=3, marks=5)"
```

Risultato atteso: 1 pagina da 464,882 × 640,63 pt, tutti i font incorporati, copertura massima 281% e nessun pixel sopra il 300%, segni di taglio solo K100, QR che si decodifica nel link esatto.

Confronto della rigenerazione del 3 dicembre con il v9 consegnato. I font incorporati sono gli stessi e tutti i controlli sopra passano. Testi neri, riga IPA e QR risultano K100 puro. A 150 dpi cambia lo 0,02% dei pixel, solo dentro le due scritte sfumate INSTAPAY e عبر إنستاباي: Chromium le rasterizza in modo appena diverso da una versione all'altra. Per lo stesso motivo `finish.py` segnala 8 riempimenti portati a K100 invece degli 11 del 12 ottobre, senza effetti sul nero stampato.

Per riesportare gli SVG degli asset:

```bash
cd print/instapay-stand/buildkit
python3 ../scripts/export_assets.py ../assets/vector
```

### Differenze tra lo zip e buildkit/

Lo zip è rimasto com'era. In `buildkit/` ho corretto cinque righe che puntavano a percorsi della vecchia sessione di lavoro e che, fuori da quella, facevano uscire i PDF senza font:

| File | Correzione |
|---|---|
| `common.py` | i font si cercano in `fonts/` accanto allo script, non in `/home/claude/ip/fonts/` |
| `render.py` | apre l'HTML dalla cartella corrente, non da `/home/claude/ip/` |
| `export_all.sh`, `finish.py`, `loop.py` | importano `export_print.py` da `../scripts`, non dalla cartella della skill zoom-design |

### Script di misura e calibrazione

Non servono per rigenerare la v9. Servono solo se cambiano un testo o un elemento.

| Script | Cosa fa |
|---|---|
| `calib.py` | risolve corpo e tracking di ogni riga contro la larghezza misurata sul comp (`comp.png`) e scrive `params.json` |
| `svgcal.py` | lo stesso per le due righe sfumate, scrive `svgtext.json` |
| `loop.py` | rigenera il PDF, misura ogni riga sul raster esportato e corregge `params.json` e `svgtext.json`. Li sovrascrive: va usato solo quando si cambia un testo |
| `verify11.py` | confronto 1:1 di 68 elementi e 9 curve con il comp, su un render `v*_ref.png` |
| `meas.py`, `meas_curves.py`, `numdiff.py` | misure sul comp e confronto numerico dei testi |
| `trace.py`, `mk_halo.py`, `fit_hearts.py`, `fit_hearts4.py`, `fit_shadow.py` | producono `traced.json`, `ipn_halo.json`, `hearts2.json` e i valori delle ombre |
| `cmp/make.py`, `cmp/template.html` | generano la pagina di confronto con il comp |

## Tabella tipografica (v9)

La tabella vale per la v9. Per la v10 moltiplica i corpi per i fattori in `buildkit/v10.py`; la tabella v10 riassunta è in `ZoomDental_InstaPayStand_A5_v10_COLOUR_SPEC.txt`, sezione TYPOGRAPHY AS PRINTED.

Corpo e tracking sono convertiti dalla griglia del comp con 1 px = 148/1054 mm. Il tracking è il `letter-spacing` applicato in Chromium; le righe arabe non ne hanno, perché spezzerebbe le legature.

| Elemento | Font | Peso | Corpo (pt) | Tracking (pt) | Tracking (‰ em) | Note |
|---|---|---|---:|---:|---:|---|
| ZOOM | Questrial | Regular | 30,59 | −0,031 | −1 | |
| DENTAL CLINIC | Questrial | Regular | 8,24 | +1,065 | +129 | contorno di 0,3 px nello stesso teal, per il peso del comp |
| EASY PAYMENT | Plus Jakarta Sans | ExtraBold | 14,96 | −0,334 | −22 | |
| WITH | Plus Jakarta Sans | ExtraBold | 14,96 | +0,531 | +35 | |
| INSTAPAY | Plus Jakarta Sans | ExtraBold Italic | 22,52 | 0 | 0 | sfumatura viola-arancio |
| ادفع بسهولة | Cairo | ExtraBold | 18,44 | 0 | 0 | |
| عبر إنستاباي | Cairo | ExtraBold | 19,37 | 0 | 0 | sfumatura viola-arancio |
| Scan the QR code | Manrope | Medium | 8,75 | 0 | 0 | |
| or click the link | Manrope | Medium | 8,55 | 0 | 0 | |
| to send money | Manrope | Medium | 8,66 | 0 | 0 | |
| easily & securely | Manrope | Bold | 8,72 | 0 | 0 | teal |
| امسح الكود أو اضغط | Cairo | Medium | 7,75 | 0 | 0 | |
| علـى الرابـط لإرسـال | Cairo | Medium | 8,36 | 0 | 0 | |
| المال بسهولة وأمان | Cairo | SemiBold | 8,10 | 0 | 0 | teal |
| omaraboelyazeed250@instapay | Manrope | Medium | 9,68 | 0 | 0 | |
| Powered by | Manrope | Medium | 8,37 | 0 | 0 | |
| دفـع آمـن | Cairo | 650 (istanza custom) | 8,57 | 0 | 0 | footer |
| ومـوثـوق | Cairo | 650 | 8,23 | 0 | 0 | footer |
| تحويل فوري | Cairo | 650 | 7,60 | 0 | 0 | footer |
| وسهل | Cairo | 650 | 7,94 | 0 | 0 | footer |
| ادفع مـن أي | Cairo | 650 | 7,71 | 0 | 0 | footer |
| بنك في مصر | Cairo | 650 | 8,45 | 0 | 0 | footer |
| شكراً لدعمك | Cairo | 650 | 8,22 | 0 | 0 | footer |
| وثقتك بنا | Cairo | 650 | 9,24 | 0 | 0 | footer |
| SAFE & SECURE | Manrope | SemiBold | 5,86 | +0,291 | +50 | footer |
| PAYMENT | Manrope | SemiBold | 5,86 | +0,316 | +54 | footer |
| INSTANT & EASY | Manrope | SemiBold | 5,86 | +0,309 | +53 | footer |
| TRANSFER | Manrope | SemiBold | 5,86 | +0,398 | +68 | footer |
| PAY FROM ANY | Manrope | SemiBold | 5,86 | +0,438 | +75 | footer |
| BANK IN EGYPT | Manrope | SemiBold | 5,86 | +0,446 | +76 | footer |
| THANK YOU FOR | Manrope | SemiBold | 5,86 | +0,412 | +70 | footer |
| YOUR TRUST | Manrope | SemiBold | 5,86 | +0,369 | +63 | footer |

Valori da `buildkit/params.json`, `buildkit/svgtext.json` e `buildkit/items.py`.

## QR

Il QR codifica il link di pagamento firmato di InstaPay per `omaraboelyazeed250`, letto dal QR dell'app (`buildkit/real/app_qr.jpg`) e salvato in `buildkit/real/payload.txt`, 157 caratteri. Il parametro `ISIGN` è una firma: cambiando anche un solo carattere il link smette di funzionare, quindi il QR non va né accorciato né ricodificato a mano.

Codifica segno, versione 13, correzione d'errore H (lo stesso livello dell'app), 69 moduli. In stampa misura 42,27 mm, con moduli da 0,613 mm, ed è centrato nella cornice viola. Al centro c'è il logo IPN ufficiale su un alone bianco che segue il contorno del logo a 0,6 mm.

## Font

Tutti i file in `fonts/` sono istanze statiche in woff2, con le name table riscritte (ID 1, 2, 4, 6, 16, 17) e il peso giusto in OS/2. Senza questa riscrittura Chromium e il controllo preliminare della tipografia vedono ogni peso come "Regular".

| File | Famiglia e peso |
|---|---|
| `Cairo-400` … `Cairo-900` | Cairo Regular, Medium, SemiBold, Bold, ExtraBold, Black |
| `Cairo-650` | istanza custom a peso 650, tra SemiBold e Bold, ricavata da `ofl/cairo/Cairo[slnt,wght].ttf` di google/fonts con wght 650 e slnt 0. Usata per l'arabo del footer |
| `Manrope-400` … `Manrope-700` | Manrope Regular, Medium, SemiBold, Bold |
| `PlusJakartaSans-700`, `PlusJakartaSans-800` | Plus Jakarta Sans Bold, ExtraBold |
| `PlusJakartaSans-800i` | istanza custom ExtraBold Italic, ricavata da `ofl/plusjakartasans/PlusJakartaSans-Italic[wght].ttf` con wght 800. Usata per INSTAPAY |
| `Questrial-400` | Questrial Regular, per ZOOM e DENTAL CLINIC |

Le due istanze custom sono state ricavate dai font variabili di google/fonts indicati sopra. Gli altri file sono stati estratti dal sorgente del review stand v10, dove erano già incorporati. In `buildkit/fonts/` ci sono gli stessi file: è da lì che `common.py` li incorpora nell'HTML.

## v11-v13 (21-22 Dec 2026)
- v11: doctor's notes (voice 5, photo WA0025): bigger wordmark, frame like the review stand, QR side texts +4 pt, footer texts larger. Overrides in `buildkit/v11.py`.
- v12: wordmark matched to review stand v13/v14 (ZOOM 45.6 pt, DENTAL CLINIC 13.8 pt).
- v13: CSS box-shadows replaced by RGBA PNGs (`buildkit/shadow.py`); the iPhone preview drew them as grey boxes. Same look.
Build: `cd buildkit && ./export_all.sh ZoomDental_InstaPayStand_A5_v13`.
