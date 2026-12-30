"""Exact pure-stdlib Operational Metacognition math core for atau-proxy.

Implements:
  - Accessible Volume: A_tau(p) = |{x : p(x) > tau}|
  - Kloster Functional via exact sorted-knot layer-cake quadrature:
        K_phi(p) = int_0^1 phi'(tau) A_tau(p) d(tau) = sum_x phi(p(x))
    for kernels: shannon, gini, sqrt, sharp (M_4^(1/4) quartic sharpness)
  - Section 8.3 Top-K Exact Tail-Mass Envelope (pigeonhole certifiability for
    A_tau and Karamata/Schur majorization bounds for K_phi)
  - Theorem 13 Unbiased Collision U-Statistic for black-box multi-sample streams
  - Deterministic SHA-384 telemetry receipts

Constitutional Axiom:
  measurement != evidence != belief update != action
"""

from __future__ import annotations

from collections import Counter
import hashlib
import json
import math
from typing import Any, Callable, Mapping, Sequence

CONTRACT: str = "atau-proxy/v0.1"
PACKAGE_VERSION: str = "0.1.0"
DEFAULT_TAU: float = 0.16
DEFAULT_VOCAB_SIZE: int = 152064
KERNELS: tuple[str, ...] = ("shannon", "gini", "sqrt", "sharp")

CONSTITUTIONAL_INVARIANTS: dict[str, Any] = {
    "axiom": "measurement != evidence != belief update != action",
    "advisory_only": True,
    "clinical_action_authorized": False,
    "cure_claim": False,
    "wet_lab_validation_required": True,
    "sentience_claimed": False,
    "zoe_clone_claimed": False,
    "l5_agi_qualified": False,
    "external_actions": 0,
}

REGIME_SEVERITY: dict[str, int] = {
    "SHARP_COMMIT": 0,
    "OPTIMAL_BREADTH": 1,
    "AMBIGUOUS_ESCALATE": 2,
    "NOISE_ABSTAIN": 3,
}


def canonical_json(payload: Any) -> str:
    """Serialize payload into deterministic canonical JSON."""
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def canonical_sha384(payload: Any) -> str:
    """Compute deterministic SHA-384 hex digest over canonical JSON."""
    return hashlib.sha384(canonical_json(payload).encode("utf-8")).hexdigest()


def _validate_finite(val: Any, name: str) -> float:
    if isinstance(val, bool) or not isinstance(val, (int, float)) or not math.isfinite(float(val)):
        raise ValueError(f"{name} must be a finite real number, got {val!r}")
    return float(val)


def _validate_tau(tau: float) -> float:
    t = _validate_finite(tau, "tau")
    if not (0.0 < t < 1.0):
        raise ValueError(f"tau must lie strictly in (0, 1), got {t!r}")
    return t


def _validate_probs(probs: Sequence[float], *, allow_sub_simplex: bool = True) -> list[float]:
    if not probs:
        raise ValueError("probs must be non-empty")
    cleaned: list[float] = []
    for raw in probs:
        v = _validate_finite(raw, "prob")
        if v < -1e-12 or v > 1.0 + 1e-9:
            raise ValueError(f"probability must lie in [0, 1], got {v!r}")
        cleaned.append(min(1.0, max(0.0, v)))
    total = math.fsum(cleaned)
    if total > 1.0 + 1e-6:
        raise ValueError(f"probabilities sum to {total:.9f} > 1.0")
    if not allow_sub_simplex and abs(total - 1.0) > 1e-6:
        raise ValueError(f"full simplex probabilities must sum to 1.0 within 1e-6, got {total:.9f}")
    return cleaned


def probs_from_logprobs(logprobs: Sequence[float]) -> list[float]:
    """Convert natural log-probabilities (<= 0) into probabilities in (0, 1]."""
    if not logprobs:
        raise ValueError("logprobs must be non-empty")
    out: list[float] = []
    for raw in logprobs:
        lp = _validate_finite(raw, "logprob")
        if lp > 1e-9:
            raise ValueError(f"natural log-probability must be <= 0, got {lp!r}")
        out.append(math.exp(min(0.0, lp)))
    return out


