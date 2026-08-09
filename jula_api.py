"""
Hämtar produktdata från Julas interna API (digital-platform/v1).

Token-strategi (i ordning):
  1. Besök jula.se med session_l cookie → servern sätter ny session_s JWT
  2. Om det misslyckas: be användaren klistra in session_s manuellt

Kör: python jula_api.py [artikelnummer]
Kräver: pip install requests
"""

import sys
import json
import requests

BASE_API = "https://www.jula.se/digital-platform/v1"
STORE_ID = "410"

_BROWSER_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/150.0.0.0 Safari/537.36"
    ),
    "Accept": "*/*",
    "Accept-Language": "sv-SE,sv;q=0.9",
    "sec-fetch-dest": "empty",
    "sec-fetch-mode": "cors",
    "sec-fetch-site": "same-origin",
    "Referer": "https://www.jula.se/",
}

_jwt_cache: str | None = None


def _hamta_jwt_via_session_l(session_l: str) -> str | None:
    """
    Besöker jula.se med session_l-cookie.
    Julas Next.js-server bör svara med Set-Cookie: session_s (ny JWT).
    """
    s = requests.Session()
    s.headers.update({
        **_BROWSER_HEADERS,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    })
    s.cookies.set("session_l", session_l, domain="www.jula.se", path="/")

    try:
        r = s.get("https://www.jula.se/", timeout=20, allow_redirects=True)
        print(f"[session] jula.se → {r.status_code}")
        print(f"[session] Cookies efter besök: {list(s.cookies.keys())}")

        session_s = s.cookies.get("session_s")
        if session_s:
            print("[session] Lyckades! Fick ny session_s JWT.")
            return session_s

        # Kolla raw Set-Cookie headers (om requests missade)
        for v in r.headers.get("set-cookie", "").split(","):
            if "session_s=" in v:
                val = v.split("session_s=")[1].split(";")[0].strip()
                if val:
                    print("[session] Hittade session_s i raw Set-Cookie.")
                    return val

    except Exception as e:
        print(f"[session] Fel: {e}")

    print("[session] Fick ingen session_s från servern.")
    return None


def _hamta_jwt(session_l: str | None, session_s: str | None) -> str | None:
    global _jwt_cache
    if _jwt_cache:
        return _jwt_cache

    if session_s:
        _jwt_cache = session_s
        return session_s

    if session_l:
        tok = _hamta_jwt_via_session_l(session_l)
        if tok:
            _jwt_cache = tok
            return tok

    return None


def _api_get(url: str, params: dict | None = None, jwt: str | None = None) -> requests.Response | None:
    headers = dict(_BROWSER_HEADERS)
    if jwt:
        headers["Authorization"] = f"Bearer {jwt}"
    try:
        return requests.get(url, params=params, headers=headers, timeout=10)
    except Exception as e:
        print(f"[api] Fel: {e}")
        return None


def hamta_lagerinfo(artikelnummer: str, jwt: str) -> dict:
    """Hämtar lagerstatus och hyllplats för ett artikelnummer."""
    r = _api_get(
        f"{BASE_API}/variantStock",
        params={"returnShippingUsps": "true", "storeId": STORE_ID, "variantIds": artikelnummer},
        jwt=jwt,
    )
    if r is not None:
        print(f"[variantStock] {artikelnummer} → {r.status_code}")
        if r.status_code == 200:
            return r.json()
        if r.status_code != 401:
            print(r.text[:300])
    return {}


def hamta_produktinfo(artikelnummer: str, jwt: str) -> dict:
    """Provar olika endpoint-mönster för produktdetaljer."""
    kandidater = [
        (f"{BASE_API}/Variants/{artikelnummer}", None),
        (f"{BASE_API}/ProductVariants/{artikelnummer}", None),
        (f"{BASE_API}/Products/{artikelnummer}", None),
        (f"{BASE_API}/search", {"q": artikelnummer, "storeId": STORE_ID, "pageSize": "1"}),
        (f"{BASE_API}/Search", {"query": artikelnummer, "storeId": STORE_ID, "pageSize": "1"}),
    ]
    for url, params in kandidater:
        r = _api_get(url, params=params, jwt=jwt)
        if r is not None:
            display = url + (f"?{requests.compat.urlencode(params)}" if params else "")
            print(f"  [{r.status_code}] {display}")
            if r.status_code == 200:
                return r.json()
    return {}


if __name__ == "__main__":
    artikelnummer = sys.argv[1] if len(sys.argv) > 1 else "030725"

    # --- Klistra in FÄRSKA cookies från DevTools → Application → Cookies ---
    # OBS: Lägg ALDRIG in riktiga cookie-värden här om filen ska in i ett
    # publikt repo. Använd i stället miljövariabler lokalt, t.ex.:
    #   export JULA_SESSION_L="ditt-värde-här"
    # och läs dem via os.environ.get(...). Nedan är endast placeholders.
    import os
    SESSION_L = os.environ.get("JULA_SESSION_L")  # klistra ALDRIG in värdet direkt i koden
    SESSION_S = os.environ.get("JULA_SESSION_S")

    print(f"\n=== Testar artikelnummer: {artikelnummer} ===\n")

    jwt = _hamta_jwt(session_l=SESSION_L, session_s=SESSION_S)
    if not jwt:
        print("\nKunde inte hämta JWT. Gör så här:")
        print("  1. Öppna https://www.jula.se i Chrome")
        print("  2. DevTools (F12) → Application → Cookies → www.jula.se")
        print("  3. Kopiera värdet på 'session_s' (börjar med eyJ...)")
        print("  4. Klistra in det som SESSION_S = '...' i den här filen")
        sys.exit(1)

    print(f"\n[jwt] Token börjar: {jwt[:40]}...\n")

    print("--- Lagerinfo ---")
    lager = hamta_lagerinfo(artikelnummer, jwt)
    print(json.dumps(lager, ensure_ascii=False, indent=2))

    print("\n--- Produktinfo ---")
    info = hamta_produktinfo(artikelnummer, jwt)
    if info:
        print(json.dumps(info, ensure_ascii=False, indent=2))
    else:
        print("Ingen produktinfo-endpoint fungerade.")
