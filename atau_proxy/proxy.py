"""Zero-dependency OpenAI-compatible loopback metacognition HTTP proxy.

Wraps llama-server, Ollama, or any OpenAI-compatible /v1/chat/completions
endpoint, auto-injects top-K logprob requests, computes exact Section 8.3
Accessible Volume and Kloster functional envelopes in real time, attaches
deterministic telemetry HTTP headers, maintains a bounded ring buffer, and
serves a zero-CDN live AMOLED HUD at GET /hud.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import math
import threading
import time
from typing import Any, Mapping
import urllib.error
import urllib.request

from .hud import render_hud_html
from .math_core import (
    CONSTITUTIONAL_INVARIANTS,
    CONTRACT,
    DEFAULT_TAU,
    DEFAULT_VOCAB_SIZE,
    KERNELS,
    PACKAGE_VERSION,
    REGIME_SEVERITY,
    collision_blackbox_audit,
    evaluate_section83_envelope,
    probs_from_logprobs,
    summarize_turn_envelopes,
    verify_layer_cake_parity,
)

MAX_REQUEST_BYTES: int = 4 * 1024 * 1024
MAX_RESPONSE_BYTES: int = 16 * 1024 * 1024
MAX_PREVIEW_CHARS: int = 1200
MAX_MESSAGE_PREVIEW_CHARS: int = 400
MAX_PREVIEW_MESSAGES: int = 6
MAX_TOP_PROBS_SAMPLE: int = 16
MAX_TOKEN_PREVIEW_COUNT: int = 24
MAX_TOKEN_CANDIDATES: int = 8


def _truncate_token(raw: Any, limit: int = 48) -> str:
    """Bound a token string while preserving leading BPE whitespace."""
    if raw is None:
        return ""
    text = str(raw).replace("\x00", "")
    if len(text) <= limit:
        return text
    return text[: limit - 3] + "..."


def _truncate_text(raw: Any, limit: int = MAX_PREVIEW_CHARS) -> str:
    """Return a clean, bounded preview string with zero control-character bloat."""
    if raw is None:
        return ""
    text = str(raw).replace("\x00", "").strip()
    if len(text) <= limit:
        return text
    if limit <= 3:
        return text[:limit]
    return text[: limit - 3].rstrip() + "..."


def _extract_message_text(content: Any) -> str:
    """Safely extract text content from string or multimodal content parts without base64 blobs."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts: list[str] = []
        for item in content:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, Mapping):
                if isinstance(item.get("text"), str):
                    parts.append(item["text"])
                elif item.get("type"):
                    parts.append(f"[{item['type']}]")
        return " ".join(p.strip() for p in parts if p and p.strip())
    if content is None:
        return ""
    return str(content)


def _build_request_preview(req_body: Mapping[str, Any]) -> dict[str, Any]:
    """Build a safe, memory-bounded preview of an incoming chat completion request."""
    model = _truncate_text(req_body.get("model") or "unknown", 128)
    raw_messages = req_body.get("messages")
    messages_preview: list[dict[str, str]] = []
    message_count = 0
    summary = ""

    if isinstance(raw_messages, list):
        message_count = len(raw_messages)
        tail_slice = raw_messages[-MAX_PREVIEW_MESSAGES:]
        for msg in tail_slice:
            if not isinstance(msg, Mapping):
                continue
            role = _truncate_text(msg.get("role") or "user", 32)
            text = _truncate_text(_extract_message_text(msg.get("content")), MAX_MESSAGE_PREVIEW_CHARS)
            messages_preview.append({"role": role, "content": text})
        # Prefer last user message as summary, falling back to last message
        for item in reversed(messages_preview):
            if item["role"].lower() == "user" and item["content"]:
                summary = _truncate_text(item["content"], MAX_MESSAGE_PREVIEW_CHARS)
                break
        if not summary and messages_preview:
            summary = _truncate_text(messages_preview[-1]["content"], MAX_MESSAGE_PREVIEW_CHARS)
    elif isinstance(req_body.get("prompt"), str):
        summary = _truncate_text(req_body["prompt"], MAX_MESSAGE_PREVIEW_CHARS)
        messages_preview.append({"role": "prompt", "content": summary})
        message_count = 1

    preview: dict[str, Any] = {
        "model": model,
        "message_count": message_count,
        "summary": summary,
        "messages": messages_preview,
    }
    for key in ("temperature", "top_p"):
        val = req_body.get(key)
        if isinstance(val, (int, float)) and not isinstance(val, bool) and math.isfinite(float(val)):
            preview[key] = round(float(val), 4)
    for key in ("max_tokens", "n", "top_logprobs"):
        val = req_body.get(key)
        if isinstance(val, int) and not isinstance(val, bool):
            preview[key] = val
    return preview


