# Brochure aziende A5: brief per la v2

Riscontro di Yassin sulla v1 (25 dicembre 2026): l'idea è buona, livello professionale e presentazione devono salire. Gli asset nuovi si generano con Codex.

La v1 è in `release/v1/`. Il codice che la produce è in `src/`.

## Cosa resta
- A5, 20 pagine, punto metallico a destra. Arabo da pagina 1, inglese da pagina 20, incontro a 10-11.
- Testi in `src/content.py`. L'elenco dei 12 servizi è dei dottori: parole e ordine non si toccano.
- Colori: teal `#0A7183`, teal scuro `#01525A`, oro `#C89E4B`, crema `#F8F6F4`.
- Font: Cairo (arabo), Montserrat (latino e numeri), Questrial (ZOOM). Non se ne aggiungono altri.
- Logo, mappa, QR e testi sono sempre vettoriali o testo vero, mai generati.

## Cosa non va nella v1
1. La copertina è corretta ma prevedibile: foto in un cerchio e titolo su fondo piatto. Manca profondità.
2. Si parla di dipendenti e famiglie, ma in 20 pagine non c'è una persona.
3. I servizi sono un elenco con spunte. Un responsabile HR deve capirli a colpo d'occhio.
4. Metà araba e metà inglese ripetono sterilizzazione e sala visita. La reception e la sala d'attesa compaiono sia in copertina sia dentro.
5. Le pagine 3, 9, 12 e 18 hanno molto vuoto, con testo piccolo rispetto allo spazio.
6. Le quattro icone della pagina 8 sono generiche e hanno un altro stile rispetto al resto.

## Scelte per la v6 (valgono sopra tutto il resto)
La v5 "non era professionale". Riferimenti di stile in `codex/comps/v6/` (nessuna foto della clinica passata al generatore).
- Carta crema `#F8F6F4`, titoli grandi e leggeri (Cairo 400, Montserrat 300), testo piccolo, molto spazio.
- Ogni doppia pagina è una composizione sola, con una foto dominante. In 6-7 e 14-15 la foto grande attraversa la piega.
- Una sola famiglia di curve: fascia che si assottiglia, con filetto oro, come l'anello del logo. Niente fasce laterali, esagoni o cornici.
- Tutte le foto con la stessa luce (`src/grade.py`): solo luce e colore. Le strisce blu del soffitto diventano bianco caldo, come già nel flyer. Da far vedere ai dottori.
- Ingresso intero: pagina 2 e 19 a tutta larghezza, e al centro.
- Le quattro qualità e i pagamenti restano, senza riquadri.

## Correzioni di Yassin per la v5
Al dottore piacciono tutte le foto della clinica: si devono vedere benissimo, come in un album, tagliate il meno possibile, soprattutto l'ingresso. Non una griglia di foto: curve, un po' di testo, composizione creativa.
- Si usano i file interi di `photos-src` (4:3 o verticali), non i ritagli quadrati del flyer. Tv accese con `src/tv_on_wide.py` (montaggio, da approvare).
- Ingresso largo quanto la pagina (2 e 19), circa 180 dpi. La foto in uso è quadrata: non esiste una versione più ampia dello stesso scatto. Le "original" di ingresso e sterilizzazione restano sostituite.
- Album a pagina 5-7 e 14-16: una foto larga quanto la pagina che finisce in una curva, una seconda con due angoli tondi e bordo oro, titolo e una riga. La stessa curva passa da una pagina all'altra.
- Reception e sala grande sono sulle copertine, tra due curve.
- La pagina "Dal controllo alla cura" è uscita per fare posto. I testi restano in `content.py` (`path`).
- Testi nuovi in `album`, da confermare con i dottori.
- Fuori: corridoio (`hx_doctor`, si vede la porta del bagno) e poltrona (`hx_waiting_original`, non usata nel flyer finale).

