import hashlib
import hmac
import json
import os
import time
from pathlib import Path
from urllib.parse import parse_qsl

from dotenv import load_dotenv
from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

load_dotenv()

BOT_TOKEN = os.environ["BOT_TOKEN"]
MAX_AUTH_AGE_SEC = 86400
BASE_DIR = Path(__file__).resolve().parent

app = FastAPI()


class AuthPayload(BaseModel):
    init_data: str


def verify_init_data(init_data: str) -> dict:
    if not init_data:
        raise HTTPException(status_code=401, detail="Empty initData")

    pairs = dict(parse_qsl(init_data, keep_blank_values=True))
    received_hash = pairs.pop("hash", None)
    if not received_hash:
        raise HTTPException(status_code=401, detail="Missing hash")

    auth_date_raw = pairs.get("auth_date")
    if not auth_date_raw or not auth_date_raw.isdigit():
        raise HTTPException(status_code=401, detail="Invalid auth_date")
    if time.time() - int(auth_date_raw) > MAX_AUTH_AGE_SEC:
        raise HTTPException(status_code=401, detail="initData expired")

    data_check_string = "\n".join(f"{k}={v}" for k, v in sorted(pairs.items()))
    secret_key = hmac.new(b"WebAppData", BOT_TOKEN.encode("utf-8"), hashlib.sha256).digest()
    calculated_hash = hmac.new(
        secret_key, data_check_string.encode("utf-8"), hashlib.sha256
    ).hexdigest()

    if not hmac.compare_digest(calculated_hash, received_hash):
        raise HTTPException(status_code=401, detail="Invalid signature")

    user = None
    if "user" in pairs:
        try:
            user = json.loads(pairs["user"])
        except json.JSONDecodeError:
            user = None

    return {"ok": True, "user": user}


@app.get("/")
def index():
    return FileResponse(BASE_DIR / "webapp" / "index.html")


@app.post("/api/auth")
def auth(payload: AuthPayload):
    return verify_init_data(payload.init_data)


@app.get("/api/me")
def me(x_telegram_init_data: str = Header(default="")):
    return verify_init_data(x_telegram_init_data)