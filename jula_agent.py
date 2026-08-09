"""
Prototyp: Jula-kundassistent for handdator/demo.

Regelbaserad "simple reflex agent" (condition-action-regler) som svarar
pa fragor om Julas sortiment i Partille via nyckelordssokning - normalisering
av svenska tecken, stoppordsfiltrering och prefixmatchning for att hantera
bojningsformer (se jula_agent.py och projektrapporten for detaljer).

Forsoker forst skrapa jula.se pa riktigt (jula_scraper.py, Playwright). Om det
misslyckas faller den tillbaka pa mock_data.py sa att demot alltid gar
att kora och visa upp.

Kor: python jula_agent.py            (kor exempelfragor)
Kor: python jula_agent.py --chat     (interaktivt lage)
Kraver: inga externa paket for grundlaget (jula_scraper.py kraver
        separat "playwright" + "playwright-stealth" om skrapning ska testas)
"""

from mock_data import MOCK_PRODUKTER

try:
    import jula_scraper
    SKRAPNING_TILLGANGLIG = True
except ImportError:
    SKRAPNING_TILLGANGLIG = False


def sok_produkt(sokord: str) -> list[dict]:
    if SKRAPNING_TILLGANGLIG:
        try:
            traffar = jula_scraper.sok_produkter(sokord)
            if traffar:
                return traffar
        except Exception:
            pass

    sokord_lower = sokord.lower()
    traffar = [
        {"namn": p["namn"], "artikelnummer": p["artikelnummer"], "kategori": p["kategori"]}
        for p in MOCK_PRODUKTER
        if sokord_lower in p["namn"].lower() or sokord_lower in p["beskrivning"].lower()
    ]
    return traffar if traffar else [{"info": "Ingen produkt hittades pa mockat data."}]


def hamta_produktdetaljer(artikelnummer: str) -> dict:
    for p in MOCK_PRODUKTER:
        if p["artikelnummer"] == artikelnummer:
            return p
    return {"fel": f"Hittade ingen produkt med artikelnummer {artikelnummer}"}



def _normalisera(text: str) -> str:
    return text.lower().replace("å", "a").replace("ä", "a").replace("ö", "o")


_STOPPORD = {
    "och", "att", "det", "som", "den", "har", "for", "kan", "men", "var",
    "hur", "man", "han", "hon", "vad", "nar", "dar", "sig", "sin", "ett",
    "ska", "med", "till", "vid", "inte", "nagon", "manga", "eller", "sta",
    "star", "fragar", "anvands", "svarar", "jag", "kund", "passar", "har",
    "vilka", "finns", "lager", "oss", "era", "din", "dit", "dem", "dom",
    "vanlig", "villa", "villor", "huset", "hemma", "anvanda", "anvander",
}

def _matchar(sokord: str, produkttext: str) -> bool:
    """Exakt substring ELLER gemensam prefix ≥ 5 tecken (hanterar svenska böjningar)."""
    PREFIX_MIN = 5
    for pw in produkttext.split():
        if len(pw) < 3:
            continue
        if sokord in pw or pw.startswith(sokord):
            return True
        if len(sokord) >= PREFIX_MIN and len(pw) >= PREFIX_MIN:
            i = 0
            while i < len(sokord) and i < len(pw) and sokord[i] == pw[i]:
                i += 1
            if i >= PREFIX_MIN:
                return True
    return False


def _hitta_relevanta_produkter(fraga: str) -> list[dict]:
    ord_i_fraga = [
        _normalisera(o.strip("?,!.:;,")) for o in fraga.split()
        if len(o.strip("?,!.:;,")) > 3 and _normalisera(o.strip("?,!.:;,")) not in _STOPPORD
    ]
    if not ord_i_fraga:
        return []

    poang = []
    for p in MOCK_PRODUKTER:
        soktext = _normalisera(
            p["namn"] + " " + p["beskrivning"] + " " + p["kategori"]
        )
        matchningar = sum(1 for o in ord_i_fraga if _matchar(o, soktext))
        if matchningar > 0:
            poang.append((matchningar, p))

    poang.sort(key=lambda x: x[0], reverse=True)
    return [p for _, p in poang]


_MAX_SVAR = 3


def _fraga_om_beskrivning(fraga_norm: str) -> bool:
    return any(w in fraga_norm for w in [
        "anvands", "vad ar", "forklara", "passar", "lampar", "till", "beskrivning",
    ])


def _ar_janej_fraga(fraga: str) -> bool:
    return _normalisera(fraga).startswith(("har vi", "finns det", "har ni", "finns ni"))


def _formattera_en(p: dict, fraga_norm: str, janej: bool) -> str:
    namn = p["namn"]
    artnr = p["artikelnummer"]
    hyllplats = p["hyllplats_partille"]
    saldo = p["saldo_partille"]
    pris = p["pris"]

    prefix = "Ja! " if janej else ""

    if _fraga_om_beskrivning(fraga_norm):
        return (
            f"{prefix}{namn} (art.nr {artnr}) – {p['beskrivning']} "
            f"Du hittar den på {hyllplats}. Saldo: {saldo}. Pris: {pris}."
        )
    return (
        f"{prefix}{namn} (art.nr {artnr}) finns på {hyllplats}. "
        f"Saldo: {saldo}. Pris: {pris}."
    )


def stall_fraga(fraga: str) -> str:
    relevanta = _hitta_relevanta_produkter(fraga)[:_MAX_SVAR]

    if not relevanta:
        return "Jag hittar tyvärr ingen produkt som matchar din fråga."

    fraga_norm = _normalisera(fraga)
    janej = _ar_janej_fraga(fraga)

    if len(relevanta) == 1:
        return _formattera_en(relevanta[0], fraga_norm, janej)

    intro = f"Hittade {len(relevanta)} produkter som matchar:"
    rader = [intro]
    for i, p in enumerate(relevanta, 1):
        rader.append(
            f"{i}. {p['namn']} (art.nr {p['artikelnummer']}) – "
            f"{p['hyllplats_partille']}, {p['saldo_partille']}. Pris: {p['pris']}."
        )
    return "\n".join(rader)


def kor_exempelfragor():
    exempel_fragor = [
        "Var star rorklammorna for 15mm ror, och hur manga har ni i lager?",
        "En kund fragar vad en termostatventil anvands till, vad svarar jag?",
        "Har vi nagon jordfelsbrytare, och passar den for en vanlig villa?",
    ]
    for f in exempel_fragor:
        print(f"\nFraga: {f}")
        print(f"Svar: {stall_fraga(f)}")


def kor_interaktivt():
    print("Skriv en fraga (eller 'q' for att avsluta).")
    while True:
        fraga = input("\nDu: ").strip()
        if fraga.lower() in ("q", "quit", "exit"):
            break
        if fraga:
            print(f"Assistent: {stall_fraga(fraga)}")


if __name__ == "__main__":
    import sys
    if "--chat" in sys.argv:
        kor_interaktivt()
    else:
        kor_exempelfragor()
