import os, shutil, zipfile, tempfile
from pathlib import Path
from fastapi import HTTPException, UploadFile
from .security import safe_path, user_root

def list_files(uid, path="."):
    p = safe_path(uid, path)
    if not p.exists(): raise HTTPException(404, "Directory not found")
    if not p.is_dir(): raise HTTPException(400, "Path is not a directory")
    rows = []
    for x in sorted(p.iterdir(), key=lambda q: (not q.is_dir(), q.name.lower())):
        st = x.stat()
        rows.append({"name": x.name, "path": str(x.relative_to(user_root(uid))),
                     "type": "directory" if x.is_dir() else "file",
                     "size": st.st_size, "modified": st.st_mtime})
    return {"path": str(p.relative_to(user_root(uid))), "items": rows}

def read_file(uid, path):
    p = safe_path(uid, path)
    if not p.is_file(): raise HTTPException(404, "File not found")
    if p.stat().st_size > 2_000_000: raise HTTPException(413, "File is larger than 2 MB; download it instead")
    try: return {"path": str(p.relative_to(user_root(uid))), "content": p.read_text(encoding="utf-8")}
    except UnicodeDecodeError: raise HTTPException(415, "Binary files cannot be edited in the browser")

def write_file(uid, path, content):
    p = safe_path(uid, path)
    if p.exists() and p.is_dir(): raise HTTPException(400, "Cannot write to a directory")
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")
    return {"ok": True, "path": str(p.relative_to(user_root(uid)))}

def delete_path(uid, path):
    p = safe_path(uid, path)
    if p == user_root(uid): raise HTTPException(400, "Cannot delete workspace root")
    if not p.exists(): raise HTTPException(404, "Path not found")
    if p.is_dir(): shutil.rmtree(p)
    else: p.unlink()
    return {"ok": True}

def make_folder(uid, path):
    p = safe_path(uid, path); p.mkdir(parents=True, exist_ok=False)
    return {"ok": True, "path": str(p.relative_to(user_root(uid)))}

async def upload_file(uid, dest, upload: UploadFile, max_bytes):
    base = safe_path(uid, dest)
    if base.exists() and base.is_dir(): target = base / Path(upload.filename or "upload.bin").name
    else: target = base
    target = safe_path(uid, str(target))
    target.parent.mkdir(parents=True, exist_ok=True)
    data = await upload.read(max_bytes + 1)
    if len(data) > max_bytes: raise HTTPException(413, "Upload exceeds configured limit")
    target.write_bytes(data)
    return {"ok": True, "path": str(target.relative_to(user_root(uid))), "size": len(data)}

def extract_zip(uid, archive, destination):
    src = safe_path(uid, archive); dest = safe_path(uid, destination)
    if not src.is_file(): raise HTTPException(404, "Archive not found")
    dest.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(src) as z:
        for info in z.infolist():
            out = (dest / info.filename).resolve()
            try: out.relative_to(dest.resolve())
            except ValueError: raise HTTPException(400, "Unsafe archive path detected")
            if info.file_size > 100_000_000: raise HTTPException(413, "Archive member too large")
        z.extractall(dest)
    return {"ok": True, "destination": str(dest.relative_to(user_root(uid)))}