"""
Laser produktdata fran en CSV-fil till samma format som mock_data.py.

Kraver kolumnerna namn och artikelnummer. Ovriga kolumner ar valfria:
kategori, beskrivning, pris, hyllplats och saldo. Se exempel_produkter.csv.

Klarar det svenska Excel brukar ge: semikolon som avgransare, UTF-8 eller
Windows-1252, decimalkomma och artikelnummer som tappat inledande nollor.
"""

import csv
import io
import re
from pathlib import Path

ARTNR_LANGD = 6

# Kolumnnamn i filen -> falt i agenten. Jamfors med gemener utan mellanslag.
_KOLUMNER = {
    "namn": "namn",
    "produktnamn": "namn",
    "benämning": "namn",
    "artikelnummer": "artikelnummer",
    "artnr": "artikelnummer",
    "art.nr": "artikelnummer",
    "kategori": "kategori",
    "beskrivning": "beskrivning",
    "pris": "pris",
    "hyllplats": "hyllplats_partille",
    "hyllplats_partille": "hyllplats_partille",
    "saldo": "saldo_partille",
    "lagersaldo": "saldo_partille",
    "saldo_partille": "saldo_partille",
}
_FALT = list(dict.fromkeys(_KOLUMNER.values()))
_OBLIGATORISKA = ("namn", "artikelnummer")


class ProduktdataFel(Exception):
    """Filen kan inte anvandas. Meddelandet ar skrivet for anvandaren."""


def _las_text(sokvag: Path) -> str:
    try:
        ra = sokvag.read_bytes()
    except OSError as e:
        raise ProduktdataFel(f"Kan inte läsa {sokvag}: {e.strerror}") from e
    try:
        return ra.decode("utf-8-sig")
    except UnicodeDecodeError:
        return ra.decode("cp1252", errors="replace")


def _som_tal(varde: str) -> float | None:
    kompakt = re.sub(r"\s", "", varde).replace(",", ".")
    return float(kompakt) if re.fullmatch(r"-?\d+(\.\d+)?", kompakt) else None


def _formattera_pris(varde: str) -> str:
    tal = _som_tal(varde)
    if tal is None:
        return varde
    return f"{tal:.0f} kr" if tal.is_integer() else f"{tal:.2f} kr".replace(".", ",")


def _formattera_saldo(varde: str) -> str:
    tal = _som_tal(varde)
    return varde if tal is None else f"{tal:g} st".replace(".", ",")


def las_csv(sokvag: str | Path) -> tuple[list[dict], list[int]]:
    """Returnerar (produkter, radnummer som hoppades over)."""
    text = _las_text(Path(sokvag))
    rubrikrad = text.split("\n", 1)[0]
    avgransare = max(";,\t", key=rubrikrad.count)
    lasare = csv.reader(io.StringIO(text, newline=""), delimiter=avgransare)

    rubriker = next(lasare, [])
    falt = [_KOLUMNER.get(re.sub(r"\s", "", r).lower()) for r in rubriker]
    saknas = [f for f in _OBLIGATORISKA if f not in falt]
    if saknas:
        raise ProduktdataFel(
            f"{sokvag} saknar kolumnen {' och '.join(saknas)}. "
            f"Hittade: {', '.join(rubriker) or 'inga kolumner'}"
        )

    produkter, overhoppade = [], []
    for rad in lasare:
        if not any(v.strip() for v in rad):
            continue
        p = dict.fromkeys(_FALT, "")
        p.update({f: v.strip() for f, v in zip(falt, rad) if f})
        if not all(p[f] for f in _OBLIGATORISKA):
            overhoppade.append(lasare.line_num)
            continue
        if p["artikelnummer"].isdigit():
            p["artikelnummer"] = p["artikelnummer"].zfill(ARTNR_LANGD)
        p["pris"] = _formattera_pris(p["pris"])
        p["saldo_partille"] = _formattera_saldo(p["saldo_partille"])
        produkter.append(p)

    if not produkter:
        raise ProduktdataFel(f"{sokvag} innehåller inga användbara produktrader.")
    return produkter, overhoppade
