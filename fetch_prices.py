#!/usr/bin/env python3
"""Fetch daily Cardmarket Pokémon price guide and NBP EUR/PLN rate into public/prices.json."""

from datetime import datetime, timezone
import json
from pathlib import Path
import urllib.request

CARDMARKET_URL = (
    "https://downloads.s3.cardmarket.com/productCatalog/priceGuide/price_guide_6.json"
)
NBP_EUR_URL = "https://api.nbp.pl/api/exchangerates/rates/a/eur/?format=json"
OUTPUT_DIR = Path("public")
OUTPUT_FILE = OUTPUT_DIR / "prices.json"
INDEX_FILE = OUTPUT_DIR / "index.html"
USER_AGENT = "cradmarket-prices/1.0 (+https://github.com/vbagieta/cradmarket-prices)"


def fetch_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))


def round_price(value):
    if value is None:
        return None
    try:
        return round(float(value), 2)
    except (TypeError, ValueError):
        return None


def main() -> None:
    print(f"Fetching NBP EUR/PLN rate from {NBP_EUR_URL}...")
    nbp_data = fetch_json(NBP_EUR_URL)
    eur_rate = nbp_data["rates"][0]["mid"]
    eur_date = nbp_data["rates"][0]["effectiveDate"]
    print(f"EUR/PLN = {eur_rate} (effective {eur_date})")

    print(f"Fetching Cardmarket Pokémon price guide from {CARDMARKET_URL}...")
    cm_data = fetch_json(CARDMARKET_URL)
    source_date = cm_data.get("createdAt")
    price_guides = cm_data.get("priceGuides", [])
    print(f"Received {len(price_guides)} entries (createdAt: {source_date})")

    prices = {}
    for entry in price_guides:
        product_id = entry.get("idProduct")
        if product_id is None:
            continue
        row = [
            round_price(entry.get("avg")),
            round_price(entry.get("low")),
            round_price(entry.get("trend")),
            round_price(entry.get("avg1")),
            round_price(entry.get("avg7")),
            round_price(entry.get("avg30")),
            round_price(entry.get("avg-holo")),
            round_price(entry.get("low-holo")),
            round_price(entry.get("trend-holo")),
        ]
        # Skip entries where every price metric is missing
        if any(v is not None for v in row):
            prices[str(product_id)] = row

    payload = {
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source_date": source_date,
        "currency": "EUR",
        "eur_pln": round(float(eur_rate), 4),
        "eur_pln_date": eur_date,
        "fields": [
            "avg",
            "low",
            "trend",
            "avg1",
            "avg7",
            "avg30",
            "avg-holo",
            "low-holo",
            "trend-holo",
        ],
        "count": len(prices),
        "prices": prices,
    }

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    with OUTPUT_FILE.open("w", encoding="utf-8") as f:
        json.dump(payload, f, separators=(",", ":"), ensure_ascii=False)

    size_mb = OUTPUT_FILE.stat().st_size / (1024 * 1024)
    print(f"Wrote {len(prices)} priced products to {OUTPUT_FILE} ({size_mb:.2f} MB)")

    INDEX_FILE.write_text(
        """<!DOCTYPE html>
<html lang="pl">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Cardmarket Pokémon Prices</title>
</head>
<body>
  <h1>Cardmarket Pokémon Prices</h1>
  <p>Dane cenowe (EUR) + kurs EUR/PLN (NBP): <a href="./prices.json">prices.json</a></p>
  <p>Aktualizacja: codzienna przez GitHub Actions. Serwowane z nagłówkiem CORS (<code>Access-Control-Allow-Origin: *</code>).</p>
</body>
</html>
""",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
