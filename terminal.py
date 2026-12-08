import os, pty, fcntl, termios, struct, select, signal, asyncio
from .config import ENABLE_TERMINAL, SINGLE_USER_MODE, TERMINAL_ALLOWED_UIDS
from .security import user_root
_sessions = {}

def terminal_allowed(uid):
    return ENABLE_TERMINAL and SINGLE_USER_MODE and uid in TERMINAL_ALLOWED_UIDS

async def serve_terminal(ws, uid):
    if not terminal_allowed(uid):
        await ws.close(code=4403, reason="Terminal disabled. Configure single-user mode and an allowed UID.")
        return
    await ws.accept()
    root=user_root(uid)
    pid, fd=pty.fork()
    if pid == 0:
        os.chdir(root)
        env=os.environ.copy()
        env.update({"HOME":str(root/"home"),"TERM":"xterm-256color","PS1":"\\u@mytermux:\\w$ "})
        os.execvpe("/bin/bash",["bash","--login","-i"],env)
    _sessions.setdefault(uid,set()).add(pid)
    async def reader():
        loop=asyncio.get_running_loop()
        while True:
            ready,_,_=select.select([fd],[],[],0.08)
            if ready:
                try: data=os.read(fd,4096)
                except OSError: break
                if not data: break
                await ws.send_bytes(data)
            await asyncio.sleep(0)
    task=asyncio.create_task(reader())
    try:
        while True:
            msg=await ws.receive()
            if msg.get("type")=="websocket.disconnect": break
            if msg.get("bytes") is not None:
                os.write(fd,msg["bytes"])
            elif msg.get("text"):
                import json
                obj=json.loads(msg["text"])
                if obj.get("type")=="resize":
                    rows=max(2,min(200,int(obj.get("rows",24))))
                    cols=max(2,min(400,int(obj.get("cols",80))))
                    fcntl.ioctl(fd,termios.TIOCSWINSZ,struct.pack("HHHH",rows,cols,0,0))
    except Exception: pass
    finally:
        task.cancel()
        try: os.kill(pid,signal.SIGHUP)
        except ProcessLookupError: pass
        try: os.close(fd)
        except OSError: pass
        _sessions.get(uid,set()).discard(pid)