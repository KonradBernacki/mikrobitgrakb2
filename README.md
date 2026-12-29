# Gra z odbijaniem piłki na Micro:bit – System Rankingowy

System łączący grę na **BBC Micro:bit** (odbijanie piłki platformą na LED 5×5), transmisję radiową (grupa `67`, format `id|wynik`, max 19 znaków), bramę na komputerze (Micro:bit-odbiornik + skrypt USB → HTTP), backend w **FastAPI** na **Vercel**, bazę **Firebase Realtime Database** oraz stronę rankingu.

## Aktualny status i co działa na żywo

- **Backend (FastAPI + Firebase RTDB):** `https://mikrobitgrakb2.vercel.app/` (`GET /`, `POST /results`, `GET /ranking`).
- **Frontend (ranking):** `https://konradbernacki.github.io/mikrobitgrakb2/web/index.html` — pobiera listę wyników z API (z awaryjnym odczytem z Firebase RTDB).
- **Część sprzętowa / radiowa:** kod gry i odbiornika jest w folderze `microbit/`, a skrypt mostka w `bridge/`; pełny test automatyczny bez ręcznego `POST` wymaga fizycznego Micro:bita-odbiornika po USB.

## Protokół radiowy (grupa 67)

- Kanał: `radio.setGroup(67)`.
- Format pakietu: `id|wynik` (np. `001|12` lub `22|-5`), wysyłany **raz** po zakończeniu rozgrywki.
- Limit długości: maksymalnie **19 znaków** łącznie z separatorem `|` i ewentualnym znakiem minus.

## Endpointy API

- `GET /` – status usługi.
- `POST /results` – zapis wyniku (`id: str`, `wynik: int`) wraz z datą UTC w Firebase RTDB.
- `GET /ranking?limit=10` – lista wyników posortowana malejąco po `wynik`.
- `/openapi.json` – schemat OpenAPI (interaktywne `/docs` jest wyłączone).

## Struktura repozytorium

- `api/` – aplikacja FastAPI wdrażana na Vercel.
- `bridge/` – skrypt mostka odbierającego `id|wynik` po USB i wysyłającego `POST /results`.
- `microbit/` – kody MakeCode (gra i odbiornik radiowy na grupie 67).
- `web/index.html` – strona WWW z tabelą rankingu.
- `README.md` – dokumentacja projektu.
- `requirements.txt` – zależności Pythona dla backendu.

## Uruchomienie i weryfikacja

1. **Test API (GET):** otwórz `https://mikrobitgrakb2.vercel.app/ranking`.
2. **Test zapisu (POST):**
   ```powershell
   Invoke-RestMethod -Method Post -Uri "[https://mikrobitgrakb2.vercel.app/results](https://mikrobitgrakb2.vercel.app/results)" -ContentType "application/json" -Body '{"id":"001","wynik":12}'