def _build_response_preview(resp_json: Mapping[str, Any]) -> dict[str, Any]:
    """Build a safe, memory-bounded preview of an upstream chat completion response."""
    choices = resp_json.get("choices")
    text = ""
    finish_reason = ""
    choice_count = 0
    choices_preview: list[str] = []

    if isinstance(choices, list):
        choice_count = len(choices)
        for idx, ch in enumerate(choices[:4]):
            if not isinstance(ch, Mapping):
                continue
            ch_text = ""
            msg = ch.get("message")
            if isinstance(msg, Mapping) and msg.get("content") is not None:
                ch_text = _extract_message_text(msg.get("content"))
            elif isinstance(ch.get("text"), str):
                ch_text = ch["text"]
            if idx == 0:
                text = _truncate_text(ch_text, MAX_PREVIEW_CHARS)
                finish_reason = _truncate_text(ch.get("finish_reason") or "", 32)
            choices_preview.append(_truncate_text(ch_text, 240))

    usage_out: dict[str, int] = {}
    usage = resp_json.get("usage")
    if isinstance(usage, Mapping):
        for key in ("prompt_tokens", "completion_tokens", "total_tokens"):
            val = usage.get(key)
            if isinstance(val, int) and not isinstance(val, bool):
                usage_out[key] = val

    out: dict[str, Any] = {
        "text": text,
        "finish_reason": finish_reason,
        "choice_count": choice_count,
    }
    if len(choices_preview) > 1:
        out["choices_preview"] = choices_preview
    if usage_out:
        out["usage"] = usage_out
    return out


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _normalize_upstream_chat_url(upstream: str) -> str:
    base = upstream.strip().rstrip("/")
    if not base:
        raise ValueError("upstream URL must be non-empty")
    if base.endswith("/v1/chat/completions"):
        return base
    if base.endswith("/v1"):
        return f"{base}/chat/completions"
    return f"{base}/v1/chat/completions"


@dataclass(frozen=True)
class ProxyConfig:
    upstream: str = "http://127.0.0.1:8080"
    host: str = "127.0.0.1"
    port: int = 8081
    tau: float = DEFAULT_TAU
    top_logprobs: int = 16
    kernel: str = "sharp"
    vocab_size: int = DEFAULT_VOCAB_SIZE
    inject_logprobs: bool = True
    embed_envelope: bool = True
    buffer_size: int = 100
    timeout_seconds: float = 60.0

    @property
    def upstream_chat_url(self) -> str:
        return _normalize_upstream_chat_url(self.upstream)