## Scelta di Yassin per la v4: griglia
La v3 era "sfarfallata, non organizzata". Tra tre proposte (`codex/comps/`) ha scelto la A, griglia, da rendere più professionale con logo, curve ed esagoni già confermati nel flyer.
- Una sola griglia: testo e foto larghi 117 mm, 19 mm dal bordo esterno e 12 mm dalla piega. Titolo, filetto oro e inizio del contenuto sempre alla stessa altezza.
- Fascia teal sul bordo esterno, che nasce dalla curva d'angolo del flyer, con simbolo e nome.
- Una sola onda attraversa le due pagine aperte. Le due copertine si completano con la stessa curva.
- Foto rettangolari e intere, nome sotto. Esagoni del flyer per servizi e passaggi. Niente personaggi.

## Correzioni di Yassin per la v3 (valgono sopra tutto il resto)
Il dottore tiene molto alla clinica: il giro nelle stanze è la parte più importante.
- Foto intere, senza onde, etichette o oggetti sopra. Il nome della stanza sta sotto. Fanno eccezione le copertine.
- Ingresso intero a pagina 2 e 19 e al centro. Sterilizzazione intera a pagina 8 e 13.
- Niente personaggi illustrati (`team`, `dentist`). Al loro posto decorazioni del flyer: esagoni, onde, filetti oro, simbolo del logo.
- Televisori sempre accesi. Quello della sala d'attesa si accende con `src/tv_on_lobby.py` (montaggio).

## Decisione finale di Yassin sulla v2
La prima prova (fondo teal scuro, foto nel cerchio, dente davanti, logo orizzontale) è stata scartata: logo, foto, posizioni e misure non andavano. La v2 segue il flyer approvato, e dove è diversa dalla tabella sotto vale questa sezione:
- Fondo bianco, angolo curvo e onda del flyer (`src/flyer.py`, stesse misure). Niente cerchi grandi.
- Logo verticale del flyer: disco teal, ZOOM, DENTAL CLINIC, filetto e slogan. Mai la versione orizzontale.
- Foto larghe quanto la pagina, senza oggetti davanti. Ingresso nell'esagono del flyer.
- `cover-tooth` e `cover-bg` non sono usati.
- Solo foto già usate nel flyer o nella v1. In `photos-src` l'ingresso e la sterilizzazione "original" sono versioni sostituite.

## Direzione della v2 (prima ipotesi)
Un solo linguaggio: il cerchio "zoom" della v1 più una famiglia di oggetti 3D in ceramica bianca, teal e oro, la stessa del dente del flyer. Gli oggetti escono dal cerchio e dalle fasce, così la pagina ha profondità. Niente altre decorazioni. Una sola immagine dominante per pagina.

| Pagine AR / EN | v2 | Asset |
|---|---|---|
| 1 / 20 | Fondo `cover-bg` continuo su tutte e due le copertine. Cerchio con la foto e `cover-tooth` davanti, che supera il bordo del cerchio. Titolo più grande. | `cover-bg`, `cover-tooth` |
| 2 / 19 | Foto a tutta pagina, come ora | nessuno |
| 3 / 18 | Lettera più grande nella metà alta, `team` in basso su una fascia curva teal chiaro. Nomi dei dottori in una riga ordinata, non in fondo da soli. | `team` |
| 4 / 17 | Griglia 3 x 4: oggetto 3D e nome del servizio sotto. Ordine di lettura da destra in arabo, da sinistra in inglese. | `services-a-1..6`, `services-b-1..6` |
| 5 / 16 | Foto della sala in alto, `dentist` che esce dalla fascia teal accanto ai tre passaggi | `dentist` |
| 6-7 / 14-15 | Album. Nessuna foto ripetuta tra le due lingue finché ce ne sono di diverse. | nessuno |
| 8 / 13 | Sterilizzazione. Icone ridisegnate in SVG, un solo spessore. Foto o taglio diverso tra arabo e inglese. | nessuno |
| 9 / 12 | Tre passi con oggetti 3D grandi e numeri. Riquadro del pagamento allineato alla griglia. | `steps-1..3` |
| 10-11 | Ingresso, mappa, QR. Struttura della v1, con margini e gerarchia rifiniti. | nessuno |

