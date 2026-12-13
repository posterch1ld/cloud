import json
import os
import socket
import threading
import time
import urllib.request

from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)
STARTED = time.time()

ROLE = os.getenv("ROLE", "public")                 # public | private
CLOUD_NAME = os.getenv("CLOUD_NAME", "unknown")
PUBLIC_URL = os.getenv("PUBLIC_URL", "").strip()   # private side: where to send heartbeats
TOKEN = os.getenv("HEARTBEAT_TOKEN", "change-me")  # shared secret for heartbeats

LABELS = {
    "aws-ec2": ("AWS EC2", "#ffb347"), "aws-lambda": ("AWS Lambda", "#ffb347"),
    "azure-vm": ("Azure", "#4fc3f7"), "gcp-vm": ("Google Cloud", "#81c784"),
    "oracle-vm": ("Oracle Cloud", "#ff7a6b"), "kubernetes": ("Kubernetes", "#7c9cff"),
}

def where():
    if CLOUD_NAME.startswith("private-"):
        return "Private: " + CLOUD_NAME.split("-", 1)[1].title(), "#c49bff"
    return LABELS.get(CLOUD_NAME, (CLOUD_NAME, "#9fb3c8"))

# ---------- public side state: what the private site last told us ----------
PRIVATE = {"last_seen": None, "addr": None, "site": None}
LOCK = threading.Lock()

# ---------- private side state: result of our last heartbeat ----------
HB = {"ok": None, "time": None, "error": ""}

def my_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))          # no packet is sent, just picks the outgoing interface
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return socket.gethostbyname(socket.gethostname())

def heartbeat_loop():
    url = PUBLIC_URL.rstrip("/") + "/api/heartbeat"
    while True:
        try:
            body = json.dumps({"site": CLOUD_NAME, "addr": my_ip()}).encode()
            req = urllib.request.Request(url, data=body, method="POST",
                                         headers={"Content-Type": "application/json", "X-Token": TOKEN})
            urllib.request.urlopen(req, timeout=5).read()
            HB.update(ok=True, time=time.time(), error="")
        except Exception as e:
            HB.update(ok=False, time=time.time(), error=str(e)[:120])
        time.sleep(10)

if ROLE == "private" and PUBLIC_URL:
    threading.Thread(target=heartbeat_loop, daemon=True).start()

PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Hybrid Cloud</title>
<style>
  :root { --accent: {{ accent }}; }
  * { box-sizing: border-box; margin: 0; }
  body { min-height: 100vh; overflow: hidden; color: #eef3fb; display: grid; place-items: center; position: relative;
    font-family: "Segoe UI", system-ui, -apple-system, sans-serif;
    background: linear-gradient(180deg, #0b1030 0%, #1b2a5e 45%, #5b4b8a 75%, #f2a07b 100%); }
  body.private { background: linear-gradient(180deg, #120a26 0%, #2b1b57 50%, #52337e 78%, #b86f9a 100%); }
  .stars { position: absolute; inset: 0; background-image:
      radial-gradient(1.5px 1.5px at 12% 18%, #fff, transparent), radial-gradient(1px 1px at 28% 8%, #fff, transparent),
      radial-gradient(1.5px 1.5px at 47% 22%, #fff, transparent), radial-gradient(1px 1px at 63% 12%, #fff, transparent),
      radial-gradient(1.5px 1.5px at 78% 26%, #fff, transparent), radial-gradient(1px 1px at 90% 9%, #fff, transparent);
    animation: twinkle 5s ease-in-out infinite alternate; }
  @keyframes twinkle { from { opacity: .45 } to { opacity: 1 } }
  .moon { position: absolute; top: 8%; right: 12%; width: 70px; height: 70px; border-radius: 50%;
    background: radial-gradient(circle at 35% 35%, #fffbe8, #f3e6b4 70%); box-shadow: 0 0 60px 18px rgba(255,244,200,.22); }
  .hills { position: absolute; bottom: 0; left: 0; width: 100%; height: 30vh; }
  .card { position: relative; z-index: 2; width: min(92vw, 540px); padding: 30px 32px 24px;
    background: rgba(12,18,48,.58); backdrop-filter: blur(14px); border: 1px solid rgba(255,255,255,.16);
    border-radius: 22px; box-shadow: 0 24px 70px rgba(0,0,0,.45); }
  .tag { display: inline-flex; align-items: center; gap: 8px; font-size: 12px; letter-spacing: .14em; text-transform: uppercase; color: var(--accent); }
  .dot { width: 9px; height: 9px; border-radius: 50%; background: var(--accent); animation: pulse 2s infinite; }
  @keyframes pulse { 0% { box-shadow: 0 0 0 0 var(--accent); } 70% { box-shadow: 0 0 0 10px transparent; } 100% { box-shadow: 0 0 0 0 transparent; } }
  h1 { margin: 12px 0 6px; font-size: clamp(26px, 6vw, 38px); letter-spacing: -.02em; }
  h1 span { color: var(--accent); }
  p.sub { color: #b8c4dc; line-height: 1.5; margin-bottom: 18px; font-size: 14px; }
  .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
  .cell { background: rgba(255,255,255,.06); border-radius: 12px; padding: 10px 13px; }
  .cell b, .panel b { display: block; font-size: 11px; font-weight: 600; letter-spacing: .1em; text-transform: uppercase; color: #8fa1c4; margin-bottom: 4px; }
  .cell span { font-size: 15px; word-break: break-all; }
  .panel { margin-top: 12px; background: rgba(255,255,255,.07); border-radius: 12px; padding: 12px 14px; }
  .row { display: flex; align-items: center; gap: 10px; font-size: 15px; }
  .lamp { width: 10px; height: 10px; border-radius: 50%; background: #6b7894; flex: none; }
  .lamp.on { background: #6ee7a0; box-shadow: 0 0 10px #6ee7a0; } .lamp.off { background: #ff7a6b; }
  button { margin-top: 10px; background: transparent; color: var(--accent); border: 1px solid var(--accent);
    border-radius: 9px; padding: 7px 12px; font: inherit; font-size: 13px; cursor: pointer; }
  button:hover { background: rgba(255,255,255,.08); }
  #probe { margin-top: 8px; font-size: 13px; color: #b8c4dc; min-height: 18px; }
  .foot { margin-top: 16px; font-size: 13px; color: #8fa1c4; display: flex; justify-content: space-between; }
  .foot a { color: var(--accent); text-decoration: none; }
</style></head>
<body class="{{ role }}">
  <div class="stars"></div><div class="moon"></div>
  <svg class="hills" viewBox="0 0 1200 300" preserveAspectRatio="none" aria-hidden="true">
    <path d="M0,210 C150,120 280,170 420,130 C560,90 640,190 800,150 C940,115 1060,170 1200,120 L1200,300 L0,300 Z" fill="#2c2459" opacity=".9"/>
    <path d="M0,250 C180,190 320,240 500,205 C700,165 820,250 1000,215 C1100,196 1160,210 1200,200 L1200,300 L0,300 Z" fill="#161338"/>
  </svg>
  <main class="card">
  {% if role == "public" %}
    <div class="tag"><i class="dot"></i> Public site &middot; live</div>
    <h1>Hybrid cloud, <span>running.</span></h1>
    <p class="sub">The public half of the system. It can be reached from the internet, but it can never reach into the private side.</p>
    <div class="grid">
      <div class="cell"><b>Running on</b><span>{{ label }}</span></div>
      <div class="cell"><b>Container</b><span>{{ host }}</span></div>
      <div class="cell"><b>Uptime</b><span id="up" data-start="{{ uptime }}">&hellip;</span></div>
      <div class="cell"><b>Your time</b><span id="clock">&hellip;</span></div>
    </div>
    <div class="panel">
      <b>Private site</b>
      <div class="row"><i class="lamp" id="lamp"></i><span id="pstate">Waiting for the private site&hellip;</span></div>
      <button id="btn">Try to reach it from here</button>
      <div id="probe"></div>
    </div>
  {% else %}
    <div class="tag"><i class="dot"></i> Private site &middot; sealed</div>
    <h1>Private cloud, <span>sealed.</span></h1>
    <p class="sub">The private half. It calls out to the public site, and nothing from the internet can call in.</p>
    <div class="grid">
      <div class="cell"><b>Running on</b><span>{{ label }}</span></div>
      <div class="cell"><b>Container</b><span>{{ host }}</span></div>
      <div class="cell"><b>Uptime</b><span id="up" data-start="{{ uptime }}">&hellip;</span></div>
      <div class="cell"><b>Public site</b><span>{{ public_url or "not set" }}</span></div>
    </div>
    <div class="panel">
      <b>Heartbeat to public site</b>
      <div class="row"><i class="lamp" id="lamp"></i><span id="pstate">&hellip;</span></div>
    </div>
  {% endif %}
    <div class="foot"><span>Port 8080</span><span><a href="/health">/health</a> &middot; <a href="/api/status">/api/status</a></span></div>
  </main>
<script>
  function fmt(s){ s=Math.floor(s); var h=Math.floor(s/3600), m=Math.floor(s%3600/60), x=s%60;
    return (h? h+"h ":"") + (h||m? m+"m ":"") + x+"s"; }
  var up = document.getElementById("up"), t0 = parseFloat(up.dataset.start), loaded = Date.now();
  var clock = document.getElementById("clock");
  setInterval(function(){ up.textContent = fmt(t0 + (Date.now()-loaded)/1000); if (clock) clock.textContent = new Date().toLocaleTimeString(); }, 1000);
  var lamp = document.getElementById("lamp"), pstate = document.getElementById("pstate");
  function poll(){
    fetch("/api/status").then(function(r){ return r.json(); }).then(function(d){
      if (d.role === "public") {
        if (d.private_seen_ago !== null && d.private_seen_ago < 30) {
          lamp.className = "lamp on";
          pstate.textContent = "Connected · last seen " + Math.floor(d.private_seen_ago) + "s ago · " + d.private_addr;
        } else if (d.private_seen_ago !== null) {
          lamp.className = "lamp off"; pstate.textContent = "Lost · last seen " + Math.floor(d.private_seen_ago) + "s ago";
        } else { lamp.className = "lamp"; pstate.textContent = "Waiting for the private site…"; }
      } else {
        if (d.heartbeat === true) { lamp.className = "lamp on"; pstate.textContent = "OK · " + Math.floor(d.heartbeat_ago) + "s ago"; }
        else if (d.heartbeat === false) { lamp.className = "lamp off"; pstate.textContent = "Failed · " + d.error; }
        else { lamp.className = "lamp"; pstate.textContent = "Not started" + (d.public_url ? "" : " (PUBLIC_URL not set)"); }
      }
    }).catch(function(){});
  }
  poll(); setInterval(poll, 3000);
  var btn = document.getElementById("btn");
  if (btn) btn.onclick = function(){
    var out = document.getElementById("probe"); out.textContent = "Trying to connect to the private site…";
    fetch("/api/probe").then(function(r){ return r.json(); }).then(function(d){ out.textContent = d.message; });
  };
</script></body></html>"""

@app.route("/")
def home():
    label, accent = where()
    return render_template_string(PAGE, role=ROLE, label=label, accent=accent, host=socket.gethostname(),
                                  uptime=time.time() - STARTED, public_url=PUBLIC_URL)

@app.route("/api")
def api():
    return jsonify(message="Hybrid cloud app is running", role=ROLE, running_on=CLOUD_NAME)

@app.route("/api/status")
def status():
    now = time.time()
    if ROLE == "public":
        with LOCK:
            seen = PRIVATE["last_seen"]
            return jsonify(role="public", running_on=CLOUD_NAME,
                           private_seen_ago=None if seen is None else now - seen,
                           private_addr=PRIVATE["addr"], private_site=PRIVATE["site"])
    return jsonify(role="private", running_on=CLOUD_NAME, public_url=PUBLIC_URL, heartbeat=HB["ok"],
                   heartbeat_ago=None if HB["time"] is None else now - HB["time"], error=HB["error"])

# ---- private -> public: allowed. The private site calls this. ----
@app.route("/api/heartbeat", methods=["POST"])
def heartbeat():
    if ROLE != "public":
        return jsonify(error="not a public site"), 404
    if request.headers.get("X-Token") != TOKEN:
        return jsonify(error="bad token"), 403
    data = request.get_json(silent=True) or {}
    with LOCK:
        PRIVATE.update(last_seen=time.time(), addr=str(data.get("addr", ""))[:64], site=str(data.get("site", ""))[:64])
    return jsonify(ok=True)

# ---- public -> private: must fail. The public site tries and reports the result. ----
@app.route("/api/probe")
def probe():
    if ROLE != "public":
        return jsonify(message="Only the public site probes."), 404
    with LOCK:
        addr = PRIVATE["addr"]
    if not addr:
        return jsonify(message="The private site hasn't reported an address yet.")
    try:
        socket.create_connection((addr, 8080), timeout=3).close()
        return jsonify(reachable=True, message="REACHABLE: " + addr + ":8080 answered. The private site is exposed. Check your firewall!")
    except Exception as e:
        return jsonify(reachable=False, message="BLOCKED: " + addr + ":8080 is not reachable from the public side (" + type(e).__name__ + "). As designed.")

@app.route("/health")
def health():
    return "ok"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