class ProxyMetricsStore:
    """Thread-safe bounded ring buffer (maxlen=100 by default) for proxied turn telemetry."""

    def __init__(self, *, maxlen: int = 100) -> None:
        self._lock = threading.Lock()
        self._maxlen = max(1, int(maxlen))
        self._turns: deque[dict[str, Any]] = deque(maxlen=self._maxlen)
        self._total_turns = 0
        self._regime_counts: dict[str, int] = {r: 0 for r in REGIME_SEVERITY}

    @property
    def maxlen(self) -> int:
        return self._maxlen

    def record(self, turn_entry: Mapping[str, Any]) -> None:
        with self._lock:
            self._total_turns += 1
            entry = dict(turn_entry)
            entry.setdefault("turn_id", self._total_turns)
            self._turns.appendleft(entry)
            regime = str(entry.get("regime", "AMBIGUOUS_ESCALATE"))
            self._regime_counts[regime] = self._regime_counts.get(regime, 0) + 1

    def snapshot(self, config: ProxyConfig) -> dict[str, Any]:
        with self._lock:
            recent = list(self._turns)
            total = self._total_turns
            regimes = dict(self._regime_counts)

        if recent:
            n = len(recent)
            mean_a_min = math.fsum(float(t.get("a_tau_min", 0.0)) for t in recent) / n
            mean_a_max = math.fsum(float(t.get("a_tau_max", 0.0)) for t in recent) / n
            mean_tail = math.fsum(float(t.get("tail_mass", 0.0)) for t in recent) / n
            mean_k_min = math.fsum(float(t.get("k_phi_min", 0.0)) for t in recent) / n
            mean_k_max = math.fsum(float(t.get("k_phi_max", 0.0)) for t in recent) / n
            mean_phi4_min = math.fsum(float(t.get("phi4_min", 0.0)) for t in recent) / n
            cert_rate = sum(1 for t in recent if t.get("certifiable")) / n
        else:
            mean_a_min = mean_a_max = mean_tail = mean_k_min = mean_k_max = mean_phi4_min = cert_rate = 0.0

        return {
            "contract": CONTRACT,
            "version": PACKAGE_VERSION,
            "upstream": config.upstream_chat_url,
            "tau": config.tau,
            "kernel": config.kernel,
            "top_logprobs": config.top_logprobs,
            "buffer_capacity": self._maxlen,
            "aggregate": {
                "total_turns": total,
                "buffered_turns": len(recent),
                "regime_counts": regimes,
                "mean_a_tau_min": round(mean_a_min, 6),
                "mean_a_tau_max": round(mean_a_max, 6),
                "mean_tail_mass": round(mean_tail, 6),
                "mean_k_phi_min": round(mean_k_min, 6),
                "mean_k_phi_max": round(mean_k_max, 6),
                "mean_phi4_min": round(mean_phi4_min, 6),
                "certifiable_rate": round(cert_rate, 6),
            },
            "recent_turns": recent,
            "constitutional": dict(CONSTITUTIONAL_INVARIANTS),
        }


TurnRingBuffer = ProxyMetricsStore


def extract_token_top_probs(response_json: Mapping[str, Any]) -> list[dict[str, Any]]:
    """Extract per-token top-K probability lists and candidate labels from OpenAI or llama-server responses."""
    steps: list[dict[str, Any]] = []
    choices = response_json.get("choices")
    if isinstance(choices, list) and choices:
        first = choices[0]
        if isinstance(first, Mapping):
            lp_block = first.get("logprobs")
            if isinstance(lp_block, Mapping):
                content = lp_block.get("content")
                if isinstance(content, list):
                    for item in content:
                        if not isinstance(item, Mapping):
                            continue
                        top_list = item.get("top_logprobs")
                        lps: list[float] = []
                        labels: list[str] = []
                        if isinstance(top_list, list) and top_list:
                            for cand in top_list:
                                if isinstance(cand, Mapping) and "logprob" in cand:
                                    lps.append(float(cand["logprob"]))
                                    labels.append(_truncate_token(cand.get("token", ""), 48))
                        elif "logprob" in item and item["logprob"] is not None:
                            lps.append(float(item["logprob"]))
                            labels.append(_truncate_token(item.get("token", ""), 48))
                        if lps:
                            probs = probs_from_logprobs(lps)
                            # Clamp floating rounding overshoot cleanly
                            s = math.fsum(probs)
                            if s > 1.0:
                                probs = [p / s for p in probs]
                            candidates = sorted(
                                (
                                    {"token": lbl, "prob": round(p, 6)}
                                    for lbl, p in zip(labels, probs)
                                ),
                                key=lambda x: x["prob"],
                                reverse=True,
                            )
                            steps.append({
                                "token": _truncate_token(item.get("token", ""), 48),
                                "probs": probs,
                                "candidates": candidates[:MAX_TOKEN_CANDIDATES],
                            })
                    if steps:
                        return steps

                # Legacy completions format: logprobs.top_logprobs = [{tok: lp}, ...]
                legacy_tops = lp_block.get("top_logprobs")
                if isinstance(legacy_tops, list):
                    for entry in legacy_tops:
                        if isinstance(entry, Mapping) and entry:
                            labels = [_truncate_token(k, 48) for k in entry.keys()]
                            lps = [float(v) for v in entry.values()]
                            probs = probs_from_logprobs(lps)
                            s = math.fsum(probs)
                            if s > 1.0:
                                probs = [p / s for p in probs]
                            candidates = sorted(
                                (
                                    {"token": lbl, "prob": round(p, 6)}
                                    for lbl, p in zip(labels, probs)
                                ),
                                key=lambda x: x["prob"],
                                reverse=True,
                            )
                            steps.append({
                                "token": candidates[0]["token"] if candidates else "",
                                "probs": probs,
                                "candidates": candidates[:MAX_TOKEN_CANDIDATES],
                            })
                    if steps:
                        return steps

    # llama.cpp native completion_probabilities fallback
    comp_probs = response_json.get("completion_probabilities")
    if isinstance(comp_probs, list):
        for item in comp_probs:
            if not isinstance(item, Mapping):
                continue
            cand_list = item.get("top_probs") or item.get("probs")
            if isinstance(cand_list, list) and cand_list:
                probs: list[float] = []
                labels = []
                for c in cand_list:
                    if isinstance(c, Mapping) and "prob" in c:
                        probs.append(float(c["prob"]))
                        labels.append(_truncate_token(c.get("tok_str") or c.get("token") or "", 48))
                if probs:
                    s = math.fsum(probs)
                    if s > 1.0:
                        probs = [p / s for p in probs]
                    candidates = sorted(
                        (
                            {"token": lbl, "prob": round(p, 6)}
                            for lbl, p in zip(labels, probs)
                        ),
                        key=lambda x: x["prob"],
                        reverse=True,
                    )
                    steps.append({
                        "token": _truncate_token(item.get("content", ""), 48),
                        "probs": probs,
                        "candidates": candidates[:MAX_TOKEN_CANDIDATES],
                    })
    return steps