Abbinamento servizi e immagini, nell'ordine del flyer:
- `services-a`: 1 كشف شامل, 2 علاج أسنان الأطفال, 3 تقويم الأسنان, 4 حشوات تجميلية, 5 علاج الجذور, 6 التركيبات الثابتة و المتحركة
- `services-b`: 1 الڤينيرز, 2 تركيبات الزيركون و الايماكس, 3 ابتسامة هوليوود الثابتة و المتحركة, 4 تنظيف و تلميع الاسنان, 5 تبييض الاسنان, 6 زراعة الاسنان

Regole tipografiche (A5): titoli 24-30 pt, testo almeno 11 pt in arabo e 10 pt in inglese, didascalie almeno 9 pt. Margini di 13 mm. Una griglia sola per tutte le pagine interne.

## Asset
Prompt in `codex/prompts/`, elenco e misure in `codex/assets.json`, script in `codex/generate.py`.

```
cd print/company-brochure/codex
python generate.py          # crea quelli che mancano
python generate.py team     # ne rifà uno, tiene il vecchio
python generate.py --check  # solo ritaglio e controlli
```

- Lo script chiama `codex exec`, recupera l'immagine, toglie il fondo, divide i fogli in oggetti singoli e controlla la risoluzione. I file pronti vanno in `assets-in/`.
- Lo script è stato provato solo con un Codex simulato. Se la vera CLI si comporta in modo diverso, leggere `codex/raw/<nome>.log` e correggere `generate()`.
- Se Codex non risponde: generare in ChatGPT con lo stesso prompt (più `_style.txt`, tranne `cover-bg`), salvare in `codex/raw/<nome>.png`, poi `--check`.
- Guardare sempre `codex/raw/_proof.png`: mani, denti, scritte finte, bordi magenta, luce uguale. Se un'immagine non va, correggere il prompt e rifarla. Massimo 3 tentativi, poi chiedere a Yassin.
- Le ombre a terra vanno in un PNG sfocato sotto l'oggetto. Niente ombre CSS e maschere SVG: in anteprima sul telefono possono uscire grigie.

## Limiti
- **Le foto della clinica non si passano a un generatore.** Mostrano un posto vero che l'azienda visiterà. Vanno bene luce, colore, taglio e ingrandimento.
- **Le persone restano chiaramente illustrate.** Non devono sembrare foto dei dottori, dello staff o di pazienti. Nessun nome accanto ai personaggi.
- Niente sconti, prezzi, orari, anni di esperienza, numero di pazienti o certificazioni: non sono confermati.
- Il numero fisso non si scrive: `02 2447 1825` e `24473794` (insegna) non coincidono.
- Nei PDF per i dottori nessun riferimento agli strumenti usati, anche nei metadati. Se i dottori chiedono come sono fatte le immagini, si risponde con la verità.

## Note tecniche
- Nel PDF un elemento CSS più alto della pagina si spezza e si deforma: cerchi e archi grandi si disegnano con `P.disc` e `P.ring` (SVG a pagina intera).
- Asset grandi: PNG ridotto alla misura stampata a 300 dpi, per tenere leggero il PDF.
- Riga sottile alla piega in anteprima: viene dall'unione di due pagine. Per eliminarla, comporre le doppie pagine direttamente in HTML.

## Finito quando
1. 20 pagine 148 x 210 mm, abbondanza 3 mm, font incorporati, inchiostro sotto il 300%, segni di taglio solo K100, i due QR letti dal PDF finale (`src/export.py v2`).
2. Ogni pagina è stata guardata a 150 dpi, da sola e in doppia pagina, accanto alla v1.
3. Un responsabile HR capisce in 10 secondi chi è la clinica, cosa offre e come iniziare.
4. File in `release/v2/`. La v1 non si tocca.
