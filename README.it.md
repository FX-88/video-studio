# video-studio

[English](README.md) · **Italiano** · [Come funziona](docs/guide.md#video-studio-come-funziona) · [Servizi Google](docs/google.md#collegare-i-servizi-google)

> **Beta.** È un progetto personale, condiviso così com'è, senza assistenza garantita. Vedi [cosa aspettarsi](#cosa-aspettarsi).

Plugin personale per Claude Code: video animati in inglese (predefinito) e in altre cinque lingue, 9:16 e 16:9.

Crea script, voce, animazioni, montaggio, testi SEO e testo per la copertina. Il video si genera in codice sul tuo computer: servono solo un account Claude e internet, nessuna chiave a pagamento.

## Esempi

Quattro video fatti con il plugin, dallo script al montaggio finale: i primi due sono in inglese, gli altri in italiano. Clicca per guardarli; sono copie leggere, gli originali sono in 1080p.

<p align="center">
  <a href="docs/examples/lost-en.mp4"><img src="docs/examples/lost-en.jpg" height="300" alt="Video cartoon verticale su chi si perde e cammina in cerchio, in inglese"></a>
  <a href="docs/examples/pythagoras-en.mp4"><img src="docs/examples/pythagoras-en.jpg" height="300" alt="Video cartoon 3D verticale sugli agrimensori babilonesi che usavano la formula di Pitagora prima di lui, in inglese"></a>
  <a href="docs/examples/lightning-it.mp4"><img src="docs/examples/lightning-it.jpg" height="300" alt="Video verticale sul fulmine, in italiano"></a>
  <a href="docs/examples/ocean-it.mp4"><img src="docs/examples/ocean-it.jpg" height="300" alt="Video orizzontale sulla profondità dell'oceano, in italiano"></a>
</p>

| Video | Stile | Formato | Durata |
|---|---|---|---|
| [Perché chi si perde cammina in cerchio?](docs/examples/lost-en.mp4) (inglese) | stickman cartoon: `/stickman-video --style cartoon` | 9:16 | 63 secondi |
| [La formula più vecchia di Pitagora](docs/examples/pythagoras-en.mp4) (inglese) | cartoon 3D: `/cartoon-3d` | 9:16 | 32 secondi |
| [Quanto è caldo un fulmine?](docs/examples/lightning-it.mp4) | predefinito, `teded-editorial-cutout` | 9:16 | 42 secondi |
| [Quanto è profondo l'oceano?](docs/examples/ocean-it.mp4) | predefinito, `kurzgesagt-cosmos` | 16:9 | 2 minuti e 47 |

Tutti gli altri stili, con un'immagine ciascuno: [guarda ogni stile](docs/guide.md#guardare-ogni-stile-prima-di-scegliere).

## Prima di iniziare

**Indice:** [Strumenti necessari](#1-strumenti-necessari) · [Mac](#2-preparare-un-mac) · [Linux](#3-preparare-un-pc-linux) · [Installare il plugin](#4-installare-il-plugin) · [Prima configurazione](#5-prima-configurazione) · [Primo video](#6-primo-video) · [Aggiornare e disinstallare](#aggiornare-e-disinstallare) · [Problemi comuni](#problemi-comuni) · [Lingue](#lingue) · [Stickman](#video-stickman) · [Ritagli e cartoon 3D](#storie-cutout-e-cartoon-3d) · [Edits](#ritocchi-in-edits) · [Comandi](#comandi) · [Cosa aspettarsi](#cosa-aspettarsi) · [Licenza](#licenza)

## 1. Strumenti necessari

| Strumento | Versione | A cosa serve |
|---|---|---|
| Claude Code | recente, con accesso già fatto | esegue il plugin |
| Git | qualsiasi | scaricare il plugin |
| Python | **3.12 o successivo** | voce, montaggio, controlli |
| Node.js | **20.11 o successivo** | motore delle animazioni, musica, effetti |
| ffmpeg | completo di sottotitoli (`libass`) | montaggio; con `libvmaf` anche i controlli del giudice video |
| Browser | Chrome, Chromium, Brave o Edge | disegna i fotogrammi, senza aprire finestre |

Spazio su disco: circa 1,5 GB, più i video. Facoltativi: 310 MB per lo stile cartoon, 860 MB per tutti gli stili stickman, meno di 1 MB per lo stile cutout (serve anche `cairo`, vedi [sotto](#storie-cutout-e-cartoon-3d)), circa 370 MB per lo stile cartoon 3D, 42 MB per i suoi [dettagli in più](docs/guide.md#più-dettaglio-nel-cartoon-3d). Windows non è supportato.

Il resto (librerie Python, motore video, giudice video) lo scarica il plugin in una sua cartella, senza toccare il sistema.

## 2. Preparare un Mac

Serve [Homebrew](https://brew.sh). Poi:

```bash
brew install git python node ffmpeg-full
```

Facoltativo, solo per lo stile cutout (`/cutout-video`): `cairo`, un programma di disegno gratuito.

```bash
brew install cairo pkgconf
```

Se non hai nessuno dei browser indicati:

```bash
brew install --cask google-chrome
```

Se non hai Claude Code:

```bash
curl -fsSL https://claude.ai/install.sh | bash
```

`ffmpeg-full` è diverso dal normale `ffmpeg`: contiene i sottotitoli. Il plugin lo trova da solo, anche se Homebrew avvisa che non è nel PATH.

## 3. Preparare un PC Linux

> **Sperimentale**: provato su Ubuntu 24.04 (ARM) in un container Docker, da questi passi fino a un breve video finito, ma non ancora su un PC vero ([cosa manca](#cosa-non-è-stato-provato)). Per Ubuntu 24.04 e Debian 13 o successivi: le versioni precedenti hanno un Python troppo vecchio.

```bash
sudo apt update && sudo apt install git curl python3 python3-venv ffmpeg
```

Facoltativo, solo per lo stile cutout (`/cutout-video`): `cairo`, un programma di disegno gratuito.

```bash
sudo apt install libcairo2-dev pkg-config python3-dev gcc
```

**Node.js:** controlla la versione con `node --version`. Quella di Ubuntu 24.04 è troppo vecchia: installa la 24 con [nvm](https://github.com/nvm-sh/nvm#installing-and-updating) (`nvm install 24`) o dal [sito di Node](https://nodejs.org/en/download).

**Browser:** consigliato [Google Chrome](https://www.google.com/chrome/) in formato `.deb`.

Se non hai Claude Code:

```bash
curl -fsSL https://claude.ai/install.sh | bash
```

## 4. Installare il plugin

Aggiungi il plugin a Claude Code:

```bash
claude plugin marketplace add FX-88/video-studio
```

```bash
claude plugin install video-studio@fedes-plugins
```

## 5. Prima configurazione

Apri Claude Code nella cartella in cui vuoi tenere i lavori (il plugin ci crea dentro `video-projects/`):

```bash
claude
```

e scrivi:

```text
/setup
```

`/setup` fa queste cose:

1. controlla gli strumenti e, se ne manca uno, mostra il comando per installarlo;
2. scarica le librerie e il motore video (circa 270 MB, qualche minuto);
3. chiede nicchia, pubblico, voce e preferenze. Puoi anche partire da un documento Google: `/setup --template` dà il modello, `/setup <link>` lo legge;
4. mostra il riepilogo e salva solo dopo il tuo ok.

I video sono in **inglese** se non scegli altro. Per farli in italiano: `/setup --lang it`. Per ricontrollare tutto senza modificare nulla: `/setup --check`. Per cambiare nicchia o ripartire da zero: `/setup --niche "cucina"` e `/setup --reset` ([come](docs/guide.md#cambiare-nicchia-o-ripartire-da-zero)).

Il profilo resta sul singolo computer e non va su GitHub: su ogni PC si rifà `/setup`. Con lo stesso documento Google bastano pochi secondi.

## 6. Primo video

```text
/full-generation Perché il cielo è blu? --lang it --auto --economy
```

Richiede circa 30-40 minuti. I file finiti sono in `~/Movies/video-studio/deliveries/<data>/<titolo>` (Linux: `~/Videos/...`): video, `seo.txt`, `thumbnail-prompt.txt` e fotogramma di riferimento. Il plugin non pubblica nulla da solo.

**Guarda e ascolta sempre il video prima di pubblicarlo:** il plugin controlla fotogrammi e livelli audio, non la pronuncia.

## Aggiornare e disinstallare

Aggiornare, poi riavviare Claude Code:

```bash
claude plugin marketplace update fedes-plugins && claude plugin update video-studio@fedes-plugins
```

L'aggiornamento arriva solo se in `.claude-plugin/plugin.json` è cambiata `version`. Se sono cambiate le dipendenze, rilancia `/setup`.

Disinstallare. Senza `--keep-data` si cancellano anche profilo e librerie; i video restano:

```bash
claude plugin uninstall video-studio@fedes-plugins --keep-data
```

## Problemi comuni

| Problema | Soluzione |
|---|---|
| `/setup` o un altro comando non parte, o parte quello di un altro plugin | usa il nome completo: `/video-studio:setup` |
| "MANCA Python 3.12+" su Mac dopo l'installazione | chiudi e riapri il terminale, poi controlla `python3 --version` |
| "MANCA ffmpeg con sottotitoli" su Mac | hai solo `ffmpeg`: installa `ffmpeg-full` |
| "MANCA Librerie Python" o "Motore video" | rilancia `/setup`: riprende da ciò che manca |
| "AVVISO libvmaf" | i video si creano lo stesso; il giudice video ha meno misure. Su Ubuntu 24.04 è normale: il suo `ffmpeg` non lo contiene |
| La voce non si genera | edge-tts richiede internet: controlla la connessione e riprova. Se Microsoft ha tolto una voce, chiedi a `/audio-voice` l'elenco attuale e usa `--voice` |
| Generazione interrotta | `/full-generation --resume` riparte dall'ultima fase completata |
| Il computer è lento durante il render | è normale: i render vanno in coda, uno per volta e a bassa priorità |

## Lingue

Inglese (`en`, predefinito), italiano (`it`), spagnolo (`es`), francese (`fr`), tedesco (`de`), portoghese (`pt`).

| Cosa vuoi | Come |
|---|---|
| Un solo video in un'altra lingua | aggiungi `--lang it` a `/full-generation`, `/script-short`, `/script-long`, `/video-explainer`, `/stickman-video`, `/cutout-video`, `/cartoon-3d`, `/audio-voice` |
| Cambiare lingua per tutti i video | `/setup --lang it` |
| Sentire le voci di una lingua | `/setup --lang it`, oppure `/audio-voice` chiedendo le prove |

La lingua vale per script, voce, sottotitoli, testi a schermo, SEO e testo di copertina. I comandi e le spiegazioni restano in italiano. Lo script viene scritto da zero in quella lingua, non tradotto. La voce del profilo si usa solo per la lingua del profilo; per le altre c'è una voce predefinita, che cambi con `--voice`.

Per aggiungere una lingua basta una voce in `scripts/lingue.py`. Quelle che non separano le parole con spazi (cinese, giapponese) non funzionano.

## Video stickman

```text
/full-generation Perché sbadigliamo? --lang it --style stickman-cartoon --auto
```

| Stile | Aspetto | Da scaricare |
|---|---|---|
| `--style stickman-cartoon` | personaggi piatti a colori che camminano e usano oggetti | circa 310 MB, la prima volta |
| `--style cartoon-3d` | personaggi di carta dentro un modellino 3D, vedi [sotto](#storie-cutout-e-cartoon-3d) | circa 370 MB, la prima volta |
| `--style whiteboard` | omini disegnati a mano, un tratto alla volta | niente |
| `--style cutout` | personaggi piatti ritagliati, etichette, timbri, fumetti | meno di 1 MB, serve `cairo` |
| `--style B3`, `--style B7` | vecchia TV, pixel art | circa 800 MB, dopo la tua conferma |
| `--style kurzgesagt-cosmos` | un nome qualsiasi dei 132 stili predefiniti | niente |

La [guida](docs/guide.md#i-valori-di---style-in-full-generation) elenca i valori e i nomi utili del catalogo.

`--style` cambia solo il disegno: script, giudici, voce, musica, copertina, SEO e consegna restano uguali. Crea un solo video invece di due a confronto. Senza `--style` ottieni un video 2D e uno 3D, e vince il migliore.

- `/stickman-video`: un video stickman senza tutto il processo. Il suo stile predefinito è la lavagna, disegnata a mano un tratto alla volta, disponibile anche con `/full-generation --style whiteboard`. Dà accesso anche agli altri stili di [stickman-video-director](https://github.com/doorlessai/stickman-video-director) (`--style B3`), scaricando la skill completa dopo una conferma. Molti richiedono immagini o video generati da servizi a pagamento: il comando lo dice prima.
- `/stickman-short`: storie a puntate in cui il pubblico sceglie A o B, da [claude-stickman-shorts](https://github.com/SyedBahjat/claude-stickman-shorts).

Lo stile cartoon usa Remotion: gratuito per privati e aziende fino a 3 dipendenti, a pagamento per quelle più grandi ([licenza](https://www.remotion.dev/license)).

## Storie cutout e cartoon 3D

```text
/cutout-video E se fossi nato nell'antica Roma come lavandaio? --lang it
/cartoon-3d Il ponte crollato per una marcia --lang it
/full-generation Il furto che rese famosa la Gioconda --lang it --style cartoon-3d --auto
```

| Comando | Aspetto | Adatto a | Da scaricare |
|---|---|---|---|
| `/cutout-video` | personaggi piatti ritagliati su ambienti a strati, con etichette, timbri e fumetti | vite, mestieri, epoche, "E se fossi nato..." | meno di 1 MB |
| `/cartoon-3d` | personaggi di carta dentro un modellino 3D, con ombre vere, luce calda al tramonto e negli interni e un'inquadratura nuova ogni 1-2 secondi | storie vere, invenzioni, fatti storici | circa 370 MB, la prima volta |

Per tutto il processo in cartoon 3D usa `/full-generation --style cartoon-3d`: sceglie una storia vera con più luoghi e personaggi, e aggiunge giudici, copertina, SEO e consegna. `--style cutout` fa lo stesso con lo stile cutout.

I due comandi qui sopra sono la via breve. Scrivono lo script, te lo mostrano, poi creano voce, scene, musica ed effetti con gli stessi strumenti gratuiti degli altri video. Non lanciano giudici, copertina, SEO o consegna: aggiungi `/video-judge`, `/thumb-prompt`, `/seo-package` e `/deliver` quando ti servono. `--format`, `--duration`, `--lang` e `--model` funzionano come al solito.

- **`/cutout-video` richiede `cairo`**, un programma di disegno gratuito: `brew install cairo pkgconf` su Mac, `sudo apt install libcairo2-dev pkg-config python3-dev gcc` su Linux. Se manca, il comando lo dice e si ferma.
- I personaggi si muovono poco: contano etichette, camera e ritmo. Per mostrare come funziona un fenomeno fisico vanno meglio gli stili predefiniti.
- `/cartoon-3d` usa Remotion, con le stesse condizioni di licenza dello stile cartoon qui sopra.
- **Più dettaglio:** `/setup --hd-assets on` aggiunge allo stile cartoon 3D materiali fotografici, modelli 3D e immagini vere di pubblico dominio. È spento di norma: [guarda la differenza](docs/guide.md#più-dettaglio-nel-cartoon-3d).

Entrambi vengono da [roblox-reels-skill](https://github.com/playlikemen/roblox-reels-skill) (`growkaz-cutout-tales` e l'aspetto diorama di `cartoon-3d-short`). Se ne usano solo i kit di disegno; il plugin aggiunge formato verticale, sottotitoli e controlli automatici.

## Ritocchi in Edits

`/edit-edits` fa ritocchi precisi dentro [Edits](https://edits.instagram.com/desktop), l'app di montaggio di Instagram: testi, volumi, tagli, colori. **È spento**: non serve per creare video e si accende così, solo su un Mac con chip Apple.

1. Installa Edits dal sito ufficiale e accedi.
2. In Edits: Settings > Automation > Enable Automation Server.
3. Salva il token nel Portachiavi. Questo comando lo chiede senza mostrarlo; non incollarlo mai in chat:

   ```bash
   security add-generic-password -U -a "$USER" -s video-studio-edits -w
   ```

4. In Claude Code: `/setup --edits on`. Dice se manca qualcosa. Per spegnere: `/setup --edits off`.

Poi, ad esempio:

```text
/edit-edits ~/Movies/video-studio/venere-pezzi abbassa la musica nel finale
```

- Lavora su un progetto **nuovo**, creato con i pezzi di `/edit-handoff`. Se in Edits è aperto un altro tuo progetto si ferma.
- Non può eliminare progetti, registrare dal microfono, pubblicare o usare file fuori dalla cartella dei pezzi.
- Dopo 40 operazioni si ferma e chiede se continuare.
- Finché il server è acceso, chi ha il token può modificare i tuoi progetti: spegnilo quando non ti serve.

Meta non pubblica la documentazione di questo collegamento: un aggiornamento di Edits può cambiarlo.

## Comandi

| Compito | Comandi |
|---|---|
| **Tutto con un comando** | `/full-generation` |
| Configurazione | `/setup` |
| Idee | `/ideas-find`, `/ideas-save`, `/ideas-council` |
| Script | `/script-short`, `/script-long`, `/script-hooks`, `/script-judge`, `/script-refine` |
| Voce | `/audio-voice` |
| Video | `/video-explainer`, `/video-segments`, `/video-judge` |
| Stickman | `/stickman-video`, `/stickman-short`, `/full-generation --style stickman-cartoon` |
| Cutout e cartoon 3D | `/cutout-video`, `/cartoon-3d`, `/full-generation --style cartoon-3d` o `cutout` |
| Montaggio | `/edit-join`, `/edit-ffmpeg`, `/edit-handoff`; con Edits acceso `/edit-edits` |
| Copertina | `/thumb-prompt`; con Canva attivo `/thumb-canva` e `/canva-visuals` |
| SEO | `/seo-package`, `/seo-keywords` |
| Canale | `/channel-audit`, `/channel-strategy`, `/channel-calendar`, `/channel-competitor`, `/channel-monetize`, `/channel-repurpose` |
| Canale, con accesso Google | `/channel-retention`, `/channel-analytics`, `/channel-upload`, `/channel-replies` |
| Social | `/social-captions`, `/social-linkedin` |
| TikTok, spente | `/social-tiktok-trends`, `/social-tiktok-analytics` |
| Consegna | `/deliver` |

Ogni comando funziona anche con il prefisso, ad esempio `/video-studio:setup`.

## Chiavi, tutte facoltative

Nessuna serve per creare video.

| Cosa | A cosa serve | Dove si mette |
|---|---|---|
| Accesso a YouTube (progetto Google personale) | abbandono del pubblico, statistiche, caricamento, commenti | [guida](docs/google.md#collegare-i-servizi-google), poi `/setup --google` |
| Chiave Apify, può avere costi | TikTok | Mac: Portachiavi, servizio `video-studio-apify`. Linux: `sudo apt install libsecret-tools`, poi `secret-tool store --label video-studio service video-studio-apify` |
| Token di Edits, solo Mac | `/edit-edits` | Portachiavi, servizio `video-studio-edits`: vedi [Ritocchi in Edits](#ritocchi-in-edits) |
| Connettori Google Drive, Docs, Sheets e Canva | documento di `/setup`, foglio idee, consegna, copertine | impostazioni di claude.ai |

Le chiavi non passano da `userConfig`: gli script lanciati dalle skill non potrebbero leggerle. Caricamenti e risposte ai commenti partono solo con una conferma esplicita.

## Sviluppo

Dalla cartella del repository scaricato:

```bash
python3 -m venv .venv && mkdir -p .data && ln -sfn ../.venv .data/venv
scripts/vs .data installa
.venv/bin/python -m unittest discover -s tests
claude --plugin-dir .
```

`tests/google_finto.py` simula Google Drive e Sheets con documenti compilati bene e male, per provare `/setup` senza un account. Avvia una sessione vera, circa 0,20 $ a caso, con un profilo a parte: `python3 tests/google_finto.py sbagliato /setup LINK`.

`.venv/`, `.data/` e `video-projects/` sono esclusi da git.

## Repo in vendor/

`vendor/sources.txt` elenca repo, commit e cartelle copiate, senza modifiche. Per aggiornarne una cambia il commit e lancia `scripts/aggiorna-vendor.sh nome`, poi rifai i test e un video di prova.
Le copie in `vendor/` mantengono la loro licenza, che è in ogni cartella; `tyler-skills` e `llm-council` dichiarano la licenza MIT nel loro README.

## Musica ed effetti

18 brani e 16 effetti sono generati in codice da `vendor/music-engine` e `scripts/effetti.mjs`: nessun costo e nessun diritto da pagare. Il primo uso di un brano richiede qualche secondo, poi resta in cache. Puoi usare anche un tuo file, indicandolo in `style.json` (`"musica": "percorso/brano.mp3"`).

## /full-generation

```
/full-generation [argomento] [--question "..."] [--format 9:16|16:9|both] [--duration N] [--long-video] [--lang it|en|es|fr|de|pt]
                 [--style cartoon-3d|stickman-cartoon|whiteboard|cutout|B3|B7|nome-dal-catalogo] [--model opus|sonnet] [--auto] [--economy] [--canva on|off] [--resume]
```

Lavorano in parallelo: gli autori degli script, i giudici, i due costruttori di video, copertina e SEO. I render si mettono in coda e girano a bassa priorità, così il computer resta utilizzabile. Lo stato è in `state.json` e le scelte in `log.md`, nella cartella del lavoro: se si interrompe, `--resume` riparte dall'ultima fase completata.

`--model sonnet`: tutti gli agenti usano Sonnet, che costa meno; `--model opus`: tutti Opus. Senza, Opus per script, scene e giudici, Sonnet per copertina e SEO. La sessione che coordina tiene il suo modello: per usare solo Sonnet scegli Sonnet anche lì.

`--long-video`: video orizzontale di circa 9 minuti, o della `--duration` indicata (almeno 180). Le scene se le dividono tre agenti; script, voce e musica restano unici. Consuma molto più di un video breve: senza `--auto` approvi una scena campione prima della parte costosa.

`--economy`: 2 script, un giudice, un solo video completo con lo stile scelto da due provini.

`--question "Perché il caricatore scalda senza telefono?"`: il video risponde a una domanda di tutti i giorni. Se non la scrivi, il plugin ne cerca una interessante nella tua nicchia, o la inventa se la ricerca non trova nulla di adatto. Prima la domanda si verifica sulle fonti (normale, guasto o falso mito) e lo script segue da lì, con consigli prudenti. Vale anche in `/script-short`. Vedi la [guida](docs/guide.md#video-da-una-domanda-di-tutti-i-giorni).

### Consumi misurati

| Prova | Tempo | Token scritti | Token letti dalla cache | Costo a listino API |
|---|---|---|---|---|
| `--auto --economy --duration 45`, 9:16, argomento trovato da solo | 33 min | circa 205.000 | circa 10 milioni | 9,79 $ |
| Tutto con Sonnet a sforzo alto, `--auto --economy --duration 30`, 9:16 | 25 min | circa 180.000 | circa 10,5 milioni | 5,16 $ |
| `--long-video --duration 180 --auto --economy --model sonnet`, 16:9: 3 minuti e 10 | 56 min | circa 415.000 | circa 21 milioni | 10,88 $ |
| `/cutout-video` con Sonnet a sforzo alto, `--duration 30`, 9:16, fino al video finito | 13 min | circa 66.000 | circa 3,5 milioni | 1,76 $ |
| `/stickman-video --style cartoon` con Sonnet a sforzo alto, `--duration 60`, 9:16, fino al video finito | 12 min | circa 53.000 | circa 3 milioni | 1,54 $ |
| `/cartoon-3d` con Sonnet a sforzo alto, `--duration 60`, 9:16, fino al video finito | 20 min | circa 105.000 | circa 6,5 milioni | 2,57 $ |
| Tutto con Sonnet a sforzo alto, in stile cartoon 3D, `--auto --economy --duration 45`, 9:16, argomento trovato da solo | 51 min | circa 232.000 | circa 12,6 milioni | 6,24 $ |
| `--resume` dalla sola consegna | 1 min | | | 0,84 $ |
| Versione completa `--auto --duration 90`, 16:9: 3 script, 2 video, 6 giudizi | circa 40 min | circa 325.000 | circa 13,5 milioni | 16,59 $ |

Le skill singole di testo costano tra 0,10 e 0,50 $, `/ideas-council` circa 1,30 $ (misurate con il modello Sonnet).

Il costo è quello che Claude Code riporta ai prezzi di listino dell'API: con un abbonamento non è un addebito, ma consuma il limite d'uso.

**Con il piano Claude Pro**, il video cartoon 3D da 45 secondi della tabella ha usato **circa il 40% del limite delle 5 ore e circa il 6% di quello settimanale, con Sonnet 5.6 a sforzo alto**. È una stima approssimativa, letta dalla barra dei consumi per un solo video: video più lunghi, altri stili o Opus consumano in modo diverso.

## Voce

La voce inglese è Andrew e quella italiana è Diego (edge-tts, gratuite, richiedono internet); le altre lingue hanno la loro. Lo script la dirige con toni tra parentesi quadre, ad esempio `[curious]` o `[reveal]`, in inglese in ogni lingua, e ogni segno di punteggiatura ha una pausa misurata. L'audio originale non viene elaborato: cambi di altezza ed eco la rendevano robotica.

## Giudice video

`/video-judge` usa media-judge con il dizionario della lingua del video. La prima volta scarica circa 500 MB nella cartella dati (Python 3.12, OpenCV e un piccolo riconoscitore di testo). Non trascrive la voce e non scarica modelli per i volti.

## Cosa aspettarsi

**Assistenza.** È un progetto personale in beta. Puoi aprire una segnalazione, ma non prometto una risposta o una correzione. Controlla sempre un video prima di pubblicarlo: fatti, fonti e audio.

**Manutenzione.** Il plugin si appoggia a programmi e servizi di altri. Se uno cambia, una parte può smettere di funzionare finché non viene aggiornata:

| Serve per | Dipende da |
|---|---|
| Voce | [edge-tts](https://github.com/rany2/edge-tts), che usa le voci online di Microsoft senza un accordo ufficiale |
| Scene e render | [explainer-video](https://github.com/doorlessai/explainer-video), Three.js, Playwright e il tuo browser |
| Omini cartoon, cartoon 3D | [Remotion](https://www.remotion.dev), con una sua licenza |
| Montaggio | ffmpeg |
| Controlli sul video | media-judge, OpenCV, RapidOCR |
| Ricerche su YouTube | [yt-dlp](https://github.com/yt-dlp/yt-dlp), che deve spesso inseguire i cambiamenti di YouTube |
| Statistiche, caricamento e commenti | API YouTube di Google |
| TikTok | Apify, un servizio a pagamento |
| Ritocchi in Edits | collegamento locale di Edits, non documentato da Meta |

**Buon uso.** Serve a fare video a cui tieni, non a riempire le piattaforme di contenuti non controllati. Per questo chiede le fonti, usa dei giudici e non pubblica mai senza il tuo sì.

## Licenza

Open source con [licenza MIT](LICENSE): puoi usare, modificare, condividere e vendere il plugin, purché mantieni l'avviso di copyright e di licenza. I video che fai sono tuoi. Le parti di altri in `vendor/` restano con le loro licenze.

## Cosa non è stato provato

- `/setup` con un vero documento Google e `/ideas-save` come comando: provati con connettori simulati, su documenti e fogli compilati bene e male. Il foglio delle idee è stato invece creato, scritto e letto su un vero account Google.
- `/setup --niche` e `/setup --reset` dentro Claude: il reset è stato provato su dati inventati, le vecchie idee del foglio mai.
- Consegna su Google Drive reale, aggiornamento automatico del foglio delle idee a fine video, Canva (`/thumb-canva`, `/canva-visuals`).
- `/channel-retention` su un video vero con il grafico di permanenza, e le lezioni del canale che i prossimi script leggono: provati i calcoli su grafici inventati e il comando con un canale finto. L'accesso è stato provato con un account vero.
- `--long-video` a durata piena, 8-9 minuti: provato fino a 3 minuti e 10.
- `/channel-analytics` su un canale con dati sufficienti (ha letto un canale vero ancora senza statistiche); `/channel-upload`, `/channel-replies` con un account vero: provati i controlli e il blocco senza conferma.
- TikTok con una chiave Apify.
- Una serie A/B di più puntate e un video stickman più lungo di un minuto: completati un video cartoon di 63 secondi e uno a lavagna di 22, con tutti i controlli tecnici superati. `/full-generation --style stickman-cartoon` non è mai stato eseguito dall'inizio alla fine.
- `/cutout-video`: un video verticale completo di 31 secondi, con tutti i controlli tecnici superati ma senza il voto del giudice. In 16:9 solo una scena di prova.
- Cartoon 3D: sei video verticali completi, da 30 a 60 secondi, con tutti i controlli tecnici superati. Il terzo è uscito spoglio, quindi dalla versione 0.14 la prova segnala poche inquadrature, pochi personaggi e sfondi vuoti; il quarto, fatto con quella versione e `/full-generation --style cartoon-3d`, è stato giudicato pubblicabile; anche il quinto, fatto con la 1.0.0. Il sesto (1.6.2, 30 secondi) ha passato il giudice video con 72/100 ma aveva difetti che ha visto solo una persona, corretti nella 1.6.3. Mai provato in 16:9.
- La luce del tramonto e degli interni e le inquadrature di 1-2 secondi della versione 1.3.0: usate in un video completo (il sesto qui sopra).
- Le correzioni del cartoon 3D della versione 1.6.3 (cornetta rossa del telefono, cuffie che seguono la testa, ombre che seguono il sole o la luna disegnati, texture che si ripetono, avviso per i pezzi fatti a mano rimasti sospesi): provate rifacendo il render di un video già fatto, non generandone uno nuovo. L'avviso vede solo i pezzi tra 3 e 60 cm da terra; un oggetto infilato in un altro non viene rilevato.
- `--hd-assets`: provato su due scene mute, 15 secondi in tutto, preparate per il confronto, scaricando solo 13,6 dei 42 MB. Nessun video completo è ancora stato fatto così.
- Gli oggetti pronti del cartoon 3D: circa 30 su 210 sono stati usati in un video completo. Gli altri sono stati visti solo in immagini ferme, e il piccione in una clip muta di 10 secondi.
- Il peso dei personaggi del cartoon 3D (passi, oggetti portati e spinti, salti, cadute, emozioni di tutto il corpo): tenere e portare oggetti ha funzionato in un video completo; camminate, salti, spinte e cadute sono state viste soprattutto in clip mute. Dei 34 costumi cinque sono stati usati in quel video, gli altri quasi solo in immagini ferme.
- Le regole degli script e i sottotitoli verticali più alti della versione 0.13: provati in un video completo, in stile cartoon 3D. Gli altri stili non sono ancora stati visti con i sottotitoli nuovi.
- Video completi in spagnolo, francese, tedesco e portoghese: provata solo la voce.
- Linux su un PC vero, su processori Intel o AMD e su Debian. In un container Ubuntu 24.04 ARM si sono installati il plugin e i tre stili facoltativi, i test automatici sono passati ed è stato creato un video di 6 secondi con voce e musica. Lì non sono stati provati `/setup` e gli altri comandi dentro Claude, i video negli stili stickman, cutout e cartoon 3D e il giudice video.
- `/full-generation` da un'[attività programmata](docs/guide.md#programmare-un-video).
- `--format both`.
- `--question`: provato in un video completo (31 dicembre 2026, `/full-generation --question --auto --economy --model sonnet`, in inglese): il plugin ha scelto da sé la domanda, l'ha verificata sulle fonti e ha finito il video verticale, approvato dal giudice video con 73/100. Mai provati: `/script-short --question`, una domanda scritta da te, i casi "guasto" e "falso mito", la versione completa senza `--economy` e `--question` insieme a `--style`.
- `--style whiteboard`, `cutout`, `B3`, `B7` e i nomi del catalogo in `/full-generation`: istruzioni nuove, nessun video è stato fatto così. `B3` e `B7` non sono mai stati provati, nemmeno con `/stickman-video`.
- Le voci spagnola, francese, tedesca e portoghese non sono ancora state ascoltate. Quella inglese in più video: naturale, e più espressiva di quella italiana. Quella italiana a fondo: i video di prova sono stati ascoltati per intero e la voce è risultata ben fatta, anche se poco espressiva. Il plugin da solo misura l'audio ma non lo sente, quindi ogni video nuovo va ascoltato.
- `/edit-edits` con la vera app Edits: provato solo contro un server finto che la imita, costruito su ciò che altri progetti aperti hanno verificato con le versioni 454 e 455.
