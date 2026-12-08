import json, os
from fastapi import HTTPException, Header, WebSocket
import firebase_admin
from firebase_admin import auth, credentials

_app = None

def _firebase_app():
    global _app
    if _app:
        return _app
    raw = os.getenv("FIREBASE_SERVICE_ACCOUNT_JSON", "").strip()
    if not raw:
        raise RuntimeError("Firebase Admin is not configured. Set FIREBASE_SERVICE_ACCOUNT_JSON.")
    try:
        info = json.loads(raw)
        cred = credentials.Certificate(info)
        _app = firebase_admin.initialize_app(cred)
    except Exception as exc:
        raise RuntimeError(f"Firebase Admin configuration error: {exc}")
    return _app

def verify_token(token: str):
    try:
        _firebase_app()
        return auth.verify_id_token(token, check_revoked=True)
    except Exception as exc:
        raise HTTPException(status_code=401, detail=f"Authentication failed: {exc}")

async def current_user(authorization: str = Header(default="")):
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing Firebase bearer token")
    return verify_token(authorization[7:].strip())

async def websocket_user(ws: WebSocket):
    token = ws.query_params.get("token", "")
    if not token:
        await ws.close(code=4401)
        return None
    try:
        return verify_token(token)
    except Exception:
        await ws.close(code=4401)
        return None