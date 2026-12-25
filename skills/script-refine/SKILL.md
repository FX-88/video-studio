---
name: script-refine
description: Critica e riscrive uno script video già scelto, applicando innesti e correzioni, senza cambiarne fatti e durata. Usala su un solo script finito. Non per scriverne uno da zero o per confrontarne più di uno.
argument-hint: "[cartella dello script]"
---

# /script-refine

Cartella: `$ARGUMENTS`. Leggi `${CLAUDE_PLUGIN_ROOT}/vendor/writers-room/skills/writers-room/pipeline/06-critique.md`, `07-polish.md` nella stessa cartella e `${CLAUDE_PLUGIN_ROOT}/vendor/writers-room/skills/writers-room/evals/critic-panel.md`. Esegui solo queste due fasi, in autopilot, in formato video.

**Al posto dei file che chiedono:** il profilo in `${CLAUDE_PLUGIN_DATA}/profile.md` fa da brand (pubblico, tono, argomenti da evitare); `sources.md` è il materiale; `script-verdict.md`, se c'è, dà innesti e punti deboli.

**Adattamenti, prevalgono sull'originale:**
- Prima gli innesti (massimo 3), poi le critiche. Un innesto deve portare con sé la sua fonte.
- **Niente taglio fisso del 15-20%**: la durata è già approvata. Accorcia solo se supera quella richiesta.
- Resta nella lingua dello script. Le liste di parole vietate valgono solo per l'inglese; nelle altre lingue togli le formule equivalenti a: "nel mondo di oggi", "scopriamo insieme", "in questo video", "ma non è finita qui", superlativi senza prova, elenchi di tre aggettivi.
- Nessun fatto, numero o citazione nuovo che non sia in `sources.md`.
- Assegna la **regia della voce** in `script.txt`: un tono all'inizio di ogni passaggio, come spiegato in `/audio-voice`.

Consegna `script-final.md` (con la critica in breve e ciò che è cambiato) e aggiorna `script.txt`, dopo aver salvato l'originale come `script-prima.txt`.
Infine ricontrolla i bloccanti: `"${CLAUDE_PLUGIN_ROOT}/scripts/vs" "${CLAUDE_PLUGIN_DATA}" voce --testo script.txt --out prova --lingua XX` per la durata (massimo +10%), nessun segnaposto, ogni affermazione con la sua fonte.
