import re
import requests
import serial

PORT = "COM3"  # podmień na port Micro:bita-odbiornika
BAUD = 115200
API_URL = "https://mikrobitgrakb2.vercel.app/results"

pattern = re.compile(r"^([ -~]{1,17})\|(-?\d+)$")

with serial.Serial(PORT, BAUD, timeout=1) as ser:
  while True:
    line = ser.readline().decode("ascii", errors="ignore").strip()
    if not line or len(line) > 19:
      continue

    match = pattern.match(line)
    if not match:
      continue

    player_id, score_str = match.groups()
    if "|" in player_id:
      continue

    payload = {"id": player_id, "wynik": int(score_str)}
    resp = requests.post(API_URL, json=payload, timeout=10)
    print(payload, "->", resp.status_code, resp.text)