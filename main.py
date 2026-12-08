import os, shutil
from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Form, WebSocket
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from .config import firebase_config, WORKSPACE_ROOT, MAX_UPLOAD_MB
from .auth import current_user, websocket_user
from .security import safe_path, user_root
from . import filesystem as fs
from .packages import detect
from .processes import system_info, processes
from .terminal import serve_terminal, _sessions

app=FastAPI(title="MyTermux API", version="1.0.0")
class WriteBody(BaseModel):
    path:str
    content:str
class PathBody(BaseModel):
    path:str
class ExtractBody(BaseModel):
    archive:str
    destination:str="."

@app.on_event("startup")
def startup():
    WORKSPACE_ROOT.mkdir(parents=True,exist_ok=True)

@app.get("/health")
def health(): return {"status":"ok","service":"mytermux"}

@app.get("/api/firebase-config")
def get_firebase_config():
    cfg=firebase_config()
    return {"config":cfg,"configured":bool(cfg["apiKey"] and cfg["projectId"])}

@app.get("/api/me")
async def me(user=Depends(current_user)):
    user_root(user["uid"])
    return {"uid":user["uid"],"email":user.get("email"),"email_verified":user.get("email_verified",False)}

@app.get("/api/system")
async def system(user=Depends(current_user)):
    return system_info(len(_sessions.get(user["uid"],set())))

@app.get("/api/files")
async def files(path:str=".",user=Depends(current_user)):
    return fs.list_files(user["uid"],path)

@app.get("/api/file")
async def file(path:str,user=Depends(current_user)):
    return fs.read_file(user["uid"],path)

@app.put("/api/file")
async def put_file(body:WriteBody,user=Depends(current_user)):
    return fs.write_file(user["uid"],body.path,body.content)

@app.delete("/api/file")
async def delete_file(path:str,user=Depends(current_user)):
    return fs.delete_path(user["uid"],path)

@app.post("/api/folder")
async def folder(body:PathBody,user=Depends(current_user)):
    return fs.make_folder(user["uid"],body.path)

@app.post("/api/upload")
async def upload(path:str=Form("."),upload:UploadFile=File(...),user=Depends(current_user)):
    return await fs.upload_file(user["uid"],path,upload,MAX_UPLOAD_MB*1024*1024)

@app.get("/api/download")
async def download(path:str,user=Depends(current_user)):
    p=safe_path(user["uid"],path)
    if not p.is_file(): raise HTTPException(404,"File not found")
    return FileResponse(p,filename=p.name)

@app.post("/api/extract")
async def extract(body:ExtractBody,user=Depends(current_user)):
    return fs.extract_zip(user["uid"],body.archive,body.destination)

@app.get("/api/packages")
async def packages(user=Depends(current_user)): return {"tools":detect()}

@app.get("/api/processes")
async def get_processes(user=Depends(current_user)): return {"processes":processes()}

@app.get("/api/environments")
async def environments(user=Depends(current_user)):
    import platform
    return {"primary_container":{"distribution":system_info()["platform"],"architecture":platform.machine()},
      "nested_containers":"Not enabled: Render does not guarantee privileged Docker, namespaces or nested container support.",
      "available_isolation":["per-user workspace path checks for file API"],
      "not_provided":["Android Termux","Android kernel/root","PRoot/chroot distributions"]}

@app.websocket("/ws/terminal")
async def terminal(ws:WebSocket):
    user=await websocket_user(ws)
    if not user: return
    await serve_terminal(ws,user["uid"])

frontend = os.path.join(os.path.dirname(os.path.dirname(__file__)),"frontend")
app.mount("/",StaticFiles(directory=frontend,html=True),name="frontend")