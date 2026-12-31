#!/usr/bin/env python3
"""Fetch daily Cardmarket Pokémon price guide and NBP EUR/PLN rate.

Outputs:
- public/prices.json               (full daily snapshot, minified JSON)
- public/history/YYYY-MM-DD.json.gz (compact history snapshot: avg, avg7, avg30, avg-holo)
- public/history/index.json        (list of all available historical dates)
- public/index.html                (simple landing page)
"""

from datetime import datetime, timezone
import gzip
import json
from pathlib import Path
import urllib.request

CARDMARKET_URL = (
    "https://downloads.s3.cardmarket.com/productCatalog/priceGuide/price_guide_6.json"
)
NBP_EUR_URL = "https://api.nbp.pl/api/exchangerates/rates/a/eur/?format=json"
NBP_USD_URL = "https://api.nbp.pl/api/exchangerates/rates/a/usd/?format=json"
OUTPUT_DIR = Path("public")
HISTORY_DIR = OUTPUT_DIR / "history"
OUTPUT_FILE = OUTPUT_DIR / "prices.json"
HISTORY_INDEX_FILE = HISTORY_DIR / "index.json"
INDEX_FILE = OUTPUT_DIR / "index.html"
USER_AGENT = "cradmarket-prices/1.0 (+https://github.com/vbagieta/cradmarket-prices)"

HISTORY_FIELDS = ["avg", "avg7", "avg30", "avg-holo"]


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
    now_utc = datetime.now(timezone.utc)
    updated_at = now_utc.strftime("%Y-%m-%dT%H:%M:%SZ")
    snapshot_date = now_utc.strftime("%Y-%m-%d")

    print(f"Fetching NBP EUR/PLN rate from {NBP_EUR_URL}...")
    nbp_data = fetch_json(NBP_EUR_URL)
    eur_rate = round(float(nbp_data["rates"][0]["mid"]), 4)
    eur_date = nbp_data["rates"][0]["effectiveDate"]
    print(f"EUR/PLN = {eur_rate} (effective {eur_date})")

    print(f"Fetching NBP USD/PLN rate from {NBP_USD_URL}...")
    nbp_usd_data = fetch_json(NBP_USD_URL)
    usd_rate = round(float(nbp_usd_data["rates"][0]["mid"]), 4)
    usd_date = nbp_usd_data["rates"][0]["effectiveDate"]
    print(f"USD/PLN = {usd_rate} (effective {usd_date})")

    print(f"Fetching Cardmarket Pokémon price guide from {CARDMARKET_URL}...")
    cm_data = fetch_json(CARDMARKET_URL)
    source_date = cm_data.get("createdAt")
    price_guides = cm_data.get("priceGuides", [])
    print(f"Received {len(price_guides)} entries (createdAt: {source_date})")

    prices = {}
    history_prices = {}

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
        ]
        if any(v is not None for v in row):
            prices[str(product_id)] = row

        h_row = [round_price(entry.get(field)) for field in HISTORY_FIELDS]
        if any(v is not None for v in h_row):
            history_prices[str(product_id)] = h_row

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    HISTORY_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Full daily snapshot (prices.json)
    payload = {
        "updated_at": updated_at,
        "source_date": source_date,
        "currency": "EUR",
        "eur_pln": eur_rate,
        "eur_pln_date": eur_date,
        "usd_pln": usd_rate,
        "usd_pln_date": usd_date,
        "fields": ["avg", "low", "trend", "avg1", "avg7", "avg30"],
        "count": len(prices),
        "prices": prices,
    }
    with OUTPUT_FILE.open("w", encoding="utf-8") as f:
        json.dump(payload, f, separators=(",", ":"), ensure_ascii=False)

    size_mb = OUTPUT_FILE.stat().st_size / (1024 * 1024)
    print(f"Wrote {len(prices)} priced products to {OUTPUT_FILE} ({size_mb:.2f} MB)")

    # 2. Compact gzipped historical snapshot (history/YYYY-MM-DD.json.gz)
    history_file = HISTORY_DIR / f"{snapshot_date}.json.gz"
    history_payload = {
        "date": snapshot_date,
        "source_date": source_date,
        "currency": "EUR",
        "fields": HISTORY_FIELDS,
        "count": len(history_prices),
        "prices": history_prices,
    }
    raw_bytes = json.dumps(
        history_payload, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")
    with gzip.open(history_file, "wb", compresslevel=9) as gz:
        gz.write(raw_bytes)

    gz_kb = history_file.stat().st_size / 1024
    print(
        f"Wrote history snapshot {history_file} ({gz_kb:.1f} KB gzipped, "
        f"{len(history_prices)} products)"
    )

    # 3. History index (history/index.json)
    dates = sorted(
        p.name.removesuffix(".json.gz")
        for p in HISTORY_DIR.glob("*.json.gz")
    )
    index_payload = {
        "updated_at": updated_at,
        "fields": HISTORY_FIELDS,
        "format": "gzip",
        "count": len(dates),
        "dates": dates,
    }
    with HISTORY_INDEX_FILE.open("w", encoding="utf-8") as f:
        json.dump(index_payload, f, separators=(",", ":"), ensure_ascii=False)

    print(f"Updated {HISTORY_INDEX_FILE} with {len(dates)} date(s)")

    # 4. Simple landing page
    INDEX_FILE.write_text(
        f"""<!DOCTYPE html>
<html lang="pl">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Cardmarket Pokémon Prices</title>
</head>
<body>
  <h1>Cardmarket Pokémon Prices</h1>
  <ul>
    <li>Aktualne ceny (EUR) + kurs EUR/PLN (NBP): <a href="./prices.json">prices.json</a></li>
    <li>Indeks historii: <a href="./history/index.json">history/index.json</a> ({len(dates)} dni)</li>
    <li>Ostatni snapshot historyczny: <a href="./history/{snapshot_date}.json.gz">history/{snapshot_date}.json.gz</a></li>
  </ul>
  <p>Aktualizacja: codzienna przez GitHub Actions. Serwowane z nagłówkiem CORS (<code>Access-Control-Allow-Origin: *</code>).</p>
</body>
</html>
""",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
