---
name: stickman-short
description: Crea storie verticali a puntate con omini stilizzati, in cui il pubblico sceglie A o B e la puntata dopo segue la scelta. Usala per serie "decidi tu" e puntate successive. Per spiegazioni e divulgazione c'è stickman-video.
argument-hint: "[idea della storia | cartella della serie --part N --choice A|B] [--lang it|en|es|fr|de|pt]"
---

# /stickman-short

Per `$ARGUMENTS`. `VS` = `"${CLAUDE_PLUGIN_ROOT}/scripts/vs" "${CLAUDE_PLUGIN_DATA}"`. Lingua: dal comando, altrimenti dal profilo. Originale: `ORIG` = `${CLAUDE_PLUGIN_ROOT}/vendor/stickman-shorts/skills/stickman-shorts`.

1. Leggi `ORIG/SKILL.md`, `ORIG/references/STORY.md` e `ORIG/references/STYLE.md`. Esempi di scrittura in `${CLAUDE_PLUGIN_ROOT}/vendor/stickman-shorts/stories/`: guarda la struttura, non copiare trame o personaggi.
2. **Serie nuova**: proponi 3 idee in una riga e fai scegliere. Scrivi in `video-projects/AAAA-MM-GG-titolo/` (se nella cartella corrente c'è già `lavori/`, lì): `series.md` (trama con tutti i bivi) e `continuity.md` (ora, luogo, oggetti, chi sa cosa). **Puntata successiva**: leggi quei due file e segui la scelta vinta; si apre con l'equivalente di "la maggior parte ha scelto...".
3. **Puntata**, in `part-N/` (`parte-N/` se la serie ha già quelle): `script.txt` di 60-90 secondi in seconda persona, frasi brevi, un bivio A/B davvero difficile alla fine. Regia della voce come in `/audio-voice`. Mostralo e chiedi l'ok prima di proseguire.
4. `VS voce --text part-N/script.txt --out part-N [--lang XX]`; la prima volta avvisa dei 310 MB e lancia `VS stickman cartoon`; `VS segmenti part-N --format 9:16 --engine cartoon`.
5. Scene secondo la parte "Cartoon" di `${CLAUDE_PLUGIN_ROOT}/modelli/stickman.md`, anche con un agente `video-studio:stickman-builder`. Qui puoi usare anche `../sets/` e, da `../kit/Overlays`, `Hud`, `RuleCard`, `ChoiceCards`, `MostOfYouSaid`: hanno testi inglesi predefiniti (`IMPACT IN`, `DAY`, `MOST OF YOU SAID`, `FOLLOW FOR PART`), e anche i cartelli dei `sets` sono in inglese (`LINE 4`, `MIND THE DOORS`). Passa testi tradotti dove il componente lo permette, altrimenti riscrivi la scheda in `drawings.tsx`.
6. `VS render part-N prova`, guarda i fogli, `finale`, poi `/edit-join`. Musica tesa: `thriller`, `filature`, `compte-a-rebours`.
7. `/seo-package`: la domanda "A o B?" va nella descrizione e nelle didascalie, non nel video. Aggiorna `continuity.md`.
8. Alla prima puntata, `VS stato ricorda CARTELLA "la serie in una frase"`, poi "Video fatto" di `video-studio:ideas-save`: così non si ripete.

**Prevalgono sull'originale:** nessun clone della repo e nessun VoiceStudio; una sola voce narrante, che riporta anche le battute; volume e mix li fa `/edit-join`. Per ricreare il formato di un video altrui (`ORIG/references/CLONE-ANY-VIDEO.md`) prendi solo ritmo e struttura, mai testi, personaggi, musica o marchi.

Non pubblicare nulla. Non modificare i file del plugin (`${CLAUDE_PLUGIN_ROOT}`): se trovi un errore, segnalalo all'utente.
