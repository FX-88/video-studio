---
name: seo-package
description: Scrive titolo, descrizione, capitoli, hashtag, tag e didascalie social per un video finito, in un file pronto da copiare. Usala dopo il montaggio. Non per la sola ricerca di parole chiave.
argument-hint: "[cartella del lavoro]"
---

# /seo-package

Cartella: `$ARGUMENTS`. Leggi `sub-skills/seo.md`, `sub-skills/metadata.md` e `references/seo-playbook.md` in `${CLAUDE_PLUGIN_ROOT}/vendor/claude-youtube/skills/claude-youtube/` (per i 9:16 anche `references/shorts-playbook.md`), poi `script.txt`, `sources.md`, `captions.srt` e il profilo.

Scrivi `seo.txt`, testo semplice senza markdown. I contenuti sono nella lingua del video (`lingua` in `style.json`); i titoli delle sezioni restano questi, esatti, ognuno su una riga:

```
TITOLO
TITOLI ALTERNATIVI (2)
DESCRIZIONE YOUTUBE
CAPITOLI
HASHTAG
KEYWORD PRINCIPALE
KEYWORD SECONDARIE
TAG YOUTUBE
DIDASCALIA TIKTOK
DIDASCALIA INSTAGRAM
POST LINKEDIN
FONTI
PROMEMORIA: controllare se la piattaforma richiede l'etichetta per contenuti creati con IA
```

- `CAPITOLI` solo nei 16:9: da 0:00, almeno 3, distanti almeno 10 secondi, con i **tempi reali** di `captions.srt` e `segments.json`.
- La keyword principale compare nel titolo e nelle prime due righe della descrizione, scritta allo stesso modo e in una frase naturale.
- Titolo sotto i 100 caratteri, nei brevi circa 40. Descrizione sotto i 5.000, tag sotto i 500 in totale, da 3 a 5 hashtag.
- Verifica le parole chiave con una ricerca sul web. **Non inventare volumi di ricerca**: se non ci sono, scrivi "volume: non disponibile" accanto alla keyword secondaria, mai nella riga della principale.
- Niente promesse che il video non mantiene. Niente segnaposto: se un link non c'è, non nominarlo.
- LinkedIn: 3-6 righe che insegnano qualcosa, senza hashtag a raffica. TikTok e Instagram: prima riga con il gancio.
- Salta JSON-LD, schede, schermate finali e orari di pubblicazione: qui non servono.

Controlla con `"${CLAUDE_PLUGIN_ROOT}/scripts/vs" "${CLAUDE_PLUGIN_DATA}" testi seo CARTELLA` finché dice `OK`. Se c'è `copertina-prompt.txt`, verifica che titolo e copertina si completino senza ripetersi.

Non modificare i file del plugin (`${CLAUDE_PLUGIN_ROOT}`): se trovi un errore, segnalalo all'utente.
