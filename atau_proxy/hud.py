"""Self-contained, zero-CDN AMOLED 3-Pane Operational Metacognition Workbench HUD.

Zero external scripts, fonts, stylesheets, or remote network URLs.
All DOM mutations strictly use createElement and textContent (zero unsafe HTML
string injection).
"""

from __future__ import annotations

from html import escape


def render_hud_html(
    *,
    title: str = "Atau Proxy // Operational Metacognition Workbench",
    default_tau: float = 0.16,
    default_kernel: str = "sharp",
) -> str:
    """Return a complete, self-contained, zero-CDN HTML5 3-pane workbench document."""
    safe_title = escape(title)
    safe_kernel = escape(default_kernel)
    tau_str = f"{float(default_tau):g}"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="icon" href="data:,">
<title>{safe_title}</title>
<style>
:root {{
  --bg: #000000;
  --panel: #080b10;
  --panel-alt: #0f141d;
  --panel-elev: #141c28;
  --border: #1e293b;
  --border-strong: #2d3d55;
  --text: #e6edf3;
  --muted: #9aa4b2;
  --cyan: #38bdf8;
  --pink: #f472b6;
  --green: #22c55e;
  --amber: #f59e0b;
  --red: #ef4444;
  --mono: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  --sans: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
}}
* {{ box-sizing: border-box; }}
html, body {{
  margin: 0;
  padding: 0;
  background: var(--bg);
  color: var(--text);
  font-family: var(--sans);
  line-height: 1.5;
  min-height: 100vh;
}}
body {{
  padding: 12px 16px 18px 16px;
}}
.shell {{
  max-width: 1680px;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: 10px;
}}
.topbar {{
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  padding: 10px 14px;
  background: var(--panel);
  border: 1px solid var(--border);
  border-radius: 10px;
}}
.brand-group {{
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 240px;
}}
h1 {{
  margin: 0;
  font-size: 1.05rem;
  letter-spacing: 0.03em;
  font-weight: 700;
}}
.subtitle {{
  color: var(--muted);
  font-family: var(--mono);
  font-size: 0.74rem;
}}
.status-actions {{
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
}}
.pill {{
  display: inline-flex;
  align-items: center;
  gap: 6px;
  min-height: 36px;
  padding: 4px 10px;
  border-radius: 999px;
  font-family: var(--mono);
  font-size: 0.74rem;
  border: 1px solid var(--border);
  background: var(--panel-alt);
  color: var(--text);
}}
.dot {{
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--green);
  flex-shrink: 0;
}}
.kpi-strip {{
  display: grid;
  grid-template-columns: repeat(5, minmax(150px, 1fr));
  gap: 8px;
}}
.kpi-tile {{
  background: var(--panel);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 8px 12px;
  display: flex;
  flex-direction: column;
  gap: 2px;
}}
.kpi-label {{
  color: var(--muted);
  font-size: 0.69rem;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  font-weight: 600;
}}
.kpi-value {{
  font-family: var(--mono);
  font-size: 1.12rem;
  font-weight: 700;
  color: var(--text);
}}
.kpi-sub {{
  color: var(--muted);
  font-family: var(--mono);
  font-size: 0.71rem;
}}
.bar-track {{
  width: 100%;
  height: 8px;
  border-radius: 999px;
  background: var(--panel-alt);
  border: 1px solid var(--border);
  overflow: hidden;
  position: relative;
  margin-top: 4px;
}}
.bar-fill {{
  height: 100%;
  background: linear-gradient(90deg, var(--cyan), var(--green));
  width: 0%;
  transition: width 180ms ease;
}}
.mode-bar {{
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
  padding: 6px 10px;
  background: var(--panel);
  border: 1px solid var(--border);
  border-radius: 10px;
}}
.mode-tabs {{
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}}
button, select, input {{
  font-family: var(--mono);
  font-size: 0.78rem;
  color: var(--text);
  background: var(--panel-alt);
  border: 1px solid var(--border);
  border-radius: 8px;
}}
button {{
  cursor: pointer;
  padding: 0 14px;
  min-height: 44px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  font-weight: 600;
  transition: background 120ms ease, border-color 120ms ease, color 120ms ease;
}}
button:hover {{
  background: var(--panel-elev);
  border-color: var(--border-strong);
}}
button:focus-visible, input:focus-visible, select:focus-visible, tr:focus-visible {{
  outline: 2px solid var(--cyan);
  outline-offset: 1px;
}}
.btn-primary {{
  background: #0e2238;
  border-color: var(--cyan);
  color: var(--cyan);
}}
.btn-primary:hover {{
  background: #143252;
}}
.btn-accent {{
  background: #231122;
  border-color: var(--pink);
  color: var(--pink);
}}
.btn-accent:hover {{
  background: #331731;
}}
.mode-tab {{
  background: var(--panel-alt);
  border-color: #162030;
  color: var(--muted);
  min-width: 112px;
}}
.mode-tab:hover {{
  color: var(--text);
  background: var(--panel-alt);
  border-color: var(--border);
}}
.mode-tab.is-active {{
  background: #0e2238;
  border-color: var(--cyan);
  color: var(--cyan);
}}
.view-panel {{
  display: flex;
  flex-direction: column;
  gap: 10px;
}}
.is-hidden {{
  display: none !important;
}}
.filter-strip {{
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  background: var(--panel);
  border: 1px solid var(--border);
  border-radius: 10px;
}}
.regime-pills {{
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}}
.filter-pill {{
  min-height: 36px;
  padding: 0 10px;
  font-size: 0.72rem;
  border-radius: 999px;
  color: var(--muted);
  background: var(--panel-alt);
  border: 1px solid var(--border);
}}
.filter-pill.is-active {{
  color: var(--cyan);
  border-color: var(--cyan);
  background: #0e2238;
}}
.toggle-chip {{
  display: inline-flex;
  align-items: center;
  gap: 6px;
  min-height: 36px;
  padding: 0 10px;
  border-radius: 8px;
  border: 1px solid var(--border);
  background: var(--panel-alt);
  font-family: var(--mono);
  font-size: 0.74rem;
  color: var(--text);
  cursor: pointer;
  user-select: none;
}}
.toggle-chip input {{
  margin: 0;
  width: 15px;
  height: 15px;
  accent-color: var(--green);
}}
.search-input {{
  flex: 1 1 220px;
  min-height: 36px;
  padding: 6px 10px;
}}
.count-pill {{
  font-family: var(--mono);
  font-size: 0.74rem;
  color: var(--muted);
  margin-left: auto;
  white-space: nowrap;
}}
.workbench-layout {{
  display: grid;
  grid-template-columns: minmax(0, 1fr) 332px;
  gap: 10px;
  align-items: start;
}}
.workbench-layout.inspector-collapsed {{
  grid-template-columns: minmax(0, 1fr);
}}
.workbench-main {{
  display: flex;
  flex-direction: column;
  gap: 10px;
  min-width: 0;
}}
.pane {{
  background: var(--panel);
  border: 1px solid var(--border);
  border-radius: 10px;
  display: flex;
  flex-direction: column;
  min-width: 0;
  overflow: hidden;
}}
.pane-header {{
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  background: var(--panel-alt);
  border-bottom: 1px solid var(--border);
}}
.pane-title {{
  margin: 0;
  font-size: 0.78rem;
  font-family: var(--mono);
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--muted);
  font-weight: 700;
}}
.pane-meta {{
  font-family: var(--mono);
  font-size: 0.72rem;
  color: var(--muted);
}}
.table-scroll {{
  max-height: 290px;
  overflow: auto;
}}
table {{
  width: 100%;
  border-collapse: collapse;
  font-family: var(--mono);
  font-size: 0.75rem;
}}
thead th {{
  position: sticky;
  top: 0;
  z-index: 2;
  background: #0c1119;
  color: var(--muted);
  font-weight: 600;
  text-align: left;
  padding: 8px 9px;
  border-bottom: 1px solid var(--border-strong);
  white-space: nowrap;
}}
tbody td {{
  padding: 6px 9px;
  border-bottom: 1px solid #131b27;
  vertical-align: middle;
  white-space: nowrap;
}}
tbody tr.turn-row {{
  cursor: pointer;
  transition: background 100ms ease;
}}
tbody tr.turn-row:hover {{
  background: #0f1724;
}}
tbody tr.turn-row.is-selected {{
  background: #10243a;
}}
tbody tr.turn-row.tag-green td:first-child {{
  box-shadow: inset 3px 0 0 var(--green);
}}
tbody tr.turn-row.tag-amber td:first-child {{
  box-shadow: inset 3px 0 0 var(--amber);
}}
tbody tr.turn-row.tag-red td:first-child {{
  box-shadow: inset 3px 0 0 var(--red);
}}
.tag-btn {{
  min-height: 28px;
  min-width: 28px;
  padding: 0;
  border-radius: 999px;
  background: transparent;
  border: 1px solid var(--border);
}}
.tag-dot {{
  width: 10px;
  height: 10px;
  border-radius: 50%;
  display: inline-block;
  border: 1px solid var(--muted);
  background: transparent;
}}
.tag-dot.tag-green {{ background: var(--green); border-color: var(--green); }}
.tag-dot.tag-amber {{ background: var(--amber); border-color: var(--amber); }}
.tag-dot.tag-red {{ background: var(--red); border-color: var(--red); }}
.note-cell {{
  min-width: 165px;
}}
.note-input {{
  width: 100%;
  min-width: 145px;
  min-height: 30px;
  padding: 4px 8px;
  font-size: 0.72rem;
  background: #05080d;
  border: 1px solid #1a2433;
  border-radius: 6px;
  color: var(--text);
}}
.note-input:focus {{
  border-color: var(--cyan);
  background: #0a1019;
}}
.badge {{
  display: inline-block;
  padding: 2px 7px;
  border-radius: 6px;
  font-family: var(--mono);
  font-size: 0.70rem;
  font-weight: 700;
  border: 1px solid transparent;
}}
.regime-SHARP_COMMIT {{ color: var(--green); border-color: rgba(34,197,94,0.45); background: rgba(34,197,94,0.12); }}
.regime-OPTIMAL_BREADTH {{ color: var(--cyan); border-color: rgba(56,189,248,0.45); background: rgba(56,189,248,0.12); }}
.regime-AMBIGUOUS_ESCALATE {{ color: var(--amber); border-color: rgba(245,158,11,0.45); background: rgba(245,158,11,0.12); }}
.regime-NOISE_ABSTAIN {{ color: var(--red); border-color: rgba(239,68,68,0.45); background: rgba(239,68,68,0.12); }}
.cert-exact {{ color: var(--green); border-color: rgba(34,197,94,0.4); background: rgba(34,197,94,0.1); }}
.cert-bounded {{ color: var(--amber); border-color: rgba(245,158,11,0.4); background: rgba(245,158,11,0.1); }}
.detail-split {{
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
}}
.segmented {{
  display: inline-flex;
  gap: 4px;
  background: #05080d;
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 3px;
}}
.seg-btn {{
  min-height: 30px;
  padding: 0 10px;
  font-size: 0.72rem;
  border: 1px solid transparent;
  background: transparent;
  color: var(--muted);
  border-radius: 6px;
}}
.seg-btn.is-active {{
  background: #0e2238;
  border-color: var(--cyan);
  color: var(--cyan);
}}
.pane-body {{
  padding: 12px;
  min-height: 270px;
  max-height: 410px;
  overflow: auto;
  font-size: 0.82rem;
  line-height: 1.5;
}}
.kv-grid {{
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 6px 10px;
  margin-bottom: 10px;
}}
.kv-item {{
  background: var(--panel-alt);
  border: 1px solid var(--border);
  border-radius: 6px;
  padding: 6px 8px;
}}
.kv-k {{
  font-family: var(--mono);
  font-size: 0.67rem;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--muted);
}}
.kv-v {{
  font-family: var(--mono);
  font-size: 0.78rem;
  color: var(--text);
  word-break: break-word;
}}
.msg-list {{
  display: flex;
  flex-direction: column;
  gap: 8px;
}}
.msg-card {{
  background: #05080d;
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 8px 10px;
}}
.msg-role {{
  font-family: var(--mono);
  font-size: 0.69rem;
  text-transform: uppercase;
  color: var(--cyan);
  font-weight: 700;
  margin-bottom: 4px;
}}
.msg-text {{
  font-family: var(--sans);
  font-size: 0.84rem;
  white-space: pre-wrap;
  word-break: break-word;
  color: var(--text);
}}
pre.code-block {{
  margin: 0;
  padding: 10px;
  background: #04060a;
  border: 1px solid var(--border);
  border-radius: 8px;
  font-family: var(--mono);
  font-size: 0.73rem;
  line-height: 1.5;
  color: #b7e4fc;
  overflow: auto;
  white-space: pre-wrap;
  word-break: break-word;
}}
.token-step {{
  background: #05080d;
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 8px 10px;
  margin-bottom: 8px;
}}
.token-step-head {{
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 6px;
  margin-bottom: 6px;
  font-family: var(--mono);
  font-size: 0.74rem;
}}
.token-chip {{
  display: inline-block;
  padding: 1px 6px;
  border-radius: 4px;
  background: #132238;
  border: 1px solid var(--cyan);
  color: var(--text);
  font-weight: 700;
}}
.dist-row {{
  display: grid;
  grid-template-columns: 92px 1fr 56px;
  align-items: center;
  gap: 8px;
  margin-bottom: 5px;
  font-family: var(--mono);
  font-size: 0.72rem;
}}
.dist-tok {{
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  color: var(--text);
}}
.dist-track {{
  position: relative;
  height: 12px;
  border-radius: 4px;
  background: var(--panel-alt);
  border: 1px solid var(--border);
  overflow: hidden;
}}
.dist-fill {{
  height: 100%;
  background: var(--cyan);
}}
.dist-fill.above-tau {{
  background: var(--green);
}}
.tau-marker {{
  position: absolute;
  top: 0;
  bottom: 0;
  width: 2px;
  background: var(--pink);
  z-index: 2;
}}
.inspector-drawer {{
  background: var(--panel);
  border: 1px solid var(--border);
  border-radius: 10px;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}}
