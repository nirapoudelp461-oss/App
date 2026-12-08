import os
from pathlib import Path

WORKSPACE_ROOT = Path(os.getenv("WORKSPACE_ROOT", "/var/data/workspaces")).resolve()
MAX_UPLOAD_MB = int(os.getenv("MAX_UPLOAD_MB", "50"))
ENABLE_TERMINAL = os.getenv("ENABLE_TERMINAL", "false").lower() == "true"
SINGLE_USER_MODE = os.getenv("SINGLE_USER_MODE", "false").lower() == "true"
TERMINAL_ALLOWED_UIDS = {x.strip() for x in os.getenv("TERMINAL_ALLOWED_UIDS", "").split(",") if x.strip()}

def firebase_config():
    return {
        "apiKey": os.getenv("FIREBASE_API_KEY", ""),
        "authDomain": os.getenv("FIREBASE_AUTH_DOMAIN", ""),
        "databaseURL": os.getenv("FIREBASE_DATABASE_URL", ""),
        "projectId": os.getenv("FIREBASE_PROJECT_ID", ""),
    }