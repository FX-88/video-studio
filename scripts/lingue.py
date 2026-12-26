"""Lingue dei video. Per aggiungerne una basta una voce in LINGUE (serve una lingua che separi le parole con spazi)."""

# Microsoft cambia le voci nel tempo: se una predefinita sparisce, "vs DATI voce --list --lang xx" mostra quelle attuali.
# nome, altri nomi accettati, voce predefinita di edge-tts, frase di prova, parole da non lasciare a fine riga nei sottotitoli
LINGUE = {
    "it": ("italiano", "italian", "it-IT-DiegoNeural", "Lo sapevi che su Venere un giorno dura più di un anno? Sembra impossibile, ma è tutto vero.",
           "il lo la i gli le un uno una di a da in con su per tra fra del dello della dei degli delle al allo alla ai agli alle dal dalla nel nella sul sulla e o che non più se ne"),
    "en": ("inglese", "english", "en-US-AndrewNeural", "Did you know that a day on Venus lasts longer than a year? It sounds impossible, but it's true.",
           "the a an of to in on at by for from with and or but that than as is are was were be not no my your his her its our their this these"),
    "es": ("spagnolo", "español espanol spanish", "es-ES-AlvaroNeural", "¿Sabías que en Venus un día dura más que un año? Parece imposible, pero es verdad.",
           "el la los las un una unos unas de del a al en con por para sin sobre y o que no más se su sus lo le es"),
    "fr": ("francese", "français francais french", "fr-FR-YvesNeural", "Saviez-vous que sur Vénus, un jour dure plus longtemps qu'une année ? Cela semble impossible, mais c'est vrai.",
           "le la les un une des de du à au aux en dans sur par pour avec sans et ou que qui ne pas plus se sa son ses ce cette est"),
    "de": ("tedesco", "deutsch german", "de-DE-ChristophNeural", "Wusstest du, dass ein Tag auf der Venus länger dauert als ein Jahr? Klingt unmöglich, ist aber wahr.",
           "der die das den dem des ein eine einen einem einer eines von zu zum zur in im an am auf mit für aus bei und oder dass als nicht ist sein ihr"),
    "pt": ("portoghese", "português portugues portuguese", "pt-BR-AntonioNeural", "Você sabia que em Vênus um dia dura mais do que um ano? Parece impossível, mas é verdade.",
           "o a os as um uma uns umas de do da dos das em no na nos nas por para com sem e ou que não mais se seu sua é ao à"),
}

PREDEFINITA = "en"  # senza --lang e senza una lingua nel profilo


def codice(testo: str) -> str:
    """'inglese', 'English', 'en' e 'en-US' diventano 'en'."""
    t = " ".join(str(testo).lower().split())
    for c, (nome, altri, *_) in LINGUE.items():
        if t == c or t.startswith(c + "-") or t == nome or t in altri.split():
            return c
    raise ValueError(f"lingua '{testo}' non disponibile. Scegli tra: {', '.join(f'{v[0]} ({k})' for k, v in LINGUE.items())}")


def scegli(richiesta: str | None, profilo: dict) -> tuple:
    """Lingua e voce di un video. La voce del profilo vale solo per la lingua del profilo."""
    base = codice(profilo.get("lingua") or PREDEFINITA)
    c = codice(richiesta) if richiesta else base
    return c, (profilo.get("voce") if c == base else None) or LINGUE[c][2]
