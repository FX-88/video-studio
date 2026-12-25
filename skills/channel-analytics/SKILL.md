---
name: channel-analytics
description: Legge le statistiche private del canale YouTube dell'utente e spiega cosa funziona. Usala per visualizzazioni, permanenza, traffico e iscritti del proprio canale. Per i dati pubblici di un canale c'è channel-audit.
argument-hint: "[--days 28] [--video ID] [--shorts]"
---

# /channel-analytics

`VS` = `"${CLAUDE_PLUGIN_ROOT}/scripts/vs" "${CLAUDE_PLUGIN_DATA}"`. Controlla prima `VS youtube accesso`.

**Se `client` è `false`**, spiega in breve cosa deve fare l'utente, da solo, e fermati:
1. In [Google Cloud](https://console.cloud.google.com/) creare un progetto e attivare YouTube Data API v3 e YouTube Analytics API.
2. Creare la schermata di consenso, aggiungendo sé stesso tra gli utenti di prova, e un client OAuth di tipo **Desktop**.
3. Salvare il file scaricato come `client.json` nella cartella indicata da `VS youtube accesso`.
Non farti incollare il contenuto in chat.

**Poi** `VS youtube statistiche $ARGUMENTS`. La prima volta si apre il browser: l'accesso lo fa l'utente. Il permesso è di sola lettura.

Analizza seguendo i passi 3 e 4 di `${CLAUDE_PLUGIN_ROOT}/vendor/tyler-skills/yt-analytics/SKILL.md`, con questi adattamenti: brevi e lunghi sempre separati; confronti con la media del canale; massimo 3 consigli, ognuno legato a un dato; niente riferimenti al canale dell'autore. Con meno di 10 video o 1.000 visualizzazioni di' che i dati sono troppo pochi per trarre conclusioni.

Non modificare i file del plugin (`${CLAUDE_PLUGIN_ROOT}`): se trovi un errore, segnalalo all'utente.
