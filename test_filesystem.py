import os, tempfile
from pathlib import Path
from fastapi import HTTPException
from backend import security, filesystem

def test_workspace_and_file_roundtrip(tmp_path, monkeypatch):
    monkeypatch.setattr(security, "WORKSPACE_ROOT", tmp_path)
    filesystem.write_file("uid-one", "projects/demo.py", "print('ok')")
    assert filesystem.read_file("uid-one", "projects/demo.py")["content"] == "print('ok')"
    assert filesystem.list_files("uid-one", "projects")["items"][0]["name"] == "demo.py"

def test_workspace_isolation(tmp_path, monkeypatch):
    monkeypatch.setattr(security, "WORKSPACE_ROOT", tmp_path)
    filesystem.write_file("one", "home/a.txt", "secret")
    try:
        security.safe_path("two", "../" + str((tmp_path / str(abs(hash("one"))) / "home" / "a.txt")))
    except HTTPException:
        pass
    else:
        raise AssertionError("Path escape was not rejected")