import psutil, platform, shutil, os, subprocess
from .packages import detect
def system_info(active_sessions=0):
    disk=psutil.disk_usage(os.getenv("WORKSPACE_ROOT","/var/data/workspaces"))
    try:
        distro=open("/etc/os-release").read().splitlines()
        distro=next((x.split("=",1)[1].strip('"') for x in distro if x.startswith("PRETTY_NAME=")), platform.system())
    except Exception: distro=platform.system()
    tools=detect()
    def ver(cmd):
        if not shutil.which(cmd): return None
        try:
            p=subprocess.run([cmd,"--version"],capture_output=True,text=True,timeout=2)
            return (p.stdout or p.stderr).splitlines()[0][:100]
        except Exception: return "Installed"
    return {"platform":distro,"architecture":platform.machine(),"python":platform.python_version(),
      "node":ver("node"),"git":ver("git"),"cpu_percent":psutil.cpu_percent(interval=0.15),
      "memory":{"total":psutil.virtual_memory().total,"used":psutil.virtual_memory().used,"percent":psutil.virtual_memory().percent},
      "disk":{"total":disk.total,"used":disk.used,"free":disk.free,"percent":disk.percent},
      "process_count":len(psutil.pids()),"active_sessions":active_sessions,
      "workspace_root":os.getenv("WORKSPACE_ROOT","/var/data/workspaces"),
      "persistent_path_exists":os.path.isdir(os.getenv("WORKSPACE_ROOT","/var/data/workspaces")),
      "installed_tool_count":sum(1 for x in tools if x["installed"])}
def processes():
    out=[]
    for p in psutil.process_iter(["pid","name","username","status","cpu_percent","memory_info"]):
        try:
            i=p.info; out.append({"pid":i["pid"],"name":i["name"],"user":i["username"],"status":i["status"],
              "memory":i["memory_info"].rss if i["memory_info"] else 0})
        except (psutil.NoSuchProcess,psutil.AccessDenied): pass
    return out