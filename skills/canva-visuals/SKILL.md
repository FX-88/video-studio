---
name: canva-visuals
description: Prepara con Canva immagini, grafiche e brevi clip da inserire nelle scene di un video, quando in codice verrebbero male. Usala solo se Canva è attivo nel profilo. Non per le copertine.
argument-hint: "[cartella del lavoro]"
---

# /canva-visuals

Se `canva` in `${CLAUDE_PLUGIN_DATA}/profile.md` è `no`: a mano, chiedi se attivarlo; dentro un workflow, non fare nulla e non chiamare il connettore.

Per ogni scena scegli il primo metodo che funziona: **codice** (testi, grafici, icone, schemi, forme, 2D e 3D), poi **immagine Canva** (soggetti realistici, ambienti, texture complesse), infine **clip Canva** (solo movimento realistico).

**Immagini:** massimo 4 nei video brevi e 10 nei lunghi, coerenti con `style.json`, proporzioni del video, nessun testo dentro. Riusa quelle già create per l'argomento. Salvale in `scene/immagini/` e inseriscile con un movimento leggero. Annotale in `segments.json` (`immagini`).

**Clip:** chiedi conferma prima di ognuna, dicendo a cosa serve: può consumare gran parte del limite IA mensile. Con `--auto` non generarne, usa un'immagine animata. Massimo 2 per video, usane 2-4 secondi, senza audio, nella stessa risoluzione, fps, codec e formato colore degli altri segmenti.

Niente persone reali riconoscibili, marchi, personaggi protetti o immagini realistiche presentate come fatti veri. Annota in `log.md` ciò che è creato con l'IA. Se Canva non risponde, fai la scena in codice e continua.

**Limite attuale:** `/edit-join` non accetta ancora segmenti di tipo `clip`. Finché non è provato con Canva attivo, usa solo immagini.
