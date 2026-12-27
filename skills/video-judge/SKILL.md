---
name: video-judge
description: Controlla un video animato finito, o ne confronta due, con misure automatiche e un giudice che non l'ha creato. Usala dopo edit-join, prima di consegnare. Non per montare o correggere.
argument-hint: "[cartella del lavoro] [seconda cartella]"
---

# /video-judge

Cartelle: `$ARGUMENTS`. `VS` = `"${CLAUDE_PLUGIN_ROOT}/scripts/vs" "${CLAUDE_PLUGIN_DATA}"`.

1. **Misura** ogni video, in background perché dura circa il doppio del video: `VS giudica video-misura CARTELLA`. Usa media-judge con il dizionario della lingua del video e crea in `CARTELLA/review/` i fogli di fotogrammi e `measurements.json`. La prima volta scarica circa 500 MB di librerie. Aggiungi `--banding` solo se le sfumature scure sembrano a gradini.
2. **Giudica.** Avvia un agente `video-studio:giudice-video`, mai chi ha costruito il video, con: percorso di `measurements.json`, pubblico, file dei voti `review/scores-1.json`. Per due video avviane due in parallelo, uno con ordine A poi B, l'altro con B poi A, e file dei voti in una cartella comune, `video-review/`.
   Controlla che i file dei voti esistano prima di proseguire.
3. **Decidi.** `VS giudica video-decidi CARTELLA-DEI-VOTI`. Un difetto bloccante conta più del punteggio. Se serve il terzo giudice, avvialo.
4. **Controlla tu** ogni bloccante aprendo il fotogramma: se il giudice ha visto male, correggi il file dei voti e scrivi il motivo.
5. **Correggi.** Se il vincitore ha difetti bloccanti o importanti, rifai solo i segmenti interessati con `/video-segments`, poi `/edit-join`, e ripeti dal punto 1. Massimo 2 volte.
6. **Scrivi `video-verdict.md`** nella cartella: punteggi con minuto e prova, difetti corretti, difetti rimasti, sospetti scartati. Chiudi sempre con "Non verificato": l'agente ha visto fotogrammi e misure, non il video in movimento, e non ha sentito l'audio.

Non modificare i file del plugin (`${CLAUDE_PLUGIN_ROOT}`): se trovi un errore, segnalalo all'utente.