.inspector-drawer.is-collapsed {{
  display: none;
}}
.inspector-body {{
  padding: 12px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}}
.insp-list {{
  display: flex;
  flex-direction: column;
  gap: 6px;
}}
.insp-row {{
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
  padding: 6px 8px;
  background: var(--panel-alt);
  border: 1px solid var(--border);
  border-radius: 6px;
  font-family: var(--mono);
  font-size: 0.74rem;
}}
.insp-k {{
  color: var(--muted);
}}
.insp-v {{
  color: var(--text);
  font-weight: 600;
  text-align: right;
}}
.receipt-box {{
  background: #04060a;
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 8px;
  font-family: var(--mono);
  font-size: 0.69rem;
  color: var(--cyan);
  word-break: break-all;
  line-height: 1.45;
}}
.insp-actions {{
  display: flex;
  flex-direction: column;
  gap: 8px;
}}
.compare-controls {{
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(0, 1fr) auto;
  align-items: end;
  gap: 10px;
  padding: 12px;
  background: var(--panel);
  border: 1px solid var(--border);
  border-radius: 10px;
}}
.compare-field {{
  display: flex;
  flex-direction: column;
  gap: 4px;
  flex: 1 1 260px;
}}
.compare-field label {{
  font-family: var(--mono);
  font-size: 0.72rem;
  color: var(--muted);
  text-transform: uppercase;
}}
.compare-field select {{
  min-height: 44px;
  padding: 6px 10px;
}}
.delta-strip {{
  display: grid;
  grid-template-columns: repeat(4, minmax(170px, 1fr));
  gap: 10px;
}}
.delta-card {{
  background: var(--panel);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 10px 12px;
}}
.compare-grid {{
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
}}
.probe-grid {{
  display: grid;
  grid-template-columns: minmax(320px, 460px) minmax(0, 1fr);
  gap: 10px;
  align-items: start;
}}
.probe-form {{
  display: flex;
  flex-direction: column;
  gap: 10px;
}}
.field-row {{
  display: flex;
  flex-direction: column;
  gap: 4px;
}}
.field-row label {{
  font-family: var(--mono);
  font-size: 0.72rem;
  color: var(--muted);
  text-transform: uppercase;
}}
.field-row input, .field-row select {{
  min-height: 44px;
  padding: 8px 10px;
  width: 100%;
}}
.field-inline {{
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px;
}}
.mt-8 {{
  margin-top: 8px;
}}
.preset-row {{
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 6px;
}}
.preset-btn {{
  min-height: 44px;
  padding: 0 10px;
  font-size: 0.72rem;
  width: 100%;
}}
.probe-pane-body {{
  max-height: 540px;
}}
.empty-state {{
  color: var(--muted);
  font-family: var(--mono);
  font-size: 0.78rem;
  padding: 16px 8px;
}}
footer {{
  margin-top: 4px;
  padding: 10px 12px;
  background: var(--panel);
  border: 1px solid var(--border);
  border-radius: 10px;
  color: var(--muted);
  font-family: var(--mono);
  font-size: 0.71rem;
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: 8px;
}}
.wordmark {{
  color: var(--text);
  font-weight: 700;
}}
.nr-b {{ color: var(--cyan); }}
.nr-w {{ color: var(--text); }}
.nr-p {{ color: var(--pink); }}
@media (max-width: 1120px) {{
  .workbench-layout {{
    grid-template-columns: minmax(0, 1fr);
  }}
  .detail-split, .compare-grid, .probe-grid, .compare-controls {{
    grid-template-columns: minmax(0, 1fr);
  }}
  .kpi-strip {{
    grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  }}
  .delta-strip {{
    grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
  }}
}}
</style>
</head>
<body>
<div class="shell">
  <header class="topbar">
    <div class="brand-group">
      <h1>ATAU PROXY // LIVE METACOGNITION HUD</h1>
      <div class="subtitle" id="meta-line">Operational Metacognition Workbench | A_tau(p) &amp; K_phi(p) Section 8.3 Envelope | Zero-CDN Loopback</div>
    </div>
    <div class="status-actions">
      <span class="pill"><span class="dot" id="status-dot"></span><span id="status-text">ONLINE</span></span>
      <button type="button" id="refresh-btn" class="btn-primary">Refresh</button>
    </div>
  </header>

  <section class="kpi-strip" aria-label="Telemetry Summary">
    <div class="kpi-tile">
      <div class="kpi-label">Recorded Turns</div>
      <div class="kpi-value" id="kpi-turns">0</div>
      <div class="kpi-sub" id="kpi-cap">ring buffer 0 / 100</div>
    </div>
    <div class="kpi-tile">
      <div class="kpi-label">Mean A_tau Envelope</div>
      <div class="kpi-value" id="kpi-atau">-</div>
      <div class="kpi-sub" id="kpi-tau">tau = {tau_str}</div>
    </div>
    <div class="kpi-tile">
      <div class="kpi-label">Mean K_phi ({safe_kernel})</div>
      <div class="kpi-value" id="kpi-kphi">-</div>
      <div class="kpi-sub" id="kpi-tail">mean tail mass = -</div>
    </div>
    <div class="kpi-tile">
      <div class="kpi-label">Pigeonhole Certified</div>
      <div class="kpi-value" id="kpi-cert">-</div>
      <div class="kpi-sub">exact full-vocab A_tau</div>
    </div>
    <div class="kpi-tile">
      <div class="kpi-label">Sharpness Readiness (Phi_4)</div>
      <div class="kpi-value" id="readiness-pct">0.0%</div>
      <div class="bar-track"><div class="bar-fill" id="readiness-bar"></div></div>
    </div>
  </section>

  <nav class="mode-bar" aria-label="Primary Workbench Modes">
    <div class="mode-tabs" role="tablist">
      <button type="button" role="tab" id="tab-workbench" class="mode-tab is-active" data-mode="workbench" aria-selected="true">Workbench</button>
      <button type="button" role="tab" id="tab-compare" class="mode-tab" data-mode="compare" aria-selected="false">Compare</button>
      <button type="button" role="tab" id="tab-probe" class="mode-tab" data-mode="probe" aria-selected="false">Probe</button>
    </div>
    <div class="status-actions">
      <button type="button" id="toggle-inspector-btn" aria-expanded="true" aria-controls="inspector-drawer">Hide Inspector</button>
    </div>
  </nav>

  <main id="mode-workbench" class="view-panel">
    <section class="filter-strip" aria-label="Turn Filters">
      <div class="regime-pills" id="regime-pills" role="group" aria-label="Regime Filter">
        <button type="button" class="filter-pill is-active" data-regime="ALL">ALL</button>
        <button type="button" class="filter-pill" data-regime="SHARP_COMMIT">SHARP_COMMIT</button>
        <button type="button" class="filter-pill" data-regime="OPTIMAL_BREADTH">OPTIMAL_BREADTH</button>
        <button type="button" class="filter-pill" data-regime="AMBIGUOUS_ESCALATE">AMBIGUOUS_ESCALATE</button>
        <button type="button" class="filter-pill" data-regime="NOISE_ABSTAIN">NOISE_ABSTAIN</button>
      </div>
      <label class="toggle-chip" for="filter-cert-only">
        <input type="checkbox" id="filter-cert-only">
        <span>Certifiable Only</span>
      </label>
      <input type="text" id="filter-search" class="search-input" placeholder="Search model, prompt, response, note, SHA-384..." aria-label="Filter turns">
      <span class="count-pill" id="filter-count">Showing 0 of 0</span>
    </section>

    <div class="workbench-layout" id="workbench-layout">
      <div class="workbench-main">
        <section class="pane" aria-label="Master Turn Ledger">
          <div class="pane-header">
            <h2 class="pane-title">Proxied Turns Ledger (Master Table)</h2>
            <span class="pane-meta">Click row or use ArrowUp / ArrowDown | Tags &amp; Notes persist locally by SHA-384</span>
          </div>
          <div class="table-scroll">
            <table>
              <thead>
                <tr>
                  <th>#</th>
                  <th>Tag</th>
                  <th>Time (UTC)</th>
                  <th>Regime</th>
                  <th>[A_tau.min, A_tau.max]</th>
                  <th>K_phi</th>
                  <th>Certifiable</th>
                  <th>Note</th>
                </tr>
              </thead>
              <tbody id="turns-body">
                <tr><td colspan="8" class="empty-state">Waiting for proxied /v1/chat/completions traffic...</td></tr>
              </tbody>
            </table>
          </div>
        </section>

        <section class="detail-split" aria-label="Request and Response Detail Panes">
          <article class="pane">
            <div class="pane-header">
              <h2 class="pane-title">Request / Input</h2>
              <div class="segmented" role="group" aria-label="Request View Mode">
                <button type="button" class="seg-btn is-active" data-req-lens="pretty">Pretty</button>
                <button type="button" class="seg-btn" data-req-lens="raw">Raw</button>
              </div>
            </div>
            <div class="pane-body" id="detail-request">
              <div class="empty-state">Select a turn row to inspect model parameters and bounded prompt preview.</div>
            </div>
          </article>

          <article class="pane">
            <div class="pane-header">
              <h2 class="pane-title">Response / Telemetry</h2>
              <div class="segmented" role="group" aria-label="Response View Mode">
                <button type="button" class="seg-btn is-active" data-resp-lens="pretty">Pretty</button>
                <button type="button" class="seg-btn" data-resp-lens="raw">Raw</button>
                <button type="button" class="seg-btn" data-resp-lens="tokens">Tokens</button>
              </div>
            </div>
            <div class="pane-body" id="detail-response">
              <div class="empty-state">Select a turn row to inspect completion preview, token top-K distribution bars, or raw JSON.</div>
            </div>
          </article>
        </section>
      </div>

      <aside class="inspector-drawer" id="inspector-drawer" aria-label="Turn Inspector Drawer">
        <div class="pane-header">
          <h2 class="pane-title">Inspector</h2>
          <span class="pane-meta" id="insp-turn-id">No selection</span>
        </div>
        <div class="inspector-body" id="inspector-body">
          <div class="empty-state">Select any turn in the Master Table to inspect exact Section 8.3 bounds and SHA-384 receipt.</div>
        </div>
      </aside>
    </div>
  </main>

  <section id="mode-compare" class="view-panel is-hidden" aria-label="Side-by-Side Turn Compare">
    <div class="compare-controls">
      <div class="compare-field">
        <label for="compare-select-a">Turn A (Baseline)</label>
        <select id="compare-select-a"></select>
      </div>
      <div class="compare-field">
        <label for="compare-select-b">Turn B (Candidate)</label>
        <select id="compare-select-b"></select>
      </div>
      <button type="button" id="compare-swap-btn" class="btn-primary">Swap A / B</button>
    </div>

    <div class="delta-strip" id="compare-deltas">
      <div class="delta-card">
        <div class="kpi-label">Delta A_tau (B - A)</div>
        <div class="kpi-value" id="delta-atau">-</div>
        <div class="kpi-sub" id="delta-atau-sub">min / max shift</div>
      </div>
      <div class="delta-card">
        <div class="kpi-label">Delta K_phi (B - A)</div>
        <div class="kpi-value" id="delta-kphi">-</div>
        <div class="kpi-sub" id="delta-kphi-sub">lower / upper shift</div>
      </div>
      <div class="delta-card">
        <div class="kpi-label">Delta Tail Mass (B - A)</div>
        <div class="kpi-value" id="delta-tail">-</div>
        <div class="kpi-sub" id="delta-tail-sub">unobserved mass diff</div>
      </div>
      <div class="delta-card">
        <div class="kpi-label">Regime Transition</div>
        <div class="kpi-value" id="delta-regime">-</div>
        <div class="kpi-sub" id="delta-regime-sub">A -> B classification</div>
      </div>
    </div>

    <div class="compare-grid">
      <article class="pane">
        <div class="pane-header">
          <h2 class="pane-title" id="compare-title-a">Turn A</h2>
          <span class="pane-meta" id="compare-meta-a">-</span>
        </div>
        <div class="pane-body" id="compare-body-a">
          <div class="empty-state">Record at least one turn to inspect Turn A.</div>
        </div>
      </article>
      <article class="pane">
        <div class="pane-header">
          <h2 class="pane-title" id="compare-title-b">Turn B</h2>
          <span class="pane-meta" id="compare-meta-b">-</span>
        </div>
        <div class="pane-body" id="compare-body-b">
          <div class="empty-state">Record at least two turns to diff Turn A against Turn B.</div>
        </div>
      </article>
    </div>
  </section>

  <section id="mode-probe" class="view-panel is-hidden" aria-label="Interactive Distributional Gate Probe">
    <div class="probe-grid">
      <article class="pane">
        <div class="pane-header">
          <h2 class="pane-title">Distributional Gate Probe (/api/probe)</h2>
          <div class="segmented" role="group" aria-label="Probe Mode">
            <button type="button" class="seg-btn is-active" data-probe-mode="whitebox">Top-K Probs</button>
            <button type="button" class="seg-btn" data-probe-mode="blackbox">Thm-13 Samples</button>
          </div>
        </div>
        <div class="pane-body">
          <form class="probe-form" id="probe-form">
            <div id="probe-whitebox-fields">
              <div class="field-row">
                <label for="probe-probs">Top-K Probabilities (comma-separated)</label>
                <input type="text" id="probe-probs" value="0.65,0.20,0.10,0.05">
              </div>
              <div class="field-inline mt-8">
                <div class="field-row">
                  <label for="probe-tau">Threshold tau</label>
                  <input type="text" id="probe-tau" value="{tau_str}">
                </div>
                <div class="field-row">
                  <label for="probe-kernel">Kloster Kernel</label>
                  <select id="probe-kernel">
                    <option value="sharp" selected>sharp (Phi_4)</option>
                    <option value="shannon">shannon</option>
                    <option value="gini">gini</option>
                    <option value="sqrt">sqrt</option>
                  </select>
                </div>
              </div>
            </div>

            <div id="probe-blackbox-fields" class="is-hidden">
              <div class="field-row">
                <label for="probe-samples">Black-Box Samples (comma-separated)</label>
                <input type="text" id="probe-samples" value="Paris,Paris,Paris,Lyon,Paris">
              </div>
              <div class="field-inline mt-8">
                <div class="field-row">
                  <label for="probe-support">Support Size N</label>
                  <input type="text" id="probe-support" value="20000">
                </div>
                <div class="field-row">
                  <label for="probe-zalpha">Stopping z_alpha</label>
                  <input type="text" id="probe-zalpha" value="3.0">
                </div>
              </div>
            </div>

            <button type="submit" id="probe-submit-btn" class="btn-primary">Evaluate Section 8.3 Envelope</button>

            <div class="field-row">
              <label>Quick Presets</label>
              <div class="preset-row">
                <button type="button" class="preset-btn" data-preset="0.92,0.04,0.02,0.01">Sharp Commit</button>
                <button type="button" class="preset-btn" data-preset="0.42,0.28,0.18,0.07,0.03">Optimal Breadth</button>
                <button type="button" class="preset-btn" data-preset="0.22,0.20">Ambiguous Bounded</button>
                <button type="button" class="preset-btn" data-preset="0.10,0.10,0.10,0.10,0.10,0.10,0.10,0.10,0.10,0.10">Noise Abstain</button>
              </div>
            </div>
          </form>
        </div>
      </article>

      <article class="pane">
        <div class="pane-header">
          <h2 class="pane-title">Probe Envelope &amp; Distribution Geometry</h2>
          <span class="pane-meta" id="probe-source-note">Manual probe</span>
        </div>
        <div class="pane-body probe-pane-body">
          <div class="kv-grid" id="probe-summary-grid"></div>
          <div id="probe-bars"></div>
          <pre class="code-block" id="probe-out">Submit top-K probabilities or click "Send to Probe" from the Workbench Inspector.</pre>
        </div>
      </article>
    </div>
  </section>

  <footer>
    <span class="wordmark">Nuclide Research <span class="nr-b">|</span><span class="nr-w">|</span><span class="nr-p">|</span></span>
    <span>Constitutional Axiom: measurement != evidence != belief update != action | advisory_only=true | clinical_action_authorized=false | cure_claim=false | wet_lab_validation_required=true | sentience_claimed=false | zoe_clone_claimed=false | l5_agi_qualified=false</span>
  </footer>
