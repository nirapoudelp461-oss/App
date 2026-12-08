import shutil, subprocess
TOOLS = ["bash","sh","zsh","fish","python3","pip3","node","npm","pnpm","yarn","php","composer",
"java","javac","mvn","gradle","gcc","g++","clang","make","cmake","ninja","gdb","go","rustc",
"cargo","ruby","gem","perl","lua","R","dart","swift","git","gh","curl","wget","aria2c","axel",
"nano","vim","nvim","micro","emacs","tmux","screen","shellcheck","shfmt","sqlite3","psql",
"mysql","redis-cli","ffmpeg","convert","pandoc","dot","rsync","rclone","tesseract","unzip","zip",
"7z","unrar","zstd","ping","ssh","scp","sftp","dig","nslookup","traceroute","ip","ss","jq","yq"]
def detect():
    result=[]
    for name in TOOLS:
        path=shutil.which(name)
        version=None
        if path:
            try:
                p=subprocess.run([name,"--version"],capture_output=True,text=True,timeout=2)
                version=(p.stdout or p.stderr).splitlines()[0][:140] if (p.stdout or p.stderr) else "Available"
            except Exception: version="Available (version flag unsupported)"
        result.append({"name":name,"installed":bool(path),"path":path,"version":version})
    return result