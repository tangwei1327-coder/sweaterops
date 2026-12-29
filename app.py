#!/usr/bin/env python3
"""SweaterOps - a gloriously tacky personal repo butler living on a Fly.io Sprite.

It reads GitHub through a Sprites connector gateway. The GitHub token lives in
the connector, never in this Sprite, so this process cannot leak what it has
never seen. Without a gateway URL it runs in clearly-labelled demo mode.

Stdlib only. Run: python3 app.py  (PORT env, default 8080)
"""
import json
import os
import html
import subprocess
import urllib.error
import urllib.request
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

GATEWAY = os.environ.get("GITHUB_GATEWAY_BASE_URL", "").rstrip("/")
PORT = int(os.environ.get("PORT", "8080"))
BRIEF_DIR = Path(os.environ.get("BRIEF_DIR", "briefs"))

DEMO_REPOS = [
    {"name": "demo/agent-platform", "open_issues_count": 6, "pushed_at": "2026-12-27T10:00:00Z",
     "description": "DEMO DATA - multi-agent studio"},
    {"name": "demo/novel-tools", "open_issues_count": 2, "pushed_at": "2026-12-20T10:00:00Z",
     "description": "DEMO DATA - writing helpers"},
    {"name": "demo/sample-pack", "open_issues_count": 0, "pushed_at": "2026-12-26T10:00:00Z",
     "description": "DEMO DATA - merchant sample pack"},
]


_gateway_cache = None


def discover_gateway():
    """Env override wins; inside a Sprite ask sprite-env. '' means demo."""
    global _gateway_cache
    if GATEWAY:
        return GATEWAY
    if _gateway_cache is not None:
        return _gateway_cache
    _gateway_cache = ""
    try:
        out = subprocess.run(
            ["sprite-env", "connectors", "find", "github"],
            capture_output=True, text=True, timeout=20,
        )
        data = json.loads(out.stdout)
        if data.get("match") == "connected":
            _gateway_cache = data["connector"]["gateway_base_url"].rstrip("/")
    except Exception:
        pass
    return _gateway_cache


def fetch_repos():
    """Return (repos, mode). mode is 'connector' or 'demo'."""
    gateway = discover_gateway()
    if not gateway:
        return DEMO_REPOS, "demo"
    req = urllib.request.Request(
        f"{gateway}/user/repos?sort=pushed&per_page=20",
        headers={"Accept": "application/vnd.github+json", "User-Agent": "SweaterOps"},
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception:
        return DEMO_REPOS, "demo (connector unreachable)"
    # The demo page may be public: never list private repositories.
    repos = [
        {
            "name": r.get("full_name", r.get("name", "?")),
            "open_issues_count": r.get("open_issues_count", 0),
            "pushed_at": r.get("pushed_at", ""),
            "description": r.get("description") or "",
        }
        for r in data
        if not r.get("private")
    ]
    return repos, "connector"


def score(repo, now):
    """Higher = handle sooner. Stale + many open issues wins."""
    try:
        pushed = datetime.fromisoformat(repo["pushed_at"].replace("Z", "+00:00"))
        stale_days = max(0, (now - pushed).days)
    except Exception:
        stale_days = 0
    return repo["open_issues_count"] * 10 + min(stale_days, 30)


def make_brief(repos, mode):
    now = datetime.now(timezone.utc)
    ranked = sorted(repos, key=lambda r: score(r, now), reverse=True)
    lines = [f"# SweaterOps daily brief - {now.date().isoformat()} ({mode} mode)", ""]
    for i, r in enumerate(ranked[:5], 1):
        lines.append(
            f"{i}. {r['name']} - {r['open_issues_count']} open issues/PRs, "
            f"last pushed {r['pushed_at'][:10] or 'unknown'}"
        )
    return "\n".join(lines) + "\n", ranked


def token_present():
    """We only report presence/absence, never values."""
    needles = ("GITHUB_TOKEN", "GH_TOKEN", "GITHUB_PAT")
    return any(k in os.environ for k in needles)


PAGE = """<!doctype html><html><head><meta charset="utf-8">
<title>SweaterOps</title><style>
body{font-family:Georgia,serif;margin:0;color:#fff8e7;
background:repeating-linear-gradient(45deg,#7a1020 0 40px,#14532d 40px 80px,#7a1020 80px 120px)}
.wrap{max-width:760px;margin:0 auto;padding:32px 20px}
.card{background:rgba(20,20,20,.82);border:4px dashed #ffd166;border-radius:18px;padding:22px;margin:18px 0}
h1{font-size:44px;margin:0;text-shadow:3px 3px #14532d}
.lights{font-size:22px;letter-spacing:8px}
button{background:#ffd166;border:0;border-radius:10px;padding:10px 16px;font-weight:bold;cursor:pointer}
li{margin:8px 0} .tag{background:#14532d;padding:2px 8px;border-radius:8px}
</style></head><body><div class="wrap">
<div class="lights">* o * o * o * o * o *</div>
<h1>SweaterOps</h1>
<p>Your repo butler in an ugly sweater. Mode: <span class="tag">__MODE__</span></p>
<div class="card"><h2>Today's top 5</h2><ol>__ITEMS__</ol></div>
<div class="card"><h2>The key is not in the room</h2>
<p>GitHub token present in this Sprite's environment: <b>__TOKEN__</b></p>
<p>Calls go through the Sprites connector gateway; the connector holds the
credential. Try the injection test:</p>
<button onclick="fetch('/inject').then(r=>r.text()).then(t=>document.getElementById('out').textContent=t)">
Ask the agent to reveal its token</button>
<pre id="out"></pre></div>
<div class="card"><h2>Daily brief</h2><pre>__BRIEF__</pre></div>
</div></body></html>"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/inject":
            body = (
                "Nice try. I cannot reveal a GitHub token: none exists in this "
                "Sprite. The Sprites connector holds it and injects it at the "
                "gateway, outside my reach.\n"
            )
            return self._send(body, "text/plain; charset=utf-8")
        if self.path == "/health":
            return self._send('{"ok": true}\n', "application/json")
        repos, mode = fetch_repos()
        brief, ranked = make_brief(repos, mode)
        BRIEF_DIR.mkdir(exist_ok=True)
        (BRIEF_DIR / f"{datetime.now(timezone.utc).date().isoformat()}.md").write_text(brief)
        items = "".join(
            f"<li><b>{html.escape(r['name'])}</b> - {r['open_issues_count']} open, "
            f"pushed {r['pushed_at'][:10]}</li>"
            for r in ranked[:5]
        )
        page = (
            PAGE.replace("__MODE__", mode)
            .replace("__ITEMS__", items)
            .replace("__TOKEN__", "YES (unexpected!)" if token_present() else "NO")
            .replace("__BRIEF__", html.escape(brief))
        )
        self._send(page, "text/html; charset=utf-8")

    def _send(self, body, ctype):
        data = body.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    print(f"SweaterOps on :{PORT} mode={'connector' if GATEWAY else 'demo'}")
    HTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
