# Connecting Google services

**English** · [Italiano](#collegare-i-servizi-google)

None of this is needed to create videos. Connect only what you want to use, then run `/setup --google`: it tests every service and tells you what is missing.

There are two separate connections:

| Service | What the plugin does with it | How it connects |
|---|---|---|
| Google Drive | keeps a copy of finished videos | claude.ai connector, plus the Drive app for the video files |
| Google Docs | reads the `/setup` document | claude.ai connector |
| Google Sheets | keeps the list of ideas and of the topics already used | claude.ai connector |
| YouTube | shows where viewers leave (`/channel-retention`), searches, statistics; uploads and comments if you use them | your own free Google Cloud project |

## Drive, Docs and Sheets

1. On [claude.ai](https://claude.ai), open **Settings > Connectors**.
2. Connect **Google Drive**, **Google Docs** and **Google Sheets**, if listed, and sign in with your Google account.
3. Restart Claude Code and run `/setup --google`.

If Docs is not listed, connect Drive: `/setup --google` checks whether it can read your document that way.

**Videos on Drive.** The connector is only good for small files. To copy videos automatically, install [Google Drive for desktop](https://www.google.com/drive/download/) on your Mac: `/deliver` finds its folder by itself. On Linux, name a folder with `--drive`.

### Filling in the setup document

`/setup --template` creates it. You can also write one yourself, even as plain text: only niche and audience are required. `/setup <link>` shows how it understood every value and saves only after you say yes, so a mistake never goes unnoticed.

| Write | Not | Because |
|---|---|---|
| values in the middle column | in the third one | the third shows what you get if you leave it empty |
| `45 seconds`, `5 minutes` | `45` | without a unit it could be either; `/setup` asks |
| `9:16`, `16:9` or both | | "vertical" and "horizontal" are understood too |
| `en-US-AndrewNeural` | `Andrew`, `a deep voice` | the full name is needed; leave it empty to choose by listening |
| a voice in the language of the videos | an Italian voice for English videos | it is refused |
| the link of the ideas sheet | its name | |
| nothing about passwords or keys | | anyone who can open the document can read them |

### Changing the document later

> [!IMPORTANT]
> The plugin does not notice your changes by itself. After editing the document, run:
>
> ```text
> /setup --refresh
> ```
>
> It reads the document again, shows only what changed and saves after you say yes.

- **The first time it needs the link.** Run `/setup <link>` once, so the plugin remembers which document to read. If you did the setup by answering questions, `--refresh` has nothing to read yet.
- **If you empty a cell**, the plugin shows you the old value and asks whether to go back to the default. Voice, language, Canva, Edits, HD details and the ideas sheet are an exception: an empty cell leaves them as they are, because they can also be set with a command.
- **To change niche**, edit niche and audience here and run `/setup --refresh`, or use `/setup --niche`, which also checks the ideas sheet: [how it works](guide.md#changing-niche-or-starting-over).
- **The ideas sheet is different.** It is read every time it is needed, so changes there count immediately.

### Preparing the ideas sheet

`/setup --google` offers to create it, and then puts its link in the profile. To make it yourself, put these headings in the first row, one idea per row, and give the link to `/ideas-save`:

| Date | Idea | Format | Status | Link |
|---|---|---|---|---|
| 2026-12-26 | Roman concrete that repairs itself | 9:16 | to do | |

`Status` can be `to do`, `in progress`, `done` or `on hold`, for an idea to leave aside for now. Other headings, `TODO`, an empty status or the Italian words used up to version 0.9 work too. When a video is finished, its topic becomes `done`, or is added as a new row: that way it is not repeated, not even on another computer. `/full-generation` without a topic takes the first idea still to do. Without a status column it cannot know which ideas are already done, and it only skips the ones made on that computer.

## YouTube

It takes about ten minutes, once per computer. You need the **same Google account that owns the channel**.

1. Open Google's [setup page for personal use](https://console.cloud.google.com/auth/overview/personal). *Personal* mode works only for you, needs no review by Google and does not make you sign in again every 7 days, which the *External* mode in testing does. It cannot be chosen later on an existing project.
2. Let it create a new project. As application type choose **Desktop app**. Accept the terms and continue.
3. Click **Download JSON**. The file is shown only once. **Never paste its content into the chat.**
4. In the same project, enable these two services with the **Enable** button:
   - [YouTube Data API v3](https://console.cloud.google.com/apis/library/youtube.googleapis.com)
   - [YouTube Analytics API](https://console.cloud.google.com/apis/library/youtubeanalytics.googleapis.com)
5. Run `/setup --google`. It tells you the folder where the file goes; move it there and name it `client.json`.
6. Your browser opens: sign in and allow access. `/setup --google` then shows the name of the channel it can read.

### What each permission allows

You are asked for them one at a time, the first time you use the command.

| Commands | Permission |
|---|---|
| `/channel-retention`, `/channel-analytics` | **read only**: channel, videos, statistics |
| `/channel-upload` | uploading videos; the plugin does it only after you confirm |
| `/channel-replies` | managing comments; the plugin sends replies only after you confirm |

The keys stay on your computer, in the plugin's data folder, readable only by your user. They are not in the repository.

### Studying a video

```text
/channel-retention ~/Movies/video-studio/deliveries/2026-12-26/se-il-sole-sparisse
```

The first time, it looks for the video on your channel by title and length and asks you to confirm. Then it writes `retention.md` in that folder: where viewers left, on which sentence and scene, likely causes, the searches that brought them, what to try next.

- It also keeps a short list of lessons, `channel-lessons.md` in the plugin's data folder, that the script commands read before writing the next video. Videos with fewer than 500 views add nothing to it. You can edit or delete it.
- The graph arrives a few days after publishing. Below 500 views, treat the results as hints.
- The published video must be as long as the one in the folder. If you cut it in another program, times no longer match.
- Videos delivered before version 0.6.0 lack the timing data: use their work folder in `video-projects/` instead.

### If something goes wrong

| Problem | What to do |
|---|---|
| `client_user_mismatch` | you signed in with an account other than the one that created the project |
| "API has not been used" or "is disabled" | repeat step 4 in the right project, wait a few minutes |
| It reads the wrong channel | delete `token-analytics.json` from the same folder and sign in again, choosing the right channel |
| Your channel is a brand account and you cannot sign in | Personal mode may not cover it: not tested yet |
| You want to remove access | [your Google account's connections](https://myaccount.google.com/connections), then delete the `google` folder in the plugin's data |

---

# Collegare i servizi Google

[English](#connecting-google-services) · **Italiano**

Niente di tutto questo serve per creare video. Collega solo ciò che vuoi usare, poi lancia `/setup --google`: prova ogni servizio e ti dice cosa manca.

I collegamenti sono di due tipi:

| Servizio | A cosa serve nel plugin | Come si collega |
|---|---|---|
| Google Drive | tiene una copia dei video finiti | connettore di claude.ai, più l'app Drive per i file video |
| Google Docs | legge il documento di `/setup` | connettore di claude.ai |
| Google Sheets | tiene l'elenco delle idee e degli argomenti già usati | connettore di claude.ai |
| YouTube | mostra dove il pubblico se ne va (`/channel-retention`), ricerche, statistiche; caricamento e commenti, se li usi | un tuo progetto gratuito su Google Cloud |

## Drive, Docs e Sheets

1. Su [claude.ai](https://claude.ai) apri **Impostazioni > Connettori**.
2. Collega **Google Drive**, **Google Docs** e **Google Sheets**, se compaiono, e accedi con il tuo account Google.
3. Riavvia Claude Code e lancia `/setup --google`.

Se Docs non compare, collega Drive: `/setup --google` verifica se riesce a leggere il documento in quel modo.

**Video su Drive.** Il connettore va bene solo per i file piccoli. Per copiare i video in automatico installa [Google Drive per computer](https://www.google.com/drive/download/) sul Mac: `/deliver` trova da solo la sua cartella. Su Linux indica una cartella con `--drive`.

### Compilare il documento di setup

Lo crea `/setup --template`. Puoi anche scriverne uno tuo, persino come testo libero: sono obbligatori solo nicchia e pubblico. `/setup <link>` mostra come ha capito ogni valore e salva solo dopo il tuo sì, quindi un errore non passa inosservato.

| Scrivi | Non | Perché |
|---|---|---|
| i valori nella colonna centrale | nella terza | la terza mostra cosa ottieni se lasci vuoto |
| `45 secondi`, `5 minuti` | `45` | senza unità può voler dire entrambi; `/setup` lo chiede |
| `9:16`, `16:9` o entrambi | | capisce anche "verticale" e "orizzontale" |
| `en-US-AndrewNeural` | `Andrew`, `una voce profonda` | serve il nome completo; lascia vuoto per scegliere ascoltando |
| una voce nella lingua dei video | una voce italiana per video in inglese | viene rifiutata |
| il link del foglio delle idee | il suo nome | |
| niente password o chiavi | | chiunque apra il documento può leggerle |

### Modificare il documento dopo

> [!IMPORTANT]
> Il plugin non si accorge da solo delle modifiche. Dopo aver cambiato il documento, lancia:
>
> ```text
> /setup --refresh
> ```
>
> Rilegge il documento, mostra solo cosa è cambiato e salva dopo il tuo sì.

- **La prima volta serve il link.** Lancia una volta `/setup <link>`, così il plugin ricorda quale documento leggere. Se hai fatto il setup rispondendo alle domande, `--refresh` non ha ancora niente da leggere.
- **Se svuoti una casella**, il plugin ti mostra il vecchio valore e chiede se tornare al predefinito. Fanno eccezione voce, lingua, Canva, Edits, dettagli HD e foglio delle idee: una casella vuota li lascia come sono, perché si scelgono anche con un comando.
- **Per cambiare nicchia**, modifica qui nicchia e pubblico e lancia `/setup --refresh`, oppure usa `/setup --niche`, che controlla anche il foglio delle idee: [come funziona](guide.md#cambiare-nicchia-o-ripartire-da-zero).
- **Il foglio delle idee è diverso.** Viene letto ogni volta che serve, quindi lì le modifiche valgono subito.

### Preparare il foglio delle idee

`/setup --google` propone di crearlo e poi ne mette il link nel profilo. Per farlo da te, scrivi queste intestazioni nella prima riga, un'idea per riga, e dai il link a `/ideas-save`:

| Date | Idea | Format | Status | Link |
|---|---|---|---|---|
| 2026-12-26 | Il cemento romano che si ripara da solo | 9:16 | to do | |

`Status` può essere `to do` (da fare), `in progress` (in corso), `done` (fatta) o `on hold` (in pausa: per ora non viene usata). Funzionano anche intestazioni diverse, `TODO`, uno stato vuoto o le parole italiane usate fino alla versione 0.9. Quando un video è finito, il suo argomento diventa `done`, oppure si aggiunge come riga nuova: così non si ripete, nemmeno su un altro computer. `/full-generation` senza argomento prende la prima idea ancora da fare. Senza la colonna dello stato non può sapere quali idee sono già fatte, e salta solo quelle realizzate su quel computer.

## YouTube

Richiede circa dieci minuti, una volta per computer. Serve **lo stesso account Google che possiede il canale**.

1. Apri la [pagina di Google per l'uso personale](https://console.cloud.google.com/auth/overview/personal). La modalità *Personal* funziona solo per te, non richiede controlli da parte di Google e non ti fa ripetere l'accesso ogni 7 giorni, come invece succede con la modalità *External* in prova. Non si può scegliere dopo, su un progetto già esistente.
2. Lascia che crei un progetto nuovo. Come tipo di applicazione scegli **Desktop app**. Accetta i termini e continua.
3. Premi **Download JSON**. Il file viene mostrato una volta sola. **Non incollarne mai il contenuto in chat.**
4. Nello stesso progetto attiva questi due servizi con il pulsante **Enable** (Abilita):
   - [YouTube Data API v3](https://console.cloud.google.com/apis/library/youtube.googleapis.com)
   - [YouTube Analytics API](https://console.cloud.google.com/apis/library/youtubeanalytics.googleapis.com)
5. Lancia `/setup --google`. Ti indica la cartella in cui mettere il file: spostalo lì e chiamalo `client.json`.
6. Si apre il browser: accedi e consenti. `/setup --google` mostra poi il nome del canale che riesce a leggere.

### Cosa consente ogni permesso

Vengono chiesti uno alla volta, la prima volta che usi il comando.

| Comandi | Permesso |
|---|---|
| `/channel-retention`, `/channel-analytics` | **sola lettura**: canale, video, statistiche |
| `/channel-upload` | caricare video; il plugin lo fa solo dopo la tua conferma |
| `/channel-replies` | gestire i commenti; il plugin invia risposte solo dopo la tua conferma |

Le chiavi restano sul tuo computer, nella cartella dati del plugin, leggibili solo dal tuo utente. Non sono nel repository.

### Studiare un video

```text
/channel-retention ~/Movies/video-studio/deliveries/2026-12-26/se-il-sole-sparisse
```

La prima volta cerca il video sul tuo canale per titolo e durata e ti chiede conferma. Poi scrive `retention.md` in quella cartella: dove il pubblico se n'è andato, su quale frase e scena, le cause probabili, le ricerche che l'hanno portato lì, cosa provare dopo.

- Tiene anche un breve elenco di lezioni, `channel-lessons.md` nella cartella dati del plugin, che i comandi di script leggono prima di scrivere il video successivo. I video sotto le 500 visualizzazioni non aggiungono nulla. Puoi modificarlo o cancellarlo.
- Il grafico arriva qualche giorno dopo la pubblicazione. Sotto le 500 visualizzazioni, considera i risultati solo indizi.
- Il video pubblicato deve durare quanto quello nella cartella. Se l'hai tagliato in un altro programma, i tempi non corrispondono più.
- I video consegnati prima della versione 0.6.0 non hanno i dati sui tempi: usa la loro cartella di lavoro in `video-projects/`.

### Se qualcosa non va

| Problema | Cosa fare |
|---|---|
| `client_user_mismatch` | hai fatto l'accesso con un account diverso da quello che ha creato il progetto |
| "API has not been used" oppure "is disabled" | ripeti il passo 4 nel progetto giusto e aspetta qualche minuto |
| Legge il canale sbagliato | cancella `token-analytics.json` dalla stessa cartella e rifai l'accesso, scegliendo il canale giusto |
| Il canale è un account del brand e non riesci ad accedere | la modalità Personal potrebbe non coprirlo: non ancora provato |
| Vuoi togliere l'accesso | [collegamenti del tuo account Google](https://myaccount.google.com/connections), poi cancella la cartella `google` nei dati del plugin |