def tight_strict_upper_bound(tau: float) -> int:
    """Exact strict-inequality Markov upper bound ceil(1/tau) - 1 for A_tau(p)."""
    t = _validate_tau(tau)
    return max(0, int(math.ceil(1.0 / t - 1e-12)) - 1)


def accessible_volume(probs: Sequence[float], tau: float) -> int:
    """Exact Accessible Volume A_tau(p) = |{x : p(x) > tau}|."""
    t = _validate_tau(tau)
    cleaned = _validate_probs(probs, allow_sub_simplex=True)
    return sum(1 for p in cleaned if p > t)


def kloster_knot_quadrature(probs: Sequence[float], phi: Callable[[float], float]) -> float:
    """Exact sorted-knot Lebesgue quadrature for K_phi(p) = int_0^1 phi'(tau) A_tau(p) d(tau).

    Assumes phi(0) = 0 and phi is absolutely continuous on [0, 1].
    """
    ordered = sorted(_validate_finite(v, "p") for v in probs)
    n = len(ordered)
    if n == 0:
        return 0.0
    prev = 0.0
    phi_prev = float(phi(0.0))
    terms: list[float] = []
    for idx, knot in enumerate(ordered):
        if knot > prev:
            phi_curr = float(phi(knot))
            terms.append(float(n - idx) * (phi_curr - phi_prev))
            prev = knot
            phi_prev = phi_curr
    return math.fsum(terms)


def _kernel_spec(kernel: str) -> tuple[Callable[[float], float], bool]:
    """Return (phi, is_convex) for supported Kloster kernels with phi(0) = 0."""
    name = kernel.strip().lower()
    if name == "shannon":
        return (lambda u: -u * math.log(u) if u > 0.0 else 0.0, False)
    if name == "gini":
        return (lambda u: u * (1.0 - u), False)
    if name == "sqrt":
        return (lambda u: math.sqrt(max(0.0, u)), False)
    if name == "sharp":
        return (lambda u: u * u * u * u, True)
    raise ValueError(f"Unsupported kernel {kernel!r}; choose one of {KERNELS}")


def kloster_functional(probs: Sequence[float], kernel: str = "sharp") -> dict[str, Any]:
    """Evaluate K_phi(p) both directly and via exact sorted-knot layer-cake quadrature."""
    name = kernel.strip().lower()
    phi, is_convex = _kernel_spec(name)
    cleaned = _validate_probs(probs, allow_sub_simplex=True)

    direct_raw = math.fsum(phi(p) for p in cleaned)
    knot_raw = kloster_knot_quadrature(cleaned, phi)
    raw_abs_err = abs(direct_raw - knot_raw)

    result: dict[str, Any] = {
        "kernel": name,
        "convex": is_convex,
        "additive_direct": direct_raw,
        "additive_layer_cake": knot_raw,
        "additive_abs_error": raw_abs_err,
        "parity_ok": raw_abs_err < 1e-12,
    }
    if name == "sharp":
        phi4_direct = max(0.0, direct_raw) ** 0.25
        phi4_knot = max(0.0, knot_raw) ** 0.25
        phi4_err = abs(phi4_direct - phi4_knot)
        result["value"] = phi4_knot
        result["direct_value"] = phi4_direct
        result["layer_cake_value"] = phi4_knot
        result["abs_error"] = phi4_err
        result["parity_ok"] = (raw_abs_err < 1e-12) and (phi4_err < 1e-12)
    else:
        result["value"] = knot_raw
        result["direct_value"] = direct_raw
        result["layer_cake_value"] = knot_raw
        result["abs_error"] = raw_abs_err
    return result


