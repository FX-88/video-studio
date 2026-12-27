---
name: thumb-prompt
description: Prepara il testo pronto da incollare in qualsiasi generatore di immagini per la copertina di un video, con due concetti e un fotogramma di riferimento. Usala per ogni video finito. Non genera l'immagine.
argument-hint: "[cartella del lavoro]"
---

# /thumb-prompt

Cartella: `$ARGUMENTS`. `VS` = `"${CLAUDE_PLUGIN_ROOT}/scripts/vs" "${CLAUDE_PLUGIN_DATA}"`.

1. Leggi `sub-skills/thumbnail.md` e `references/thumbnail-ctr-guide.md` in `${CLAUDE_PLUGIN_ROOT}/vendor/claude-youtube/skills/claude-youtube/`, poi `script.txt` e il titolo in `seo.txt`, se c'è. Ignora la generazione con NanoBanana e le tre varianti: qui servono 2 concetti davvero diversi.
2. `VS testi fotogrammi CARTELLA` crea `thumbnail-candidates.jpg`: guardalo, scegli il fotogramma con il soggetto più forte, senza sottotitoli e, se possibile, senza altre scritte (l'inizio di un'inquadratura spesso non ne ha ancora), poi `VS testi riferimento CARTELLA --t SECONDI`.
3. Scrivi `thumbnail-prompt.txt`, testo semplice. Per ogni concetto e ogni formato richiesto, esattamente questi titoli, ognuno su una riga:

```
CONCEPT 1 (RECOMMENDED) - FORMAT 16:9, 1920x1080
ITALIAN PROMPT
ENGLISH PROMPT
THUMBNAIL TEXT
TEXT POSITION, FONT AND COLOR
COLORS
WHAT TO AVOID
```

   L'altro formato è `FORMAT 9:16, 1080x1920`. `(RECOMMENDED)` va su un solo concetto, in tutti i suoi formati. In fondo, una riga `WHY:` con il motivo. A parte `ITALIAN PROMPT` e `THUMBNAIL TEXT`, scrivi tutto in inglese.
4. `VS testi copertina CARTELLA`, correggi finché dice `OK`, poi stampa in chat il file intero in un blocco di codice.

Regole:
- Ogni prompt funziona da solo, incollato senza spiegazioni: soggetto, azione, espressione, sfondo, inquadratura, luce, stile, colori, spazio vuoto per il testo.
- L'immagine è **senza scritte**, e il prompt lo dice in italiano ("senza scritte") e in inglese ("no text"). Le parole si aggiungono dopo.
- `THUMBNAIL TEXT` è nella lingua del video (`lingua` in `style.json`).
- Un soggetto dominante, forte contrasto, leggibile a 160 pixel di larghezza. Testo di massimo 4 parole, che completa il titolo e non lo ripete.
- Il 9:16 ha una composizione propria, con soggetto e testo lontani dai bordi alto e basso.
- La copertina mantiene ciò che il video mostra davvero. Niente marchi, personaggi protetti, artisti viventi, persone reali.
