---
name: script-judge
description: Confronta da 2 a 5 script video con giudici indipendenti e sceglie il migliore, con prove e modifiche richieste. Usala quando esistono più versioni dello stesso script. Non per riscrivere un solo script, per quello c'è script-refine.
argument-hint: "[cartella1] [cartella2] ..."
---

# /script-judge

Ogni cartella contiene `script.txt` e `sources.md`. `VS` = `"${CLAUDE_PLUGIN_ROOT}/scripts/vs" "${CLAUDE_PLUGIN_DATA}"`.

1. **Prepara.** `VS giudica script-prepara CARTELLE... --out GIUDIZIO --duration SECONDI --lang XX` (dal profilo o dalla richiesta). Rende anonimi gli script, li legge con una voce di prova per misurarne la durata e applica i controlli bloccanti: segnaposto, fonti assenti, oltre il 10% di durata, primi 3 secondi vuoti.
2. **Se tutti sono esclusi**, falli correggere una volta e ripeti. Se resta un solo ammesso, vince: salta al punto 5, ma scrivilo.
   Se i `sources.md` iniziano con `Verdict:` sono risposte a una domanda: ai giudici, dopo `script.md`, dai come regole anche `${CLAUDE_PLUGIN_ROOT}/modelli/script-question.md`. Un consiglio rischioso o senza fonte è bloccante: aggiungilo in `script-checks.json`.
3. **Due giudici in parallelo**: avvia due agenti `video-studio:giudice-script`, uno con `ordine_giudice_1`, l'altro con `ordine_giudice_2`. A ognuno dai solo: percorsi dei file `A.md`, `B.md`... nell'ordine, le regole in `${CLAUDE_PLUGIN_ROOT}/modelli/script.md`, il pubblico del profilo, la lingua del video, il file da scrivere (`GIUDIZIO/scores-1.json` e `scores-2.json`). Non dire chi ha scritto cosa né quale preferisci.
   Un'affermazione importante senza fonte, segnalata da un giudice e confermata da te in `sources.md`, è bloccante: aggiungila in `script-checks.json`.
   Prima di decidere controlla che i file dei voti esistano davvero: se un giudice dice di averlo scritto ma non c'è, faglielo riscrivere.
4. **Decidi.** `VS giudica script-decidi GIUDIZIO`. Se risponde `serve_terzo_giudice_su`, avvia un terzo giudice solo su quei due, file `scores-3.json`, e rilancia.
5. **Scrivi `script-verdict.md`** in GIUDIZIO: tabella dei punteggi con le prove, esclusi e perché, vincitore e motivo, massimo 3 innesti dagli script perdenti, modifiche richieste. Se il vincitore compare in `apertura_da_rifare`, la prima modifica è **riscrivere l'apertura**, con i no ricevuti e la migliore apertura tra gli script perdenti, se regge. Se i due giudici si sono scostati di oltre 15 punti, segnalalo.
6. Passa il vincitore, gli innesti e i punti deboli a `/script-refine`.

Con `--economy` basta un giudice: scrivi nel verdetto che il giudizio è di uno solo.

Non modificare i file del plugin (`${CLAUDE_PLUGIN_ROOT}`): se trovi un errore, segnalalo all'utente.