def verify_layer_cake_parity(probs: Sequence[float], *, tol: float = 1e-12) -> dict[str, Any]:
    """Verify exact layer-cake identity across all four canonical kernels."""
    per_kernel = {k: kloster_functional(probs, kernel=k) for k in KERNELS}
    max_err = max(
        max(info["abs_error"], info["additive_abs_error"])
        for info in per_kernel.values()
    )
    return {
        "tolerance": tol,
        "max_abs_error": max_err,
        "all_passed": max_err < tol,
        "kernels": per_kernel,
    }


def _tail_majorization_bounds(
    top_probs_desc: Sequence[float],
    tail_mass: float,
    kernel: str,
    vocab_size: int,
) -> tuple[float, float]:
    """Exact Karamata/Schur majorization bounds [k_phi_min, k_phi_max] for unobserved tail.

    Every unobserved token satisfies 0 <= q_j <= p_last and sum_j q_j = tail_mass.
    """
    phi, is_convex = _kernel_spec(kernel)
    obs_val = kloster_knot_quadrature(top_probs_desc, phi)
    if tail_mass <= 1e-15:
        if kernel == "sharp":
            root = max(0.0, obs_val) ** 0.25
            return root, root
        return obs_val, obs_val

    p_last = top_probs_desc[-1] if top_probs_desc else 1.0
    cap = min(p_last, tail_mass) if p_last > 0.0 else 0.0

    # Concentrated tail allocation: m full chunks of size `cap` + remainder
    if cap > 1e-15:
        m_full = int(math.floor(tail_mass / cap + 1e-12))
        rem = max(0.0, tail_mass - m_full * cap)
        delta_conc = float(m_full) * phi(cap) + (phi(rem) if rem > 1e-15 else 0.0)
        min_slots = m_full + (1 if rem > 1e-15 else 0)
    else:
        delta_conc = 0.0
        min_slots = 1

    # Dispersed (uniform) tail allocation across remaining vocabulary slots
    remaining_slots = max(min_slots, vocab_size - len(top_probs_desc))
    if remaining_slots > 0 and tail_mass > 1e-15:
        atom = tail_mass / float(remaining_slots)
        delta_unif = float(remaining_slots) * phi(atom)
    else:
        delta_unif = 0.0

    if is_convex:
        # Convex phi(u) = u^4: uniform tail minimizes (0 in V -> inf limit), concentrated maximizes
        raw_min = obs_val + min(delta_unif, delta_conc)
        raw_max = obs_val + max(delta_unif, delta_conc)
        if kernel == "sharp":
            return max(0.0, raw_min) ** 0.25, max(0.0, raw_max) ** 0.25
        return raw_min, raw_max

    # Concave phi (shannon, gini, sqrt): concentrated tail minimizes, uniform maximizes
    raw_min = obs_val + min(delta_conc, delta_unif)
    raw_max = obs_val + max(delta_conc, delta_unif)
    return raw_min, raw_max


def classify_regime(
    *,
    a_tau_min: int,
    a_tau_max: int,
    certifiable: bool,
    phi4_min: float,
    phi4_max: float,
) -> str:
    """Classify distribution into SHARP_COMMIT, OPTIMAL_BREADTH, AMBIGUOUS_ESCALATE, or NOISE_ABSTAIN."""
    if a_tau_max == 0 or phi4_max < 0.28:
        return "NOISE_ABSTAIN"
    if not certifiable:
        return "AMBIGUOUS_ESCALATE"
    if a_tau_min == 1 and phi4_min >= 0.55:
        return "SHARP_COMMIT"
    if 2 <= a_tau_min <= 4 and phi4_min >= 0.35:
        return "OPTIMAL_BREADTH"
    return "AMBIGUOUS_ESCALATE"


