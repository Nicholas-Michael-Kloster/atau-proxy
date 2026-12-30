"""End-to-end loopback proxy, HUD zero-CDN, and CLI integration tests."""

from __future__ import annotations

from contextlib import redirect_stdout
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import io
import json
import math
import threading
import unittest
import urllib.request

from atau_proxy.cli import main as cli_main
from atau_proxy.proxy import (
    MAX_MESSAGE_PREVIEW_CHARS,
    MAX_PREVIEW_CHARS,
    MAX_TOP_PROBS_SAMPLE,
    ProxyConfig,
    TurnRingBuffer,
    create_proxy_server,
)


class TestAtauProxyServer(unittest.TestCase):
    def setUp(self) -> None:
        self.upstream_requests: list[dict] = []
        self.next_mode: str = "sharp"
        test_case = self

        class MockOpenAIHandler(BaseHTTPRequestHandler):
            def log_message(self, format: str, *args) -> None:  # noqa: A002
                return

            def do_POST(self) -> None:
                length = int(self.headers.get("Content-Length", "0"))
                req_json = json.loads(self.rfile.read(length).decode("utf-8"))
                test_case.upstream_requests.append(req_json)

                if test_case.next_mode == "blackbox_multi":
                    payload = {
                        "id": "chatcmpl-bb",
                        "object": "chat.completion",
                        "model": "mock-blackbox",
                        "choices": [
                            {"index": 0, "message": {"role": "assistant", "content": "Option A"}, "logprobs": None},
                            {"index": 1, "message": {"role": "assistant", "content": "Option A"}, "logprobs": None},
                            {"index": 2, "message": {"role": "assistant", "content": "Option A"}, "logprobs": None},
                            {"index": 3, "message": {"role": "assistant", "content": "Option B"}, "logprobs": None},
                        ],
                    }
                elif test_case.next_mode == "breadth":
                    payload = {
                        "id": "chatcmpl-breadth",
                        "object": "chat.completion",
                        "model": "mock-llama-8b",
                        "choices": [
                            {
                                "index": 0,
                                "message": {"role": "assistant", "content": "blue sky"},
                                "logprobs": {
                                    "content": [
                                        {
                                            "token": "blue",
                                            "logprob": math.log(0.42),
                                            "top_logprobs": [
                                                {"token": "blue", "logprob": math.log(0.42)},
                                                {"token": "gray", "logprob": math.log(0.30)},
                                                {"token": "gold", "logprob": math.log(0.20)},
                                                {"token": "red", "logprob": math.log(0.05)},
                                            ],
                                        },
                                        {
                                            "token": " sky",
                                            "logprob": math.log(0.48),
                                            "top_logprobs": [
                                                {"token": " sky", "logprob": math.log(0.48)},
                                                {"token": " sea", "logprob": math.log(0.32)},
                                                {"token": " fog", "logprob": math.log(0.15)},
                                            ],
                                        },
                                    ]
                                },
                            }
                        ],
                    }
                else:
                    payload = {
                        "id": "chatcmpl-sharp",
                        "object": "chat.completion",
                        "model": "mock-llama-8b",
                        "choices": [
                            {
                                "index": 0,
                                "message": {"role": "assistant", "content": "42"},
                                "logprobs": {
                                    "content": [
                                        {
                                            "token": "42",
                                            "logprob": math.log(0.93),
                                            "top_logprobs": [
                                                {"token": "42", "logprob": math.log(0.93)},
                                                {"token": "41", "logprob": math.log(0.03)},
                                                {"token": "43", "logprob": math.log(0.02)},
                                                {"token": "40", "logprob": math.log(0.01)},
                                            ],
                                        }
                                    ]
                                },
                            }
                        ],
                    }

                raw = json.dumps(payload).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)

        self.upstream = ThreadingHTTPServer(("127.0.0.1", 0), MockOpenAIHandler)
        self.upstream_port = self.upstream.server_address[1]
        threading.Thread(
            target=self.upstream.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True
        ).start()

        cfg = ProxyConfig(
            upstream=f"http://127.0.0.1:{self.upstream_port}",
            host="127.0.0.1",
            port=0,
            tau=0.16,
            top_logprobs=16,
            kernel="sharp",
        )
        self.proxy = create_proxy_server(cfg)
        self.proxy_port = self.proxy.server_address[1]
        threading.Thread(
            target=self.proxy.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True
        ).start()
        self.base_url = f"http://127.0.0.1:{self.proxy_port}"

    def tearDown(self) -> None:
        self.proxy.shutdown()
        self.proxy.server_close()
        self.upstream.shutdown()
        self.upstream.server_close()

    def _post_json(self, path: str, payload: dict) -> tuple[int, dict[str, str], dict]:
        req = urllib.request.Request(
            f"{self.base_url}{path}",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=5.0) as resp:
            headers = {k.lower(): v for k, v in resp.headers.items()}
            body = json.loads(resp.read().decode("utf-8"))
            return int(resp.status), headers, body

    def test_end_to_end_forwarding_headers_metrics_and_blackbox_fallback(self) -> None:
        # 1. Sharp completion -> auto-injects logprobs + top_logprobs=16
        self.next_mode = "sharp"
        status, hdrs, body = self._post_json(
            "/v1/chat/completions",
            {"model": "mock-llama-8b", "messages": [{"role": "user", "content": "6 * 7?"}]},
        )
        self.assertEqual(status, 200)
        self.assertTrue(self.upstream_requests[-1]["logprobs"])
        self.assertEqual(self.upstream_requests[-1]["top_logprobs"], 16)
        self.assertEqual(hdrs["x-atau-min"], "1")
        self.assertEqual(hdrs["x-atau-max"], "1")
        self.assertEqual(hdrs["x-atau-certifiable"], "true")
        self.assertEqual(hdrs["x-atau-regime"], "SHARP_COMMIT")
        self.assertEqual(len(hdrs["x-atau-receipt-sha384"]), 96)
        self.assertEqual(body["atau_telemetry"]["regime"], "SHARP_COMMIT")

        # 2. Creative breadth completion
        self.next_mode = "breadth"
        status_b, hdrs_b, body_b = self._post_json(
            "/v1/chat/completions",
            {"model": "mock-llama-8b", "messages": [{"role": "user", "content": "Color?"}]},
        )
        self.assertEqual(status_b, 200)
        self.assertEqual(hdrs_b["x-atau-regime"], "OPTIMAL_BREADTH")
        self.assertEqual(body_b["atau_telemetry"]["token_count"], 2)

        # 3. Black-box multi-choice completion -> Theorem 13 collision fallback
        self.next_mode = "blackbox_multi"
        status_bb, hdrs_bb, body_bb = self._post_json(
            "/v1/chat/completions",
            {"model": "mock-blackbox", "n": 4, "messages": [{"role": "user", "content": "Pick"}]},
        )
        self.assertEqual(status_bb, 200)
        self.assertEqual(body_bb["atau_telemetry"]["mode"], "blackbox_thm13")
        self.assertEqual(body_bb["atau_telemetry"]["thm13_collision"]["verdict"], "DECIDE_SIGNAL")
        self.assertEqual(hdrs_bb["x-atau-regime"], "OPTIMAL_BREADTH")

        # 4. GET /health and GET /api/metrics reflect all 3 recorded turns
        with urllib.request.urlopen(f"{self.base_url}/health", timeout=5.0) as hresp:
            health = json.loads(hresp.read().decode("utf-8"))
        self.assertEqual(health["status"], "ok")
        self.assertEqual(health["turns_recorded"], 3)

        with urllib.request.urlopen(f"{self.base_url}/api/metrics", timeout=5.0) as mresp:
            metrics = json.loads(mresp.read().decode("utf-8"))
        self.assertEqual(metrics["aggregate"]["total_turns"], 3)
        self.assertEqual(len(metrics["recent_turns"]), 3)
        # Verify all 7 non-clinical constitutional invariants are preserved
        const = metrics["constitutional"]
        self.assertTrue(const["advisory_only"])
        self.assertFalse(const["clinical_action_authorized"])
        self.assertFalse(const["cure_claim"])
        self.assertTrue(const["wet_lab_validation_required"])
        self.assertFalse(const["sentience_claimed"])
        self.assertFalse(const["zoe_clone_claimed"])
        self.assertFalse(const["l5_agi_qualified"])

        # Verify bounded turn previews in TurnRingBuffer (newest first: blackbox, breadth, sharp)
        turn_bb, turn_breadth, turn_sharp = metrics["recent_turns"]
        self.assertEqual(turn_sharp["turn_id"], 1)
        self.assertEqual(turn_sharp["model"], "mock-llama-8b")
        self.assertEqual(turn_sharp["request_preview"]["summary"], "6 * 7?")
        self.assertEqual(turn_sharp["response_preview"]["text"], "42")
        self.assertGreaterEqual(len(turn_sharp["top_probs_sample"]), 4)
        self.assertAlmostEqual(turn_sharp["top_probs_sample"][0], 0.93, places=2)
        self.assertEqual(len(turn_sharp["per_token_preview"]), 1)
        self.assertEqual(turn_sharp["per_token_preview"][0]["top_candidates"][0]["token"], "42")

        self.assertEqual(turn_breadth["turn_id"], 2)
        self.assertEqual(turn_breadth["request_preview"]["summary"], "Color?")
        self.assertEqual(turn_breadth["response_preview"]["text"], "blue sky")
        self.assertEqual(len(turn_breadth["per_token_preview"]), 2)
        self.assertEqual(turn_breadth["per_token_preview"][1]["token"], " sky")

        self.assertEqual(turn_bb["turn_id"], 3)
        self.assertEqual(turn_bb["model"], "mock-blackbox")
        self.assertEqual(turn_bb["mode"], "blackbox_thm13")
        self.assertEqual(turn_bb["response_preview"]["choice_count"], 4)
        self.assertEqual(len(turn_bb["response_preview"]["choices_preview"]), 4)
        self.assertIn("thm13_collision", turn_bb)

    def test_turn_ring_buffer_bounded_previews_and_eviction(self) -> None:
        buf = TurnRingBuffer(maxlen=2)
        buf.record({"model": "m1", "regime": "SHARP_COMMIT", "receipt_sha384": "a" * 96})
        buf.record({"model": "m2", "regime": "OPTIMAL_BREADTH", "receipt_sha384": "b" * 96})
        buf.record({"model": "m3", "regime": "NOISE_ABSTAIN", "receipt_sha384": "c" * 96})
        snap = buf.snapshot(ProxyConfig(upstream="http://127.0.0.1:8080"))
        self.assertEqual(snap["aggregate"]["total_turns"], 3)
        self.assertEqual(snap["aggregate"]["buffered_turns"], 2)
        self.assertEqual([t["turn_id"] for t in snap["recent_turns"]], [3, 2])

        # Huge prompt/response payload is safely truncated inside TurnRingBuffer
        self.next_mode = "sharp"
        long_prompt = "X" * (MAX_PREVIEW_CHARS * 4)
        status, _, _ = self._post_json(
            "/v1/chat/completions",
            {"model": "mock-llama-8b", "messages": [{"role": "user", "content": long_prompt}]},
        )
        self.assertEqual(status, 200)
        with urllib.request.urlopen(f"{self.base_url}/api/metrics", timeout=5.0) as mresp:
            latest = json.loads(mresp.read().decode("utf-8"))["recent_turns"][0]
        self.assertLessEqual(len(latest["request_preview"]["summary"]), MAX_MESSAGE_PREVIEW_CHARS)
        self.assertLessEqual(len(latest["response_preview"]["text"]), MAX_PREVIEW_CHARS)
        self.assertLessEqual(len(latest["top_probs_sample"]), MAX_TOP_PROBS_SAMPLE)

    def test_probe_endpoint_and_zero_cdn_hud(self) -> None:
        status, _, probe = self._post_json(
            "/api/probe",
            {"probs": [0.65, 0.20, 0.10, 0.05], "tau": 0.16, "kernel": "sharp"},
        )
        self.assertEqual(status, 200)
        self.assertEqual(probe["a_tau_min"], 2)
        self.assertEqual(probe["a_tau_max"], 2)
        self.assertTrue(probe["certifiable"])
        self.assertTrue(probe["layer_cake_parity"]["all_passed"])

        with urllib.request.urlopen(f"{self.base_url}/hud", timeout=5.0) as resp:
            ctype = resp.headers.get("Content-Type", "")
            html = resp.read().decode("utf-8")
        self.assertIn("text/html", ctype)
        self.assertIn("ATAU PROXY // LIVE METACOGNITION HUD", html)
        self.assertIn("#000000", html)
        self.assertIn("line-height: 1.5;", html)
        # Strict zero-CDN, zero-innerHTML, zero-em-dash hygiene
        self.assertNotIn("http://", html)
        self.assertNotIn("https://", html)
        self.assertNotIn("innerHTML", html)
        self.assertNotIn("outerHTML", html)
        self.assertNotIn("\u2014", html)
        # Frontier AI Lab terminology: Compare (not Comparer)
        self.assertNotIn("Comparer", html)
        # 3-pane workbench elements
        for marker in (
            'id="tab-workbench"',
            'id="tab-compare"',
            'id="tab-probe"',
            'id="toggle-inspector-btn"',
            'id="inspector-drawer"',
            'data-regime="ALL"',
            'data-regime="SHARP_COMMIT"',
            'data-regime="OPTIMAL_BREADTH"',
            'data-regime="AMBIGUOUS_ESCALATE"',
            'data-regime="NOISE_ABSTAIN"',
            'id="filter-cert-only"',
            'id="filter-search"',
            'id="filter-count"',
            'data-req-lens="pretty"',
            'data-req-lens="raw"',
            'data-resp-lens="pretty"',
            'data-resp-lens="raw"',
            'data-resp-lens="tokens"',
            "Send to Probe",
            'id="compare-select-a"',
            'id="compare-select-b"',
            "Delta A_tau",
            "Delta K_phi",
            "Regime Transition",
            "advisory_only=true",
            "clinical_action_authorized=false",
            "cure_claim=false",
            "wet_lab_validation_required=true",
            "sentience_claimed=false",
            "zoe_clone_claimed=false",
            "l5_agi_qualified=false",
        ):
            self.assertIn(marker, html)

    def test_cli_self_test_and_probe(self) -> None:
        buf_self = io.StringIO()
        with redirect_stdout(buf_self):
            rc_self = cli_main(["self-test", "--json"])
        self.assertEqual(rc_self, 0)
        st = json.loads(buf_self.getvalue())
        self.assertTrue(st["all_passed"])
        self.assertTrue(st["checks"]["loopback_proxy_roundtrip"]["passed"])

        buf_probe = io.StringIO()
        with redirect_stdout(buf_probe):
            rc_probe = cli_main(["probe", "--probs", "0.65,0.20,0.10,0.05", "--tau", "0.16", "--json"])
        self.assertEqual(rc_probe, 0)
        pr = json.loads(buf_probe.getvalue())
        self.assertEqual(pr["a_tau_min"], 2)
        self.assertEqual(pr["a_tau_max"], 2)
        self.assertEqual(pr["regime"], "OPTIMAL_BREADTH")


if __name__ == "__main__":
    unittest.main()