</div>

<script>
(function() {{
  const STORAGE_KEY = "atau_proxy_workbench_meta_v1";
  const TAG_CYCLE = ["none", "green", "amber", "red"];
  const DEFAULT_TAU = {float(default_tau)};
  const DEFAULT_KERNEL = "{safe_kernel}";

  const state = {{
    mode: "workbench",
    inspectorOpen: true,
    regimeFilter: "ALL",
    certOnly: false,
    searchQuery: "",
    reqLens: "pretty",
    respLens: "pretty",
    probeMode: "whitebox",
    turns: [],
    filteredTurns: [],
    selectedReceipt: null,
    compareReceiptA: null,
    compareReceiptB: null,
    lastTurnsSig: "",
    metaMap: {{}},
    configTau: DEFAULT_TAU,
    configKernel: DEFAULT_KERNEL
  }};

  function loadMeta() {{
    try {{
      const raw = window.localStorage.getItem(STORAGE_KEY);
      if (!raw) return {{}};
      const parsed = JSON.parse(raw);
      return (parsed && typeof parsed === "object") ? parsed : {{}};
    }} catch (_err) {{
      return {{}};
    }}
  }}

  function saveMeta() {{
    try {{
      window.localStorage.setItem(STORAGE_KEY, JSON.stringify(state.metaMap));
    }} catch (_err) {{
      // Ignore storage quota or private-mode restrictions
    }}
  }}

  function getTurnMeta(receipt) {{
    if (!receipt) return {{ tag: "none", note: "" }};
    const item = state.metaMap[receipt];
    if (!item || typeof item !== "object") return {{ tag: "none", note: "" }};
    return {{
      tag: TAG_CYCLE.indexOf(item.tag) >= 0 ? item.tag : "none",
      note: typeof item.note === "string" ? item.note : ""
    }};
  }}

  function setTurnMeta(receipt, patch) {{
    if (!receipt) return;
    const prev = getTurnMeta(receipt);
    state.metaMap[receipt] = {{
      tag: patch.tag !== undefined ? patch.tag : prev.tag,
      note: patch.note !== undefined ? patch.note : prev.note
    }};
    saveMeta();
  }}

  function setText(id, text) {{
    const el = document.getElementById(id);
    if (el) el.textContent = String(text);
  }}

  function clearEl(el) {{
    while (el && el.firstChild) {{
      el.removeChild(el.firstChild);
    }}
  }}

  function mk(tag, className, text) {{
    const el = document.createElement(tag);
    if (className) el.className = className;
    if (text !== undefined && text !== null) el.textContent = String(text);
    return el;
  }}

  function fmtNum(v, digits) {{
    const n = Number(v);
    if (!Number.isFinite(n)) return "-";
    return n.toFixed(digits);
  }}

  function fmtSigned(v, digits) {{
    const n = Number(v);
    if (!Number.isFinite(n)) return "-";
    const sign = n > 0 ? "+" : "";
    return sign + n.toFixed(digits);
  }}

  function fmtTimeShort(iso) {{
    if (!iso || typeof iso !== "string") return "-";
    const idx = iso.indexOf("T");
    if (idx >= 0) {{
      return iso.slice(idx + 1).replace("Z", "");
    }}
    return iso;
  }}

  function turnKey(t) {{
    return String(t.receipt_sha384 || ("turn-" + (t.turn_id || 0)));
  }}

  function turnLabel(t) {{
    const id = t.turn_id != null ? "#" + t.turn_id : "#?";
    const model = t.model || "unknown";
    const regime = t.regime || "AMBIGUOUS_ESCALATE";
    const prompt = (t.request_preview && t.request_preview.summary) ? t.request_preview.summary.slice(0, 36) : "";
    return id + " | " + model + " | " + regime + (prompt ? " | " + prompt : "");
  }}

  function matchesFilters(turn) {{
    if (state.regimeFilter !== "ALL" && (turn.regime || "") !== state.regimeFilter) {{
      return false;
    }}
    if (state.certOnly && !turn.certifiable) {{
      return false;
    }}
    const q = state.searchQuery.trim().toLowerCase();
    if (!q) return true;
    const meta = getTurnMeta(turnKey(turn));
    const reqSummary = (turn.request_preview && turn.request_preview.summary) ? turn.request_preview.summary : "";
    const respText = (turn.response_preview && turn.response_preview.text) ? turn.response_preview.text : "";
    const haystack = [
      String(turn.turn_id || ""),
      String(turn.model || ""),
      String(turn.regime || ""),
      String(turn.receipt_sha384 || ""),
      reqSummary,
      respText,
      meta.tag,
      meta.note
    ].join(" ").toLowerCase();
    return haystack.indexOf(q) >= 0;
  }}

  function getSelectedTurn() {{
    if (!state.filteredTurns.length) return null;
    if (state.selectedReceipt) {{
      for (let i = 0; i < state.filteredTurns.length; i += 1) {{
        if (turnKey(state.filteredTurns[i]) === state.selectedReceipt) {{
          return state.filteredTurns[i];
        }}
      }}
    }}
    state.selectedReceipt = turnKey(state.filteredTurns[0]);
    return state.filteredTurns[0];
  }}

  function setMode(nextMode) {{
    state.mode = nextMode;
    const modes = ["workbench", "compare", "probe"];
    modes.forEach(function(m) {{
      const panel = document.getElementById("mode-" + m);
      const tab = document.getElementById("tab-" + m);
      const active = (m === nextMode);
      if (panel) panel.classList.toggle("is-hidden", !active);
      if (tab) {{
        tab.classList.toggle("is-active", active);
        tab.setAttribute("aria-selected", active ? "true" : "false");
      }}
    }});
    const inspBtn = document.getElementById("toggle-inspector-btn");
    if (inspBtn) {{
      inspBtn.classList.toggle("is-hidden", nextMode !== "workbench");
    }}
    if (nextMode === "compare") {{
      renderCompare();
    }}
  }}

  function applyInspectorVisibility() {{
    const layout = document.getElementById("workbench-layout");
    const drawer = document.getElementById("inspector-drawer");
    const btn = document.getElementById("toggle-inspector-btn");
    if (layout) layout.classList.toggle("inspector-collapsed", !state.inspectorOpen);
    if (drawer) drawer.classList.toggle("is-collapsed", !state.inspectorOpen);
    if (btn) {{
      btn.textContent = state.inspectorOpen ? "Hide Inspector" : "Show Inspector";
      btn.setAttribute("aria-expanded", state.inspectorOpen ? "true" : "false");
    }}
  }}

  function renderMasterTable(forceRender) {{
    const tbody = document.getElementById("turns-body");
    if (!tbody) return;

    // Never disrupt an active inline note edit during periodic polling
    const activeEl = document.activeElement;
    if (!forceRender && activeEl && activeEl.classList && activeEl.classList.contains("note-input")) {{
      return;
    }}

    state.filteredTurns = state.turns.filter(matchesFilters);
    setText("filter-count", "Showing " + state.filteredTurns.length + " of " + state.turns.length);

    clearEl(tbody);
    if (state.filteredTurns.length === 0) {{
      const tr = mk("tr");
      const td = mk("td", "empty-state");
      td.colSpan = 8;
      td.textContent = state.turns.length === 0
        ? "Waiting for proxied /v1/chat/completions traffic..."
        : "No turns match the active filter criteria.";
      tr.appendChild(td);
      tbody.appendChild(tr);
      renderSelectedDetails();
      return;
    }}

    const selected = getSelectedTurn();
    const selKey = selected ? turnKey(selected) : "";

    state.filteredTurns.forEach(function(turn, idx) {{
      const key = turnKey(turn);
      const meta = getTurnMeta(key);
      const tr = mk("tr", "turn-row");
      tr.tabIndex = 0;
      tr.setAttribute("data-receipt", key);
      if (meta.tag && meta.tag !== "none") {{
        tr.classList.add("tag-" + meta.tag);
      }}
      if (key === selKey) {{
        tr.classList.add("is-selected");
      }}

      // # column
      const tdId = mk("td", "", String(turn.turn_id != null ? turn.turn_id : (state.turns.length - idx)));
      tr.appendChild(tdId);

      // Color tag cycle column
      const tdTag = mk("td");
      const tagBtn = mk("button", "tag-btn");
      tagBtn.type = "button";
      tagBtn.setAttribute("aria-label", "Cycle color tag (" + meta.tag + ")");
      tagBtn.title = "Tag: " + meta.tag + " (click to cycle)";
      const dot = mk("span", "tag-dot" + (meta.tag !== "none" ? " tag-" + meta.tag : ""));
      tagBtn.appendChild(dot);
      tagBtn.addEventListener("click", function(ev) {{
        ev.stopPropagation();
        const cur = getTurnMeta(key).tag;
        const nextTag = TAG_CYCLE[(TAG_CYCLE.indexOf(cur) + 1) % TAG_CYCLE.length];
        setTurnMeta(key, {{ tag: nextTag }});
        state.selectedReceipt = key;
        renderMasterTable(true);
      }});
      tdTag.appendChild(tagBtn);
      tr.appendChild(tdTag);

      // Time column
      const tdTime = mk("td", "", fmtTimeShort(turn.timestamp_utc));
      tdTime.title = String(turn.timestamp_utc || "");
      tr.appendChild(tdTime);

      // Regime badge
      const tdReg = mk("td");
      const rName = turn.regime || "AMBIGUOUS_ESCALATE";
      tdReg.appendChild(mk("span", "badge regime-" + rName, rName));
      tr.appendChild(tdReg);

      // [A_tau.min, A_tau.max]
      const atauStr = "[" + fmtNum(turn.a_tau_min, 2) + ", " + fmtNum(turn.a_tau_max, 2) + "]";
      tr.appendChild(mk("td", "", atauStr));

      // K_phi
      const kphiStr = "[" + fmtNum(turn.k_phi_min, 4) + ", " + fmtNum(turn.k_phi_max, 4) + "]";
      tr.appendChild(mk("td", "", kphiStr));

      // Certifiable
      const tdCert = mk("td");
      tdCert.appendChild(
        mk("span", "badge " + (turn.certifiable ? "cert-exact" : "cert-bounded"), turn.certifiable ? "EXACT" : "BOUNDED")
      );
      tr.appendChild(tdCert);

      // Inline note field persisted in localStorage keyed by receipt_sha384
      const tdNote = mk("td", "note-cell");
      const noteInput = mk("input", "note-input");
      noteInput.type = "text";
      noteInput.value = meta.note;
      noteInput.placeholder = "Add note...";
      noteInput.setAttribute("aria-label", "Turn note for " + key.slice(0, 12));
      noteInput.addEventListener("click", function(ev) {{
        ev.stopPropagation();
        if (state.selectedReceipt !== key) {{
          state.selectedReceipt = key;
          highlightSelectedRow(key);
          renderSelectedDetails();
        }}
      }});
      noteInput.addEventListener("input", function() {{
        setTurnMeta(key, {{ note: noteInput.value }});
        if (state.selectedReceipt === key) {{
          renderInspector(turn);
        }}
      }});
      tdNote.appendChild(noteInput);
      tr.appendChild(tdNote);

      tr.addEventListener("click", function() {{
        state.selectedReceipt = key;
        highlightSelectedRow(key);
        renderSelectedDetails();
      }});
      tr.addEventListener("keydown", function(ev) {{
        if (ev.key === "Enter" || ev.key === " ") {{
          ev.preventDefault();
          state.selectedReceipt = key;
          highlightSelectedRow(key);
          renderSelectedDetails();
        }}
      }});

      tbody.appendChild(tr);
    }});

    renderSelectedDetails();
  }}

  function highlightSelectedRow(key) {{
    const rows = document.querySelectorAll("#turns-body tr.turn-row");
    rows.forEach(function(r) {{
      const isSel = r.getAttribute("data-receipt") === key;
      r.classList.toggle("is-selected", isSel);
      if (isSel && typeof r.scrollIntoView === "function") {{
        r.scrollIntoView({{ block: "nearest" }});
      }}
    }});
  }}

  function renderSelectedDetails() {{
    const turn = getSelectedTurn();
    renderRequestPane(turn);
    renderResponsePane(turn);
    renderInspector(turn);
  }}

  function renderRequestPane(turn) {{
    const host = document.getElementById("detail-request");
    if (!host) return;
    clearEl(host);
    if (!turn) {{
      host.appendChild(mk("div", "empty-state", "Select a turn row to inspect model parameters and bounded prompt preview."));
      return;
    }}
    const reqPrev = (turn.request_preview && typeof turn.request_preview === "object")
      ? turn.request_preview
      : {{ model: turn.model || "unknown", message_count: 0, summary: "", messages: [] }};

    if (state.reqLens === "raw") {{
      const rawObj = {{
        turn_id: turn.turn_id,
        timestamp_utc: turn.timestamp_utc,
        model: turn.model || reqPrev.model || "unknown",
        tau: turn.tau != null ? turn.tau : state.configTau,
        kernel: turn.kernel || state.configKernel,
        mode: turn.mode || "section83_top_k",
        latency_ms: turn.latency_ms,
        request_preview: reqPrev
      }};
      host.appendChild(mk("pre", "code-block", JSON.stringify(rawObj, null, 2)));
      return;
    }}

    const kv = mk("div", "kv-grid");
    const pairs = [
      ["Model", turn.model || reqPrev.model || "unknown"],
      ["Threshold tau", String(turn.tau != null ? turn.tau : state.configTau)],
      ["Kloster Kernel", String(turn.kernel || state.configKernel)],
      ["Latency", turn.latency_ms != null ? String(turn.latency_ms) + " ms" : "-"],
      ["Mode", String(turn.mode || "section83_top_k")],
      ["Messages", String(reqPrev.message_count != null ? reqPrev.message_count : (reqPrev.messages ? reqPrev.messages.length : 0))]
    ];
    pairs.forEach(function(pair) {{
      const item = mk("div", "kv-item");
      item.appendChild(mk("div", "kv-k", pair[0]));
      item.appendChild(mk("div", "kv-v", pair[1]));
      kv.appendChild(item);
    }});
    host.appendChild(kv);

    const msgs = Array.isArray(reqPrev.messages) ? reqPrev.messages : [];
    if (msgs.length > 0) {{
      const list = mk("div", "msg-list");
      msgs.forEach(function(m) {{
        const card = mk("div", "msg-card");
        card.appendChild(mk("div", "msg-role", String(m.role || "user")));
        card.appendChild(mk("div", "msg-text", String(m.content || "")));
        list.appendChild(card);
      }});
      host.appendChild(list);
    }} else if (reqPrev.summary) {{
      const card = mk("div", "msg-card");
      card.appendChild(mk("div", "msg-role", "prompt"));
      card.appendChild(mk("div", "msg-text", String(reqPrev.summary)));
      host.appendChild(card);
    }} else {{
      host.appendChild(mk("div", "empty-state", "No prompt preview captured for this turn."));
    }}
  }}

  function renderDistributionBars(container, candidates, tauVal) {{
    const tauPct = Math.max(0, Math.min(100, (Number(tauVal) || DEFAULT_TAU) * 100));
    candidates.forEach(function(c) {{
      const prob = Math.max(0, Math.min(1, Number(c.prob) || 0));
      const row = mk("div", "dist-row");
      const tokLabel = (c.token !== undefined && c.token !== "") ? JSON.stringify(c.token) : "cand";
      const tokEl = mk("span", "dist-tok", tokLabel);
      tokEl.title = tokLabel;

      const track = mk("div", "dist-track");
      const fill = mk("div", "dist-fill" + (prob > tauVal ? " above-tau" : ""));
      fill.style.width = (prob * 100).toFixed(2) + "%";
      const marker = mk("div", "tau-marker");
      marker.style.left = tauPct.toFixed(2) + "%";
      marker.title = "tau = " + tauVal;
      track.appendChild(fill);
      track.appendChild(marker);

      const pctEl = mk("span", "", (prob * 100).toFixed(1) + "%");
      pctEl.style.textAlign = "right";

      row.appendChild(tokEl);
      row.appendChild(track);
      row.appendChild(pctEl);
      container.appendChild(row);
    }});
  }}

  function renderResponsePane(turn) {{
    const host = document.getElementById("detail-response");
    if (!host) return;
    clearEl(host);
    if (!turn) {{
      host.appendChild(mk("div", "empty-state", "Select a turn row to inspect completion preview, token top-K distribution bars, or raw JSON."));
      return;
    }}
    const respPrev = (turn.response_preview && typeof turn.response_preview === "object")
      ? turn.response_preview
      : {{ text: "", finish_reason: "", choice_count: 0 }};

    if (state.respLens === "raw") {{
      host.appendChild(mk("pre", "code-block", JSON.stringify(turn, null, 2)));
      return;
    }}

    if (state.respLens === "tokens") {{
      const tauVal = Number(turn.tau != null ? turn.tau : state.configTau);
      const perTok = Array.isArray(turn.per_token_preview) ? turn.per_token_preview : [];
      if (perTok.length > 0) {{
        perTok.forEach(function(step, idx) {{
          const box = mk("div", "token-step");
          const head = mk("div", "token-step-head");
          const left = mk("span");
          left.appendChild(mk("span", "", "step " + (idx + 1) + " "));
          left.appendChild(mk("span", "token-chip", JSON.stringify(step.token || "")));
          const right = mk("span", "", "A_tau=[" + step.a_tau_min + "," + step.a_tau_max + "] tail=" + fmtNum(step.tail_mass, 4));
          head.appendChild(left);
          head.appendChild(right);
          box.appendChild(head);

          const cands = Array.isArray(step.top_candidates) ? step.top_candidates : [];
          if (cands.length > 0) {{
            renderDistributionBars(box, cands, tauVal);
          }}
          host.appendChild(box);
        }});
        return;
      }}

      const topSample = Array.isArray(turn.top_probs_sample) ? turn.top_probs_sample : [];
      if (topSample.length > 0) {{
        const box = mk("div", "token-step");
        box.appendChild(mk("div", "token-step-head", "Top-K Probability Sample (pink marker = tau)"));
        const cands = topSample.map(function(p, i) {{ return {{ token: "top_" + (i + 1), prob: p }}; }});
        renderDistributionBars(box, cands, tauVal);
        host.appendChild(box);
        return;
      }}

      if (turn.thm13_collision) {{
        const audit = turn.thm13_collision;
        const kv = mk("div", "kv-grid");
        [
          ["Mode", "Theorem 13 Black-Box Collision"],
          ["Verdict", String(audit.verdict || "-")],
          ["M2_hat_U", fmtNum(audit.m2_hat_u, 6)],
          ["z_score / z_alpha", fmtNum(audit.z_score, 3) + " / " + String(audit.z_alpha || 3.0)],
          ["Draws / Unique", String(audit.draws || 0) + " / " + String(audit.unique_classes || 0)],
          ["S_min Budget", audit.s_min != null ? String(audit.s_min) : "none"]
        ].forEach(function(pair) {{
          const item = mk("div", "kv-item");
          item.appendChild(mk("div", "kv-k", pair[0]));
          item.appendChild(mk("div", "kv-v", pair[1]));
          kv.appendChild(item);
        }});
        host.appendChild(kv);
        return;
      }}

      host.appendChild(mk("div", "empty-state", "No per-token logprob distribution was exposed by the upstream model for this turn."));
      return;
    }}

    // Pretty lens
    const card = mk("div", "msg-card");
    const roleHeader = "assistant completion" + (respPrev.finish_reason ? " (" + respPrev.finish_reason + ")" : "");
    card.appendChild(mk("div", "msg-role", roleHeader));
    card.appendChild(mk("div", "msg-text", respPrev.text || "(empty completion text)"));
    host.appendChild(card);

    if (Array.isArray(respPrev.choices_preview) && respPrev.choices_preview.length > 1) {{
      const multi = mk("div", "msg-list");
      multi.style.marginTop = "8px";
      respPrev.choices_preview.forEach(function(txt, i) {{
        const chCard = mk("div", "msg-card");
        chCard.appendChild(mk("div", "msg-role", "choice #" + (i + 1)));
        chCard.appendChild(mk("div", "msg-text", String(txt)));
        multi.appendChild(chCard);
      }});
      host.appendChild(multi);
    }}

    const kv = mk("div", "kv-grid");
    kv.style.marginTop = "10px";
    const summaryPairs = [
      ["A_tau Bounds", "[" + fmtNum(turn.a_tau_min, 2) + ", " + fmtNum(turn.a_tau_max, 2) + "]"],
      ["K_phi Bounds", "[" + fmtNum(turn.k_phi_min, 4) + ", " + fmtNum(turn.k_phi_max, 4) + "]"],
      ["Phi_4 Sharpness", "[" + fmtNum(turn.phi4_min, 4) + ", " + fmtNum(turn.phi4_max != null ? turn.phi4_max : turn.phi4_min, 4) + "]"],
      ["Tail Mass", fmtNum(turn.tail_mass, 6)],
      ["Token Steps", String(turn.token_count != null ? turn.token_count : 0)],
      ["Certifiable", turn.certifiable ? "EXACT (Pigeonhole)" : "BOUNDED"]
    ];
    summaryPairs.forEach(function(pair) {{
      const item = mk("div", "kv-item");
      item.appendChild(mk("div", "kv-k", pair[0]));
      item.appendChild(mk("div", "kv-v", pair[1]));
      kv.appendChild(item);
    }});
    host.appendChild(kv);
  }}

  function renderInspector(turn) {{
    const body = document.getElementById("inspector-body");
    if (!body) return;
    clearEl(body);
    if (!turn) {{
      setText("insp-turn-id", "No selection");
      body.appendChild(mk("div", "empty-state", "Select any turn in the Master Table to inspect exact Section 8.3 bounds and SHA-384 receipt."));
      return;
    }}
    const key = turnKey(turn);
    const meta = getTurnMeta(key);
    setText("insp-turn-id", "Turn #" + (turn.turn_id != null ? turn.turn_id : "?"));

    const list = mk("div", "insp-list");
    const rows = [
      ["Model", String(turn.model || "unknown")],
      ["Time (UTC)", String(turn.timestamp_utc || "-")],
      ["A_tau Bounds", "[" + fmtNum(turn.a_tau_min, 2) + ", " + fmtNum(turn.a_tau_max, 2) + "]"],
      ["K_phi Bounds", "[" + fmtNum(turn.k_phi_min, 4) + ", " + fmtNum(turn.k_phi_max, 4) + "]"],
      ["Tail Mass", fmtNum(turn.tail_mass, 6)],
      ["Certifiable", turn.certifiable ? "EXACT" : "BOUNDED"],
      ["Color Tag", meta.tag.toUpperCase()],
      ["Note", meta.note || "-"]
    ];

    // Regime row with badge
    const regRow = mk("div", "insp-row");
    regRow.appendChild(mk("span", "insp-k", "Regime"));
    const rName = turn.regime || "AMBIGUOUS_ESCALATE";
    regRow.appendChild(mk("span", "badge regime-" + rName, rName));
    list.appendChild(regRow);

    rows.forEach(function(pair) {{
      const row = mk("div", "insp-row");
      row.appendChild(mk("span", "insp-k", pair[0]));
      row.appendChild(mk("span", "insp-v", pair[1]));
      list.appendChild(row);
    }});
    body.appendChild(list);

    // SHA-384 Immutable Receipt
    const shaLabel = mk("div", "kpi-label", "IMMUTABLE RECORD (SHA-384)");
    body.appendChild(shaLabel);
    const shaBox = mk("div", "receipt-box", String(turn.receipt_sha384 || "-"));
    body.appendChild(shaBox);

    // Actions
    const actions = mk("div", "insp-actions");

    const sendProbeBtn = mk("button", "btn-primary", "Send to Probe");
    sendProbeBtn.type = "button";
    sendProbeBtn.id = "inspector-send-probe";
    sendProbeBtn.addEventListener("click", function() {{
      sendTurnToProbe(turn);
    }});
    actions.appendChild(sendProbeBtn);

    const copyBtn = mk("button", "", "Copy SHA-384 Receipt");
    copyBtn.type = "button";
    copyBtn.id = "inspector-copy-sha";
    copyBtn.addEventListener("click", function() {{
      const sha = String(turn.receipt_sha384 || "");
      if (navigator.clipboard && typeof navigator.clipboard.writeText === "function" && sha) {{
        navigator.clipboard.writeText(sha).then(function() {{
          copyBtn.textContent = "Receipt Copied";
          setTimeout(function() {{ copyBtn.textContent = "Copy SHA-384 Receipt"; }}, 1400);
        }}).catch(function() {{
          copyBtn.textContent = "Copy Unavailable";
        }});
      }} else {{
        copyBtn.textContent = "Selected Receipt Ready";
      }}
    }});
    actions.appendChild(copyBtn);

    const cmpBtn = mk("button", "btn-accent", "Open in Compare");
    cmpBtn.type = "button";
    cmpBtn.id = "inspector-send-compare";
    cmpBtn.addEventListener("click", function() {{
      state.compareReceiptA = key;
      if (!state.compareReceiptB || state.compareReceiptB === key) {{
        for (let i = 0; i < state.turns.length; i += 1) {{
          const other = turnKey(state.turns[i]);
          if (other !== key) {{
            state.compareReceiptB = other;
            break;
          }}
        }}
      }}
      setMode("compare");
    }});
    actions.appendChild(cmpBtn);

    body.appendChild(actions);
  }}

  function setProbeMode(nextProbeMode) {{
    state.probeMode = nextProbeMode;
    const wb = document.getElementById("probe-whitebox-fields");
    const bb = document.getElementById("probe-blackbox-fields");
    const submit = document.getElementById("probe-submit-btn");
    if (wb) wb.classList.toggle("is-hidden", nextProbeMode !== "whitebox");
    if (bb) bb.classList.toggle("is-hidden", nextProbeMode !== "blackbox");
    if (submit) {{
      submit.textContent = nextProbeMode === "whitebox"
        ? "Evaluate Section 8.3 Envelope"
        : "Run Theorem 13 Collision Audit";
    }}
    document.querySelectorAll("[data-probe-mode]").forEach(function(btn) {{
      btn.classList.toggle("is-active", btn.getAttribute("data-probe-mode") === nextProbeMode);
    }});
  }}

  function sendTurnToProbe(turn) {{
    const topSample = Array.isArray(turn.top_probs_sample) ? turn.top_probs_sample : [];
    const choices = (turn.response_preview && Array.isArray(turn.response_preview.choices_preview))
      ? turn.response_preview.choices_preview
      : [];
    const turnTag = "Loaded from Turn #" + (turn.turn_id != null ? turn.turn_id : "?") + " (" + (turn.model || "unknown") + ")";
    setText("probe-source-note", turnTag);

    if (topSample.length > 0) {{
      setProbeMode("whitebox");
      const probsEl = document.getElementById("probe-probs");
      const tauEl = document.getElementById("probe-tau");
      const kerEl = document.getElementById("probe-kernel");
      if (probsEl) probsEl.value = topSample.join(",");
      if (tauEl) tauEl.value = String(turn.tau != null ? turn.tau : state.configTau);
      if (kerEl && turn.kernel) kerEl.value = String(turn.kernel);
      setMode("probe");
      runProbe();
      return;
    }}

    if (choices.length >= 2) {{
      setProbeMode("blackbox");
      const smpEl = document.getElementById("probe-samples");
      if (smpEl) smpEl.value = choices.join(",");
      setMode("probe");
      runProbe();
      return;
    }}

    setProbeMode("whitebox");
    setMode("probe");
    setText("probe-out", "Selected turn had no top-K logprobs or multi-choice samples; edit probabilities above to probe manually.");
  }}

  function populateCompareSelectors() {{
    const selA = document.getElementById("compare-select-a");
    const selB = document.getElementById("compare-select-b");
    if (!selA || !selB) return;

    const validKeys = state.turns.map(turnKey);
    if (!state.compareReceiptA || validKeys.indexOf(state.compareReceiptA) < 0) {{
      state.compareReceiptA = validKeys.length > 0 ? validKeys[0] : null;
    }}
    if (!state.compareReceiptB || validKeys.indexOf(state.compareReceiptB) < 0) {{
      state.compareReceiptB = validKeys.length > 1 ? validKeys[1] : (validKeys.length > 0 ? validKeys[0] : null);
    }}

    [selA, selB].forEach(function(sel, which) {{
      clearEl(sel);
      if (state.turns.length === 0) {{
        sel.appendChild(mk("option", "", "No buffered turns available"));
        sel.disabled = true;
        return;
      }}
      sel.disabled = false;
      const targetVal = which === 0 ? state.compareReceiptA : state.compareReceiptB;
      state.turns.forEach(function(t) {{
        const opt = mk("option", "", turnLabel(t));
        opt.value = turnKey(t);
        if (opt.value === targetVal) opt.selected = true;
        sel.appendChild(opt);
      }});
    }});
  }}

  function findTurnByKey(key) {{
    if (!key) return null;
    for (let i = 0; i < state.turns.length; i += 1) {{
      if (turnKey(state.turns[i]) === key) return state.turns[i];
    }}
    return null;
  }}

  function renderCompareCard(bodyId, titleId, metaId, turn, label) {{
    const body = document.getElementById(bodyId);
    if (!body) return;
    clearEl(body);
    if (!turn) {{
      setText(titleId, label);
      setText(metaId, "-");
      body.appendChild(mk("div", "empty-state", "No turn selected."));
      return;
    }}
    setText(titleId, label + " // Turn #" + (turn.turn_id != null ? turn.turn_id : "?"));
    setText(metaId, (turn.model || "unknown") + " | " + fmtTimeShort(turn.timestamp_utc));

    const kv = mk("div", "kv-grid");
    [
      ["Regime", String(turn.regime || "AMBIGUOUS_ESCALATE")],
      ["Certifiable", turn.certifiable ? "EXACT" : "BOUNDED"],
      ["[A_tau.min, A_tau.max]", "[" + fmtNum(turn.a_tau_min, 2) + ", " + fmtNum(turn.a_tau_max, 2) + "]"],
      ["[K_phi.min, K_phi.max]", "[" + fmtNum(turn.k_phi_min, 4) + ", " + fmtNum(turn.k_phi_max, 4) + "]"],
      ["Tail Mass", fmtNum(turn.tail_mass, 6)],
      ["SHA-384 Prefix", String(turn.receipt_sha384 || "-").slice(0, 20) + "..."]
    ].forEach(function(pair) {{
      const item = mk("div", "kv-item");
      item.appendChild(mk("div", "kv-k", pair[0]));
      item.appendChild(mk("div", "kv-v", pair[1]));
      kv.appendChild(item);
    }});
    body.appendChild(kv);

    const reqSummary = (turn.request_preview && turn.request_preview.summary) ? turn.request_preview.summary : "(no request preview)";
    const respText = (turn.response_preview && turn.response_preview.text) ? turn.response_preview.text : "(no response preview)";

    const reqCard = mk("div", "msg-card");
    reqCard.appendChild(mk("div", "msg-role", "request preview"));
    reqCard.appendChild(mk("div", "msg-text", reqSummary));
    body.appendChild(reqCard);

    const respCard = mk("div", "msg-card");
    respCard.style.marginTop = "8px";
    respCard.appendChild(mk("div", "msg-role", "response preview"));
    respCard.appendChild(mk("div", "msg-text", respText));
    body.appendChild(respCard);
  }}

  function renderCompare() {{
    populateCompareSelectors();
    const turnA = findTurnByKey(state.compareReceiptA);
    const turnB = findTurnByKey(state.compareReceiptB);

    if (!turnA || !turnB) {{
      setText("delta-atau", "-");
      setText("delta-kphi", "-");
      setText("delta-tail", "-");
      setText("delta-regime", "-");
      setText("delta-regime-sub", "Record turns to compare");
      renderCompareCard("compare-body-a", "compare-title-a", "compare-meta-a", turnA, "Turn A");
      renderCompareCard("compare-body-b", "compare-title-b", "compare-meta-b", turnB, "Turn B");
      return;
    }}

    const dAMin = Number(turnB.a_tau_min || 0) - Number(turnA.a_tau_min || 0);
    const dAMax = Number(turnB.a_tau_max || 0) - Number(turnA.a_tau_max || 0);
    const dKMin = Number(turnB.k_phi_min || 0) - Number(turnA.k_phi_min || 0);
    const dKMax = Number(turnB.k_phi_max || 0) - Number(turnA.k_phi_max || 0);
    const dTail = Number(turnB.tail_mass || 0) - Number(turnA.tail_mass || 0);

    setText("delta-atau", "[" + fmtSigned(dAMin, 2) + ", " + fmtSigned(dAMax, 2) + "]");
    setText("delta-kphi", fmtSigned(dKMin, 4));
    setText("delta-kphi-sub", "upper delta " + fmtSigned(dKMax, 4));
    setText("delta-tail", fmtSigned(dTail, 6));

    const regEl = document.getElementById("delta-regime");
    if (regEl) {{
      clearEl(regEl);
      const rA = turnA.regime || "AMBIGUOUS_ESCALATE";
      const rB = turnB.regime || "AMBIGUOUS_ESCALATE";
      regEl.appendChild(mk("span", "badge regime-" + rA, rA));
      regEl.appendChild(mk("span", "", " -> "));
      regEl.appendChild(mk("span", "badge regime-" + rB, rB));
      setText("delta-regime-sub", rA === rB ? "Regime unchanged" : "Regime transition detected");
    }}

    renderCompareCard("compare-body-a", "compare-title-a", "compare-meta-a", turnA, "Turn A");
    renderCompareCard("compare-body-b", "compare-title-b", "compare-meta-b", turnB, "Turn B");
  }}

  async function runProbe() {{
    const outEl = document.getElementById("probe-out");
    const grid = document.getElementById("probe-summary-grid");
    const bars = document.getElementById("probe-bars");
    if (grid) clearEl(grid);
    if (bars) clearEl(bars);

    try {{
      let payload = null;
      let probsForBars = [];
      let tauForBars = DEFAULT_TAU;

      if (state.probeMode === "blackbox") {{
        const rawSamples = document.getElementById("probe-samples").value;
        const samples = rawSamples.split(",").map(function(s) {{ return s.trim(); }}).filter(Boolean);
        const supportSize = parseInt(document.getElementById("probe-support").value, 10) || 20000;
        const zAlpha = parseFloat(document.getElementById("probe-zalpha").value) || 3.0;
        payload = {{ samples: samples, support_size: supportSize, z_alpha: zAlpha }};
      }} else {{
        const raw = document.getElementById("probe-probs").value;
        const probs = raw.split(",").map(function(x) {{ return parseFloat(x.trim()); }}).filter(function(x) {{ return Number.isFinite(x); }});
        const tau = parseFloat(document.getElementById("probe-tau").value);
        const kernel = document.getElementById("probe-kernel").value;
        probsForBars = probs;
        tauForBars = Number.isFinite(tau) ? tau : DEFAULT_TAU;
        payload = {{ probs: probs, tau: tau, kernel: kernel }};
      }}

      const resp = await fetch("/api/probe", {{
        method: "POST",
        headers: {{ "Content-Type": "application/json" }},
        body: JSON.stringify(payload)
      }});
      const body = await resp.json();
      if (outEl) outEl.textContent = JSON.stringify(body, null, 2);

      if (!resp.ok || body.error) return;

      if (grid) {{
        const items = body.mode === "blackbox_thm13"
          ? [
              ["Regime", String(body.regime || "-")],
              ["Verdict", String(body.verdict || "-")],
              ["M2_hat_U", fmtNum(body.m2_hat_u, 6)],
              ["z_score / S_min", fmtNum(body.z_score, 3) + " / " + String(body.s_min != null ? body.s_min : "none")]
            ]
          : [
              ["Regime", String(body.regime || "-")],
              ["[A_tau.min, A_tau.max]", "[" + body.a_tau_min + ", " + body.a_tau_max + "] (" + (body.certifiable ? "EXACT" : "BOUNDED") + ")"],
              ["[K_phi.min, K_phi.max]", "[" + fmtNum(body.k_phi_min, 4) + ", " + fmtNum(body.k_phi_max, 4) + "]"],
              ["Tail Mass / Parity", fmtNum(body.tail_mass, 4) + " | " + (body.layer_cake_parity && body.layer_cake_parity.all_passed ? "PARITY OK" : "-")]
            ];
        items.forEach(function(pair) {{
          const box = mk("div", "kv-item");
          box.appendChild(mk("div", "kv-k", pair[0]));
          box.appendChild(mk("div", "kv-v", pair[1]));
          grid.appendChild(box);
        }});
      }}

      if (bars && probsForBars.length > 0) {{
        const sorted = probsForBars.slice().sort(function(a, b) {{ return b - a; }});
        const cands = sorted.map(function(p, i) {{ return {{ token: "p_(" + (i + 1) + ")", prob: p }}; }});
        const wrap = mk("div", "token-step");
        wrap.appendChild(mk("div", "token-step-head", "Probed Output Distribution (pink line = tau)"));
        renderDistributionBars(wrap, cands, tauForBars);
        bars.appendChild(wrap);
      }}
    }} catch (err) {{
      if (outEl) outEl.textContent = "Probe error: " + String(err);
    }}
  }}

  async function refresh(forceTable) {{
    try {{
      const resp = await fetch("/api/metrics", {{ cache: "no-store" }});
      const data = await resp.json();
      const agg = data.aggregate || {{}};
      state.configTau = Number(data.tau != null ? data.tau : DEFAULT_TAU);
      state.configKernel = String(data.kernel || DEFAULT_KERNEL);

      setText("status-text", "ONLINE");
      const dot = document.getElementById("status-dot");
      if (dot) dot.style.background = "var(--green)";
      setText(
        "meta-line",
        "upstream=" + (data.upstream || "-") + " | tau=" + data.tau + " | kernel=" + data.kernel + " | Zero-CDN Loopback"
      );
      setText("kpi-turns", agg.total_turns != null ? agg.total_turns : 0);
      const turns = Array.isArray(data.recent_turns) ? data.recent_turns : [];
      setText("kpi-cap", "ring buffer " + turns.length + " / " + (data.buffer_capacity || 100));
      setText("kpi-tau", "tau = " + data.tau);

      if ((agg.total_turns || 0) > 0) {{
        setText("kpi-atau", "[" + fmtNum(agg.mean_a_tau_min, 2) + ", " + fmtNum(agg.mean_a_tau_max, 2) + "]");
        setText("kpi-kphi", fmtNum(agg.mean_k_phi_min, 4));
        setText("kpi-tail", "mean tail mass = " + fmtNum(agg.mean_tail_mass, 4));
        setText("kpi-cert", (Number(agg.certifiable_rate || 0) * 100).toFixed(1) + "%");
        const readiness = Math.max(0, Math.min(100, Number(agg.mean_phi4_min || 0) * 100));
        setText("readiness-pct", readiness.toFixed(1) + "%");
        const rBar = document.getElementById("readiness-bar");
        if (rBar) rBar.style.width = readiness.toFixed(1) + "%";
      }} else {{
        setText("kpi-atau", "-");
        setText("kpi-kphi", "-");
        setText("kpi-tail", "mean tail mass = -");
        setText("kpi-cert", "-");
        setText("readiness-pct", "0.0%");
        const rBar = document.getElementById("readiness-bar");
        if (rBar) rBar.style.width = "0%";
      }}

      const sig = String(agg.total_turns || 0) + ":" + turns.map(function(t) {{
        return String(t.turn_id || "") + ":" + turnKey(t);
      }}).join("|");
      const changed = (sig !== state.lastTurnsSig);
      state.turns = turns;
      state.lastTurnsSig = sig;

      if (changed || forceTable) {{
        renderMasterTable(Boolean(forceTable));
        if (state.mode === "compare") {{
          renderCompare();
        }}
      }}
    }} catch (_err) {{
      setText("status-text", "OFFLINE");
      const dot = document.getElementById("status-dot");
      if (dot) dot.style.background = "var(--red)";
    }}
  }}

  function wireEvents() {{
    state.metaMap = loadMeta();

    document.querySelectorAll(".mode-tab").forEach(function(tab) {{
      tab.addEventListener("click", function() {{
        setMode(tab.getAttribute("data-mode") || "workbench");
      }});
    }});

    const inspBtn = document.getElementById("toggle-inspector-btn");
    if (inspBtn) {{
      inspBtn.addEventListener("click", function() {{
        state.inspectorOpen = !state.inspectorOpen;
        applyInspectorVisibility();
      }});
    }}

    document.querySelectorAll(".filter-pill").forEach(function(pill) {{
      pill.addEventListener("click", function() {{
        state.regimeFilter = pill.getAttribute("data-regime") || "ALL";
        document.querySelectorAll(".filter-pill").forEach(function(other) {{
          other.classList.toggle("is-active", other === pill);
        }});
        renderMasterTable(true);
      }});
    }});

    const certToggle = document.getElementById("filter-cert-only");
    if (certToggle) {{
      certToggle.addEventListener("change", function() {{
        state.certOnly = Boolean(certToggle.checked);
        renderMasterTable(true);
      }});
    }}

    const searchInput = document.getElementById("filter-search");
    if (searchInput) {{
      searchInput.addEventListener("input", function() {{
        state.searchQuery = searchInput.value;
        renderMasterTable(true);
      }});
    }}

    document.querySelectorAll("[data-req-lens]").forEach(function(btn) {{
      btn.addEventListener("click", function() {{
        state.reqLens = btn.getAttribute("data-req-lens") || "pretty";
        document.querySelectorAll("[data-req-lens]").forEach(function(other) {{
          other.classList.toggle("is-active", other === btn);
        }});
        renderRequestPane(getSelectedTurn());
      }});
    }});

    document.querySelectorAll("[data-resp-lens]").forEach(function(btn) {{
      btn.addEventListener("click", function() {{
        state.respLens = btn.getAttribute("data-resp-lens") || "pretty";
        document.querySelectorAll("[data-resp-lens]").forEach(function(other) {{
          other.classList.toggle("is-active", other === btn);
        }});
        renderResponsePane(getSelectedTurn());
      }});
    }});

    document.querySelectorAll("[data-probe-mode]").forEach(function(btn) {{
      btn.addEventListener("click", function() {{
        setProbeMode(btn.getAttribute("data-probe-mode") || "whitebox");
      }});
    }});

    document.querySelectorAll(".preset-btn").forEach(function(btn) {{
      btn.addEventListener("click", function() {{
        setProbeMode("whitebox");
        const probsEl = document.getElementById("probe-probs");
        if (probsEl) probsEl.value = btn.getAttribute("data-preset") || "0.65,0.20,0.10,0.05";
        setText("probe-source-note", "Preset: " + btn.textContent);
        runProbe();
      }});
    }});

    const selA = document.getElementById("compare-select-a");
    if (selA) {{
      selA.addEventListener("change", function() {{
        state.compareReceiptA = selA.value;
        renderCompare();
      }});
    }}

    const selB = document.getElementById("compare-select-b");
    if (selB) {{
      selB.addEventListener("change", function() {{
        state.compareReceiptB = selB.value;
        renderCompare();
      }});
    }}

    const swapBtn = document.getElementById("compare-swap-btn");
    if (swapBtn) {{
      swapBtn.addEventListener("click", function() {{
        const tmp = state.compareReceiptA;
        state.compareReceiptA = state.compareReceiptB;
        state.compareReceiptB = tmp;
        renderCompare();
      }});
    }}

    const probeForm = document.getElementById("probe-form");
    if (probeForm) {{
      probeForm.addEventListener("submit", function(ev) {{
        ev.preventDefault();
        setText("probe-source-note", "Manual probe");
        runProbe();
      }});
    }}

    const refreshBtn = document.getElementById("refresh-btn");
    if (refreshBtn) {{
      refreshBtn.addEventListener("click", function() {{ refresh(true); }});
    }}

    // ArrowUp / ArrowDown row navigation inside Workbench
    document.addEventListener("keydown", function(ev) {{
      if (state.mode !== "workbench") return;
      if (ev.key !== "ArrowUp" && ev.key !== "ArrowDown") return;
      const tag = (document.activeElement && document.activeElement.tagName) ? document.activeElement.tagName.toUpperCase() : "";
      if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT") return;
      if (!state.filteredTurns.length) return;

      ev.preventDefault();
      let idx = -1;
      for (let i = 0; i < state.filteredTurns.length; i += 1) {{
        if (turnKey(state.filteredTurns[i]) === state.selectedReceipt) {{
          idx = i;
          break;
        }}
      }}
      if (idx < 0) {{
        idx = 0;
      }} else if (ev.key === "ArrowDown") {{
        idx = Math.min(state.filteredTurns.length - 1, idx + 1);
      }} else {{
        idx = Math.max(0, idx - 1);
      }}
      state.selectedReceipt = turnKey(state.filteredTurns[idx]);
      highlightSelectedRow(state.selectedReceipt);
      renderSelectedDetails();
    }});
  }}

  wireEvents();
  applyInspectorVisibility();
  refresh(true);
  setInterval(function() {{ refresh(false); }}, 2500);
}})();
</script>
</body>
</html>
"""
