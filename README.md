# `atau-proxy`

**Zero-Dependency Local LLM Logprob Metacognition Proxy ($A_\tau(p)$, $\mathcal{K}_\phi(p)$, Section 8.3 Exact Tail-Mass Envelope & Live AMOLED HUD)**

`atau-proxy` is a pure Python 3.10+ standard-library loopback proxy for `llama-server`, Ollama, vLLM, and any OpenAI-compatible `/v1/chat/completions` endpoint. It measures live token-distribution decisiveness and creative breadth without touching external APIs or pip dependencies, directly complementing [Operational-Metacognition-Research (`zoe-mode`)](https://github.com/Nicholas-Michael-Kloster/Operational-Metacognition-Research).

---

## Why Shannon Entropy Breaks on 150k+ Token Vocabularies

Modern open-weight LLMs decode over vocabularies of $|V| \ge 150{,}000$ tokens while APIs expose only truncated top-$K$ logprobs (e.g., $K = 16$). Even a tiny unobserved tail mass $R = 1 - \sum_{i=1}^K p_{(i)} = 0.05$ can add up to:

$$\Delta H_{\max} = -R\ln R + R\ln(|V| - K) \approx 0.75\text{ nats}$$

of Shannon entropy dust, blurring the boundary between a genuinely crisp decision and genuine hesitation.

**Accessible Volume** and the **Kloster Functional** eliminate vocabulary tail-dust distortion:

$$A_\tau(p) = \bigl|\{x \in V : p(x) > \tau\}\bigr|, \qquad \mathcal{K}_\phi(p) = \int_0^1 \phi'(\tau)\, A_\tau(p)\, d\tau = \sum_{x \in V} \phi(p(x))$$

- **Section 8.3 Top-K Exact Tail-Mass Envelope**: whenever $p_{(K)} \le \tau$ or $R \le \tau$, the pigeonhole principle certifies **exact full-vocabulary $A_\tau(p)$** ($A_\tau^{\min} = A_\tau^{\max}$) from just $K = 16$ logprobs. Exact Karamata/Schur majorization bounds $[\mathcal{K}_\phi^{\min}, \mathcal{K}_\phi^{\max}]$ stay razor-tight for quartic sharpness $\Phi_4(p) = M_4(p)^{1/4}$ while explicitly exposing Shannon entropy's tail-dust width.
- **Theorem 13 Unbiased Collision U-Statistic**: when an upstream model returns no `logprobs` (`logprobs: null`) with multiple sampled choices, `atau-proxy` automatically computes the unbiased collision estimator $\hat{M}_{2,U} = \frac{\sum_i c_i(c_i - 1)}{S(S - 1)}$ and sequential stopping budget $S_{\min}(p, z_\alpha)$.
- **Zero-CDN 3-Pane AMOLED Workbench HUD (`/hud`)**: built-in true-black Master-Detail-Inspector workbench featuring two-level navigation (`Workbench` | `Compare` | `Probe`), live regime and `Certifiable Only` filtering with text search (`Showing X of Y`), a keyboard-navigable Master Table with `localStorage`-persisted color tags and notes keyed by `receipt_sha384`, side-by-side `Request / Input` (`Pretty | Raw`) and `Response / Telemetry` (`Pretty | Raw | Tokens` top-K bar plots) panes, a collapsible right-hand `Inspector` drawer with one-click `Send to Probe`, and a `Compare` tab for Turn A vs Turn B `Delta A_tau`, `Delta K_phi`, and regime transitions with zero external scripts or fonts.

---

## Architecture

```mermaid
flowchart LR
    C["OpenAI-Compatible Client"] --> P["atau-proxy (127.0.0.1:8081)"]
    P -- "auto-inject logprobs=true, top_logprobs=16" --> U["llama-server / Ollama / vLLM"]
    U -- "choices + top_logprobs" --> M["math_core.py (A_tau, K_phi, Sec 8.3, Thm 13)"]
    M --> R["Ring Buffer (maxlen=100) + SHA-384 Receipt"]
    M -- "X-Atau-* Headers + Telemetry" --> C
    R --> H["GET /hud (Zero-CDN AMOLED Dashboard)"]
    R --> A["GET /api/metrics & POST /api/probe"]
```

---

## Quickstart

Requires **Python 3.10+** (zero pip dependencies).

```bash
git clone https://github.com/Nicholas-Michael-Kloster/atau-proxy.git
cd atau-proxy
pip install -e .
```

### 1. Run Built-In Verification (`self-test`)

```bash
atau-proxy self-test --json
```

### 2. Probe a Distribution Offline (`probe`)

```bash
# White-box top-K probabilities
atau-proxy probe --probs 0.65,0.20,0.10,0.05 --tau 0.16 --json

# Black-box multi-sample Theorem 13 collision audit
atau-proxy probe --samples "Paris,Paris,Paris,Lyon,Paris" --json
```

### 3. Wrap `llama-server` (or Ollama) with Live HUD

Start `llama-server` on port `8080`, then launch `atau-proxy` on loopback port `8081`:

```bash
atau-proxy serve --upstream http://127.0.0.1:8080 --host 127.0.0.1 --port 8081 --tau 0.16
```

Open `http://127.0.0.1:8081/hud` in any browser and send chat completions to `http://127.0.0.1:8081/v1/chat/completions`. Every response includes:

- `X-Atau-Min` / `X-Atau-Max`
- `X-Atau-Tail-Mass`
- `X-Atau-Kphi-Min` / `X-Atau-Kphi-Max`
- `X-Atau-Certifiable`
- `X-Atau-Regime` (`SHARP_COMMIT` | `OPTIMAL_BREADTH` | `AMBIGUOUS_ESCALATE` | `NOISE_ABSTAIN`)
- `X-Atau-Receipt-SHA384`

---

## Test Suite

```bash
python3 -m unittest discover -s tests -v
```

---

## Constitutional Posture & Related Research

All telemetry enforces the axiom `measurement != evidence != belief update != action` (`advisory_only = true`, `clinical_action_authorized = false`, `cure_claim = false`, `wet_lab_validation_required = true`, `sentience_claimed = false`, `zoe_clone_claimed = false`, `l5_agi_qualified = false`, `external_actions = 0`).

- Companion research repository: [Nicholas-Michael-Kloster/Operational-Metacognition-Research](https://github.com/Nicholas-Michael-Kloster/Operational-Metacognition-Research)
- Homepage: [Nuclide Research |||](https://www.nuclide-research.com/)

## License

MIT License. Copyright (c) 2026 Nicholas Michael Kloster. See [LICENSE](LICENSE).
