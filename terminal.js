import { Terminal } from "https://cdn.jsdelivr.net/npm/xterm@5.3.0/+esm";
import { FitAddon } from "https://cdn.jsdelivr.net/npm/xterm-addon-fit@0.8.0/+esm";
let term, socket;
export function connectTerminal(token,onState){
 const host=document.getElementById("terminalHost"); host.innerHTML="";
 term=new Terminal({cursorBlink:true,convertEol:true,fontFamily:"'JetBrains Mono',monospace",fontSize:13,theme:{background:"#0b0d10",foreground:"#dce3e9",cursor:"#c4f06b",green:"#b7e47b"}});
 const fit=new FitAddon();term.loadAddon(fit);term.open(host);fit.fit();
 const proto=location.protocol==="https:"?"wss":"ws";
 socket=new WebSocket(`${proto}://${location.host}/ws/terminal?token=${encodeURIComponent(token)}`);
 socket.binaryType="arraybuffer";
 socket.onopen=()=>{onState("Connected");term.write("\r\n\x1b[32mConnected to remote Bash.\x1b[0m\r\n");socket.send(JSON.stringify({type:"resize",rows:term.rows,cols:term.cols}));};
 socket.onmessage=e=>{if(e.data instanceof ArrayBuffer)term.write(new Uint8Array(e.data));else term.write(e.data);};
 socket.onclose=e=>onState(e.code===4403?"Disabled / not authorized":"Disconnected");
 socket.onerror=()=>onState("Connection error");
 term.onData(data=>{if(socket.readyState===WebSocket.OPEN)socket.send(new TextEncoder().encode(data));});
 const resize=()=>{fit.fit();if(socket.readyState===WebSocket.OPEN)socket.send(JSON.stringify({type:"resize",rows:term.rows,cols:term.cols}));};
 window.addEventListener("resize",resize);
 return ()=>{window.removeEventListener("resize",resize);socket?.close();term?.dispose();};
}