# Gra z odbijaniem piłki na Micro:bit – System Rankingowy

System łączący grę na **BBC Micro:bit** (odbijanie piłki platformą na LED 5×5), transmisję radiową (grupa `67`, format `id|wynik`, max 19 znaków), bramę na komputerze (Micro:bit-odbiornik + skrypt USB → HTTP), backend w **FastAPI** na **Vercel**, bazę **Firebase Realtime Database** oraz stronę rankingu serwowaną pod tą samą domeną.

## Adresy usługi

- **Strona rankingu (WWW):** `https://mikrobitgrakb2.vercel.app/`
- **Status API:** `https://mikrobitgrakb2.vercel.app/status`
- **Zapis wyniku (POST):** `https://mikrobitgrakb2.vercel.app/results`
- **Odczyt rankingu (GET):** `https://mikrobitgrakb2.vercel.app/ranking`
- **Schemat OpenAPI:** `https://mikrobitgrakb2.vercel.app/openapi.json` *(interaktywne `/docs` jest wyłączone)*

Backend, baza i frontend działają na jednej domenie. Kody gry i odbiornika znajdują się w folderze `microbit/`, a skrypt mostka USB w `bridge/` — pełny test radiowy wymaga fizycznych płytek Micro:bit.

## Protokół radiowy (grupa 67)

- Kanał: `radio.setGroup(67)`.
- Format pakietu: `id|wynik` (np. `001|42`), wysyłany **raz** po zakończeniu rozgrywki.
- Limit długości: maksymalnie **19 znaków** łącznie z separatorem `|`.

## Endpointy API

- `GET /` – strona rankingu (`web/index.html`).
- `GET /status` – status usługi (`ranking_page: "/"`) i mapa endpointów.
- `POST /results` – zapis wyniku (`id: string` 1–17 znaków, `wynik: integer`) wraz z datą UTC w Firebase RTDB.
- `GET /ranking?limit=10` – lista wyników posortowana malejąco po `wynik` (domyślnie `10`).
- `GET /openapi.json` – schemat OpenAPI (wersja `0.1.0`).

## Struktura repozytorium

- `api/index.py` – aplikacja FastAPI (serwowanie `web/index.html` na `/`, `/status`, `/results`, `/ranking`).
- `bridge/serial_to_api.py` – mostek odbierający ramki `id|wynik` po USB i wysyłający `POST /results`.
- `microbit/game.js` – kod gry MakeCode wysyłający wynik na grupie `67`.
- `microbit/receiver.js` – kod odbiornika radiowego (grupa `67` → port szeregowy USB).
- `web/index.html` – tabela rankingu wyświetlana pod adresem głównym.
- `docs/architecture.mmd` – szkic diagramu architektury (Mermaid).
- `vercel.json` – konfiguracja dołączania `web/` i kierowania ruchu na FastAPI.
- `requirements.txt` – zależności Pythona dla backendu.
- `README.md` – dokumentacja projektu.

## Uruchomienie i weryfikacja

1. **Test API (GET):** otwórz `https://mikrobitgrakb2.vercel.app/ranking`.
2. **Test zapisu (POST):**
   ```powershell
   Invoke-RestMethod -Method Post -Uri "[https://mikrobitgrakb2.vercel.app/results](https://mikrobitgrakb2.vercel.app/results)" -ContentType "application/json" -Body '{"id":"001","wynik":42}'