def evaluate_section83_envelope(
    top_k_probs: Sequence[float],
    *,
    tau: float = DEFAULT_TAU,
    kernel: str = "sharp",
    vocab_size: int = DEFAULT_VOCAB_SIZE,
) -> dict[str, Any]:
    """Compute exact Section 8.3 Top-K tail-mass envelope for A_tau(p) and K_phi(p)."""
    t = _validate_tau(tau)
    k_name = kernel.strip().lower()
    _kernel_spec(k_name)
    if vocab_size < 2:
        raise ValueError(f"vocab_size must be >= 2, got {vocab_size!r}")

    probs = sorted(_validate_probs(top_k_probs, allow_sub_simplex=True), reverse=True)
    p_sum = math.fsum(probs)
    tail_mass = max(0.0, 1.0 - p_sum)
    p_last = probs[-1]
    top1 = probs[0]
    top2 = probs[1] if len(probs) > 1 else 0.0
    markov_cap = tight_strict_upper_bound(t)

    a_min = sum(1 for p in probs if p > t)
    if p_last <= t or tail_mass <= t:
        a_max = a_min
    else:
        extra = max(0, int(math.ceil(tail_mass / max(t, 1e-12) - 1e-12)) - 1)
        a_max = min(markov_cap, a_min + extra)

    a_min = min(a_min, markov_cap)
    a_max = max(a_min, min(a_max, markov_cap))
    certifiable = a_min == a_max

    k_phi_min, k_phi_max = _tail_majorization_bounds(probs, tail_mass, k_name, vocab_size)
    phi4_min, phi4_max = _tail_majorization_bounds(probs, tail_mass, "sharp", vocab_size)
    shannon_min, shannon_max = _tail_majorization_bounds(probs, tail_mass, "shannon", vocab_size)

    regime = classify_regime(
        a_tau_min=a_min,
        a_tau_max=a_max,
        certifiable=certifiable,
        phi4_min=phi4_min,
        phi4_max=phi4_max,
    )

    body: dict[str, Any] = {
        "contract": CONTRACT,
        "tau": t,
        "kernel": k_name,
        "vocab_size": int(vocab_size),
        "k_observed": len(probs),
        "p_observed_sum": round(p_sum, 12),
        "p_last": round(p_last, 12),
        "top1_prob": round(top1, 12),
        "top2_prob": round(top2, 12),
        "top1_margin": round(top1 - top2, 12),
        "tail_mass": round(tail_mass, 12),
        "markov_cap": markov_cap,
        "a_tau_min": a_min,
        "a_tau_max": a_max,
        "certifiable": certifiable,
        "k_phi_min": round(k_phi_min, 12),
        "k_phi_max": round(k_phi_max, 12),
        "k_phi_width": round(max(0.0, k_phi_max - k_phi_min), 12),
        "phi4_min": round(phi4_min, 12),
        "phi4_max": round(phi4_max, 12),
        "shannon_min": round(shannon_min, 12),
        "shannon_max": round(shannon_max, 12),
        "shannon_width": round(max(0.0, shannon_max - shannon_min), 12),
        "regime": regime,
    }
    body["receipt_sha384"] = canonical_sha384(body)
    body["constitutional"] = dict(CONSTITUTIONAL_INVARIANTS)
    return body


def collision_u_statistic(counts: Sequence[int]) -> float:
    """Theorem 13 unbiased collision estimator M2_hat_U = sum_i c_i(c_i - 1) / [S(S - 1)]."""
    py_counts = [int(c) for c in counts]
    if any(c < 0 for c in py_counts):
        raise ValueError("Histogram counts must be non-negative")
    draws = sum(py_counts)
    if draws < 2:
        return 0.0
    num = sum(c * (c - 1) for c in py_counts)
    return float(num) / float(draws * (draws - 1))


def collision_null_variance(support_size: int, draws: int) -> float:
    """Theorem 13 exact variance of M2_hat_U under uniform null u_N."""
    if support_size < 2 or draws < 2:
        return 0.0
    return (2.0 * float(support_size - 1)) / (
        float(support_size * support_size) * float(draws * (draws - 1))
    )


