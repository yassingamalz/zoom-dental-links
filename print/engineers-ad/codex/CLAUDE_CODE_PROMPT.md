# Annuncio Engineers Syndicate, v2 con asset 3D

Istruzioni per Claude Code. Cartella di lavoro: `print/engineers-ad`, branch `print/engineers-syndicate-ad`.
Obiettivo: più profondità nel disegno. Testi, logo, numeri e QR della v1 non cambiano.

1. Controlla `codex --version` e `codex login status`. Se manca Codex: `npm install -g @openai/codex`. Se manca il login, fermati e chiedi a Yassin di lanciare `codex login`.
2. `pip install -r requirements.txt`. Servono anche Chrome, Ghostscript e Poppler: se ne manca uno, dillo prima di andare avanti.
3. Prova con un'immagine: `python codex/generate.py hero`. Apri `codex/raw/hero.png` e controllala.
4. Se va bene: `python codex/generate.py` crea le altre (`wave`, `corner`, `backdrop`, `accents`). Guarda `codex/raw/_proof.png`: forme, scritte finte, bordi magenta, stessa luce. Rifai quelle con difetti, massimo 3 tentativi ciascuna.
5. `cd src`, poi `python build.py v2`. Apri il PNG in `release/v2`.
   - Nessun testo coperto dalle immagini, soprattutto l'ultima riga dei servizi e la riga degli orari.
   - Se un'immagine cade male, correggi solo posizione e misura nelle chiamate `art(...)` di `build.py`.
   - Font tutti incorporati, TAC sotto 300%, QR leggibile. Il blocco `overflow` con il solo logo ZOOM è normale.
6. Non toccare `release/v1`. Commit e push sullo stesso branch, nessun merge su main.
7. Mostra a Yassin il PNG della v2 e digli quali immagini hai rifatto.

Le foto della clinica non si passano al generatore. Nei PDF nessun riferimento agli strumenti usati.
