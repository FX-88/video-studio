---
name: social-linkedin
description: Scrive un post LinkedIn curato, legato a un video o autonomo, con una scheda di controllo. Usala quando LinkedIn conta davvero. Per una semplice didascalia basta social-captions.
argument-hint: "[argomento o cartella del lavoro]"
---

# /social-linkedin

Per `$ARGUMENTS`. Prendi da `${CLAUDE_PLUGIN_ROOT}/vendor/tyler-skills/linkedin-writer/SKILL.md` solo la struttura dei due tipi di post. Ignora tutto ciò che riguarda l'autore: `~/content/BRAIN`, i suoi numeri, `render.py`, Skool.

- **Spunto** (predefinito): 6-12 righe brevi. La prima corregge un'idea comune o confessa un limite reale. Poi un fatto verificabile, cosa significa per chi legge, una domanda a cui si risponde in una riga.
- **Racconto di lavoro**: come è stato fatto qualcosa, con strumenti, passaggi numerati, un problema vero incontrato e il risultato. Solo con informazioni date dall'utente o presenti nel lavoro: se mancano, chiedile una volta.

Regole: lingua del video o, senza video, del profilo; naturale, senza markdown, emoji a raffica, "sono entusiasta di" o frasi motivazionali. Niente esperienze personali inventate. Fatti solo da `sources.md` o con una fonte nuova.

Prima di consegnare controlla e correggi: la prima riga regge da sola? C'è almeno un dato con fonte? Una persona del settore lo inoltrerebbe? C'è una sola idea? Suona scritto da una persona? Riporta ciò che non hai potuto soddisfare. Consegna il post in un blocco da copiare. Non pubblicare nulla.

Non modificare i file del plugin (`${CLAUDE_PLUGIN_ROOT}`): se trovi un errore, segnalalo all'utente.
