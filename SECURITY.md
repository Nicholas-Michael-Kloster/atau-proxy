# Security Policy

## Safe Loopback & Defensive Scope

`atau-proxy` is a zero-dependency local HTTP telemetry proxy designed to wrap local OpenAI-compatible LLM inference servers (`llama-server`, Ollama, vLLM).

- **Safe loopback default**: binds exclusively to `127.0.0.1` unless explicitly overridden by the operator.
- **Zero external CDNs or telemetry phone-home**: the `/hud` dashboard uses 100% inline HTML/CSS/JS with zero remote scripts, fonts, or stylesheets.
- **Bounded memory & request limits**: maintains a fixed-size ring buffer (`maxlen = 100`) and enforces maximum HTTP request/response payload bounds.
- **Constitutional advisory posture**: emits deterministic telemetry headers and SHA-384 receipts under the axiom `measurement != evidence != belief update != action` (`advisory_only = true`, `external_actions = 0`).
- **Header hygiene**: never logs `Authorization` headers or bearer tokens in metrics or receipts.

## Reporting a Vulnerability

Please report security issues (e.g., SSRF, header injection, XSS in `/hud`, or unbounded memory growth) privately to `ablation@nuclide-research.com` or via a GitHub Security Advisory with a minimal synthetic reproduction.
