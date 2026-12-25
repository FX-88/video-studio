---
name: script-long
description: Scrive lo script parlato in italiano per un video lungo 16:9 animato (YouTube), con ricerca e fonti. Usala per video orizzontali di più minuti. Non per Shorts, Reels o TikTok.
argument-hint: "[argomento]"
---

# /script-long

Argomento: `$ARGUMENTS`. Se c'è, usalo subito senza domande.

1. Leggi `${CLAUDE_PLUGIN_DATA}/profile.md`. Se non esiste, proponi `/setup` e fermati. Nicchia, pubblico, tono e durata (`durata_16x9`) vengono da lì, non chiederli.
2. Leggi `${CLAUDE_PLUGIN_ROOT}/vendor/claude-youtube/skills/claude-youtube/sub-skills/script.md` e il riferimento `retention-scripting-guide.md` in `${CLAUDE_PLUGIN_ROOT}/vendor/claude-youtube/skills/claude-youtube/references/`. Segui la struttura: gancio in tre parti (colpo, promessa, posta in gioco), blocchi che finiscono con un'anticipazione, secondo gancio verso il 60%, controlli finali.
3. Fai la ricerca. Ogni dato o affermazione verificabile va in `sources.md` con link; i calcoli tuoi vanno indicati come calcoli. Preferisci fonti primarie. Senza fonte, l'affermazione esce dallo script.

**Adattamenti, prevalgono sull'originale:**
- Video animato, nessun presentatore: `[CAMERA CHANGE]` e simili diventano cambi di scena. Niente istruzioni di ripresa.
- Italiano parlato, frasi brevi, scritto direttamente in italiano. Una linea che attraversa tutto il video (un viaggio, un conto, una domanda) tiene insieme i blocchi meglio di un elenco.
- Un invito a iscriversi solo se nasce dal contenuto, al massimo una volta.
- Ogni frase deve poter diventare un'immagine. Confronta i numeri con cose note.
- La durata si misura sull'audio: genera una voce di prova con `/audio-voice` e correggi se si scosta di oltre il 10%. Come partenza, circa 125 parole al minuto, non le 150 dell'originale.

**Backup**, solo se fallisce o se richiesto: `${CLAUDE_PLUGIN_ROOT}/vendor/writers-room/skills/writers-room/SKILL.md`, formato video, in autopilot, con `"lang": "it"` in `brand.json`.

**Consegna** nella cartella del lavoro (se non indicata, `lavori/AAAA-MM-GG-titolo-breve/` nella cartella corrente): `script.txt` (le parole da leggere, con la regia della voce tra parentesi quadre come spiegato in `/audio-voice`), `script.md` (struttura a blocchi con immagini e durata misurata), `sources.md`.
