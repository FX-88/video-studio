---
name: ideas-council
description: Mette a confronto opinioni diverse su una decisione difficile tra opzioni, con cinque consiglieri e un verdetto. Usala solo quando l'utente la chiede, per scelte costose da sbagliare. Non per valutare script o video.
argument-hint: "[decisione]"
---

# /ideas-council

Decisione: `$ARGUMENTS`. Segui `${CLAUDE_PLUGIN_ROOT}/vendor/llm-council/SKILL.md`, in italiano.

**Prima di partire** avvisa: avvia 11 agenti e consuma molti token. Se la domanda ha una sola risposta corretta, o è un compito di scrittura, rispondi direttamente e spiega perché il consiglio non serve.

**Adattamenti:**
- Il contesto viene da `${CLAUDE_PLUGIN_DATA}/profile.md` e dai file che l'utente cita. Non cercare altrove nella cartella.
- Non creare pagine HTML: verdetto in chat, e in `consiglio-AAAA-MM-GG.md` solo se l'utente vuole conservarlo.
- Chiudi con: su cosa concordano, su cosa si dividono, raccomandazione, primo passo concreto.

Non modificare i file del plugin (`${CLAUDE_PLUGIN_ROOT}`): se trovi un errore, segnalalo all'utente.