def collision_s_min(m2: float, support_size: int, z_alpha: float = 3.0) -> int | None:
    """Theorem 13 exact quadratic inversion for minimum sample budget S_min(p, z_alpha)."""
    if support_size < 2:
        raise ValueError(f"support_size must be >= 2, got {support_size!r}")
    z = _validate_finite(z_alpha, "z_alpha")
    if z <= 0.0:
        raise ValueError(f"z_alpha must be > 0, got {z!r}")
    m2_val = _validate_finite(m2, "m2")
    if m2_val <= 1.0 / float(support_size):
        return None
    excess = float(support_size) * m2_val - 1.0
    disc = 1.0 + (8.0 * float(support_size - 1) * (z * z)) / (excess * excess)
    return max(2, int(math.ceil(0.5 * (1.0 + math.sqrt(disc)))))


def collision_blackbox_audit(
    samples_or_counts: Sequence[str] | Sequence[int] | Mapping[Any, int],
    *,
    support_size: int = 20000,
    z_alpha: float = 3.0,
) -> dict[str, Any]:
    """Run Theorem 13 black-box multi-sample collision audit when logprobs are unavailable."""
    if support_size < 2:
        raise ValueError(f"support_size must be >= 2, got {support_size!r}")
    z = _validate_finite(z_alpha, "z_alpha")
    if z <= 0.0:
        raise ValueError(f"z_alpha must be > 0, got {z!r}")

    if isinstance(samples_or_counts, Mapping):
        counts = [int(v) for v in samples_or_counts.values()]
        unique_classes = sum(1 for c in counts if c > 0)
    else:
        items = list(samples_or_counts)
        if not items:
            counts = []
            unique_classes = 0
        elif all(isinstance(x, int) and not isinstance(x, bool) for x in items):
            counts = [int(x) for x in items]
            unique_classes = sum(1 for c in counts if c > 0)
        else:
            normalized = [str(x).strip() for x in items]
            hist = Counter(normalized)
            counts = list(hist.values())
            unique_classes = len(hist)

    draws = sum(counts)
    m2_hat = collision_u_statistic(counts)
    var_null = collision_null_variance(support_size, draws)
    z_score = (m2_hat - 1.0 / float(support_size)) / math.sqrt(var_null) if var_null > 0.0 else 0.0
    s_min = collision_s_min(m2_hat, support_size, z_alpha=z)
    verdict = "DECIDE_SIGNAL" if (draws >= 2 and z_score >= z) else "CONTINUE_SAMPLING"

    if draws < 2:
        regime = "AMBIGUOUS_ESCALATE"
    elif verdict == "DECIDE_SIGNAL" and m2_hat >= 0.55:
        regime = "SHARP_COMMIT"
    elif verdict == "DECIDE_SIGNAL":
        regime = "OPTIMAL_BREADTH"
    else:
        regime = "NOISE_ABSTAIN" if m2_hat <= 1.0 / float(support_size) else "AMBIGUOUS_ESCALATE"

    body: dict[str, Any] = {
        "contract": CONTRACT,
        "mode": "blackbox_thm13",
        "draws": draws,
        "unique_classes": unique_classes,
        "support_size": int(support_size),
        "m2_hat_u": round(m2_hat, 12),
        "null_variance": round(var_null, 15),
        "z_score": round(z_score, 8),
        "z_alpha": z,
        "s_min": s_min,
        "verdict": verdict,
        "regime": regime,
    }
    body["receipt_sha384"] = canonical_sha384(body)
    body["constitutional"] = dict(CONSTITUTIONAL_INVARIANTS)
    return body


