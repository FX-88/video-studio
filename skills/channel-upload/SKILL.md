---
name: channel-upload
description: Carica su YouTube un video finito, con titolo, descrizione e tag di seo.txt, solo dopo la conferma dell'utente. Parte solo quando la chiama l'utente.
argument-hint: "[cartella del lavoro] [--privacy private|unlisted|public] [--publish-at DATA]"
disable-model-invocation: true
---

# /channel-upload

Per `$ARGUMENTS`. `VS` = `"${CLAUDE_PLUGIN_ROOT}/scripts/vs" "${CLAUDE_PLUGIN_DATA}"`. Accesso Google come in `/channel-analytics`; se manca, spiegalo e fermati.

1. `VS youtube carica CARTELLA [opzioni]` **senza** `--confirm`: controlla `seo.txt` e mostra il piano, senza caricare nulla.
2. Mostra all'utente titolo, prime righe della descrizione, visibilità, data, copertina, file e durata. Ricorda di verificare se serve l'etichetta per contenuti creati con IA, che si imposta a mano in YouTube Studio.
3. **Aspetta un sì esplicito a questo piano**, anche se aveva già detto sì per un altro video. Se cambia qualcosa, ripeti dal punto 1.
4. Solo allora aggiungi `--confirm`. Predefinito: **privato**. `public` solo se l'utente ha scritto che vuole pubblicarlo subito.
5. Riporta il link e lo stato reale. Annotalo in `log.md`.

Da sapere: dal 2 novembre 2026 YouTube non blocca più come privati i video caricati da progetti Google non verificati, quindi anche `unlisted`, `public` e `--publish-at` funzionano senza approvazione. Il limite predefinito è di 100 caricamenti al giorno per progetto. Non caricare due volte se il primo tentativo ha dato un errore dubbio: controlla prima in YouTube Studio.

Non modificare i file del plugin (`${CLAUDE_PLUGIN_ROOT}`): se trovi un errore, segnalalo all'utente.
