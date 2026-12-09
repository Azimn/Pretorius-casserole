"""Authenticated loopback text host with explicit browser rendering ACK.

A browser receipt confirms successful client DOM insertion, not human reading.
Only one local visitor session is supported by this construction candidate.
"""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Condition, Event, Thread, Lock
from pathlib import Path
import hmac
import json
import secrets
import uuid
from time import monotonic
from .journal import hash_text

PAGE = """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Pretorius Casserole</title>
<style>body{font:16px Georgia,serif;max-width:52rem;margin:2rem auto;padding:0 1rem;background:#f4efe4;color:#28221a}
h1{font-weight:normal}#history{min-height:15rem;border-top:1px solid #a69b83;padding:1rem 0;white-space:pre-wrap}
textarea{width:100%;box-sizing:border-box;font:inherit}button{font:inherit;padding:.5rem 1rem;margin:.4rem .3rem .4rem 0}
small{color:#605545}p{line-height:1.6}</style>
<h1>Doctor Septimus Pretorius</h1><small>Local construction candidate. Not release-qualified.</small>
<div id="history" role="log" aria-live="polite"></div>
<form id="form"><label for="message">Your message</label><textarea id="message" maxlength="800" required></textarea>
<button id="send">Speak</button></form>
<button id="quiet">Quiet</button><button id="resume">Resume</button><button id="save">Save</button>
<p id="status" role="status"></p><script src="/app.js"></script></html>"""

JS = """
const token=location.hash.slice(1); history.replaceState(null,'',location.pathname);
const log=document.querySelector('#history'), status=document.querySelector('#status'), send=document.querySelector('#send');
const api=async(path,body)=>{const r=await fetch(path,{method:body===undefined?'GET':'POST',headers:{'Authorization':'Bearer '+token,'Content-Type':'application/json'},body:body===undefined?undefined:JSON.stringify(body)});const x=await r.json();if(!r.ok)throw Error(x.error||'Request failed');return x;};
function line(who,text){let p=document.createElement('p');p.textContent=who+': '+text;log.appendChild(p);}
let busy=false;
document.querySelector('#message').oninput=e=>{api('/v1/presence',{typing:!!e.target.value.trim()}).catch(()=>{});};
document.querySelector('#form').onsubmit=async e=>{e.preventDefault();if(busy)return;const input=document.querySelector('#message'), text=input.value.trim();if(!text)return;busy=true;send.disabled=true;input.value='';api('/v1/presence',{typing:false}).catch(()=>{});line('Visitor',text);try{await api('/v1/events',{event_id:crypto.randomUUID(),text});status.textContent='Considering...';}catch(e){status.textContent=e.message;busy=false;send.disabled=false;}};
let seen=new Set();
async function poll(){try{const x=await api('/v1/events');if(x.pending&&!seen.has(x.pending.id)){seen.add(x.pending.id);line('Pretorius',x.pending.text);await api('/v1/receipts',{id:x.pending.id,hash:x.pending.hash});}
if(x.error){status.textContent=x.error;busy=false;send.disabled=false;}
else if(!x.busy){busy=false;send.disabled=false;status.textContent='Ready';}}catch(e){status.textContent=e.message;}}
setInterval(poll,500);
for(const command of ['quiet','resume','save'])document.querySelector('#'+command).onclick=async()=>{try{await api('/v1/control',{command});status.textContent=command;}catch(e){status.textContent=e.message;}};
poll();
"""

class Host:
    def __init__(self, service):
        self.service = service
        self.cond = Condition()
        self.busy = False
        self.pending = None
        self.acked = False
        self.error = None
        self.last_client = None
        self.typing = False
    def submit(self, event_id, text):
        with self.cond:
            if self.busy:
                raise RuntimeError("Conversation already in progress")
            self.busy, self.error = True, None
        def work():
            try:
                self.service.turn(text, self.sink, event_id)
            except Exception as exc:
                with self.cond:
                    self.error = type(exc).__name__ + ": turn not committed; inspect local status."
            finally:
                with self.cond:
                    self.busy, self.pending = False, None
        Thread(target=work, daemon=True).start()
    def sink(self, text):
        with self.cond:
            self.acked = False
            self.pending = {"id":str(uuid.uuid4()),"text":text,"hash":hash_text(text)}
            if not self.cond.wait_for(lambda:self.acked, timeout=20):
                raise RuntimeError("Browser receipt unknown")
    def receipt(self, value):
        with self.cond:
            if not self.pending or self.pending["id"] != value.get("id") or self.pending["hash"] != value.get("hash"):
                raise ValueError("Receipt does not match active output")
            self.acked = True
            self.cond.notify_all()
    def public(self):
        with self.cond:
            self.last_client=monotonic()
            return {"busy":self.busy,"pending":self.pending,"error":self.error}

