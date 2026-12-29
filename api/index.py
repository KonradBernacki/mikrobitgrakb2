from datetime import datetime, timezone
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import requests

app = FastAPI(title="Micro:bit Game API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

FIREBASE_DB_URL = "https://microbit-ranking-kb-default-rtdb.europe-west1.firebasedatabase.app/results.json"


class ResultIn(BaseModel):
  id: str = Field(..., min_length=1)
  wynik: int = Field(..., ge=0)


@app.get("/")
def root():
  return {"status": "ok"}


@app.post("/results")
def create_result(item: ResultIn):
  record = {
      "id": item.id,
      "wynik": item.wynik,
      "data": datetime.now(timezone.utc).isoformat(),
  }
  resp = requests.post(FIREBASE_DB_URL, json=record, timeout=10)
  if resp.status_code != 200:
    raise HTTPException(status_code=502, detail="Blad zapisu do Firebase")
  return {"status": "saved", "record": record}


@app.get("/ranking")
def get_ranking(limit: int = 10):
  resp = requests.get(FIREBASE_DB_URL, timeout=10)
  if resp.status_code != 200:
    raise HTTPException(status_code=502, detail="Blad odczytu z Firebase")

  raw_data = resp.json() or {}
  items = []
  for key, val in raw_data.items():
    if isinstance(val, dict) and "id" in val and "wynik" in val:
      items.append({
          "key": key,
          "id": str(val["id"]),
          "wynik": int(val["wynik"]),
          "data": val.get("data", ""),
      })

  items.sort(key=lambda x: x["wynik"], reverse=True)
  return items[:limit]