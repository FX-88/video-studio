---
name: edit-handoff
description: Prepara una cartella con segmenti, voce, musica, effetti e sottotitoli separati, per rifinire un video a mano in Edits, CapCut o altri programmi. Usala su un lavoro già unito. Non modifica il video.
argument-hint: "[cartella del lavoro]"
---

# /edit-handoff

```bash
"${CLAUDE_PLUGIN_ROOT}/scripts/vs" "${CLAUDE_PLUGIN_DATA}" pezzi CARTELLA --title "Nome" [--no-captions]
```

Cartella: `$ARGUMENTS`. Crea `~/Movies/video-studio/<titolo>/` (Linux: `~/Videos/...`) con segmenti numerati senza audio, le tre tracce audio, `sottotitoli.srt`, immagini, il video finito come riferimento e `ordine.txt`. Non sovrascrive mai.

- Dopo `/deliver` le tracce audio separate non ci sono più: se lo script dice che mancano, prima `/edit-join`, senza rifare il render.
- Consiglia `--no-captions` a chi vuole rifarli in Edits: ripete il render, circa un minuto ogni 3 di video. Se l'utente non l'ha detto, chiedilo in una riga.
- Usa solo questo script: non aprire i file e non passarli ad agenti.
- Alla fine di' dove si trova la cartella e che in `ordine.txt` ci sono ordine e tempi.

Non modificare i file del plugin (`${CLAUDE_PLUGIN_ROOT}`): se trovi un errore, segnalalo all'utente.
