---
name: script-short
description: Scrive lo script parlato in italiano per un video breve 9:16 animato (Shorts, Reels, TikTok), con ricerca e fonti. Usala quando serve uno script fino a 3 minuti. Non per video 16:9 lunghi né per la sola didascalia.
argument-hint: "[argomento]"
---

# /script-short

Argomento: `$ARGUMENTS`. Se c'è, usalo subito senza domande.

1. Leggi `${CLAUDE_PLUGIN_DATA}/profile.md`. Se non esiste, proponi `/setup` e fermati. Non chiedere nulla che il profilo contiene già: nicchia, pubblico, obiettivo e durata vengono da lì.
2. Leggi `${CLAUDE_PLUGIN_ROOT}/vendor/claude-youtube/skills/claude-youtube/sub-skills/shorts.md` e i riferimenti che indica, in `${CLAUDE_PLUGIN_ROOT}/vendor/claude-youtube/skills/claude-youtube/references/`. Segui la sua struttura: gancio in 1-3 secondi, cambio visivo almeno ogni 3 secondi, finale che si ricollega all'inizio.
3. Fai la ricerca. Ogni dato o affermazione verificabile va in `sources.md` con link. Preferisci fonti primarie; se due fonti non concordano, scrivilo. Senza fonte, l'affermazione esce dallo script.

**Adattamenti, prevalgono sull'originale:**
- Video animato, nessun presentatore: niente `[CAMERA CHANGE]`, solo cambi di scena.
- Scrivi direttamente in italiano parlato, frasi brevi, una sola idea centrale. Non tradurre dall'inglese.
- Ogni frase deve poter diventare un'immagine. Niente "metti like" generico.
- La durata si misura sull'audio, non sulle parole: genera una voce di prova con `/audio-voice` in una cartella temporanea e correggi se supera del 10% quella richiesta. Come partenza, circa 130 parole al minuto.
- Salta le parti su ricavi, RPM e musica con licenza.

**Consegna** nella cartella del lavoro (se non indicata, `lavori/AAAA-MM-GG-titolo-breve/` nella cartella corrente):
- `script.txt`: le parole da leggere, con la regia della voce tra parentesi quadre come spiegato in `/audio-voice`;
- `script.md`: gancio, tabella tempo / immagine / testo, durata misurata;
- `sources.md`: tabella affermazione / fonte.
