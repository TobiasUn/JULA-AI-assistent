# Jula Partille – Nyckelordsbaserad Personalassistent (skolprojekt-prototyp)

Prototyp byggd för kursen D0052E (Luleå tekniska universitet). Se den
medföljande projektrapporten för fullständig PEAS-specifikation,
agentarkitektur och utvärdering.

## Vad det här är
En regelbaserad **simple reflex agent**: personal skriver en fråga på
naturligt språk (t.ex. "Har vi någon jordfelsbrytare?") och assistenten
svarar med produktinfo, hyllplats, saldo och pris – baserat på explicita
condition-action-regler och nyckelordsmatchning, **inte** en språkmodell
eller extern AI-tjänst. Se `jula_agent.py` för regellogiken.

## Struktur
```
.
├── jula_agent.py              # Huvudlösningen – kör detta för demo
├── mock_data.py                # Exempeldata som jula_agent.py använder
├── produktdata.py              # Läser produktdata från CSV
├── exempel_produkter.csv       # Mall för CSV-filen (samma exempeldata)
├── test_produktdata.py         # Tester för CSV-stödet
├── README.md
└── forsok-realtidsdata/        # Dokumenterade försök att hämta skarp data
    ├── jula_scraper.py         #   Playwright-skrapning (blockerad av Cloudflare)
    └── jula_api.py              #   Direktanrop mot Julas REST-API (401 Unauthorized)
```
Allt i `forsok-realtidsdata/` ingår **inte** i den fungerande demot – de
filerna finns kvar som dokumentation av de två försök som beskrivs i
rapportens avsnitt 5.1, och används inte av `jula_agent.py` om de
misslyckas (agenten faller då automatiskt tillbaka på `mock_data.py`).

## Filer
- `jula_agent.py` – agentens kärna: normalisering, stoppordsfiltrering,
  prefixmatchning och de fem condition-action-reglerna.
- `mock_data.py` – exempeldata (verkliga Jula-artikelnummer, mockade
  hyllplatser/saldon) som används som fallback och för demo.
- `forsok-realtidsdata/jula_scraper.py` – försök att hämta skarp data från
  jula.se med Playwright (headless Chromium). Blockerades av Cloudflare i
  praktiken; kod finns kvar för att visa den processen, men fungerar inte
  garanterat utan vidare arbete.
- `forsok-realtidsdata/jula_api.py` – försök att prata direkt med Julas
  interna REST-API. Kräver en giltig JWT-session som endast skapas via
  JavaScript i webbläsaren; gav 401 Unauthorized vid direkt anrop. Sparad
  som dokumentation av det försöket (se rapportens avsnitt 5.1).

## Installation och körning
```bash
python jula_agent.py            # kör tre exempelfrågor
python jula_agent.py --chat     # interaktivt läge
python jula_agent.py --data exempel_produkter.csv --chat   # egen produktdata
python -m unittest              # tester
```
Inga externa paket krävs för grundläget (`jula_agent.py` + `mock_data.py`).
Vill du testa skrapningsförsöket i `forsok-realtidsdata/`:
```bash
pip install playwright playwright-stealth
playwright install chromium
python forsok-realtidsdata/jula_scraper.py "skruvdragare"
```

## Egen produktdata (CSV)
Med `--data` svarar agenten från en CSV-fil i stället för `mock_data.py`.
Utgå från `exempel_produkter.csv`.

| Kolumn | Krävs | Exempel |
|---|---|---|
| `artikelnummer` | ja | `030725` |
| `namn` | ja | `Skruvdragare Kit 35 Nm` |
| `kategori` | nej | `Verktyg och maskiner` |
| `beskrivning` | nej | fritext, används i sökningen |
| `pris` | nej | `129,90` |
| `hyllplats` | nej | `Hylla E03, Fack 2` |
| `saldo` | nej | `12` |

Semikolon, komma och tabb fungerar som avgränsare. Filen kan vara sparad i
UTF-8 eller Windows-1252. Artikelnummer kortare än sex siffror fylls ut med
nollor, eftersom Excel gärna tar bort dem. Rader utan namn eller artikelnummer
hoppas över och rapporteras vid start. Går filen inte att läsa avslutas
programmet med ett felmeddelande, det byter inte till exempeldata.

Saldot är så färskt som filen. Agenten skriver ut när filen senast ändrades.

## Viktiga begränsningar (se även rapporten, avsnitt 4–5)
1. **Endast nyckelordsmatchning**, ingen förståelse av naturligt språk
   utöver det. Synonymer och omskrivningar som inte delar ordstam med
   produktdata ger inga träffar.
2. **Skrapning och API-försök fungerar inte i praktiken** just nu –
   `forsok-realtidsdata/jula_scraper.py` blockerades av Cloudflare och
   `forsok-realtidsdata/jula_api.py` saknar giltig autentisering.
   Prototypen kör därför mot `mock_data.py`, eller mot en egen CSV-fil.
3. Hyllplatser och saldon i `mock_data.py` är **exempeldata**, inte
   verklig lagerstatus – endast artikelnummer och produktnamn är hämtade
   från jula.se.
4. Ingen hänsyn är tagen till anropsfrekvens/robots.txt i skrapningsförsöket.
