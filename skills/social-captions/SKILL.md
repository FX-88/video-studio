---
name: social-captions
description: Scrive didascalie per TikTok, Instagram Reel, YouTube Shorts e LinkedIn a partire da un video o da un testo. Usala per i soli testi social. Titolo, tag e capitoli li fa seo-package.
argument-hint: "[cartella del lavoro o testo]"
---

# /social-captions

Per `$ARGUMENTS`. Leggi il passo 5 di `${CLAUDE_PLUGIN_ROOT}/vendor/tyler-skills/yt-shorts/SKILL.md` solo per la struttura. Tono e pubblico vengono da `${CLAUDE_PLUGIN_DATA}/profile.md`, i fatti da `script.txt` e `sources.md`.

**Lingua:** quella del video (`lingua` in `style.json`), altrimenti `--lingua` o il profilo.

**Adattamenti:** niente hashtag, inviti o argomenti dell'autore; niente X.

| Piattaforma | Forma |
|---|---|
| TikTok | gancio nella prima riga, 1-2 frasi, 3 hashtag |
| Instagram Reel | gancio, 2-3 righe che aggiungono qualcosa al video, una domanda vera, 3-5 hashtag |
| YouTube Shorts | titolo fino a 40 caratteri, 1 riga, 3 hashtag |
| LinkedIn | 3-6 righe che insegnano, senza hashtag a raffica |

- Ogni testo è diverso, non lo stesso accorciato. Nessuno anticipa la rivelazione finale del video.
- Hashtag reali e pertinenti, mai `#fyp` o `#viral`. Nessun fatto che non sia nelle fonti.
- Consegna in un blocco di codice per piattaforma, pronto da copiare. Se c'è `seo.txt`, resta coerente e chiedi prima di sostituirne i testi.

Non modificare i file del plugin (`${CLAUDE_PLUGIN_ROOT}`): se trovi un errore, segnalalo all'utente.
