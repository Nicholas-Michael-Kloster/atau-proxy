"""Mathematical verification tests for atau_proxy.math_core."""

from __future__ import annotations

import math
import random
import unittest

from atau_proxy.math_core import (
    KERNELS,
    accessible_volume,
    collision_blackbox_audit,
    collision_null_variance,
    collision_s_min,
    collision_u_statistic,
    evaluate_section83_envelope,
    kloster_functional,
    probs_from_logprobs,
    tight_strict_upper_bound,
    verify_layer_cake_parity,
)


class TestKlosterMathCore(unittest.TestCase):
    def test_layer_cake_parity_under_1e12_all_kernels(self) -> None:
        distributions = [
            [1.0],
            [0.65, 0.20, 0.10, 0.05],
            [0.45, 0.30, 0.20, 0.05],
            [0.10] * 10,
            [0.50, 0.25, 0.125, 0.0625, 0.03125, 0.03125],
            [0.40, 0.20, 0.10, 0.05],  # sub-simplex (top-K truncated)
        ]
        for dist in distributions:
            parity = verify_layer_cake_parity(dist, tol=1e-12)
            self.assertTrue(parity["all_passed"], f"Parity failed for {dist}: {parity['max_abs_error']}")
            self.assertLess(parity["max_abs_error"], 1e-12)
            for kernel in KERNELS:
                self.assertLess(parity["kernels"][kernel]["abs_error"], 1e-12)
                self.assertLess(parity["kernels"][kernel]["additive_abs_error"], 1e-12)

    def test_accessible_volume_and_markov_cap(self) -> None:
        probs = [0.50, 0.20, 0.16, 0.14]
        # Strict inequality: 0.16 is NOT > 0.16
        self.assertEqual(accessible_volume(probs, 0.16), 2)
        self.assertEqual(tight_strict_upper_bound(0.16), 6)
        self.assertEqual(tight_strict_upper_bound(0.25), 3)
        self.assertEqual(tight_strict_upper_bound(0.50), 1)

    def test_section83_pigeonhole_certifiability_k16_tau016(self) -> None:
        # K=16, tau=0.16: p_(16) = 0.01 <= 0.16 -> certified exact despite tail_mass = 0.20 > 0.16!
        top16 = [0.40, 0.22, 0.05] + [0.01] * 13
        env = evaluate_section83_envelope(top16, tau=0.16, kernel="sharp", vocab_size=152064)
        self.assertTrue(env["certifiable"])
        self.assertEqual(env["a_tau_min"], 2)
        self.assertEqual(env["a_tau_max"], 2)
        self.assertAlmostEqual(env["tail_mass"], 0.20, places=9)
        # Phi_4 width stays razor-tight while Shannon width blows up on 152k vocab!
        self.assertLess(env["phi4_max"] - env["phi4_min"], 1e-4)
        self.assertGreater(env["shannon_width"], 1.5)

        # Certified via small residual tail_mass <= tau even when p_last > tau
        env_res = evaluate_section83_envelope([0.55, 0.35], tau=0.16, kernel="sharp")
        self.assertTrue(env_res["certifiable"])
        self.assertEqual(env_res["a_tau_min"], 2)
        self.assertEqual(env_res["a_tau_max"], 2)
        self.assertAlmostEqual(env_res["tail_mass"], 0.10, places=9)

        # Non-certifiable bounded case: p_last = 0.20 > 0.16 and tail_mass = 0.58 > 0.16
        env_unc = evaluate_section83_envelope([0.22, 0.20], tau=0.16, kernel="sharp")
        self.assertFalse(env_unc["certifiable"])
        self.assertEqual(env_unc["a_tau_min"], 2)
        self.assertEqual(env_unc["a_tau_max"], 5)  # 2 + (ceil(0.58/0.16) - 1) = 2 + 3 = 5
        self.assertEqual(env_unc["regime"], "AMBIGUOUS_ESCALATE")

    def test_karamata_envelope_soundness_against_random_full_vocab_completions(self) -> None:
        rng = random.Random(20260401)
        vocab_size = 512
        for kernel in KERNELS:
            for _ in range(25):
                # Generate a random full-vocabulary distribution sorted descending
                raw = [rng.random() ** 3 for _ in range(vocab_size)]
                s = math.fsum(raw)
                full = sorted((x / s for x in raw), reverse=True)
                top_k = full[:16]
                env = evaluate_section83_envelope(top_k, tau=0.16, kernel=kernel, vocab_size=vocab_size)
                true_a = accessible_volume(full, 0.16)
                true_k = kloster_functional(full, kernel=kernel)["value"]

                self.assertGreaterEqual(true_a, env["a_tau_min"])
                self.assertLessEqual(true_a, env["a_tau_max"])
                self.assertGreaterEqual(true_k, env["k_phi_min"] - 1e-9)
                self.assertLessEqual(true_k, env["k_phi_max"] + 1e-9)

    def test_all_four_regimes(self) -> None:
        sharp = evaluate_section83_envelope([0.92, 0.04, 0.02, 0.02], tau=0.16)
        self.assertEqual(sharp["regime"], "SHARP_COMMIT")

        breadth = evaluate_section83_envelope([0.45, 0.30, 0.20, 0.05], tau=0.16)
        self.assertEqual(breadth["regime"], "OPTIMAL_BREADTH")

        ambig = evaluate_section83_envelope([0.22, 0.20], tau=0.16)
        self.assertEqual(ambig["regime"], "AMBIGUOUS_ESCALATE")

        noise = evaluate_section83_envelope([0.10] * 10, tau=0.16)
        self.assertEqual(noise["regime"], "NOISE_ABSTAIN")

    def test_theorem13_collision_ustat_and_stopping(self) -> None:
        # 4 copies of "A", 1 copy of "B" -> S=5, pairs = 4*3 / (5*4) = 12/20 = 0.6
        self.assertAlmostEqual(collision_u_statistic([4, 1]), 0.6, places=12)
        self.assertAlmostEqual(collision_u_statistic([1, 1, 1, 1]), 0.0, places=12)
        self.assertGreater(collision_null_variance(20000, 5), 0.0)

        s_min = collision_s_min(0.6, support_size=20000, z_alpha=3.0)
        self.assertIsNotNone(s_min)
        self.assertGreaterEqual(s_min, 2)
        self.assertIsNone(collision_s_min(1.0 / 20000.0, support_size=20000, z_alpha=3.0))

        sig = collision_blackbox_audit(["alpha", "alpha", "alpha", "beta", "alpha"], support_size=20000)
        self.assertEqual(sig["verdict"], "DECIDE_SIGNAL")
        self.assertEqual(sig["regime"], "SHARP_COMMIT")
        self.assertEqual(len(sig["receipt_sha384"]), 96)

        flat = collision_blackbox_audit(["a", "b", "c", "d", "e"], support_size=20000)
        self.assertEqual(flat["verdict"], "CONTINUE_SAMPLING")
        self.assertEqual(flat["regime"], "NOISE_ABSTAIN")

    def test_logprobs_conversion_and_receipt_determinism(self) -> None:
        lps = [math.log(0.65), math.log(0.20), math.log(0.10), math.log(0.05)]
        probs = probs_from_logprobs(lps)
        e1 = evaluate_section83_envelope(probs, tau=0.16, kernel="sharp")
        e2 = evaluate_section83_envelope(probs, tau=0.16, kernel="sharp")
        self.assertEqual(e1["receipt_sha384"], e2["receipt_sha384"])
        self.assertEqual(len(e1["receipt_sha384"]), 96)

        with self.assertRaises(ValueError):
            probs_from_logprobs([0.5])
        with self.assertRaises(ValueError):
            evaluate_section83_envelope([0.7, 0.7], tau=0.16)


if __name__ == "__main__":
    unittest.main()
