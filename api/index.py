from datetime import datetime, timezone
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
import requests

app = FastAPI(title="Micro:bit Game API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

FIREBASE_DB_URL = (
    "https://microbit-ranking-kb-default-rtdb.europe-west1.firebasedatabase.app/results.json"
)
WEB_INDEX = Path(__file__).resolve().parent.parent / "web" / "index.html"


class ResultIn(BaseModel):
    id: str = Field(..., min_length=1, max_length=17)
    wynik: int = Field(...)


@app.get("/", include_in_schema=False)
def ranking_page():
    if not WEB_INDEX.exists():
        raise HTTPException(status_code=404, detail="Nie znaleziono web/index.html")
    return FileResponse(WEB_INDEX, media_type="text/html; charset=utf-8")


@app.get("/status")
def root():
    return {
        "status": "ok",
        "service": "Micro:bit Game API",
        "ranking_page": "/app",
        "endpoints": {
            "post_results": "/results",
            "get_ranking": "/ranking",
            "openapi": "/openapi.json",
        },
    }


@app.post("/results")
def create_result(payload: ResultIn):
    clean_id = payload.id.strip()
    if not clean_id or "|" in clean_id or "\n" in clean_id or "\r" in clean_id:
        raise HTTPException(status_code=422, detail="Nieprawidłowy identyfikator gracza")

    record = {
        "id": clean_id,
        "wynik": payload.wynik,
        "data": datetime.now(timezone.utc).isoformat(),
    }

    try:
        response = requests.post(FIREBASE_DB_URL, json=record, timeout=10)
        response.raise_for_status()
    except requests.RequestException as exc:
        raise HTTPException(status_code=502, detail=f"Błąd zapisu do bazy: {exc}") from exc

    created_key = (response.json() or {}).get("name")
    return {"status": "saved", "key": created_key, "record": record}


@app.get("/ranking")
def get_ranking(limit: int = 10):
    safe_limit = max(1, min(limit, 100))

    try:
        response = requests.get(FIREBASE_DB_URL, timeout=10)
        response.raise_for_status()
    except requests.RequestException as exc:
        raise HTTPException(status_code=502, detail=f"Błąd odczytu z bazy: {exc}") from exc

    raw = response.json()
    if not isinstance(raw, dict):
        return []

    items = []
    for key, val in raw.items():
        if not isinstance(val, dict):
            continue
        player_id = val.get("id")
        score = val.get("wynik")
        if player_id is None or not isinstance(score, int):
            continue
        items.append({
            "key": key,
            "id": str(player_id),
            "wynik": score,
            "data": val.get("data", ""),
        })

    items.sort(key=lambda x: x["wynik"], reverse=True)
    return items[:safe_limit]
