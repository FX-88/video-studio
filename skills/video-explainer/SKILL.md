---
name: video-explainer
description: Crea un video animato breve in un solo pezzo, fino a circa 20 secondi, dallo script al file finito. Usala per clip rapide e prove. Per video più lunghi c'è video-segments, per il processo completo full-generation.
argument-hint: "[argomento o cartella con script.txt] [--lang it|en|es|fr|de|pt]"
---

# /video-explainer

`VS` = `"${CLAUDE_PLUGIN_ROOT}/scripts/vs" "${CLAUDE_PLUGIN_DATA}"`. Per `$ARGUMENTS`.

**Lingua** di script, voce e testi a schermo: `--lang`, altrimenti quella del profilo.

1. Se non c'è uno script, scrivilo: 35-45 parole, una sola idea, apertura e finale secondo `${CLAUDE_PLUGIN_ROOT}/modelli/script.md`, regia della voce come in `/audio-voice`. Ogni dato ha una fonte in `sources.md`.
2. `VS voce --text CARTELLA/script.txt --out CARTELLA [--lang XX]`. Se supera i 20 secondi, accorcia oppure passa a `/video-segments`.
3. `VS segmenti CARTELLA --format 9:16 --whole` (o `16:9`).
4. Scrivi `scene/drawings.js` e `scene/seg-01.html` seguendo le sezioni 2, 3 e Suono di `/video-segments`.
5. `VS render CARTELLA prova`, guarda il foglio, correggi, poi `VS render CARTELLA finale` e `VS unisci CARTELLA`.
6. Memoria: `VS stato ricorda CARTELLA "argomento in una frase"`, poi "Video fatto" di `video-studio:ideas-save`: così non si ripete.

Non usare `build-film.mjs` dell'originale: sceglierebbe una voce inglese e non farebbe le verifiche.

Non modificare i file del plugin (`${CLAUDE_PLUGIN_ROOT}`): se trovi un errore, segnalalo all'utente.
