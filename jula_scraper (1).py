"""
Skrapar produktdata från jula.se med Playwright (headless Chromium).
Kringgår Cloudflare-blockering genom att köra en riktig webbläsare.

Kor: python jula_scraper.py "sokord"
Kräver: pip install playwright && playwright install chromium
"""

from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
from playwright_stealth import Stealth

BASE_URL = "https://www.jula.se"
BUTIK_PARTILLE_ID = "goteborg-partille"


def _hamta_sida(page, url: str, timeout: int = 15000) -> bool:
    try:
        page.goto(url, wait_until="domcontentloaded", timeout=timeout)
        # Vänta på att sidan inte längre visar Cloudflares laddningsskärm
        page.wait_for_function(
            "document.title !== 'Just a moment...'",
            timeout=timeout,
        )
        return True
    except PlaywrightTimeout:
        return False


def sok_produkter(sokord: str, max_resultat: int = 5) -> list[dict]:
    """Söker på jula.se och returnerar lista med {namn, artikelnummer, url}."""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        Stealth().apply_stealth_sync(page)
        page.set_extra_http_headers({"Accept-Language": "sv-SE,sv;q=0.9"})

        ok = _hamta_sida(page, f"{BASE_URL}/search/?q={sokord}")
        if not ok:
            browser.close()
            return []

        produktkort = page.query_selector_all("article.product-card, [data-testid='product-card'], .product-item")
        resultat = []
        for kort in produktkort[:max_resultat]:
            namn_el = kort.query_selector("h2, h3, .product-name, [data-testid='product-name']")
            artnr_el = kort.query_selector(".article-number, [data-testid='article-number']")
            lank_el = kort.query_selector("a")

            namn = namn_el.inner_text().strip() if namn_el else ""
            artnr = artnr_el.inner_text().strip() if artnr_el else ""
            href = lank_el.get_attribute("href") if lank_el else ""
            url = href if href.startswith("http") else BASE_URL + href if href else ""

            if namn or url:
                resultat.append({"namn": namn, "artikelnummer": artnr, "url": url})

        browser.close()
        return resultat


def hamta_produktinfo(produkt_url: str) -> dict:
    """Hämtar namn, artikelnummer, pris och beskrivning för en produkt."""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        Stealth().apply_stealth_sync(page)
        page.set_extra_http_headers({"Accept-Language": "sv-SE,sv;q=0.9"})

        ok = _hamta_sida(page, f"{produkt_url}?store={BUTIK_PARTILLE_ID}")
        if not ok:
            browser.close()
            return {}

        def text(selector: str) -> str:
            el = page.query_selector(selector)
            return el.inner_text().strip() if el else ""

        info = {
            "namn": text("h1") or text(".product-name"),
            "artikelnummer": text(".article-number, [data-testid='article-number']"),
            "pris": text(".product-price, [data-testid='product-price'], .price"),
            "beskrivning": text(".product-description, [data-testid='product-description']"),
            "hyllplats_partille": text(".store-shelf-location, [data-testid='shelf-location']"),
            "saldo_partille": text(".store-stock-status, [data-testid='stock-status']"),
            "url": produkt_url,
        }

        browser.close()
        return info


if __name__ == "__main__":
    import sys
    sokord = sys.argv[1] if len(sys.argv) > 1 else "skruvdragare"
    print(f"Söker efter: {sokord}")
    traffar = sok_produkter(sokord)
    if not traffar:
        print("Inga träffar (Cloudflare blockerade eller fel selektorer).")
    for p in traffar:
        print(p)
