---
name: cartoon-3d
description: Crea una storia animata con personaggi di carta in un modellino 3D, con ombre, camera in movimento e sfondo sfocato (stile cartoon-3d-short). Usala per storie vere, invenzioni e fatti storici, o quando l'utente chiede cartoon 3D, diorama o modellino. Per il processo completo c'è full-generation --style cartoon-3d.
argument-hint: "[argomento o cartella] [--format 9:16|16:9] [--duration N] [--lang it|en|es|fr|de|pt] [--model opus|sonnet]"
---

# /cartoon-3d

Per `$ARGUMENTS`. `VS` = `"${CLAUDE_PLUGIN_ROOT}/scripts/vs" "${CLAUDE_PLUGIN_DATA}"`. Formato, durata e lingua: dal comando, altrimenti dal profilo.

1. **Motore.** La prima volta avvisa che scarica circa 370 MB, poi `VS stili cartoon-3d`.
2. **Script.** Se manca `script.txt`, in `video-projects/AAAA-MM-GG-titolo/` (se nella cartella corrente c'è già `lavori/`, lì): `video-studio:script-short` o `video-studio:script-long`, come **una sola storia vera e sorprendente**, con un oggetto al centro e una causa fisica: almeno due terzi delle frasi mostrano qualcuno che fa qualcosa in un luogo, in almeno 4 luoghi o momenti diversi; la spiegazione sta in una o due frasi, e si vede in un'azione. Fatti verificati, con le fonti in `sources.md`. Mostralo e chiedi l'ok.
3. **Voce.** `VS voce --text CARTELLA/script.txt --out CARTELLA [--lang XX]`.
4. **Scene.** `VS segmenti CARTELLA --format F --engine cartoon-3d`, poi segui `${CLAUDE_PLUGIN_ROOT}/modelli/cartoon-3d.md` fino a `/edit-join`. Oltre i 30 secondi, o con `--model`, affidale a un agente `video-studio:stickman-builder` con motore `cartoon-3d`; con `--model` passagli quel `model`.
5. **Controllo.** Guarda `previews/final-check.jpg`. Se l'utente vuole un voto: `/video-judge`. Per copertina, testi e consegna: `/thumb-prompt`, `/seo-package`, `/deliver`.
6. **Memoria.** `VS stato ricorda CARTELLA "argomento in una frase"`, poi "Video fatto" di `video-studio:ideas-save`: così non si ripete.

Voce, musica ed effetti sono quelli gratuiti del plugin. Gli ambienti si costruiscono con gli oggetti pronti del plugin. Modelli, materiali e immagini si scaricano solo con `VS risorse`, e solo se `--hd-assets` è acceso; mai altri modelli, cieli o suoni. Se l'utente li chiede, di' prima fonte, licenza e peso. Non pubblicare nulla. Non modificare i file del plugin (`${CLAUDE_PLUGIN_ROOT}`): se trovi un errore, segnalalo all'utente.