def analyze_completion_response(
    response_json: Mapping[str, Any],
    *,
    config: ProxyConfig,
) -> dict[str, Any]:
    """Compute Section 8.3 turn envelope (or Theorem 13 collision audit for multi-choice black-box)."""
    token_steps = extract_token_top_probs(response_json)
    if token_steps:
        token_envs: list[dict[str, Any]] = []
        for step in token_steps:
            env = evaluate_section83_envelope(
                step["probs"],
                tau=config.tau,
                kernel=config.kernel,
                vocab_size=config.vocab_size,
            )
            env["token"] = step["token"]
            env["top_candidates"] = step.get("candidates", [])[:MAX_TOKEN_CANDIDATES]
            token_envs.append(env)
        summary = summarize_turn_envelopes(token_envs, tau=config.tau, kernel=config.kernel)
        first_probs = sorted((float(p) for p in token_steps[0]["probs"]), reverse=True)
        summary["top_probs_sample"] = [round(p, 6) for p in first_probs[:MAX_TOP_PROBS_SAMPLE]]
        summary["per_token_preview"] = [
            {
                "token": e["token"],
                "a_tau_min": e["a_tau_min"],
                "a_tau_max": e["a_tau_max"],
                "tail_mass": e["tail_mass"],
                "k_phi_min": e["k_phi_min"],
                "k_phi_max": e["k_phi_max"],
                "certifiable": e["certifiable"],
                "regime": e["regime"],
                "top_candidates": e["top_candidates"],
            }
            for e in token_envs[:MAX_TOKEN_PREVIEW_COUNT]
        ]
        return summary

    # Black-box fallback: if multiple choices returned without logprobs, run Theorem 13 collision audit
    choices = response_json.get("choices")
    if isinstance(choices, list) and len(choices) >= 2:
        samples: list[str] = []
        for ch in choices:
            if isinstance(ch, Mapping):
                msg = ch.get("message")
                if isinstance(msg, Mapping) and isinstance(msg.get("content"), str):
                    samples.append(msg["content"])
                elif isinstance(ch.get("text"), str):
                    samples.append(ch["text"])
        if len(samples) >= 2:
            audit = collision_blackbox_audit(samples, support_size=config.vocab_size)
            return {
                "contract": CONTRACT,
                "mode": "blackbox_thm13",
                "tau": config.tau,
                "kernel": config.kernel,
                "token_count": 0,
                "a_tau_min": 0.0,
                "a_tau_max": 0.0,
                "tail_mass": 1.0,
                "k_phi_min": float(audit["m2_hat_u"]),
                "k_phi_max": float(audit["m2_hat_u"]),
                "phi4_min": 0.0,
                "phi4_max": 0.0,
                "certifiable": False,
                "regime": audit["regime"],
                "thm13_collision": audit,
                "receipt_sha384": audit["receipt_sha384"],
                "constitutional": dict(CONSTITUTIONAL_INVARIANTS),
            }

    return summarize_turn_envelopes([], tau=config.tau, kernel=config.kernel)