def serve(service, port=8765):
    if not 1024 <= port <= 65535:
        raise ValueError("Invalid local port")
    token = secrets.token_urlsafe(32)
    host = Host(service)
    authority = "127.0.0.1:" + str(port)
    origin = "http://" + authority
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):
            pass
        def output(self, data, code=200, content_type="application/json; charset=utf-8"):
            raw = (json.dumps(data,ensure_ascii=False) if content_type.startswith("application/json") else data).encode()
            self.send_response(code)
            self.send_header("Content-Type",content_type)
            self.send_header("Content-Length",str(len(raw)))
            self.send_header("Cache-Control","no-store")
            self.send_header("X-Content-Type-Options","nosniff")
            self.send_header("Content-Security-Policy","default-src 'self'; style-src 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'")
            self.end_headers()
            self.wfile.write(raw)
        def valid(self, auth=True):
            return (self.headers.get("Host")==authority and
                    self.headers.get("Origin",origin)==origin and
                    (not auth or hmac.compare_digest(self.headers.get("Authorization",""),"Bearer "+token)))
        def do_GET(self):
            if not self.valid(self.path not in {"/","/app.js"}):
                return self.output({"error":"Unauthorized"},403)
            if self.path=="/": return self.output(PAGE,content_type="text/html; charset=utf-8")
            if self.path=="/app.js": return self.output(JS,content_type="text/javascript; charset=utf-8")
            if self.path=="/v1/events": return self.output(host.public())
            if self.path=="/v1/status": return self.output({"host":host.public(),"qualification":"unqualified"})
            return self.output({"error":"Not found"},404)
        def do_POST(self):
            if not self.valid(): return self.output({"error":"Unauthorized"},403)
            try:
                length=int(self.headers.get("Content-Length","0"))
                if not 0<length<=4096: raise ValueError("Invalid body")
                data=json.loads(self.rfile.read(length))
                if not isinstance(data,dict): raise ValueError("Expected object")
                if self.path=="/v1/events":
                    if set(data)!={"event_id","text"} or not isinstance(data["text"],str) or not 1<=len(data["text"].strip())<=800: raise ValueError("Invalid event")
                    host.submit(str(uuid.UUID(data["event_id"])),data["text"])
                elif self.path=="/v1/receipts": host.receipt(data)
                elif self.path=="/v1/presence":
                    if set(data)!={"typing"} or type(data["typing"]) is not bool: raise ValueError("Invalid presence")
                    with host.cond:
                        host.typing=data["typing"]
                        host.last_client=monotonic()
                elif self.path=="/v1/control":
                    with host.cond:
                        if host.busy: raise RuntimeError("Turn active")
                        command=data.get("command")
                        if command=="quiet": service.quiet=True
                        elif command=="resume": service.quiet=False
                        elif command=="save": service.save()
                        else: raise ValueError("Unknown command")
                else: return self.output({"error":"Not found"},404)
                return self.output({"ok":True})
            except (ValueError,TypeError,RuntimeError,KeyError):
                return self.output({"error":"Invalid or conflicting request"},409)
    stop=Event()
    def idle():
        while not stop.wait(30):
            with host.cond:
                if host.busy: continue
                host.busy=True
                attached=host.last_client is not None and monotonic()-host.last_client<5 and not host.typing
            try:
                service.pulse()
                if attached:
                    service.poll(host.sink)
            except Exception:
                with host.cond:
                    host.error="Idle activity suspended; inspect local status."
                return
            finally:
                with host.cond:
                    host.busy=False
                    host.pending=None
    server=ThreadingHTTPServer(("127.0.0.1",port),Handler)
    worker=Thread(target=idle)
    worker.start()
    print(origin+"/#"+token,flush=True)
    try:
        server.serve_forever()
    finally:
        stop.set()
        worker.join()
        server.server_close()
