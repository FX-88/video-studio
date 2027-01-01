---
name: script-short
description: Scrive lo script parlato, in inglese o in un'altra lingua, per un video breve 9:16 animato (Shorts, Reels, TikTok), con ricerca e fonti. Usala quando serve uno script fino a 3 minuti. Non per video 16:9 lunghi né per la sola didascalia.
argument-hint: "[argomento] [--question [\"domanda\"]] [--lang it|en|es|fr|de|pt]"
---

# /script-short

Argomento: `$ARGUMENTS`. Se c'è, usalo subito senza domande.

**`--question`:** lo script risponde a una domanda di tutti i giorni, scritta dopo l'opzione o come argomento. **Se manca, non chiederla: cercala** come dice il punto 0 delle regole (`VS` = `"${CLAUDE_PLUGIN_ROOT}/scripts/vs" "${CLAUDE_PLUGIN_DATA}"`; crea la cartella del lavoro prima di segnarla). Leggi `${CLAUDE_PLUGIN_ROOT}/modelli/script-question.md`, che prevale su struttura e gancio: **prima verifica la domanda**, poi scrivi. In `script.md` aggiungi la traduzione nella lingua dell'utente, se è diversa. Senza `--question` questo file di regole non si usa.

**Lingua:** quella indicata con `--lang`, altrimenti `lingua` del profilo (italiano, inglese, spagnolo, francese, tedesco, portoghese). Tutto ciò che sente o legge il pubblico è in quella lingua, scritto direttamente e non tradotto; le fonti possono essere in qualsiasi lingua. Con l'utente parla nella sua. Passa `--lang` a ogni comando `voce`.

1. Leggi `${CLAUDE_PLUGIN_DATA}/profile.md`. Se non esiste, proponi `/setup` e fermati. Non chiedere nulla che il profilo contiene già: nicchia, pubblico, obiettivo e durata vengono da lì. Se esiste `${CLAUDE_PLUGIN_DATA}/channel-lessons.md`, leggilo e usalo come dice `modelli/script.md`.
2. Leggi `${CLAUDE_PLUGIN_ROOT}/vendor/claude-youtube/skills/claude-youtube/sub-skills/shorts.md` e i riferimenti che indica, in `${CLAUDE_PLUGIN_ROOT}/vendor/claude-youtube/skills/claude-youtube/references/`. Segui la sua struttura: gancio in 1-3 secondi, cambio visivo almeno ogni 3 secondi, finale che si ricollega all'inizio. Poi leggi `${CLAUDE_PLUGIN_ROOT}/modelli/script.md`, che prevale: patto, apertura, corpo.
3. Fai la ricerca. Ogni dato o affermazione verificabile va in `sources.md` con link. Preferisci fonti primarie; se due fonti non concordano, scrivilo. Senza fonte, l'affermazione esce dallo script.
4. Prima di consegnare rifai la prova dell'apertura: quattro sì, altrimenti riscrivila.

**Adattamenti, prevalgono sull'originale:**
- Video animato, nessun presentatore: niente `[CAMERA CHANGE]`, solo cambi di scena.
- Lingua parlata, frasi brevi, una sola idea centrale.
- Ogni frase deve poter diventare un'immagine. Niente "metti like" generico.
- La durata si misura sull'audio, non sulle parole: genera una voce di prova con `/audio-voice` in una cartella temporanea e correggi se supera del 10% quella richiesta. Come partenza, circa 130 parole al minuto (inglese e spagnolo 150).
- Salta le parti su ricavi, RPM e musica con licenza.

**Consegna** nella cartella del lavoro (se non indicata, `video-projects/AAAA-MM-GG-titolo-breve/` nella cartella corrente, o in `lavori/` se c'è già):
- `script.txt`: le parole da leggere, con la regia della voce tra parentesi quadre come spiegato in `/audio-voice`;
- `brief.md`: il patto;
- `script.md`: gancio, primo testo a schermo, tabella tempo / immagine / testo, durata misurata;
- `sources.md`: tabella affermazione / fonte.
