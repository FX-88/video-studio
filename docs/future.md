# Idee per il futuro

Appunti, non promesse: niente di ciò che è scritto qui esiste già nel plugin. Dati verificati il 28 e 29 dicembre 2026, da ricontrollare prima di iniziare.

| Idea | A cosa serve | Impegno |
|---|---|---|
| [Modelli 3D dell'utente, ad esempio Kenney](#modelli-3d-dellutente) | più oggetti nel cartoon 3D | piccolo |
| [Suoni reali con earshot](#suoni-reali) | passi, folla, porte, pioggia | medio |
| [Pubblicare con Postiz](#pubblicare-con-postiz) | programmare i video su TikTok, Instagram e altri social | piccolo: solo una sezione nella guida |

## Modelli 3D dell'utente

L'utente scarica da sé dei modelli e li mette in una cartella, ad esempio `hd-assets/custom/`; Claude sceglie quelli utili alla scena dal nome del file.

- **Fonte tipica:** [Kenney](https://kenney.nl/assets). Il pacchetto mobili ha 140 modelli, con licenza CC0. Il sito non permette di scaricare in automatico: per questo `--hd-assets` usa Poly Haven.
- **Cosa manca:** leggere la cartella e dirlo a Claude. Il plugin sa già aprire modelli in formato glTF.
- **Vantaggio:** vale per qualsiasi sito, non solo Kenney. La licenza la controlla l'utente.
- **Attenzione:** i modelli Kenney sono semplici e squadrati. Accanto agli oggetti del plugin possono sembrare meno curati: meglio per ciò che manca, come veicoli e cibo.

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
