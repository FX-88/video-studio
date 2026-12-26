# video-studio: how it works

**English** · [Italiano](#video-studio-come-funziona)

How the plugin is organised, what each skill does and which options it takes. To install it, read the [README](../README.md). To connect Google services, read [google.md](google.md).

## What it does

You give it a topic; it gives you a finished animated video, with voice, subtitles, music, thumbnail text and SEO text. Everything is drawn in code and rendered on your computer. It never publishes anything by itself.

There are two ways to use it:

- **One command**: `/full-generation` runs the whole process.
- **One step at a time**: every step is also a separate command, and works on the folder left by the previous one.

## The process

```mermaid
flowchart LR
  A[Topic] --> B[Scripts<br>and judge]
  B --> C[Voice<br>and word timing]
  C --> D[Segments<br>10-20 s each]
  D --> E[Scenes<br>preview, render]
  E --> F[Join: voice,<br>music, effects]
  F --> G[Video judge]
  G --> H[Thumbnail<br>and SEO]
  H --> I[Delivery]
```

| Phase | What happens | Commands for this step only |
|---|---|---|
| Topic | taken from the command, your ideas sheet or a search | `/ideas-find` |
| Script | 3 scripts from different angles, sources included; judges pick one, then it is refined | `/script-short`, `/script-long`, `/script-judge`, `/script-refine` |
| Voice | one audio file plus the exact time of every word | `/audio-voice` |
| Video | the audio is cut at pauses; each segment is drawn, checked on a sheet of frames, then rendered. Two versions in different styles | `/video-segments`, `/edit-join` |
| Judge | automatic measurements plus a judge that did not make the video | `/video-judge` |
| Thumbnail and SEO | text for an image generator, title, description, tags, captions | `/thumb-prompt`, `/seo-package` |
| Delivery | everything in a dated folder, and on Google Drive if connected | `/deliver` |

If it is interrupted, `/full-generation --resume` continues from the last completed phase.

### Long videos

With `--long-video` the script and the voice stay in one piece. One agent draws a sample scene and the drawings shared by the whole video; without `--auto` you approve it before the expensive part. Then three agents draw one part each, and the plugin joins everything with a single soundtrack.

## Who draws the scenes

| Engine | Look | How to choose it |
|---|---|---|
| explainer-video (default) | over 100 2D and 3D styles | nothing to add |
| `whiteboard` | stick figures drawn by hand, one stroke at a time | `--style stickman`, or `/stickman-video --style whiteboard` |
| `cartoon` | flat coloured stick characters that walk and hold objects | `--style stickman-cartoon`, or `/stickman-video --style cartoon` |
| `cutout` | flat cutout characters, name tags, stamps, speech bubbles | `/cutout-video` |
| `cartoon-3d` | paper characters in a 3D miniature | `/cartoon-3d` |

Only the drawing changes: script, voice, music, effects, judge and delivery are the same for all of them. A folder uses one engine. `cutout` and `cartoon-3d` are not part of `/full-generation`: their commands stop at the finished video, and you add judge, thumbnail, SEO and delivery with the separate commands.

## Options

| Option | Commands | Meaning |
|---|---|---|
| `--format 9:16\|16:9\|both` | `/full-generation`, and without `both`: `/stickman-video`, `/cutout-video`, `/cartoon-3d` | vertical, horizontal or both |
| `--duration N` | `/full-generation`, `/stickman-video`, `/cutout-video`, `/cartoon-3d` | length in seconds |
| `--long-video` | `/full-generation` | horizontal video of about 9 minutes, or the `--duration` you give (at least 180): one style, scenes shared by three agents |
| `--lang it\|en\|es\|fr\|de\|pt` | `/full-generation`, `/setup`, `/script-short`, `/script-long`, `/audio-voice`, `/video-explainer`, `/stickman-video`, `/stickman-short`, `/cutout-video`, `/cartoon-3d` | video language, English if omitted; with `/setup` it becomes the default |
| `--style` | `/full-generation`: `stickman`, `stickman-cartoon`. `/stickman-video`: `whiteboard`, `cartoon`, `B1`-`B10`, `A1`-`A10` | who draws the scenes |
| `--model opus\|sonnet` | `/full-generation`, `/cutout-video`, `/cartoon-3d` | one model for every agent; without it, see [the agents](#the-agents) |
| `--auto` | `/full-generation` | no questions; decisions are written in `log.md` |
| `--economy` | `/full-generation` | 2 scripts, 1 judge, 1 video: cheaper |
| `--resume` | `/full-generation` | continues an interrupted job |
| `--canva on\|off` | `/full-generation` (this video only), `/setup` (always) | use of Canva |
| `--edits on\|off` | `/setup` | turns `/edit-edits` on or off |
| `--google` | `/setup` | tests Google services and guides you through what is missing |
| `--template`, `--refresh`, `--check` | `/setup` | create the Google document to fill in; read it again; check without changing anything |
| `--part N`, `--choice A\|B` | `/stickman-short` | next episode, and the option the audience chose |
| `--days N`, `--video ID`, `--shorts` | `/channel-analytics` | period, one video, Shorts only |
| `--privacy`, `--publish-at` | `/channel-upload` | `private` (default), `unlisted` or `public`; scheduled date |

## The skills

43 in total: 42 commands and one internal skill.

**Everything and setup**

| Skill | What it does |
|---|---|
| `/full-generation` | the whole process, with several agents in parallel |
| `/setup` | installs the libraries, asks for niche, audience, voice and preferences |

**Ideas and script**

| Skill | What it does |
|---|---|
| `/ideas-find` | finds topics, backed by real YouTube data |
| `/ideas-save` | saves an idea in your Google sheet or updates its status |
| `/ideas-council` | five advisers and a verdict on a hard decision |
| `/script-short` | script for a vertical video, with research and sources |
| `/script-long` | script for a horizontal video of several minutes |
| `/script-hooks` | writes and rates the opening seconds |
| `/script-judge` | compares 2 to 5 scripts with independent judges |
| `/script-refine` | improves the chosen script without changing its facts |

**Voice, video and editing**

| Skill | What it does |
|---|---|
| `/audio-voice` | voice, word timing and subtitles from a text |
| `/video-explainer` | a clip of up to about 20 seconds in one piece |
| `/video-segments` | a longer video, made of several segments |
| `/stickman-video` | explanation with stick figures |
| `/stickman-short` | "you decide" stories in episodes, with an A/B choice at the end |
| `/cutout-video` | story with flat cutout characters, tags, stamps and speech bubbles |
| `/cartoon-3d` | true story with paper characters in a 3D miniature |
| `/canva-visuals` | images made with Canva, only if it is on |
| `video-scene-code` | internal: rules for writing scene code ([ponytail](https://github.com/DietrichGebert/ponytail), `lite` level) |
| `/edit-join` | joins the segments with voice, music and effects, then checks the result |
| `/edit-ffmpeg` | cuts, converts, compresses, extracts audio, on any file |
| `/edit-handoff` | separate pieces to finish by hand in Edits, CapCut and others |
| `/edit-edits` | touch-ups inside Edits for Mac; off by default |
| `/video-judge` | checks a finished video or compares two |

**Thumbnail, SEO and delivery**

| Skill | What it does |
|---|---|
| `/thumb-prompt` | thumbnail text to paste into any image generator, plus a reference frame |
| `/thumb-canva` | editable thumbnail in Canva, only if it is on |
| `/seo-package` | title, description, chapters, tags, social captions |
| `/seo-keywords` | keywords and the videos already using them |
| `/deliver` | gathers the finished files in a dated folder, then deletes the intermediate ones |

**Channel and social**

| Skill | What it does |
|---|---|
| `/channel-audit` | state of a channel and what to fix first |
| `/channel-strategy` | positioning, content pillars, growth plan |
| `/channel-calendar` | publishing calendar for the coming weeks |
| `/channel-competitor` | compares competitors and finds gaps |
| `/channel-monetize` | income sources suited to size and niche |
| `/channel-repurpose` | turns a finished video into other content |
| `/channel-retention` | where viewers leave a published video, on which sentence and scene, and what to try next; needs Google access |
| `/channel-analytics` | your private YouTube statistics; needs Google access |
| `/channel-upload` | uploads to YouTube, only after you confirm; needs Google access |
| `/channel-replies` | drafts replies to comments and sends them one by one after you confirm; needs Google access |
| `/social-captions` | captions for TikTok, Reels, Shorts, LinkedIn |
| `/social-linkedin` | a full LinkedIn post |
| `/social-tiktok-trends`, `/social-tiktok-analytics` | TikTok data; off until you save an Apify key, which may cost money |

## The agents

`/full-generation` starts them; `/stickman-video`, `/cutout-video` and `/cartoon-3d` use only `stickman-builder`. You never call them yourself.

| Agent | Job | Model without `--model` |
|---|---|---|
| `script-writer` | one script from one angle | Opus |
| `giudice-script` | scores anonymous scripts | Opus |
| `video-builder` | a complete video in one style, or one part of a long video | Opus |
| `stickman-builder` | a complete stickman, cutout or cartoon 3D video | Opus |
| `giudice-video` | scores the videos, without having made them | Opus |
| `thumb-maker`, `seo-writer` | thumbnail text; SEO text | Sonnet |

## Combining the steps

- **Change one scene**: ask to change it, naming the folder. `/video-segments` renders only that segment, then `/edit-join` rebuilds the video.
- **Finish an episode of `/stickman-short`**: its folder is like any other, so `/video-judge`, `/thumb-prompt`, `/seo-package`, `/edit-handoff` and `/deliver` work on it.
- **Finish by hand**: `/edit-handoff` gives you segments, voice, music and effects as separate files.
- **Use your own script**: put it in a folder as `script.txt`, then `/audio-voice` and `/video-segments`.
- **Use your own music**: name the file in the `musica` field of `style.json`.

There is no command that mixes two engines in one video, for example a cartoon scene inside a 3D explanation.

## Where things are

In the plugin:

| Folder | Content |
|---|---|
| `skills/` | one folder per skill, with its instructions in `SKILL.md` |
| `agents/` | the agents' instructions |
| `scripts/` | the programs that do the measurable work; `scripts/vs` starts them |
| `modelli/` | bases for the scenes, setup document |
| `vendor/` | unmodified copies of other projects; sources and versions in `vendor/sources.txt` |
| `docs/` | this guide and the Google one |
| `tests/` | automatic tests |

On your computer:

| Place | Content |
|---|---|
| `lavori/DATE-TOPIC/`, in the folder where you started Claude Code | work in progress: `script.txt`, `voce/`, `video-2d/`, `video-3d/`, `state.json` (phases), `log.md` (decisions) |
| `~/Movies/video-studio/consegne/DATE/` on a Mac, `~/Videos/...` on Linux | finished videos |
| `~/.claude/plugins/data/video-studio-.../` | `profile.md` with your preferences, libraries, generated music |

Inside a video folder: `segments.json` holds segments and sound effects, `style.json` format, engine, language and music, `scene/` the drawings, `provini/` the sheets of frames, `segmenti/` the rendered pieces.

### Disk space

Libraries are installed once and reused. Each video keeps its own work folder: about 120 MB for 30 seconds and 530 MB for 3 minutes after delivery.

When `/deliver` has copied the finished files and checked them, it deletes the intermediate ones, between half and two thirds of the space:

| Deleted | Kept |
|---|---|
| separate soundtrack pieces (`unione/`) | voice and word timing, also used by `/channel-retention` |
| parts of a long video already joined (`parte-N/`) | scenes, rendered segments, finished video |
| voices recorded only to measure the scripts | scripts, sources, judges' scores |

You can still correct a scene or use `/edit-handoff` afterwards: `/edit-join` rebuilds the soundtrack in a couple of minutes. The plugin never deletes delivered videos. If you no longer need a work folder in `lavori/`, you can delete it yourself; you will not be able to correct that video any more.

## Where it comes from

| Part | Project |
|---|---|
| Scenes and styles | [explainer-video](https://github.com/doorlessai/explainer-video) |
| Stick figures | [claude-stickman-shorts](https://github.com/SyedBahjat/claude-stickman-shorts), [stickman-video-director](https://github.com/doorlessai/stickman-video-director) |
| Cutout and cartoon 3D | [roblox-reels-skill](https://github.com/playlikemen/roblox-reels-skill): `growkaz-cutout-tales` by Grow With Kaz, `cartoon-3d-short` by Mr omi and Fahni |
| Channel, short scripts, SEO | [claude-youtube](https://github.com/AgriciDaniel/claude-youtube) |
| Hooks and music | [video-agent-skills](https://github.com/Melvynx/video-agent-skills) |
| Long scripts and refining | [writers-room](https://github.com/tejalogs/writers-room) |
| Video measurements and sound | [vargHQ/skills](https://github.com/vargHQ/skills) |
| Search, upload, social | [claude-skills](https://github.com/tylerprogramming/claude-skills) |
| Operations on files | [claude-ffmpeg-skill](https://github.com/ychoi-kr/claude-ffmpeg-skill) |
| Council | [llm-council-skill](https://github.com/tenfoldmarc/llm-council-skill) |
| Scene code | [ponytail](https://github.com/DietrichGebert/ponytail) |

## Limits to know

- Nothing is published or sent without your explicit yes.
- One narrator per video: characters do not have their own voices.
- Claude cannot hear the audio: listen to every video before publishing it.
- File names, script messages and the skills' instructions are in Italian.
- What has not been tested is listed in the [README](../README.md#what-has-not-been-tested).

---

# video-studio: come funziona

[English](#video-studio-how-it-works) · **Italiano**

Com'è organizzato il plugin, cosa fa ogni skill e quali opzioni accetta. Per installarlo leggi il [README](../README.it.md). Per collegare i servizi Google leggi [google.md](google.md#collegare-i-servizi-google).

## Cosa fa

Gli dai un argomento e ti restituisce un video animato finito, con voce, sottotitoli, musica, testo per la copertina e testi SEO. Tutto è disegnato in codice e renderizzato sul tuo computer. Da solo non pubblica mai nulla.

Si usa in due modi:

- **Un comando**: `/full-generation` fa tutto il processo.
- **Un passo alla volta**: ogni passo è anche un comando a sé, e lavora sulla cartella lasciata da quello prima.

## Il processo

```mermaid
flowchart LR
  A[Argomento] --> B[Script<br>e giudice]
  B --> C[Voce e tempi<br>delle parole]
  C --> D[Segmenti<br>da 10-20 s]
  D --> E[Scene:<br>prova, render]
  E --> F[Unione: voce,<br>musica, effetti]
  F --> G[Giudice video]
  G --> H[Copertina<br>e SEO]
  H --> I[Consegna]
```

| Fase | Cosa succede | Comandi per il singolo passo |
|---|---|---|
| Argomento | preso dal comando, dal foglio idee o da una ricerca | `/ideas-find` |
| Script | 3 script da angoli diversi, con le fonti; i giudici ne scelgono uno, che viene rifinito | `/script-short`, `/script-long`, `/script-judge`, `/script-refine` |
| Voce | un file audio e il tempo esatto di ogni parola | `/audio-voice` |
| Video | l'audio si taglia nelle pause; ogni segmento viene disegnato, controllato su un foglio di fotogrammi e poi renderizzato. Due versioni in stili diversi | `/video-segments`, `/edit-join` |
| Giudizio | misure automatiche e un giudice che non ha fatto il video | `/video-judge` |
| Copertina e SEO | testo per un generatore di immagini, titolo, descrizione, tag, didascalie | `/thumb-prompt`, `/seo-package` |
| Consegna | tutto in una cartella con la data, e su Google Drive se è collegato | `/deliver` |

Se si interrompe, `/full-generation --resume` riparte dall'ultima fase completata.

### Video lunghi

Con `--long-video` script e voce restano in un pezzo solo. Un agente disegna una scena campione e i disegni comuni a tutto il video; senza `--auto` la approvi prima della parte costosa. Poi tre agenti disegnano una parte ciascuno e il plugin unisce tutto con una sola colonna sonora.

## Chi disegna le scene

| Motore | Aspetto | Come si sceglie |
|---|---|---|
| explainer-video (predefinito) | oltre 100 stili 2D e 3D | niente da aggiungere |
| `whiteboard` | omini disegnati a mano, un tratto alla volta | `--style stickman`, oppure `/stickman-video --style whiteboard` |
| `cartoon` | omini piatti a colori che camminano e tengono oggetti | `--style stickman-cartoon`, oppure `/stickman-video --style cartoon` |
| `cutout` | personaggi piatti ritagliati, etichette, timbri, fumetti | `/cutout-video` |
| `cartoon-3d` | personaggi di carta in un modellino 3D | `/cartoon-3d` |

Cambia solo il disegno: script, voce, musica, effetti, giudice e consegna sono gli stessi per tutti. Ogni cartella usa un solo motore. `cutout` e `cartoon-3d` non fanno parte di `/full-generation`: i loro comandi si fermano al video finito, e giudice, copertina, SEO e consegna si aggiungono con i comandi separati.

## Opzioni

| Opzione | Comandi | Significato |
|---|---|---|
| `--format 9:16\|16:9\|both` | `/full-generation`, e senza `both`: `/stickman-video`, `/cutout-video`, `/cartoon-3d` | verticale, orizzontale o entrambi |
| `--duration N` | `/full-generation`, `/stickman-video`, `/cutout-video`, `/cartoon-3d` | durata in secondi |
| `--long-video` | `/full-generation` | video orizzontale di circa 9 minuti, o della `--duration` indicata (almeno 180): un solo stile, scene divise tra tre agenti |
| `--lang it\|en\|es\|fr\|de\|pt` | `/full-generation`, `/setup`, `/script-short`, `/script-long`, `/audio-voice`, `/video-explainer`, `/stickman-video`, `/stickman-short`, `/cutout-video`, `/cartoon-3d` | lingua del video, inglese se manca; con `/setup` diventa quella predefinita |
| `--style` | `/full-generation`: `stickman`, `stickman-cartoon`. `/stickman-video`: `whiteboard`, `cartoon`, `B1`-`B10`, `A1`-`A10` | chi disegna le scene |
| `--model opus\|sonnet` | `/full-generation`, `/cutout-video`, `/cartoon-3d` | un solo modello per tutti gli agenti; senza, vedi [gli agenti](#gli-agenti) |
| `--auto` | `/full-generation` | nessuna domanda; le scelte finiscono in `log.md` |
| `--economy` | `/full-generation` | 2 script, 1 giudice, 1 video: costa meno |
| `--resume` | `/full-generation` | riprende un lavoro interrotto |
| `--canva on\|off` | `/full-generation` (solo questo video), `/setup` (sempre) | uso di Canva |
| `--edits on\|off` | `/setup` | accende o spegne `/edit-edits` |
| `--google` | `/setup` | prova i servizi Google e ti guida su ciò che manca |
| `--template`, `--refresh`, `--check` | `/setup` | crea il documento Google da compilare; lo rilegge; controlla senza modificare nulla |
| `--part N`, `--choice A\|B` | `/stickman-short` | puntata successiva, e la scelta votata dal pubblico |
| `--days N`, `--video ID`, `--shorts` | `/channel-analytics` | periodo, un solo video, solo gli Shorts |
| `--privacy`, `--publish-at` | `/channel-upload` | `private` (predefinito), `unlisted` o `public`; data programmata |

## Le skill

In tutto 43: 42 comandi e una skill interna.

**Tutto insieme e configurazione**

| Skill | Cosa fa |
|---|---|
| `/full-generation` | tutto il processo, con più agenti in parallelo |
| `/setup` | installa le librerie, chiede nicchia, pubblico, voce e preferenze |

**Idee e script**

| Skill | Cosa fa |
|---|---|
| `/ideas-find` | trova argomenti, con dati reali di YouTube |
| `/ideas-save` | salva un'idea nel tuo foglio Google o ne aggiorna lo stato |
| `/ideas-council` | cinque consiglieri e un verdetto su una decisione difficile |
| `/script-short` | script per un video verticale, con ricerca e fonti |
| `/script-long` | script per un video orizzontale di più minuti |
| `/script-hooks` | scrive e valuta i primi secondi |
| `/script-judge` | confronta da 2 a 5 script con giudici indipendenti |
| `/script-refine` | migliora lo script scelto senza cambiarne i fatti |

**Voce, video e montaggio**

| Skill | Cosa fa |
|---|---|
| `/audio-voice` | voce, tempi delle parole e sottotitoli da un testo |
| `/video-explainer` | una clip fino a circa 20 secondi, in un pezzo solo |
| `/video-segments` | un video più lungo, fatto di più segmenti |
| `/stickman-video` | spiegazione con gli omini |
| `/stickman-short` | storie "decidi tu" a puntate, con una scelta A/B alla fine |
| `/cutout-video` | racconto con personaggi piatti ritagliati, etichette, timbri e fumetti |
| `/cartoon-3d` | storia vera con personaggi di carta in un modellino 3D |
| `/canva-visuals` | immagini fatte con Canva, solo se è acceso |
| `video-scene-code` | interna: regole per il codice delle scene ([ponytail](https://github.com/DietrichGebert/ponytail), livello `lite`) |
| `/edit-join` | unisce i segmenti con voce, musica ed effetti, poi controlla il risultato |
| `/edit-ffmpeg` | taglia, converte, comprime, estrae audio, su qualsiasi file |
| `/edit-handoff` | pezzi separati da rifinire a mano in Edits, CapCut e altri |
| `/edit-edits` | ritocchi dentro Edits per Mac; spenta di norma |
| `/video-judge` | controlla un video finito o ne confronta due |

**Copertina, SEO e consegna**

| Skill | Cosa fa |
|---|---|
| `/thumb-prompt` | testo della copertina da incollare in qualsiasi generatore di immagini, più un fotogramma di riferimento |
| `/thumb-canva` | copertina modificabile in Canva, solo se è acceso |
| `/seo-package` | titolo, descrizione, capitoli, tag, didascalie social |
| `/seo-keywords` | parole chiave e i video che già le usano |
| `/deliver` | raccoglie i file finiti in una cartella con la data, poi elimina quelli intermedi |

**Canale e social**

| Skill | Cosa fa |
|---|---|
| `/channel-audit` | stato di un canale e cosa sistemare per primo |
| `/channel-strategy` | posizionamento, temi principali, piano di crescita |
| `/channel-calendar` | calendario di pubblicazione delle prossime settimane |
| `/channel-competitor` | confronta i concorrenti e trova spazi liberi |
| `/channel-monetize` | fonti di guadagno adatte a dimensione e nicchia |
| `/channel-repurpose` | ricava altri contenuti da un video finito |
| `/channel-retention` | dove il pubblico abbandona un video pubblicato, su quale frase e scena, e cosa provare; serve l'accesso Google |
| `/channel-analytics` | le tue statistiche YouTube private; serve l'accesso Google |
| `/channel-upload` | carica su YouTube, solo dopo la tua conferma; serve l'accesso Google |
| `/channel-replies` | prepara risposte ai commenti e le invia una per una dopo la tua conferma; serve l'accesso Google |
| `/social-captions` | didascalie per TikTok, Reel, Shorts, LinkedIn |
| `/social-linkedin` | un post LinkedIn completo |
| `/social-tiktok-trends`, `/social-tiktok-analytics` | dati di TikTok; spente finché non salvi una chiave Apify, che può costare |

## Gli agenti

Li avvia `/full-generation`; `/stickman-video`, `/cutout-video` e `/cartoon-3d` usano solo `stickman-builder`. Tu non li chiami mai.

| Agente | Compito | Modello senza `--model` |
|---|---|---|
| `script-writer` | uno script da un angolo | Opus |
| `giudice-script` | dà i voti a script anonimi | Opus |
| `video-builder` | un video completo in uno stile, o una parte di un video lungo | Opus |
| `stickman-builder` | un video stickman, cutout o cartoon 3D completo | Opus |
| `giudice-video` | dà i voti ai video, senza averli fatti | Opus |
| `thumb-maker`, `seo-writer` | testo della copertina; testi SEO | Sonnet |

## Combinare i passi

- **Cambiare una scena**: chiedi la modifica indicando la cartella. `/video-segments` rifà solo quel segmento, poi `/edit-join` ricompone il video.
- **Completare una puntata di `/stickman-short`**: la sua cartella è come le altre, quindi `/video-judge`, `/thumb-prompt`, `/seo-package`, `/edit-handoff` e `/deliver` ci lavorano sopra.
- **Rifinire a mano**: `/edit-handoff` ti dà segmenti, voce, musica ed effetti in file separati.
- **Usare un tuo script**: mettilo in una cartella come `script.txt`, poi `/audio-voice` e `/video-segments`.
- **Usare una tua musica**: indica il file nel campo `musica` di `style.json`.

Non c'è un comando che mescoli due motori nello stesso video, ad esempio una scena cartoon dentro una spiegazione in 3D.

## Dove si trovano le cose

Nel plugin:

| Cartella | Contenuto |
|---|---|
| `skills/` | una cartella per skill, con le istruzioni in `SKILL.md` |
| `agents/` | le istruzioni degli agenti |
| `scripts/` | i programmi che fanno il lavoro misurabile; li avvia `scripts/vs` |
| `modelli/` | basi per le scene, documento di configurazione |
| `vendor/` | copie non modificate di altri progetti; origine e versione in `vendor/sources.txt` |
| `docs/` | questa guida e quella per Google |
| `tests/` | test automatici |

Sul tuo computer:

| Posto | Contenuto |
|---|---|
| `lavori/DATA-ARGOMENTO/`, nella cartella da cui hai avviato Claude Code | lavori in corso: `script.txt`, `voce/`, `video-2d/`, `video-3d/`, `state.json` (fasi), `log.md` (scelte) |
| `~/Movies/video-studio/consegne/DATA/` su Mac, `~/Videos/...` su Linux | video finiti |
| `~/.claude/plugins/data/video-studio-.../` | `profile.md` con le tue preferenze, librerie, musica generata |

Dentro la cartella di un video: `segments.json` contiene segmenti ed effetti sonori, `style.json` formato, motore, lingua e musica, `scene/` i disegni, `provini/` i fogli di fotogrammi, `segmenti/` i pezzi renderizzati.

### Spazio su disco

Le librerie si installano una volta e si riusano. Ogni video ha la sua cartella di lavoro: dopo la consegna circa 120 MB per 30 secondi e 530 MB per 3 minuti.

Quando `/deliver` ha copiato i file finiti e li ha controllati, elimina quelli intermedi, tra metà e due terzi dello spazio:

| Eliminati | Conservati |
|---|---|
| pezzi separati della colonna sonora (`unione/`) | voce e tempi delle parole, usati anche da `/channel-retention` |
| parti di un video lungo già riunite (`parte-N/`) | scene, segmenti renderizzati, video finito |
| voci registrate solo per misurare gli script | script, fonti, voti dei giudici |

Dopo puoi ancora correggere una scena o usare `/edit-handoff`: `/edit-join` ricrea la colonna sonora in un paio di minuti. Il plugin non cancella mai i video consegnati. Se una cartella in `lavori/` non ti serve più puoi eliminarla tu, ma quel video non si potrà più correggere.

## Da dove viene

| Parte | Progetto |
|---|---|
| Scene e stili | [explainer-video](https://github.com/doorlessai/explainer-video) |
| Omini | [claude-stickman-shorts](https://github.com/SyedBahjat/claude-stickman-shorts), [stickman-video-director](https://github.com/doorlessai/stickman-video-director) |
| Cutout e cartoon 3D | [roblox-reels-skill](https://github.com/playlikemen/roblox-reels-skill): `growkaz-cutout-tales` di Grow With Kaz, `cartoon-3d-short` di Mr omi e Fahni |
| Canale, script brevi, SEO | [claude-youtube](https://github.com/AgriciDaniel/claude-youtube) |
| Ganci iniziali e musica | [video-agent-skills](https://github.com/Melvynx/video-agent-skills) |
| Script lunghi e rifinitura | [writers-room](https://github.com/tejalogs/writers-room) |
| Misure sui video e suono | [vargHQ/skills](https://github.com/vargHQ/skills) |
| Ricerca, caricamento, social | [claude-skills](https://github.com/tylerprogramming/claude-skills) |
| Operazioni sui file | [claude-ffmpeg-skill](https://github.com/ychoi-kr/claude-ffmpeg-skill) |
| Consiglio | [llm-council-skill](https://github.com/tenfoldmarc/llm-council-skill) |
| Codice delle scene | [ponytail](https://github.com/DietrichGebert/ponytail) |

## Limiti da conoscere

- Nulla viene pubblicato o inviato senza un tuo sì esplicito.
- Un solo narratore per video: i personaggi non hanno una voce propria.
- Claude non può sentire l'audio: ascolta ogni video prima di pubblicarlo.
- Nomi dei file, messaggi degli script e istruzioni delle skill sono in italiano.
- Ciò che non è stato provato è elencato nel [README](../README.it.md#cosa-non-è-stato-provato).
