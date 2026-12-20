# cradmarket-prices

Codziennie aktualizowany plik `prices.json` z cenami kart Pokémon z Cardmarket (EUR) oraz kursem EUR/PLN z API NBP, wystawiany przez GitHub Pages (z obsługą CORS).

## Endpoint

```text
https://vbagieta.github.io/cradmarket-prices/prices.json
```

GitHub Pages automatycznie wysyła nagłówek `Access-Control-Allow-Origin: *`, więc plik można pobierać bezpośrednio z aplikacji webowych (iOS / Android / desktop).

## Format `prices.json`

Plik jest zminifikowany (bez zbędnych białych znaków). Klucze w `prices` to `idProduct` z Cardmarket, a wartości to tablice odpowiadające kolejności w polu `fields`:

```json
{
  "updated_at": "2026-12-20T06:00:00Z",
  "source_date": "2026-12-20 00:00:00",
  "currency": "EUR",
  "eur_pln": 4.2512,
  "eur_pln_date": "2026-12-18",
  "fields": ["avg", "low", "trend", "avg1", "avg7", "avg30"],
  "count": 12345,
  "prices": {
    "12345": [1.5, 1.0, 1.4, 1.6, 1.45, 1.38]
  }
}
```

## Uruchomienie na GitHub

1. Wypchnij repozytorium na branch `main`.
2. W ustawieniach repozytorium przejdź do **Settings → Pages → Build and deployment → Source** i wybierz **GitHub Actions**.
3. Workflow `.github/workflows/update-prices.yml` uruchomi się automatycznie przy pushu oraz codziennie o `06:00 UTC`. Można go też uruchomić ręcznie w zakładce **Actions** (`workflow_dispatch`).
