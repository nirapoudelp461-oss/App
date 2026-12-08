from pathlib import Path
import hashlib
from fastapi import HTTPException
from .config import WORKSPACE_ROOT

def user_root(uid: str) -> Path:
    # Firebase UIDs are treated as opaque identifiers, never as paths.
    stable_id = hashlib.sha256(uid.encode("utf-8")).hexdigest()
    root = (WORKSPACE_ROOT / stable_id).resolve()
    root.mkdir(parents=True, exist_ok=True)
    for name in ("home", "projects", "downloads"):
        (root / name).mkdir(exist_ok=True)
    return root

def safe_path(uid: str, requested: str = ".") -> Path:
    root = user_root(uid)
    candidate = Path(requested)
    if not candidate.is_absolute():
        candidate = root / candidate
    else:
        # Absolute paths are accepted only if they are already inside this user's root.
        candidate = candidate
    try:
        resolved = candidate.resolve(strict=False)
        resolved.relative_to(root)
    except (ValueError, OSError):
        raise HTTPException(status_code=403, detail="Path is outside your workspace")
    # Reject existing symlink components that resolve outside the workspace.
    cur = root
    try:
        rel = resolved.relative_to(root)
        for part in rel.parts:
            cur = cur / part
            if cur.is_symlink():
                cur.resolve().relative_to(root)
    except (ValueError, OSError):
        raise HTTPException(status_code=403, detail="Unsafe symlink path")
    return resolved