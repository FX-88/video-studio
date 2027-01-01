---
name: script-long
description: Scrive lo script parlato, in inglese o in un'altra lingua, per un video lungo 16:9 animato (YouTube), con ricerca e fonti. Usala per video orizzontali di più minuti. Non per Shorts, Reels o TikTok.
argument-hint: "[argomento] [--lang it|en|es|fr|de|pt]"
---

# /script-long

Argomento: `$ARGUMENTS`. Se c'è, usalo subito senza domande.

**Lingua:** quella indicata con `--lang`, altrimenti `lingua` del profilo (italiano, inglese, spagnolo, francese, tedesco, portoghese). Tutto ciò che sente o legge il pubblico è in quella lingua, scritto direttamente e non tradotto; le fonti possono essere in qualsiasi lingua. Con l'utente parla nella sua. Passa `--lang` a ogni comando `voce`.

1. Leggi `${CLAUDE_PLUGIN_DATA}/profile.md`. Se non esiste, proponi `/setup` e fermati. Nicchia, pubblico, tono e durata (`durata_16x9`) vengono da lì, non chiederli. Se esiste `${CLAUDE_PLUGIN_DATA}/channel-lessons.md`, leggilo e usalo come dice `modelli/script.md`.
2. Leggi `${CLAUDE_PLUGIN_ROOT}/vendor/claude-youtube/skills/claude-youtube/sub-skills/script.md` e il riferimento `retention-scripting-guide.md` in `${CLAUDE_PLUGIN_ROOT}/vendor/claude-youtube/skills/claude-youtube/references/`. Segui la struttura: gancio in tre parti (colpo, promessa, posta in gioco), blocchi che finiscono con un'anticipazione, secondo gancio verso il 60%, controlli finali. Poi leggi `${CLAUDE_PLUGIN_ROOT}/modelli/script.md`, che prevale: patto, apertura, corpo. La prima frase passa la prova dell'apertura, la promessa e la posta in gioco arrivano entro 20 secondi.
3. Fai la ricerca. Ogni dato o affermazione verificabile va in `sources.md` con link; i calcoli tuoi vanno indicati come calcoli. Preferisci fonti primarie. Senza fonte, l'affermazione esce dallo script.

**Adattamenti, prevalgono sull'originale:**
- Video animato, nessun presentatore: `[CAMERA CHANGE]` e simili diventano cambi di scena. Niente istruzioni di ripresa.
- Lingua parlata, frasi brevi. Una linea che attraversa tutto il video (un viaggio, un conto, una domanda) tiene insieme i blocchi meglio di un elenco.
- Un invito a iscriversi solo se nasce dal contenuto, al massimo una volta.
- Ogni frase deve poter diventare un'immagine. Confronta i numeri con cose note.
- La durata si misura sull'audio: genera una voce di prova con `/audio-voice` e correggi se si scosta di oltre il 10%. Come partenza, circa 125 parole al minuto (inglese e spagnolo 145).

**Backup**, solo se fallisce o se richiesto: `${CLAUDE_PLUGIN_ROOT}/vendor/writers-room/skills/writers-room/SKILL.md`, formato video, in autopilot, con `"lang"` uguale al codice della lingua in `brand.json`.

**Consegna** nella cartella del lavoro (se non indicata, `video-projects/AAAA-MM-GG-titolo-breve/` nella cartella corrente, o in `lavori/` se c'è già): `brief.md` (il patto), `script.txt` (le parole da leggere, con la regia della voce tra parentesi quadre come spiegato in `/audio-voice`), `script.md` (struttura a blocchi con immagini e durata misurata), `sources.md`.
