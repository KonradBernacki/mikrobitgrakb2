# Gra z odbijaniem piłki na Micro:bit – System Rankingowy

System łączący grę na **BBC Micro:bit** (odbijanie piłki platformą na LED 5×5), transmisję radiową (grupa `67`, format `id|wynik`, max 19 znaków), bramę na komputerze (Micro:bit-odbiornik + skrypt USB → HTTP), backend w **FastAPI** na **Vercel**, bazę **Firebase Realtime Database** oraz stronę rankingu serwowaną pod tym samym adresem.

## Adresy i status

- **Strona rankingu (WWW, auto-odświeżanie co 5 s):** `https://mikrobitgrakb2.vercel.app/app`
- **API (FastAPI + Firebase RTDB):** `https://mikrobitgrakb2.vercel.app/`
- **Zapasowy widok rankingu (GitHub Pages):** `https://konradbernacki.github.io/mikrobitgrakb2/web/index.html`
- **Schemat API (OpenAPI):** `https://mikrobitgrakb2.vercel.app/openapi.json` *(interaktywne `/docs` jest wyłączone)*

Backend, baza i frontend działają na żywo. Kody gry i odbiornika znajdują się w `microbit/`, a skrypt mostka USB w `bridge/` — pełny test radiowy wymaga fizycznych płytek Micro:bit.

## Protokół radiowy (grupa 67)

- Kanał: `radio.setGroup(67)`.
- Format pakietu: `id|wynik` (np. `001|12`), wysyłany **raz** po zakończeniu rozgrywki.
- Limit długości: maksymalnie **19 znaków** łącznie z separatorem `|`.

## Endpointy API

- `GET /` – status usługi i mapa endpointów.
- `GET /app` – strona rankingu (`web/index.html`) serwowana bezpośrednio z Vercela.
- `POST /results` – zapis wyniku (`id: str`, `wynik: int >= 0`) wraz z datą UTC w Firebase RTDB.
- `GET /ranking?limit=10` – lista wyników posortowana malejąco po `wynik`.
- `GET /openapi.json` – schemat OpenAPI.

## Struktura repozytorium

- `api/index.py` – aplikacja FastAPI (API + serwowanie `web/index.html` na `/app`).
- `bridge/serial_to_api.py` – mostek odbierający ramki `id|wynik` po USB i wysyłający `POST /results`.
- `microbit/game.js` – kod gry MakeCode wysyłający wynik na grupie `67`.
- `microbit/receiver.js` – kod odbiornika radiowego (grupa `67` → port szeregowy USB).
- `web/index.html` – tabela rankingu z auto-odświeżaniem co 5 s (i awaryjnym odczytem z Firebase RTDB).
- `docs/architecture.mmd` – szkic diagramu architektury (Mermaid).
- `requirements.txt` – zależności Pythona dla backendu.
- `README.md` – dokumentacja projektu.

## Uruchomienie i weryfikacja

1. **Test API (GET):** otwórz `https://mikrobitgrakb2.vercel.app/ranking`.
2. **Test zapisu (POST):**
   ```powershell
   Invoke-RestMethod -Method Post -Uri "[https://mikrobitgrakb2.vercel.app/results](https://mikrobitgrakb2.vercel.app/results)" -ContentType "application/json" -Body '{"id":"001","wynik":12}'
