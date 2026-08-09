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

## Filer
- `jula_agent.py` – agentens kärna: normalisering, stoppordsfiltrering,
  prefixmatchning och de fem condition-action-reglerna.
- `mock_data.py` – exempeldata (verkliga Jula-artikelnummer, mockade
  hyllplatser/saldon) som används som fallback och för demo.
- `jula_scraper.py` – försök att hämta skarp data från jula.se med
  Playwright (headless Chromium). Blockerades av Cloudflare i praktiken;
  kod finns kvar för att visa den processen, men fungerar inte
  garanterat utan vidare arbete.
- `jula_api.py` – försök att prata direkt med Julas interna REST-API.
  Kräver en giltig JWT-session som endast skapas via JavaScript i
  webbläsaren; gav 401 Unauthorized vid direkt anrop. Sparad som
  dokumentation av det försöket (se rapportens avsnitt 5.1).

## Installation och körning
```bash
python jula_agent.py            # kör tre exempelfrågor
python jula_agent.py --chat     # interaktivt läge
```
Inga externa paket krävs för grundläget (`jula_agent.py` + `mock_data.py`).
Vill du testa skrapningsförsöket:
```bash
pip install playwright playwright-stealth
playwright install chromium
python jula_scraper.py "skruvdragare"
```

## Viktiga begränsningar (se även rapporten, avsnitt 4–5)
1. **Endast nyckelordsmatchning**, ingen förståelse av naturligt språk
   utöver det. Synonymer och omskrivningar som inte delar ordstam med
   produktdata ger inga träffar.
2. **Skrapning och API-försök fungerar inte i praktiken** just nu –
   `jula_scraper.py` blockerades av Cloudflare och `jula_api.py` saknar
   giltig autentisering. Prototypen kör därför alltid mot `mock_data.py`.
3. Hyllplatser och saldon i `mock_data.py` är **exempeldata**, inte
   verklig lagerstatus – endast artikelnummer och produktnamn är hämtade
   från jula.se.
4. Ingen hänsyn är tagen till anropsfrekvens/robots.txt i skrapningsförsöket.
