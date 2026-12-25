# Prompt per Claude Code

```
Lavora sul repo yassingamalz/zoom-dental-links, branch print/company-brochure,
cartella print/company-brochure. Obiettivo: la v2 della brochure A5 per le
aziende di Zoom Dental Clinic, a un livello molto più professionale della v1.

1. Leggi BRIEF.md, src/content.py e src/build.py, poi guarda tutte le pagine di
   release/v1/Zoom_Dental_Company_Brochure_v1_preview.pdf.
   Se hai la skill zoom-design, usala.

2. Prepara l'ambiente: pip install -r requirements.txt. Servono anche Chrome,
   Ghostscript e Poppler. Rifai la v1 con src/build.py per verificare che
   funzioni, prima di cambiare qualcosa.

3. Controlla Codex: "codex --version" e "codex login status". Se manca il
   login, fermati e dimmi di lanciare "codex login".

4. Genera prima solo un'immagine: python codex/generate.py cover-tooth
   Aprila e controllala. Se va bene, genera le altre con
   python codex/generate.py, poi guarda codex/raw/_proof.png.
   Rifai quelle con difetti, massimo 3 tentativi ciascuna.

5. Costruisci prima la copertina e la doppia pagina dei servizi (4-5).
   Mostrami le immagini e aspetta il mio ok sullo stile.

6. Dopo il mio ok fai tutte le altre pagine, in arabo e in inglese, seguendo
   la tabella del BRIEF. Guarda ogni pagina a 150 dpi e correggi prima di
   mostrarmela. Sii severo: se una pagina sembra un modello generico, rifalla.

7. Esporta con src/export.py v2 e src/spec.py. Tutti i controlli del BRIEF
   devono passare. Salva in release/v2/ senza toccare la v1.

8. Aggiorna README.md, fai commit e push su print/company-brochure.
   Non fare merge su main.

Rispetta la sezione "Limiti" del BRIEF. I testi nuovi in arabo e in inglese
devono essere naturali, senza promesse che i dottori non hanno confermato.
Alla fine dimmi cosa hai cambiato, cosa resta da confermare e la fonte di
ogni dato.
```