def _format_header_number(val: float) -> str:
    if abs(val - round(val)) < 1e-9:
        return str(int(round(val)))
    return f"{val:.4f}"


class AtauProxyServer(ThreadingHTTPServer):
    """Multi-threaded loopback HTTP server holding ProxyConfig and ProxyMetricsStore."""

    allow_reuse_address = True
    daemon_threads = True

    def __init__(self, config: ProxyConfig) -> None:
        self.config = config
        self.store = ProxyMetricsStore(maxlen=config.buffer_size)
        self.hud_html = render_hud_html(
            default_tau=config.tau,
            default_kernel=config.kernel,
        ).encode("utf-8")
        super().__init__((config.host, config.port), _AtauProxyHandler)


class _AtauProxyHandler(BaseHTTPRequestHandler):
    server: AtauProxyServer

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        return  # Keep proxy silent unless explicitly logging

    def _send_bytes(
        self,
        status: int,
        body: bytes,
        *,
        content_type: str = "application/json; charset=utf-8",
        extra_headers: Mapping[str, str] | None = None,
    ) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        if extra_headers:
            for k, v in extra_headers.items():
                self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def _send_json(
        self,
        status: int,
        payload: Mapping[str, Any],
        *,
        extra_headers: Mapping[str, str] | None = None,
    ) -> None:
        raw = json.dumps(payload, ensure_ascii=True).encode("utf-8")
        self._send_bytes(status, raw, content_type="application/json; charset=utf-8", extra_headers=extra_headers)

    def _read_json_body(self) -> tuple[dict[str, Any] | None, str | None]:
        raw_len = self.headers.get("Content-Length")
        if raw_len is None:
            return None, "Missing Content-Length header."
        try:
            length = int(raw_len)
        except ValueError:
            return None, "Invalid Content-Length header."
        if length < 0 or length > MAX_REQUEST_BYTES:
            return None, f"Request body exceeds limit ({MAX_REQUEST_BYTES} bytes)."
        raw = self.rfile.read(length)
        try:
            parsed = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            return None, f"Invalid JSON payload: {exc}"
        if not isinstance(parsed, dict):
            return None, "JSON request body must be an object."
        return parsed, None

    def do_GET(self) -> None:
        path = self.path.split("?", 1)[0]
        cfg = self.server.config
        if path == "/health":
            snap = self.server.store.snapshot(cfg)
            self._send_json(
                200,
                {
                    "status": "ok",
                    "contract": CONTRACT,
                    "version": PACKAGE_VERSION,
                    "upstream": cfg.upstream_chat_url,
                    "tau": cfg.tau,
                    "kernel": cfg.kernel,
                    "top_logprobs": cfg.top_logprobs,
                    "turns_recorded": snap["aggregate"]["total_turns"],
                    "buffer_capacity": snap["buffer_capacity"],
                    "constitutional": dict(CONSTITUTIONAL_INVARIANTS),
                },
            )
            return

        if path == "/api/metrics":
            self._send_json(200, self.server.store.snapshot(cfg))
            return

        if path in ("/", "/hud"):
            self._send_bytes(
                200,
                self.server.hud_html,
                content_type="text/html; charset=utf-8",
            )
            return

        if path == "/favicon.ico":
            self._send_bytes(204, b"", content_type="image/x-icon")
            return

        self._send_json(404, {"error": f"Unknown endpoint: {path}"})

    def do_POST(self) -> None:
        path = self.path.split("?", 1)[0]
        if path == "/api/probe":
            self._handle_probe()
            return
        if path == "/v1/chat/completions":
            self._handle_chat_completions()
            return
        self._send_json(404, {"error": f"Unknown POST endpoint: {path}"})

    def _handle_probe(self) -> None:
        body, err = self._read_json_body()
        if err or body is None:
            self._send_json(400, {"error": err or "Invalid request"})
            return

        cfg = self.server.config
        try:
            tau = float(body.get("tau", cfg.tau))
            kernel = str(body.get("kernel", cfg.kernel))
            vocab_size = int(body.get("vocab_size", cfg.vocab_size))

            if "samples" in body or "counts" in body:
                raw_input = body["samples"] if "samples" in body else body["counts"]
                support_size = int(body.get("support_size", 20000))
                z_alpha = float(body.get("z_alpha", 3.0))
                audit = collision_blackbox_audit(raw_input, support_size=support_size, z_alpha=z_alpha)
                self._send_json(200, audit)
                return

            if "logprobs" in body:
                probs = probs_from_logprobs(body["logprobs"])
            elif "probs" in body:
                probs = [float(p) for p in body["probs"]]
            else:
                self._send_json(400, {"error": "Provide 'probs', 'logprobs', 'samples', or 'counts'."})
                return

            env = evaluate_section83_envelope(probs, tau=tau, kernel=kernel, vocab_size=vocab_size)
            parity = verify_layer_cake_parity(probs)
            env["layer_cake_parity"] = {
                "all_passed": parity["all_passed"],
                "max_abs_error": parity["max_abs_error"],
            }
            self._send_json(200, env)
        except (TypeError, ValueError) as exc:
            self._send_json(400, {"error": str(exc)})

    def _handle_chat_completions(self) -> None:
        body, err = self._read_json_body()
        if err or body is None:
            self._send_json(400, {"error": err or "Invalid request"})
            return

        cfg = self.server.config
        if body.get("stream") is True:
            # Force non-streaming upstream so exact token logprobs can be inspected cleanly
            body["stream"] = False

        if cfg.inject_logprobs:
            if "logprobs" not in body:
                body["logprobs"] = True
            if body.get("logprobs") and "top_logprobs" not in body:
                body["top_logprobs"] = cfg.top_logprobs

        req_bytes = json.dumps(body, ensure_ascii=True).encode("utf-8")
        forward_headers = {
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
        auth = self.headers.get("Authorization")
        if auth:
            forward_headers["Authorization"] = auth

        t0 = time.monotonic()
        upstream_req = urllib.request.Request(
            cfg.upstream_chat_url,
            data=req_bytes,
            headers=forward_headers,
            method="POST",
        )
        try:
            with urllib.request.urlopen(upstream_req, timeout=cfg.timeout_seconds) as resp:
                status_code = int(resp.status)
                raw_resp = resp.read(MAX_RESPONSE_BYTES)
        except urllib.error.HTTPError as exc:
            err_body = exc.read(MAX_RESPONSE_BYTES)
            self._send_bytes(exc.code, err_body or b'{"error":"upstream_http_error"}')
            return
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            self._send_json(502, {"error": "upstream_unreachable", "detail": str(exc)})
            return

        latency_ms = round((time.monotonic() - t0) * 1000.0, 2)
        try:
            resp_json = json.loads(raw_resp.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            self._send_bytes(status_code, raw_resp)
            return

        if not isinstance(resp_json, dict):
            self._send_bytes(status_code, raw_resp)
            return

        telemetry = analyze_completion_response(resp_json, config=cfg)
        model_name = _truncate_text(resp_json.get("model") or body.get("model") or "unknown", 128)
        turn_record: dict[str, Any] = {
            "timestamp_utc": _utc_now_iso(),
            "model": model_name,
            "tau": telemetry.get("tau", cfg.tau),
            "kernel": telemetry.get("kernel", cfg.kernel),
            "latency_ms": latency_ms,
            "mode": telemetry.get("mode", "section83_top_k"),
            "token_count": telemetry.get("token_count", 0),
            "a_tau_min": telemetry.get("a_tau_min", 0.0),
            "a_tau_max": telemetry.get("a_tau_max", 0.0),
            "a_tau_peak_min": telemetry.get("a_tau_peak_min", 0),
            "a_tau_peak_max": telemetry.get("a_tau_peak_max", 0),
            "tail_mass": telemetry.get("tail_mass", 1.0),
            "k_phi_min": telemetry.get("k_phi_min", 0.0),
            "k_phi_max": telemetry.get("k_phi_max", 0.0),
            "phi4_min": telemetry.get("phi4_min", 0.0),
            "phi4_max": telemetry.get("phi4_max", 0.0),
            "certifiable_fraction": telemetry.get("certifiable_fraction", 0.0),
            "certifiable": bool(telemetry.get("certifiable", False)),
            "regime": telemetry.get("regime", "AMBIGUOUS_ESCALATE"),
            "receipt_sha384": telemetry.get("receipt_sha384", ""),
            "request_preview": _build_request_preview(body),
            "response_preview": _build_response_preview(resp_json),
            "top_probs_sample": list(telemetry.get("top_probs_sample", []))[:MAX_TOP_PROBS_SAMPLE],
            "per_token_preview": list(telemetry.get("per_token_preview", []))[:MAX_TOKEN_PREVIEW_COUNT],
        }
        if isinstance(telemetry.get("thm13_collision"), Mapping):
            turn_record["thm13_collision"] = dict(telemetry["thm13_collision"])
        self.server.store.record(turn_record)

        extra_headers = {
            "X-Atau-Min": _format_header_number(float(telemetry.get("a_tau_min", 0.0))),
            "X-Atau-Max": _format_header_number(float(telemetry.get("a_tau_max", 0.0))),
            "X-Atau-Tail-Mass": f"{float(telemetry.get('tail_mass', 1.0)):.6f}",
            "X-Atau-Kphi-Min": f"{float(telemetry.get('k_phi_min', 0.0)):.6f}",
            "X-Atau-Kphi-Max": f"{float(telemetry.get('k_phi_max', 0.0)):.6f}",
            "X-Atau-Certifiable": "true" if telemetry.get("certifiable") else "false",
            "X-Atau-Regime": str(telemetry.get("regime", "AMBIGUOUS_ESCALATE")),
            "X-Atau-Receipt-SHA384": str(telemetry.get("receipt_sha384", "")),
        }

        if cfg.embed_envelope:
            resp_json["atau_telemetry"] = telemetry

        self._send_json(status_code, resp_json, extra_headers=extra_headers)


def create_proxy_server(config: ProxyConfig) -> AtauProxyServer:
    """Create a configured AtauProxyServer instance."""
    return AtauProxyServer(config)


def run_self_test() -> dict[str, Any]:
    """Run an offline end-to-end math + loopback proxy self-verification suite."""
    checks: dict[str, Any] = {}

    # 1. Layer-cake identity parity (< 1e-12 across all 4 kernels)
    dist = [0.65, 0.20, 0.10, 0.05]
    parity = verify_layer_cake_parity(dist)
    checks["layer_cake_parity"] = {
        "passed": bool(parity["all_passed"]),
        "max_abs_error": parity["max_abs_error"],
        "kernels_checked": list(KERNELS),
    }

    # 2. Section 8.3 pigeonhole certifiability at K=16, tau=0.16
    top16 = [0.42, 0.24, 0.12, 0.04, 0.03, 0.02] + [0.01] * 10
    env_cert = evaluate_section83_envelope(top16, tau=0.16, kernel="sharp")
    env_bound = evaluate_section83_envelope([0.22, 0.20], tau=0.16, kernel="sharp")
    checks["section83_envelope"] = {
        "passed": (
            env_cert["certifiable"] is True
            and env_cert["a_tau_min"] == 2
            and env_cert["a_tau_max"] == 2
            and env_bound["certifiable"] is False
            and env_bound["a_tau_max"] > env_bound["a_tau_min"]
        ),
        "certified_a_tau": [env_cert["a_tau_min"], env_cert["a_tau_max"]],
        "bounded_a_tau": [env_bound["a_tau_min"], env_bound["a_tau_max"]],
        "certified_regime": env_cert["regime"],
    }

    # 3. Theorem 13 collision U-statistic
    thm13 = collision_blackbox_audit(["alpha", "alpha", "alpha", "beta", "alpha"], support_size=20000)
    checks["thm13_collision"] = {
        "passed": (
            thm13["verdict"] == "DECIDE_SIGNAL"
            and abs(thm13["m2_hat_u"] - 0.6) < 1e-12
            and thm13["s_min"] is not None
        ),
        "m2_hat_u": thm13["m2_hat_u"],
        "verdict": thm13["verdict"],
    }

    # 4. End-to-end loopback proxy round-trip with ephemeral local mock upstream
    captured_req: dict[str, Any] = {}

    class _MockUpstreamHandler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
            return

        def do_POST(self) -> None:
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length)
            captured_req.update(json.loads(raw.decode("utf-8")))
            payload = {
                "id": "chatcmpl-selftest",
                "object": "chat.completion",
                "model": "mock-local-7b",
                "choices": [
                    {
                        "index": 0,
                        "message": {"role": "assistant", "content": "Paris"},
                        "finish_reason": "stop",
                        "logprobs": {
                            "content": [
                                {
                                    "token": "Paris",
                                    "logprob": math.log(0.91),
                                    "top_logprobs": [
                                        {"token": "Paris", "logprob": math.log(0.91)},
                                        {"token": "Lyon", "logprob": math.log(0.05)},
                                        {"token": "Nice", "logprob": math.log(0.02)},
                                        {"token": "Other", "logprob": math.log(0.01)},
                                    ],
                                }
                            ]
                        },
                    }
                ],
            }
            out = json.dumps(payload).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(out)))
            self.end_headers()
            self.wfile.write(out)

    upstream_srv = ThreadingHTTPServer(("127.0.0.1", 0), _MockUpstreamHandler)
    upstream_port = upstream_srv.server_address[1]
    upstream_thread = threading.Thread(
        target=upstream_srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True
    )
    upstream_thread.start()

    proxy_cfg = ProxyConfig(
        upstream=f"http://127.0.0.1:{upstream_port}",
        host="127.0.0.1",
        port=0,
        tau=0.16,
        top_logprobs=16,
    )
    proxy_srv = create_proxy_server(proxy_cfg)
    proxy_port = proxy_srv.server_address[1]
    proxy_thread = threading.Thread(
        target=proxy_srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True
    )
    proxy_thread.start()

    try:
        base = f"http://127.0.0.1:{proxy_port}"
        chat_req = urllib.request.Request(
            f"{base}/v1/chat/completions",
            data=json.dumps({"model": "mock-local-7b", "messages": [{"role": "user", "content": "Capital of France?"}]}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(chat_req, timeout=5.0) as resp:
            hdr_regime = resp.headers.get("X-Atau-Regime")
            hdr_amin = resp.headers.get("X-Atau-Min")
            hdr_amax = resp.headers.get("X-Atau-Max")
            hdr_sha = resp.headers.get("X-Atau-Receipt-SHA384")
            body = json.loads(resp.read().decode("utf-8"))

        with urllib.request.urlopen(f"{base}/api/metrics", timeout=5.0) as mresp:
            metrics = json.loads(mresp.read().decode("utf-8"))

        with urllib.request.urlopen(f"{base}/hud", timeout=5.0) as hresp:
            hud_text = hresp.read().decode("utf-8")

        zero_cdn = ("http://" not in hud_text) and ("https://" not in hud_text)
        zero_inner_html = "innerHTML" not in hud_text
        recent_turn = metrics["recent_turns"][0] if metrics.get("recent_turns") else {}
        previews_ok = (
            isinstance(recent_turn.get("request_preview"), dict)
            and isinstance(recent_turn.get("response_preview"), dict)
            and isinstance(recent_turn.get("top_probs_sample"), list)
            and len(recent_turn.get("top_probs_sample", [])) > 0
        )
        checks["loopback_proxy_roundtrip"] = {
            "passed": (
                captured_req.get("logprobs") is True
                and captured_req.get("top_logprobs") == 16
                and hdr_regime == "SHARP_COMMIT"
                and hdr_amin == "1"
                and hdr_amax == "1"
                and isinstance(hdr_sha, str)
                and len(hdr_sha) == 96
                and metrics["aggregate"]["total_turns"] == 1
                and "atau_telemetry" in body
                and previews_ok
                and zero_cdn
                and zero_inner_html
            ),
            "injected_top_logprobs": captured_req.get("top_logprobs"),
            "header_regime": hdr_regime,
            "header_atau": [hdr_amin, hdr_amax],
            "metrics_turns": metrics["aggregate"]["total_turns"],
            "previews_ok": previews_ok,
            "hud_zero_cdn": zero_cdn,
            "hud_zero_inner_html": zero_inner_html,
        }
    finally:
        proxy_srv.shutdown()
        proxy_srv.server_close()
        upstream_srv.shutdown()
        upstream_srv.server_close()

    all_passed = all(bool(item["passed"]) for item in checks.values())
    return {
        "contract": CONTRACT,
        "version": PACKAGE_VERSION,
        "all_passed": all_passed,
        "checks": checks,
        "constitutional": dict(CONSTITUTIONAL_INVARIANTS),
    }
