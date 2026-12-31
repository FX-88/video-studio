# Idee per il futuro

Appunti, non promesse: niente di ciò che è scritto qui esiste già nel plugin. Dati verificati dal 28 al 31 dicembre 2026, da ricontrollare prima di iniziare.

| Idea | A cosa serve | Impegno |
|---|---|---|
| [Materiali personali: modelli 3D, foto e video](#materiali-personali) | usare file propri nei video, in tutti gli stili | piccolo per iniziare, poi grande |
| [Suoni reali con earshot](#suoni-reali) | passi, folla, porte, pioggia | medio |
| [Pubblicare con Postiz](#pubblicare-con-postiz) | programmare i video su TikTok, Instagram e altri social | piccolo: solo una sezione nella guida |
| [Modelli creati apposta per ogni video](#modelli-su-misura) | oggetti molto più dettagliati, fatti da agenti dedicati | grande, consuma molto |
| [Cambi di visuale veloci negli altri stili](#cambi-di-visuale) | più effetto visivo, chi guarda resta di più | piccolo |
| [Scelta della qualità con `--quality`](#scelta-della-qualità) | una sola scelta tra spendere poco e puntare al migliore | piccolo |
| [Voci ElevenLabs](#voci-elevenlabs) | voce più naturale, per chi ha un abbonamento | medio |
| [Audio gratuito migliore](#audio-gratuito-migliore) | musica, effetti e voce più curati, senza pagare nulla | medio |
| [Identità del canale](#identità-del-canale) | personaggio, watermark ed elementi che fanno riconoscere il canale | medio |
| [Editor per rifinire: OpenChatCut o OpenFilm](#editor-per-rifinire) | ritoccare a mano un video finito, con l'aiuto di Claude. **Da scegliere il migliore tra i due** | piccolo: provarli |
| [Video di testi e grafiche con HyperFrames](#hyperframes) | un nuovo stile per grafiche, scritte e grafici | da provare, poi medio |

## Materiali personali

Un solo comando, `/assets-add` con un file o una cartella, per usare nei video modelli 3D, foto e clip propri. Vale per tutti gli stili.

**Com'è oggi:** il cartoon 3D sa aprire modelli glTF, ma solo quelli della nostra selezione, e le foto JPG che trova in `scene/images/` del lavoro. Gli altri stili non hanno un supporto pronto per le foto. Nessuno stile accetta video.

**Cosa fa il comando:**

1. Copia il file nella cartella dati del plugin, che resta dopo gli aggiornamenti. L'originale non si tocca.
2. Lo prepara: converte le foto dell'iPhone, toglie la posizione GPS, alleggerisce i video, controlla che i modelli 3D si aprano.
3. Lo guarda una volta e scrive una scheda: nome, cosa mostra, provenienza, licenza.
4. Mostra un'anteprima.

Un materiale può valere per tutti i video o per uno solo. Servono anche un elenco e un modo per toglierlo.

**Regole:**

- **Modelli 3D:** Claude li usa da solo quando servono alla scena.
- **Foto e video personali:** solo se l'utente li nomina per quel video.
- **Privacy:** i file restano sul computer, ma per descriverli Claude li vede, quindi passano da Anthropic. Il comando lo dice prima.
- **Diritti:** li dichiara chi aggiunge il file.

**In che ordine:**

| Passo | Cosa | Impegno |
|---|---|---|
| 1 | comando, modelli 3D e foto nel cartoon 3D | piccolo |
| 2 | foto in tutti gli altri stili, adattate a ognuno (nel cutout, un ritaglio di carta) | medio |
| 3 | clip brevi e senza audio, trasformate in fotogrammi per usare la stessa strada delle foto | grande |

I passi 2 e 3 solo se il primo viene usato davvero.

**Limiti:**

- Solo GLB e glTF: gli altri formati 3D vanno prima convertiti, ad esempio con Blender.
- I personaggi 3D esterni sarebbero statue, senza le camminate e le espressioni dei nostri.
- Un modello molto realistico può stonare accanto ai personaggi di carta.

**Dove trovare modelli:** ad esempio [Kenney](https://kenney.nl/assets). Il pacchetto mobili ha 140 modelli, con licenza CC0. Il sito non permette di scaricare in automatico: li scarica l'utente. Sono semplici e squadrati, quindi meglio per ciò che manca, come veicoli e cibo.

**Da provare:** resa e tempi di creazione con foto e clip. Per ora è stato solo letto il codice.

## Suoni reali

Oggi gli effetti sono 16, tutti "grafici": fruscii, colpi, pop. Mancano i suoni del mondo reale.

| Progetto | Cos'è | Parere |
|---|---|---|
| [earshot](https://github.com/Leonxlnx/earshot) | crea suoni in codice da una richiesta a parole: 922, molti ricavati da registrazioni di pubblico dominio. Licenza MIT, circa 350 MB, funziona senza internet | **la prima scelta** |
| real-sound, nella stessa repo | istruzioni per usare suoni registrati | solo come guida: per il montaggio audio il plugin ha già i suoi strumenti |
| [Openverse](https://openverse.org) | ricerca di suoni e immagini liberi, anche CC0 | solo se a earshot manca qualcosa: Claude non può ascoltare ciò che sceglie, i file vanno tagliati e le richieste sono limitate |

- **Come:** un'opzione spenta di norma, come `/setup --hd-sounds on`. Pochi suoni per scena, bassi sotto la voce.
- **Prova economica:** aggiungere i suoni a un video già fatto, senza generarne uno nuovo.
- **Da valutare dopo:** earshot sa anche "ascoltare" un file e descriverlo. Servono altri 2,2 GB, e la precisione l'ha misurata l'autore.

## Pubblicare con Postiz

[Postiz](https://github.com/gitroomhq/postiz-app) programma i post su molti social. Chi vuole può installarlo sul proprio server. L'idea è solo citarlo nella guida, come strumento esterno e facoltativo: non l'abbiamo provato.

- **A cosa serve:** TikTok, Instagram e gli altri social. Per YouTube basta `/channel-upload`, che sa anche programmare l'uscita.
- **Installazione:** gratuito, licenza AGPL-3.0. Servono Docker e [almeno 2 GB di RAM e 20 GB di disco](https://docs.postiz.com/self-host/installation/system-requirements), sempre acceso.
- **Chiavi:** un'app da sviluppatore per ogni social, creata dall'utente.
- **TikTok è il più difficile:** servono [un sito pubblico in https e un'app approvata](https://docs.postiz.com/self-host/providers/tiktok). Senza la verifica di TikTok i post restano privati, e le [regole](https://developers.tiktok.com/docs/en/content-sharing-guidelines) escludono le app a uso solo personale.
- **Sicurezza:** nel 2026 sono usciti [diversi avvisi critici](https://github.com/gitroomhq/postiz-app/security/advisories). Va aggiornato spesso e, se possibile, non esposto a internet.
- **Con Claude:** esiste già un loro [plugin per Claude Code](https://github.com/gitroomhq/postiz-agent). Non serve un comando nostro.

**Da rispettare se si fa:** solo link ufficiali, nessuna istruzione copiata, nessuna chiave salvata dal plugin, mai collegato a `/full-generation`. Il plugin continua a non pubblicare nulla senza un sì.

**Avviso da mettere nella guida:**

> **Pubblicare con strumenti esterni (facoltativo).** Postiz è un progetto indipendente: non fa parte di video-studio, non è collegato a noi e non lo abbiamo provato. Installazione, chiavi, sicurezza, costi, regole dei social e contenuti pubblicati sono responsabilità tua. Guarda e ascolta ogni video prima di programmarlo.

## Modelli su misura

Un comando che, a script pronto, crea sul momento più agenti: ognuno costruisce **un solo oggetto** di quel video, nel modo più dettagliato e preciso possibile. Ogni video è diverso, quindi gli agenti si creano ogni volta.

**Le istruzioni da scrivere** per chi costruisce un modello, lette al momento di creare il video: come si ricava l'oggetto dallo script, forme e materiali, stile di carta, proporzioni rispetto ai personaggi, quanti fotogrammi di controllo guardare e quando fermarsi.

**Come:**

1. Dallo script si ricava l'elenco degli oggetti che si vedranno.
2. Un agente per oggetto: lo costruisce in codice, ne guarda l'immagine e lo corregge. Non fa altro.
3. La sessione principale mette i modelli nelle scene e controlla che stiano bene insieme: stesso stile, stesse proporzioni, stessa luce.

**Regole:**

- **Spento di norma.** Si accende solo se lo chiede l'utente.
- La libreria del plugin non si modifica: i modelli nuovi restano nel lavoro.
- Prima di partire si dice quanti agenti serviranno e si chiede conferma.

**Avviso da mostrare a chi lo accende:**

> **Consuma molto.** Questa opzione crea un agente per ogni oggetto del video e usa molti più token di un video normale. Tienila spenta se hai limiti di consumo.

**Da decidere:** conservare i modelli riusciti per riusarli nei video dopo, e spendere meno.

**Da provare:** quanto migliora davvero un oggetto, quanto consuma, quanto rallentano i modelli pesanti la creazione del video. Le immagini di prova vanno create una alla volta, come i segmenti.

## Cambi di visuale

Il cartoon 3D ha già un'inquadratura nuova ogni 1-2 secondi. Stickman, cutout e le scene di `/video-segments` chiedono ancora una ogni 3-5 secondi.

**Da fare:** abbassare il ritmo anche lì, con il controllo automatico dove manca.

**Da provare:** che il ritmo resti leggibile con scritte e disegni che compaiono un po' alla volta.

## Scelta della qualità

Un'opzione di `/full-generation` per scegliere quanto spendere:

| Valore | Cosa fa |
|---|---|
| `--quality economy` | come `--economy` di oggi: meno script, un giudice, un solo video completo |
| `--quality high` | genera entrambi i video e sceglie il migliore |

**Oggi:** senza `--style` e senza `--economy` il comando fa già ciò che farebbe `high`. La differenza vera sarebbe con `--style`, che oggi crea sempre un video solo.

**Da decidere:**

- Con `--style`, `high` crea due versioni nello stesso stile e tiene la migliore? Consuma circa il doppio nella parte dei video.
- Quale valore vale se l'opzione manca.
- `--economy` resta valido, per non rompere le attività già programmate.

**Perché non `--effort`:** in Claude Code "effort" indica già quanto ragiona il modello, e si sceglie dalla chat.

## Voci ElevenLabs

Un'opzione per far leggere lo script a una voce di [ElevenLabs](https://elevenlabs.io), al posto di quella gratuita.

**Com'è oggi:** la voce si crea con `edge-tts`, gratis, con i tempi di ogni parola per i sottotitoli.

- **Spenta di norma.** Senza chiave tutto resta com'è.
- **Chiave:** dell'utente, salvata solo sul suo computer. Mai nel repo, nei log o in chat.
- **Costi e diritti** ([prezzi](https://elevenlabs.io/pricing), controllati il 30 dicembre 2026): il piano gratuito dà 10.000 crediti al mese ma **non permette l'uso commerciale** e chiede di citare ElevenLabs. Per un canale che guadagna serve un piano a pagamento, da circa 6 dollari al mese.
- **Da dire prima di usarla:** il testo dello script viene inviato a ElevenLabs.

**Da provare:** che i tempi delle parole restino precisi per i sottotitoli, e quanti crediti consuma un video.

## Audio gratuito migliore

Migliorare voce, musica ed effetti usando ciò che il plugin ha già, senza servizi a pagamento.

**Com'è oggi:** 18 brani e 16 effetti creati in codice (`vendor/music-engine`, `scripts/effetti.mjs`), mixati con `vendor/video-sound`.

**Da studiare:**

- Anche `vendor/explainer-video` ha un suo generatore di suoni e un montaggio audio (`core/audio`): vedere se suonano meglio dei nostri.
- Scegliere brano ed effetti in base a ciò che succede in ogni scena, non solo all'argomento.
- Regolare il volume di musica ed effetti sotto la voce.
- Voce: pause, ritmo ed enfasi scritti nella regia.

**Da tenere presente:** Claude non sente l'audio. Il giudizio sulla resa resta all'utente, con provini brevi prima e dopo. I suoni registrati dal mondo reale sono un'idea a parte: [Suoni reali](#suoni-reali).

## Identità del canale

Elementi propri del canale, aggiunti una volta e ripresi in ogni video, perché chi guarda lo riconosca: un **personaggio del canale**, un **watermark**, colori, un oggetto ricorrente, una sigla breve.

- **Come:** un comando per impostarli (ad esempio in `/setup`), con un'anteprima. Ognuno si può spegnere per un singolo video.
- **Watermark:** piccolo, semitrasparente, in un angolo che non copra sottotitoli e pulsanti delle app.
- **Personaggio:** descritto una volta e salvato, così resta uguale da un video all'altro e tra gli stili.
- **Da dove vengono:** disegnati dal plugin su indicazione dell'utente, oppure file suoi, con la strada di [Materiali personali](#materiali-personali).
- **Diritti:** solo elementi dell'utente. Niente personaggi o marchi di altri.

**In che ordine:** prima il watermark (piccolo, vale per tutti gli stili), poi il personaggio nel cartoon 3D, poi gli altri stili.

## Editor per rifinire

**Da decidere: quale dei due è il migliore.** Se ne tiene uno solo, come strumento esterno e facoltativo per il passaggio dopo `/edit-handoff`, che oggi prepara i file per CapCut o Edits.

| | [OpenChatCut](https://github.com/0xsline/OpenChatCut) | [OpenFilm](https://github.com/openfilm/openfilm) |
|---|---|---|
| Cos'è | programma di montaggio con linea del tempo e assistente AI, basato su Remotion | crea video da pagine web, con un piccolo editor |
| Montaggio | tagli, transizioni, sottotitoli automatici | tagli, ordine, velocità, volume, sottotitoli; transizioni solo dalla comunità |
| Con Claude Code | MCP e skill, con il programma aperto | skill, plugin o MCP |
| Licenza | AGPL-3.0, con una versione Pro a pagamento | MIT |
| Da sapere | l'app per Mac non è firmata né verificata da Apple; le funzioni AI interne richiedono chiavi | si sovrappone a ciò che il plugin fa già |

Primo parere, solo dalle loro pagine: per rifinire sembra più adatto OpenChatCut.

**Come scegliere:** la stessa cartella di `/edit-handoff` in entrambi, poi si confronta:

- se importano bene segmenti, voce, musica e sottotitoli (le pagine non dicono se leggono i file SRT);
- quanto è facile ritoccare a mano, e far fare a Claude un taglio o una modifica;
- qualità del file esportato, installazione e token consumati.

**Regole:** nessun codice copiato nel plugin (l'AGPL di OpenChatCut non va d'accordo con la nostra licenza MIT), nessuna chiave salvata, niente pubblicazione automatica.

## HyperFrames

[HyperFrames](https://github.com/heygen-com/hyperframes) trasforma pagine web animate (HTML, CSS, GSAP, Three.js) in video. L'idea è un nuovo `--style` per i video fatti di testi, grafiche e grafici.

- **Non serve a migliorare il cartoon 3D:** la resa dipende da modelli, luci e inquadrature, non dal motore.
- **Cosa serve:** Node 22.19 o più recente e FFmpeg.
- **Licenza e costi:** Apache 2.0, gratis in locale. I servizi online sono a pagamento.
- **Remotion:** si eviterebbe la sua licenza solo sostituendolo del tutto, non aggiungendo uno stile.

**Prima di collegarlo:** provarlo da solo con un video breve, guardare la resa e contare i token consumati. Se non è chiaramente meglio degli stili di oggi per le grafiche, si lascia stare.

