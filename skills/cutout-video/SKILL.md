---
name: cutout-video
description: Crea un racconto animato con personaggi piatti ritagliati, etichette, timbri e fumetti (stile growkaz-cutout-tales). Usala per "E se fossi nato nel...", vite, mestieri, epoche, western o quando l'utente chiede cutout, ritagli o growkaz. Per il processo completo c'è full-generation --style cutout.
argument-hint: "[argomento o cartella] [--format 9:16|16:9] [--duration N] [--lang it|en|es|fr|de|pt] [--model opus|sonnet]"
---

# /cutout-video

Per `$ARGUMENTS`. `VS` = `"${CLAUDE_PLUGIN_ROOT}/scripts/vs" "${CLAUDE_PLUGIN_DATA}"`. Formato, durata e lingua: dal comando, altrimenti dal profilo.

1. **Motore.** `VS stili cutout`: la prima volta scarica meno di 1 MB. Se manca `cairo`, mostra all'utente il comando indicato e fermati: i programmi di sistema li installa lui.
2. **Script.** Se manca `script.txt`, in `video-projects/AAAA-MM-GG-titolo/` (se nella cartella corrente c'è già `lavori/`, lì): `video-studio:script-short` o `video-studio:script-long`, come **racconto in seconda persona o con un protagonista**, con date, prezzi e fatti verificati. Un fatto per frase, un colpo di scena a metà. Mostralo e chiedi l'ok.
3. **Voce.** `VS voce --text CARTELLA/script.txt --out CARTELLA [--lang XX]`.
4. **Scene.** `VS segmenti CARTELLA --format F --engine cutout`, poi segui `${CLAUDE_PLUGIN_ROOT}/modelli/cutout.md` fino a `/edit-join`. Oltre i 30 secondi, o con `--model`, affidale a un agente `video-studio:stickman-builder` con motore `cutout`; con `--model` passagli quel `model`.
5. **Controllo.** Guarda `previews/final-check.jpg`. Se l'utente vuole un voto: `/video-judge`. Per copertina, testi e consegna: `/thumb-prompt`, `/seo-package`, `/deliver`.
6. **Memoria.** `VS stato ricorda CARTELLA "argomento in una frase"`, poi "Video fatto" di `video-studio:ideas-save`: così non si ripete.

Voce, musica ed effetti sono quelli gratuiti del plugin: dell'originale si usano solo i disegni. Non pubblicare nulla. Non modificare i file del plugin (`${CLAUDE_PLUGIN_ROOT}`): se trovi un errore, segnalalo all'utente.
