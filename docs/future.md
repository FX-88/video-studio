# Idee per il futuro

Appunti, non promesse: niente di ciò che è scritto qui esiste già nel plugin. Dati verificati il 28 dicembre 2026, da ricontrollare prima di iniziare.

| Idea | A cosa serve | Impegno |
|---|---|---|
| [Modelli 3D dell'utente, ad esempio Kenney](#modelli-3d-dellutente) | più oggetti nel cartoon 3D | piccolo |
| [Suoni reali con earshot](#suoni-reali) | passi, folla, porte, pioggia | medio |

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