def summarize_turn_envelopes(
    token_envelopes: Sequence[Mapping[str, Any]],
    *,
    tau: float = DEFAULT_TAU,
    kernel: str = "sharp",
) -> dict[str, Any]:
    """Aggregate per-token Section 8.3 envelopes into a turn-level telemetry summary."""
    t = _validate_tau(tau)
    if not token_envelopes:
        body: dict[str, Any] = {
            "contract": CONTRACT,
            "mode": "no_logprobs",
            "tau": t,
            "kernel": kernel,
            "token_count": 0,
            "a_tau_min": 0.0,
            "a_tau_max": 0.0,
            "a_tau_peak_min": 0,
            "a_tau_peak_max": 0,
            "tail_mass": 1.0,
            "k_phi_min": 0.0,
            "k_phi_max": 0.0,
            "phi4_min": 0.0,
            "phi4_max": 0.0,
            "certifiable_fraction": 0.0,
            "certifiable": False,
            "regime": "AMBIGUOUS_ESCALATE",
            "regime_counts": {r: 0 for r in REGIME_SEVERITY},
        }
        body["receipt_sha384"] = canonical_sha384(body)
        body["constitutional"] = dict(CONSTITUTIONAL_INVARIANTS)
        return body

    n = len(token_envelopes)
    a_min_vals = [int(e["a_tau_min"]) for e in token_envelopes]
    a_max_vals = [int(e["a_tau_max"]) for e in token_envelopes]
    tail_vals = [float(e["tail_mass"]) for e in token_envelopes]
    k_min_vals = [float(e["k_phi_min"]) for e in token_envelopes]
    k_max_vals = [float(e["k_phi_max"]) for e in token_envelopes]
    p4_min_vals = [float(e["phi4_min"]) for e in token_envelopes]
    p4_max_vals = [float(e["phi4_max"]) for e in token_envelopes]
    cert_count = sum(1 for e in token_envelopes if e["certifiable"])

    regime_counts = {r: 0 for r in REGIME_SEVERITY}
    for e in token_envelopes:
        r = str(e["regime"])
        regime_counts[r] = regime_counts.get(r, 0) + 1

    mean_a_min = math.fsum(a_min_vals) / n
    mean_a_max = math.fsum(a_max_vals) / n
    mean_tail = math.fsum(tail_vals) / n
    mean_k_min = math.fsum(k_min_vals) / n
    mean_k_max = math.fsum(k_max_vals) / n
    mean_p4_min = math.fsum(p4_min_vals) / n
    mean_p4_max = math.fsum(p4_max_vals) / n
    all_certifiable = cert_count == n

    # Conservative turn-level regime aggregation
    if regime_counts["NOISE_ABSTAIN"] > 0 and mean_p4_max < 0.35:
        turn_regime = "NOISE_ABSTAIN"
    elif not all_certifiable or (regime_counts["AMBIGUOUS_ESCALATE"] / n) >= 0.35:
        turn_regime = "AMBIGUOUS_ESCALATE"
    elif regime_counts["OPTIMAL_BREADTH"] > 0 and (
        regime_counts["OPTIMAL_BREADTH"] >= regime_counts["SHARP_COMMIT"] or mean_a_min >= 1.5
    ):
        turn_regime = "OPTIMAL_BREADTH"
    elif mean_p4_min >= 0.55 and mean_a_max <= 1.5:
        turn_regime = "SHARP_COMMIT"
    elif mean_p4_min >= 0.35 and mean_a_max <= 4.0:
        turn_regime = "OPTIMAL_BREADTH"
    else:
        turn_regime = "AMBIGUOUS_ESCALATE"

    body = {
        "contract": CONTRACT,
        "mode": "section83_top_k",
        "tau": t,
        "kernel": kernel,
        "token_count": n,
        "a_tau_min": round(mean_a_min, 6),
        "a_tau_max": round(mean_a_max, 6),
        "a_tau_peak_min": max(a_min_vals),
        "a_tau_peak_max": max(a_max_vals),
        "tail_mass": round(mean_tail, 6),
        "k_phi_min": round(mean_k_min, 6),
        "k_phi_max": round(mean_k_max, 6),
        "phi4_min": round(mean_p4_min, 6),
        "phi4_max": round(mean_p4_max, 6),
        "certifiable_fraction": round(cert_count / n, 6),
        "certifiable": all_certifiable,
        "regime": turn_regime,
        "regime_counts": regime_counts,
    }
    body["receipt_sha384"] = canonical_sha384(body)
    body["constitutional"] = dict(CONSTITUTIONAL_INVARIANTS)
    return body
