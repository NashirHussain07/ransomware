from __future__ import annotations

import json
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import HTMLResponse


STATUS_PATH = Path("agent/runtime_status.json")
app = FastAPI(title="R-GUARD Agent Dashboard", version="0.1.0")


@app.get("/status")
def status() -> dict:
    if not STATUS_PATH.exists():
        return {"status": "starting", "message": "Agent has not published status yet"}
    try:
        return json.loads(STATUS_PATH.read_text(encoding="utf-8"))
    except Exception:
        return {"status": "error", "message": "Failed to parse status"}


@app.get("/", response_class=HTMLResponse)
def home() -> str:
    return """
<!doctype html>
<html>
  <head>
    <meta charset=\"utf-8\" />
    <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\" />
    <title>R-GUARD Agent Dashboard</title>
    <script src=\"https://cdn.tailwindcss.com\"></script>
  </head>
  <body class=\"bg-slate-50 text-slate-900\">
    <div class=\"mx-auto max-w-6xl p-6\">
      <h1 class=\"text-2xl font-semibold\">R-GUARD Agent Dashboard</h1>
      <p class=\"mt-1 text-sm text-slate-600\">Local endpoint telemetry, notifications, and attack actions</p>

      <div class=\"mt-4 grid grid-cols-1 gap-3 md:grid-cols-3\">
        <div class=\"rounded-xl border bg-white p-4\"><div class=\"text-xs uppercase text-slate-500\">Host</div><div id=\"host\" class=\"mt-1 text-lg font-semibold\">-</div></div>
        <div class=\"rounded-xl border bg-white p-4\"><div class=\"text-xs uppercase text-slate-500\">Last Risk</div><div id=\"risk\" class=\"mt-1 text-lg font-semibold\">-</div></div>
        <div class=\"rounded-xl border bg-white p-4\"><div class=\"text-xs uppercase text-slate-500\">Severity</div><div id=\"severity\" class=\"mt-1 text-lg font-semibold\">-</div></div>
      </div>

      <div class=\"mt-4 grid grid-cols-1 gap-3 lg:grid-cols-2\">
        <section class=\"rounded-xl border bg-white p-4\"><h2 class=\"font-semibold\">Recent Logs</h2><div id=\"logs\" class=\"mt-2 space-y-2 text-sm\"></div></section>
        <section class=\"rounded-xl border bg-white p-4\"><h2 class=\"font-semibold\">Notifications</h2><div id=\"notes\" class=\"mt-2 space-y-2 text-sm\"></div></section>
      </div>
    </div>

    <script>
      async function refresh() {
        try {
          const res = await fetch('/status');
          const data = await res.json();
          const verdict = data.last_verdict || {};
          document.getElementById('host').textContent = data.host || '-';
          document.getElementById('risk').textContent = verdict.risk_score ? `${(verdict.risk_score * 100).toFixed(1)}%` : '-';
          document.getElementById('severity').textContent = verdict.severity || 'normal';

          const logs = (data.logs || []).slice(0, 12).map((x) => `<div class=\"rounded border p-2\">risk ${(100 * (x.risk || 0)).toFixed(1)}% | ${x.severity || 'normal'} | events ${x.events || 0}</div>`).join('');
          document.getElementById('logs').innerHTML = logs || '<div>No logs yet</div>';

          const notes = (data.notifications || []).slice(0, 12).map((n) => `<div class=\"rounded border p-2\">${n.level || 'info'}: ${n.message || ''}</div>`).join('');
          document.getElementById('notes').innerHTML = notes || '<div>No notifications yet</div>';
        } catch {
          document.getElementById('logs').innerHTML = '<div>Unable to load status</div>';
        }
      }
      refresh();
      setInterval(refresh, 5000);
    </script>
  </body>
</html>
"""
