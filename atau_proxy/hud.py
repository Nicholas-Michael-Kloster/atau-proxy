"""Self-contained, zero-CDN dark AMOLED Live HUD for atau-proxy.

Zero external scripts, fonts, stylesheets, or remote network URLs.
All rendering uses safe DOM textContent updates (no innerHTML injection).
"""

from __future__ import annotations

from html import escape


def render_hud_html(
    *,
    title: str = "Atau Proxy // Operational Metacognition HUD",
    default_tau: float = 0.16,
    default_kernel: str = "sharp",
) -> str:
    """Return a complete, self-contained, zero-CDN HTML5 dashboard document."""
    safe_title = escape(title)
    safe_kernel = escape(default_kernel)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{safe_title}</title>
<style>
:root {{
  --bg: #000000;
  --panel: #0a0d12;
  --panel-alt: #11161f;
  --border: #1e2736;
  --text: #e6edf3;
  --muted: #8b949e;
  --cyan: #38bdf8;
  --green: #22c55e;
  --amber: #f59e0b;
  --red: #ef4444;
  --mono: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  --sans: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
}}
* {{ box-sizing: border-box; }}
body {{
  margin: 0;
  background: var(--bg);
  color: var(--text);
  font-family: var(--sans);
  line-height: 1.45;
  padding: 16px;
}}
.shell {{
  max-width: 1180px;
  margin: 0 auto;
  display: grid;
  gap: 14px;
}}
header {{
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 10px;
  padding: 14px 16px;
  background: var(--panel);
  border: 1px solid var(--border);
  border-radius: 12px;
}}
h1 {{
  margin: 0;
  font-size: 1.15rem;
  letter-spacing: 0.02em;
}}
.subtitle {{
  color: var(--muted);
  font-family: var(--mono);
  font-size: 0.78rem;
}}
.pill {{
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 4px 10px;
  border-radius: 999px;
  font-family: var(--mono);
  font-size: 0.75rem;
  border: 1px solid var(--border);
  background: var(--panel-alt);
}}
.dot {{
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--green);
}}
.kpis {{
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
  gap: 12px;
}}
.card {{
  background: var(--panel);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 14px 16px;
}}
.kpi-label {{
  color: var(--muted);
  font-size: 0.75rem;
  text-transform: uppercase;
  letter-spacing: 0.06em;
}}
.kpi-value {{
  font-family: var(--mono);
  font-size: 1.55rem;
  font-weight: 700;
  margin-top: 4px;
}}
.kpi-sub {{
  color: var(--muted);
  font-family: var(--mono);
  font-size: 0.75rem;
  margin-top: 2px;
}}
.grid-2 {{
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
  gap: 12px;
}}
.section-title {{
  margin: 0 0 10px 0;
  font-size: 0.9rem;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--muted);
}}
.bar-track {{
  width: 100%;
  height: 14px;
  border-radius: 999px;
  background: var(--panel-alt);
  border: 1px solid var(--border);
  overflow: hidden;
  position: relative;
}}
.bar-fill {{
  height: 100%;
  background: linear-gradient(90deg, var(--cyan), var(--green));
  width: 0%;
  transition: width 220ms ease;
}}
.regime-row {{
  display: grid;
  grid-template-columns: 165px 1fr 48px;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
  font-family: var(--mono);
  font-size: 0.78rem;
}}
.badge {{
  display: inline-block;
  padding: 2px 8px;
  border-radius: 6px;
  font-family: var(--mono);
  font-size: 0.72rem;
  font-weight: 600;
  border: 1px solid transparent;
}}
.regime-SHARP_COMMIT {{ color: var(--green); border-color: rgba(34,197,94,0.4); background: rgba(34,197,94,0.12); }}
.regime-OPTIMAL_BREADTH {{ color: var(--cyan); border-color: rgba(56,189,248,0.4); background: rgba(56,189,248,0.12); }}
.regime-AMBIGUOUS_ESCALATE {{ color: var(--amber); border-color: rgba(245,158,11,0.4); background: rgba(245,158,11,0.12); }}
.regime-NOISE_ABSTAIN {{ color: var(--red); border-color: rgba(239,68,68,0.4); background: rgba(239,68,68,0.12); }}
.fill-SHARP_COMMIT {{ background: var(--green); }}
.fill-OPTIMAL_BREADTH {{ background: var(--cyan); }}
.fill-AMBIGUOUS_ESCALATE {{ background: var(--amber); }}
.fill-NOISE_ABSTAIN {{ background: var(--red); }}
.probe-form {{
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
}}
input, select, button {{
  background: var(--panel-alt);
  color: var(--text);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 8px 10px;
  font-family: var(--mono);
  font-size: 0.8rem;
}}
input[type="text"] {{ flex: 1 1 220px; }}
button {{
  cursor: pointer;
  background: #132238;
  border-color: var(--cyan);
  color: var(--cyan);
  font-weight: 600;
}}
button:hover {{ background: #19304f; }}
pre.probe-out {{
  margin: 10px 0 0 0;
  padding: 10px;
  background: #05070a;
  border: 1px solid var(--border);
  border-radius: 8px;
  font-family: var(--mono);
  font-size: 0.74rem;
  color: var(--cyan);
  overflow-x: auto;
  max-height: 180px;
}}
table {{
  width: 100%;
  border-collapse: collapse;
  font-family: var(--mono);
  font-size: 0.76rem;
}}
th, td {{
  text-align: left;
  padding: 8px 10px;
  border-bottom: 1px solid var(--border);
  white-space: nowrap;
}}
th {{
  color: var(--muted);
  font-weight: 600;
}}
.table-wrap {{
  overflow-x: auto;
}}
footer {{
  color: var(--muted);
  font-family: var(--mono);
  font-size: 0.72rem;
  text-align: center;
  padding: 6px;
}}
</style>
</head>
<body>
<div class="shell">
  <header>
    <div>
      <h1>ATAU PROXY // LIVE METACOGNITION HUD</h1>
      <div class="subtitle" id="meta-line">A_tau(p) &amp; K_phi(p) Section 8.3 Exact Tail-Mass Envelope | Zero-CDN Loopback</div>
    </div>
    <div style="display:flex;gap:8px;align-items:center;">
      <span class="pill"><span class="dot" id="status-dot"></span><span id="status-text">ONLINE</span></span>
      <button type="button" id="refresh-btn">Refresh</button>
    </div>
  </header>

  <section class="kpis">
    <div class="card">
      <div class="kpi-label">Recorded Turns</div>
      <div class="kpi-value" id="kpi-turns">0</div>
      <div class="kpi-sub" id="kpi-cap">ring buffer 0 / 100</div>
    </div>
    <div class="card">
      <div class="kpi-label">Mean A_tau Envelope</div>
      <div class="kpi-value" id="kpi-atau">-</div>
      <div class="kpi-sub" id="kpi-tau">tau = {default_tau}</div>
    </div>
    <div class="card">
      <div class="kpi-label">Mean K_phi ({safe_kernel})</div>
      <div class="kpi-value" id="kpi-kphi">-</div>
      <div class="kpi-sub" id="kpi-tail">mean tail mass = -</div>
    </div>
    <div class="card">
      <div class="kpi-label">Pigeonhole Certified</div>
      <div class="kpi-value" id="kpi-cert">-</div>
      <div class="kpi-sub">exact full-vocab A_tau</div>
    </div>
  </section>

  <section class="grid-2">
    <div class="card">
      <h2 class="section-title">K_phi Readiness &amp; Regime Distribution</h2>
      <div style="margin-bottom:12px;">
        <div style="display:flex;justify-content:space-between;font-family:var(--mono);font-size:0.76rem;margin-bottom:4px;">
          <span>Sharpness Readiness (Phi_4 lower bound)</span>
          <span id="readiness-pct">0.0%</span>
        </div>
        <div class="bar-track"><div class="bar-fill" id="readiness-bar"></div></div>
      </div>
      <div id="regime-bars"></div>
    </div>

    <div class="card">
      <h2 class="section-title">Interactive Section 8.3 Probe (/api/probe)</h2>
      <form class="probe-form" id="probe-form">
        <input type="text" id="probe-probs" value="0.65,0.20,0.10,0.05" aria-label="Probabilities">
        <input type="text" id="probe-tau" value="{default_tau}" style="width:74px;" aria-label="Tau threshold">
        <select id="probe-kernel" aria-label="Kernel">
          <option value="sharp" selected>sharp (Phi_4)</option>
          <option value="shannon">shannon</option>
          <option value="gini">gini</option>
          <option value="sqrt">sqrt</option>
        </select>
        <button type="submit">Probe</button>
      </form>
      <pre class="probe-out" id="probe-out">Submit comma-separated top-K probabilities to compute an exact Section 8.3 envelope.</pre>
    </div>
  </section>

  <section class="card">
    <h2 class="section-title">Recent Proxied Turns (Bounded Ring Buffer)</h2>
    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>Time (UTC)</th>
            <th>Model</th>
            <th>Tokens</th>
            <th>[A_tau min, max]</th>
            <th>Tail Mass</th>
            <th>[K_phi min, max]</th>
            <th>Cert</th>
            <th>Regime</th>
            <th>SHA-384 Receipt</th>
          </tr>
        </thead>
        <tbody id="turns-body">
          <tr><td colspan="9" style="color:var(--muted);">Waiting for proxied /v1/chat/completions traffic...</td></tr>
        </tbody>
      </table>
    </div>
  </section>

  <footer>Constitutional Axiom: measurement != evidence != belief update != action | advisory_only=true | external_actions=0</footer>
</div>

<script>
(function() {{
  const REGIMES = ["SHARP_COMMIT", "OPTIMAL_BREADTH", "AMBIGUOUS_ESCALATE", "NOISE_ABSTAIN"];

  function setText(id, text) {{
    const el = document.getElementById(id);
    if (el) el.textContent = String(text);
  }}

  function renderRegimeBars(counts, total) {{
    const host = document.getElementById("regime-bars");
    host.textContent = "";
    const denom = Math.max(1, total);
    REGIMES.forEach(function(name) {{
      const count = (counts && counts[name]) ? counts[name] : 0;
      const pct = Math.round((count / denom) * 100);
      const row = document.createElement("div");
      row.className = "regime-row";

      const lbl = document.createElement("span");
      lbl.className = "badge regime-" + name;
      lbl.textContent = name;

      const track = document.createElement("div");
      track.className = "bar-track";
      const fill = document.createElement("div");
      fill.className = "bar-fill fill-" + name;
      fill.style.width = pct + "%";
      track.appendChild(fill);

      const num = document.createElement("span");
      num.style.textAlign = "right";
      num.textContent = count + " (" + pct + "%)";

      row.appendChild(lbl);
      row.appendChild(track);
      row.appendChild(num);
      host.appendChild(row);
    }});
  }}

  function renderTurns(turns) {{
    const tbody = document.getElementById("turns-body");
    tbody.textContent = "";
    if (!turns || turns.length === 0) {{
      const tr = document.createElement("tr");
      const td = document.createElement("td");
      td.colSpan = 9;
      td.style.color = "var(--muted)";
      td.textContent = "Waiting for proxied /v1/chat/completions traffic...";
      tr.appendChild(td);
      tbody.appendChild(tr);
      return;
    }}
    turns.forEach(function(item) {{
      const tr = document.createElement("tr");
      const cells = [
        item.timestamp_utc || "-",
        item.model || "-",
        String(item.token_count ?? 0),
        "[" + Number(item.a_tau_min ?? 0).toFixed(2) + ", " + Number(item.a_tau_max ?? 0).toFixed(2) + "]",
        Number(item.tail_mass ?? 0).toFixed(4),
        "[" + Number(item.k_phi_min ?? 0).toFixed(4) + ", " + Number(item.k_phi_max ?? 0).toFixed(4) + "]",
        item.certifiable ? "EXACT" : "BOUNDED"
      ];
      cells.forEach(function(val) {{
        const td = document.createElement("td");
        td.textContent = val;
        tr.appendChild(td);
      }});
      const tdReg = document.createElement("td");
      const badge = document.createElement("span");
      const rName = item.regime || "AMBIGUOUS_ESCALATE";
      badge.className = "badge regime-" + rName;
      badge.textContent = rName;
      tdReg.appendChild(badge);
      tr.appendChild(tdReg);

      const tdSha = document.createElement("td");
      tdSha.textContent = (item.receipt_sha384 || "").slice(0, 16) + "...";
      tr.appendChild(tdSha);
      tbody.appendChild(tr);
    }});
  }}

  async function refresh() {{
    try {{
      const resp = await fetch("/api/metrics", {{ cache: "no-store" }});
      const data = await resp.json();
      const agg = data.aggregate || {{}};
      setText("status-text", "ONLINE");
      document.getElementById("status-dot").style.background = "var(--green)";
      setText("meta-line", "upstream=" + (data.upstream || "-") + " | tau=" + data.tau + " | kernel=" + data.kernel + " | Zero-CDN Loopback");
      setText("kpi-turns", agg.total_turns ?? 0);
      setText("kpi-cap", "ring buffer " + (data.recent_turns ? data.recent_turns.length : 0) + " / " + (data.buffer_capacity || 100));
      setText("kpi-tau", "tau = " + data.tau);

      if ((agg.total_turns || 0) > 0) {{
        setText("kpi-atau", "[" + Number(agg.mean_a_tau_min).toFixed(2) + ", " + Number(agg.mean_a_tau_max).toFixed(2) + "]");
        setText("kpi-kphi", Number(agg.mean_k_phi_min).toFixed(4));
        setText("kpi-tail", "mean tail mass = " + Number(agg.mean_tail_mass).toFixed(4));
        setText("kpi-cert", (Number(agg.certifiable_rate) * 100).toFixed(1) + "%");
        const readiness = Math.max(0, Math.min(100, Number(agg.mean_phi4_min || 0) * 100));
        setText("readiness-pct", readiness.toFixed(1) + "%");
        document.getElementById("readiness-bar").style.width = readiness.toFixed(1) + "%";
      }} else {{
        setText("kpi-atau", "-");
        setText("kpi-kphi", "-");
        setText("kpi-tail", "mean tail mass = -");
        setText("kpi-cert", "-");
        setText("readiness-pct", "0.0%");
        document.getElementById("readiness-bar").style.width = "0%";
      }}
      renderRegimeBars(agg.regime_counts || {{}}, agg.total_turns || 0);
      renderTurns(data.recent_turns || []);
    }} catch (err) {{
      setText("status-text", "OFFLINE");
      document.getElementById("status-dot").style.background = "var(--red)";
    }}
  }}

  document.getElementById("refresh-btn").addEventListener("click", refresh);
  document.getElementById("probe-form").addEventListener("submit", async function(ev) {{
    ev.preventDefault();
    const raw = document.getElementById("probe-probs").value;
    const probs = raw.split(",").map(function(x) {{ return parseFloat(x.trim()); }}).filter(function(x) {{ return Number.isFinite(x); }});
    const tau = parseFloat(document.getElementById("probe-tau").value);
    const kernel = document.getElementById("probe-kernel").value;
    try {{
      const resp = await fetch("/api/probe", {{
        method: "POST",
        headers: {{ "Content-Type": "application/json" }},
        body: JSON.stringify({{ probs: probs, tau: tau, kernel: kernel }})
      }});
      const body = await resp.json();
      setText("probe-out", JSON.stringify(body, null, 2));
    }} catch (err) {{
      setText("probe-out", "Probe error: " + String(err));
    }}
  }});

  refresh();
  setInterval(refresh, 2500);
}})();
</script>
</body>
</html>
"""
