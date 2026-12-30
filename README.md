# cradmarket-prices

Codziennie aktualizowany plik `prices.json` z cenami kart Pokémon z Cardmarket (EUR) oraz kursem EUR/PLN z API NBP, wystawiany przez GitHub Pages (z obsługą CORS).

## Endpointy

- Aktualny pełny snapshot:
  ```text
  https://vbagieta.github.io/cradmarket-prices/prices.json
  ```
- Lista dostępnych dat w historii:
  ```text
  https://vbagieta.github.io/cradmarket-prices/history/index.json
  ```
- Dzienny snapshot historyczny (skompresowany gzip, pola: `avg`, `avg7`, `avg30`, `avg-holo`):
  ```text
  https://vbagieta.github.io/cradmarket-prices/history/YYYY-MM-DD.json.gz
  ```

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
