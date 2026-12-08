import zipfile
from fastapi import HTTPException
from backend import security, filesystem

def test_zip_extract(tmp_path, monkeypatch):
    monkeypatch.setattr(security, "WORKSPACE_ROOT", tmp_path)
    root=security.user_root("zip-user")
    z=root/"downloads"/"a.zip"
    with zipfile.ZipFile(z,"w") as f: f.writestr("hello.txt","world")
    filesystem.extract_zip("zip-user","downloads/a.zip","projects/out")
    assert (root/"projects/out/hello.txt").read_text()=="world"

def test_zip_slip_rejected(tmp_path, monkeypatch):
    monkeypatch.setattr(security, "WORKSPACE_ROOT", tmp_path)
    root=security.user_root("zip-bad")
    z=root/"downloads"/"bad.zip"
    with zipfile.ZipFile(z,"w") as f: f.writestr("../../escape.txt","bad")
    try: filesystem.extract_zip("zip-bad","downloads/bad.zip","projects/out")
    except HTTPException: return
    raise AssertionError("Zip traversal was not rejected")