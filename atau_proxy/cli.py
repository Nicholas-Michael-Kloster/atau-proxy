"""Command-line interface for atau-proxy."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Sequence

from . import __version__
from .math_core import (
    DEFAULT_TAU,
    DEFAULT_VOCAB_SIZE,
    KERNELS,
    collision_blackbox_audit,
    evaluate_section83_envelope,
    probs_from_logprobs,
    verify_layer_cake_parity,
)
from .proxy import ProxyConfig, create_proxy_server, run_self_test


def _parse_float_csv(raw: str) -> list[float]:
    parts = [tok.strip() for tok in raw.split(",") if tok.strip()]
    if not parts:
        raise ValueError("Expected a non-empty comma-separated list of numbers.")
    return [float(tok) for tok in parts]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="atau-proxy",
        description=(
            "Zero-dependency local LLM logprob metacognition proxy implementing "
            "Accessible Volume A_tau(p), Kloster functional K_phi(p), Section 8.3 "
            "exact tail-mass envelopes, Theorem 13 collision statistics, and live AMOLED HUD."
        ),
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")

    sub = parser.add_subparsers(dest="command", required=True)

    p_serve = sub.add_parser("serve", help="Run the loopback OpenAI-compatible metacognition proxy + /hud.")
    p_serve.add_argument("--upstream", default="http://127.0.0.1:8080", help="Upstream OpenAI-compatible base URL or /v1/chat/completions endpoint.")
    p_serve.add_argument("--host", default="127.0.0.1", help="Bind host (default 127.0.0.1 loopback).")
    p_serve.add_argument("--port", type=int, default=8081, help="Listen port (default 8081).")
    p_serve.add_argument("--tau", type=float, default=DEFAULT_TAU, help=f"Accessible Volume threshold tau in (0,1) (default {DEFAULT_TAU}).")
    p_serve.add_argument("--top-logprobs", type=int, default=16, help="top_logprobs count to auto-inject (default 16).")
    p_serve.add_argument("--kernel", choices=KERNELS, default="sharp", help="Kloster kernel: shannon, gini, sqrt, sharp (default sharp).")
    p_serve.add_argument("--vocab-size", type=int, default=DEFAULT_VOCAB_SIZE, help=f"Vocabulary size for tail-mass bounds (default {DEFAULT_VOCAB_SIZE}).")
    p_serve.add_argument("--no-inject-logprobs", action="store_true", help="Do not auto-inject logprobs/top_logprobs into upstream requests.")
    p_serve.add_argument("--no-embed-envelope", action="store_true", help="Do not embed atau_telemetry inside JSON response bodies (headers only).")

    p_probe = sub.add_parser("probe", help="Evaluate a distribution or black-box sample stream offline.")
    group = p_probe.add_mutually_exclusive_group(required=True)
    group.add_argument("--probs", help="Comma-separated top-K probabilities (e.g. 0.65,0.20,0.10,0.05).")
    group.add_argument("--logprobs", help="Comma-separated top-K natural log-probabilities (e.g. -0.43,-1.61,-2.30).")
    group.add_argument("--samples", help="Comma-separated black-box text samples for Theorem 13 collision audit.")
    p_probe.add_argument("--tau", type=float, default=DEFAULT_TAU, help=f"Accessible Volume threshold tau (default {DEFAULT_TAU}).")
    p_probe.add_argument("--kernel", choices=KERNELS, default="sharp", help="Kloster kernel (default sharp).")
    p_probe.add_argument("--vocab-size", type=int, default=DEFAULT_VOCAB_SIZE, help=f"Vocabulary size (default {DEFAULT_VOCAB_SIZE}).")
    p_probe.add_argument("--support-size", type=int, default=20000, help="Support size N for Theorem 13 collision audit (default 20000).")
    p_probe.add_argument("--z-alpha", type=float, default=3.0, help="Stopping z-score threshold for Theorem 13 (default 3.0).")
    p_probe.add_argument("--json", action="store_true", help="Emit canonical JSON output.")

    p_test = sub.add_parser("self-test", help="Run built-in math parity and loopback proxy self-verification.")
    p_test.add_argument("--json", action="store_true", help="Emit JSON output.")

    return parser


def _render_probe_text(res: dict) -> str:
    if res.get("mode") == "blackbox_thm13":
        return "\n".join([
            f"[atau-proxy :: probe (Theorem 13 Black-Box)]",
            f"  draws          : {res['draws']} (unique={res['unique_classes']})",
            f"  M2_hat_U       : {res['m2_hat_u']:.6f}",
            f"  z_score        : {res['z_score']:.4f} (threshold={res['z_alpha']})",
            f"  S_min          : {res['s_min']}",
            f"  verdict        : {res['verdict']} -> {res['regime']}",
            f"  receipt_sha384 : {res['receipt_sha384'][:32]}...",
        ])
    return "\n".join([
        f"[atau-proxy :: probe (Section 8.3 Envelope)]",
        f"  tau / kernel   : {res['tau']} / {res['kernel']}",
        f"  A_tau envelope : [{res['a_tau_min']}, {res['a_tau_max']}] (certifiable={res['certifiable']})",
        f"  tail_mass      : {res['tail_mass']:.6f} (p_last={res['p_last']:.6f})",
        f"  K_phi envelope : [{res['k_phi_min']:.6f}, {res['k_phi_max']:.6f}]",
        f"  Phi_4 bounds   : [{res['phi4_min']:.6f}, {res['phi4_max']:.6f}]",
        f"  Shannon bounds : [{res['shannon_min']:.6f}, {res['shannon_max']:.6f}] (width={res['shannon_width']:.4f})",
        f"  regime         : {res['regime']}",
        f"  receipt_sha384 : {res['receipt_sha384'][:32]}...",
    ])


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "serve":
            cfg = ProxyConfig(
                upstream=args.upstream,
                host=args.host,
                port=args.port,
                tau=args.tau,
                top_logprobs=args.top_logprobs,
                kernel=args.kernel,
                vocab_size=args.vocab_size,
                inject_logprobs=not args.no_inject_logprobs,
                embed_envelope=not args.no_embed_envelope,
            )
            srv = create_proxy_server(cfg)
            print(
                f"atau-proxy v{__version__} listening on http://{cfg.host}:{cfg.port} "
                f"(HUD: http://{cfg.host}:{cfg.port}/hud -> upstream: {cfg.upstream_chat_url}, tau={cfg.tau})",
                flush=True,
            )
            try:
                srv.serve_forever()
            except KeyboardInterrupt:
                pass
            finally:
                srv.server_close()
            return 0

        if args.command == "probe":
            if args.samples is not None:
                samples = [s.strip() for s in args.samples.split(",") if s.strip()]
                res = collision_blackbox_audit(samples, support_size=args.support_size, z_alpha=args.z_alpha)
            else:
                probs = (
                    probs_from_logprobs(_parse_float_csv(args.logprobs))
                    if args.logprobs is not None
                    else _parse_float_csv(args.probs)
                )
                res = evaluate_section83_envelope(
                    probs,
                    tau=args.tau,
                    kernel=args.kernel,
                    vocab_size=args.vocab_size,
                )
                parity = verify_layer_cake_parity(probs)
                res["layer_cake_parity"] = {
                    "all_passed": parity["all_passed"],
                    "max_abs_error": parity["max_abs_error"],
                }
            if args.json:
                print(json.dumps(res, indent=2, sort_keys=True, ensure_ascii=True))
            else:
                print(_render_probe_text(res))
            return 0

        if args.command == "self-test":
            report = run_self_test()
            if args.json:
                print(json.dumps(report, indent=2, sort_keys=True, ensure_ascii=True))
            else:
                status = "PASS" if report["all_passed"] else "FAIL"
                print(f"[atau-proxy :: self-test] {status}")
                for name, detail in report["checks"].items():
                    mark = "OK" if detail["passed"] else "FAIL"
                    print(f"  [{mark}] {name}")
            return 0 if report["all_passed"] else 1
    except (ValueError, OSError) as exc:
        print(f"atau-proxy error: {exc}", file=sys.stderr)
        return 2

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
