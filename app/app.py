import os
import socket
import time
from flask import Flask, jsonify, render_template_string

app = Flask(__name__)
STARTED = time.time()

# CLOUD_NAME is set by the deploy scripts (aws-ec2, azure-vm, gcp-vm, oracle-vm, kubernetes, private-virtualbox ...)
CLOUDS = {
    "aws-ec2":    {"label": "AWS EC2",          "accent": "#ffb347"},
    "aws-lambda": {"label": "AWS Lambda",       "accent": "#ffb347"},
    "azure-vm":   {"label": "Azure",            "accent": "#4fc3f7"},
    "gcp-vm":     {"label": "Google Cloud",     "accent": "#81c784"},
    "oracle-vm":  {"label": "Oracle Cloud",     "accent": "#ff7a6b"},
    "kubernetes": {"label": "Kubernetes",       "accent": "#7c9cff"},
}

def where():
    name = os.getenv("CLOUD_NAME", "unknown")
    if name.startswith("private-"):
        return {"key": name, "label": "Private: " + name.split("-", 1)[1].title(), "accent": "#c49bff"}
    info = CLOUDS.get(name, {"label": name, "accent": "#9fb3c8"})
    return {"key": name, **info}

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Hybrid Cloud</title>
<style>
  :root { --accent: {{ w.accent }}; }
  * { box-sizing: border-box; margin: 0; }
  body {
    min-height: 100vh; overflow: hidden; color: #eef3fb;
    font-family: "Segoe UI", system-ui, -apple-system, sans-serif;
    background: linear-gradient(180deg, #0b1030 0%, #1b2a5e 45%, #5b4b8a 75%, #f2a07b 100%);
    display: grid; place-items: center; position: relative;
  }
  .stars { position: absolute; inset: 0; background-image:
      radial-gradient(1.5px 1.5px at 12% 18%, #fff, transparent),
      radial-gradient(1px 1px at 28% 8%, #fff, transparent),
      radial-gradient(1.5px 1.5px at 47% 22%, #fff, transparent),
      radial-gradient(1px 1px at 63% 12%, #fff, transparent),
      radial-gradient(1.5px 1.5px at 78% 26%, #fff, transparent),
      radial-gradient(1px 1px at 90% 9%, #fff, transparent),
      radial-gradient(1px 1px at 6% 40%, #fff, transparent),
      radial-gradient(1px 1px at 85% 44%, #fff, transparent);
    animation: twinkle 5s ease-in-out infinite alternate; }
  @keyframes twinkle { from { opacity: .45 } to { opacity: 1 } }
  .moon { position: absolute; top: 9%; right: 12%; width: 74px; height: 74px; border-radius: 50%;
    background: radial-gradient(circle at 35% 35%, #fffbe8, #f3e6b4 70%);
    box-shadow: 0 0 60px 18px rgba(255, 244, 200, .25); }
  .cloud { position: absolute; background: rgba(255,255,255,.14); border-radius: 100px; filter: blur(1px);
    animation: drift linear infinite; }
  .cloud::before, .cloud::after { content: ""; position: absolute; background: inherit; border-radius: 50%; }
  .c1 { top: 16%; left: -200px; width: 160px; height: 38px; animation-duration: 60s; }
  .c1::before { width: 70px; height: 70px; top: -34px; left: 24px; }
  .c1::after  { width: 52px; height: 52px; top: -22px; left: 82px; }
  .c2 { top: 30%; left: -300px; width: 220px; height: 48px; animation-duration: 90s; animation-delay: -30s; opacity: .7; }
  .c2::before { width: 90px; height: 90px; top: -44px; left: 34px; }
  .c2::after  { width: 66px; height: 66px; top: -28px; left: 116px; }
  @keyframes drift { to { transform: translateX(calc(100vw + 520px)); } }
  .hills { position: absolute; bottom: 0; left: 0; width: 100%; height: 34vh; }
  .card {
    position: relative; z-index: 2; width: min(92vw, 520px); padding: 34px 34px 28px;
    background: rgba(12, 18, 48, .55); backdrop-filter: blur(14px);
    border: 1px solid rgba(255,255,255,.16); border-radius: 22px;
    box-shadow: 0 24px 70px rgba(0,0,0,.45);
  }
  .tag { display: inline-flex; align-items: center; gap: 8px; font-size: 12px; letter-spacing: .14em;
    text-transform: uppercase; color: var(--accent); }
  .dot { width: 9px; height: 9px; border-radius: 50%; background: var(--accent);
    box-shadow: 0 0 0 0 var(--accent); animation: pulse 2s infinite; }
  @keyframes pulse { 70% { box-shadow: 0 0 0 10px transparent; } 100% { box-shadow: 0 0 0 0 transparent; } }
  h1 { margin: 14px 0 6px; font-size: clamp(28px, 6vw, 40px); font-weight: 700; letter-spacing: -.02em; }
  h1 span { color: var(--accent); }
  p.sub { color: #b8c4dc; line-height: 1.5; margin-bottom: 22px; }
  .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
  .cell { background: rgba(255,255,255,.06); border-radius: 12px; padding: 12px 14px; }
  .cell b { display: block; font-size: 11px; font-weight: 600; letter-spacing: .1em; text-transform: uppercase; color: #8fa1c4; margin-bottom: 4px; }
  .cell span { font-size: 15px; word-break: break-all; }
  .foot { margin-top: 18px; font-size: 13px; color: #8fa1c4; display: flex; justify-content: space-between; }
  .foot a { color: var(--accent); text-decoration: none; }
  .foot a:hover { text-decoration: underline; }
  @media (prefers-reduced-motion: reduce) { .cloud, .stars, .dot { animation: none; } }
</style>
</head>
<body>
  <div class="stars"></div>
  <div class="moon"></div>
  <div class="cloud c1"></div>
  <div class="cloud c2"></div>
  <svg class="hills" viewBox="0 0 1200 300" preserveAspectRatio="none" aria-hidden="true">
    <path d="M0,210 C150,120 280,170 420,130 C560,90 640,190 800,150 C940,115 1060,170 1200,120 L1200,300 L0,300 Z" fill="#2c2459" opacity=".9"/>
    <path d="M0,250 C180,190 320,240 500,205 C700,165 820,250 1000,215 C1100,196 1160,210 1200,200 L1200,300 L0,300 Z" fill="#161338"/>
  </svg>

  <main class="card">
    <div class="tag"><i class="dot"></i> Live &middot; healthy</div>
    <h1>Hybrid cloud, <span>running.</span></h1>
    <p class="sub">This page was served by your own pipeline: Git, Jenkins, Docker, then straight onto a server you chose.</p>
    <div class="grid">
      <div class="cell"><b>Running on</b><span>{{ w.label }}</span></div>
      <div class="cell"><b>Container</b><span>{{ host }}</span></div>
      <div class="cell"><b>Uptime</b><span id="up" data-start="{{ uptime }}">{{ uptime_text }}</span></div>
      <div class="cell"><b>Your time</b><span id="clock">&hellip;</span></div>
    </div>
    <div class="foot"><span>Port 8080</span><span><a href="/health">/health</a> &middot; <a href="/api">/api</a></span></div>
  </main>

<script>
  function fmt(s){ s=Math.floor(s); var h=Math.floor(s/3600), m=Math.floor(s%3600/60), x=s%60;
    return (h? h+"h ":"") + (h||m? m+"m ":"") + x+"s"; }
  var up = document.getElementById("up"), t0 = parseFloat(up.dataset.start), loaded = Date.now();
  function tick(){
    document.getElementById("clock").textContent = new Date().toLocaleTimeString();
    up.textContent = fmt(t0 + (Date.now()-loaded)/1000);
  }
  tick(); setInterval(tick, 1000);
</script>
</body>
</html>"""

def uptime_text(seconds):
    s = int(seconds)
    h, m, x = s // 3600, s % 3600 // 60, s % 60
    return (f"{h}h " if h else "") + (f"{m}m " if (h or m) else "") + f"{x}s"

@app.route("/")
def home():
    up = time.time() - STARTED
    return render_template_string(PAGE, w=where(), host=socket.gethostname(),
                                  uptime=up, uptime_text=uptime_text(up))

@app.route("/api")
def api():
    return jsonify(message="Hybrid cloud app is running", running_on=os.getenv("CLOUD_NAME", "unknown"))

@app.route("/health")
def health():
    return "ok"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
