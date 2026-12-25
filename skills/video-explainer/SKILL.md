---
name: video-explainer
description: Crea un video animato breve in un solo pezzo, fino a circa 20 secondi, dallo script al file finito. Usala per clip rapide e prove. Per video più lunghi c'è video-segments, per il processo completo full-generation.
argument-hint: "[argomento o cartella con script.txt] [--lingua it|en|es|fr|de|pt]"
---

# /video-explainer

`VS` = `"${CLAUDE_PLUGIN_ROOT}/scripts/vs" "${CLAUDE_PLUGIN_DATA}"`. Per `$ARGUMENTS`.

**Lingua** di script, voce e testi a schermo: `--lingua`, altrimenti quella del profilo.

1. Se non c'è uno script, scrivilo: 35-45 parole, una sola idea, gancio nella prima frase, regia della voce come in `/audio-voice`. Ogni dato ha una fonte in `sources.md`.
2. `VS voce --testo CARTELLA/script.txt --out CARTELLA [--lingua XX]`. Se supera i 20 secondi, accorcia oppure passa a `/video-segments`.
3. `VS segmenti CARTELLA --formato 9:16 --intero` (o `16:9`).
4. Scrivi `scene/disegni.js` e `scene/seg-01.html` seguendo le sezioni 2, 3 e Suono di `/video-segments`.
5. `VS render CARTELLA prova`, guarda il foglio, correggi, poi `VS render CARTELLA finale` e `VS unisci CARTELLA`.

Non usare `build-film.mjs` dell'originale: sceglierebbe una voce inglese e non farebbe le verifiche.

Non modificare i file del plugin (`${CLAUDE_PLUGIN_ROOT}`): se trovi un errore, segnalalo all'utente.
