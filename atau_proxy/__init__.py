"""Zero-dependency local LLM logprob metacognition proxy.

Implements Accessible Volume A_tau(p), Kloster functional K_phi(p),
Section 8.3 top-K exact tail-mass envelopes, Theorem 13 unbiased collision
U-statistics, and a zero-CDN live AMOLED HUD.
"""

from __future__ import annotations

from .math_core import (
    CONSTITUTIONAL_INVARIANTS,
    CONTRACT,
    KERNELS,
    accessible_volume,
    canonical_sha384,
    collision_blackbox_audit,
    collision_null_variance,
    collision_s_min,
    collision_u_statistic,
    evaluate_section83_envelope,
    kloster_functional,
    kloster_knot_quadrature,
    probs_from_logprobs,
    summarize_turn_envelopes,
    tight_strict_upper_bound,
    verify_layer_cake_parity,
)
from .proxy import (
    AtauProxyServer,
    ProxyConfig,
    ProxyMetricsStore,
    TurnRingBuffer,
    create_proxy_server,
    run_self_test,
)

__version__ = "0.1.0"

__all__ = [
    "CONSTITUTIONAL_INVARIANTS",
    "CONTRACT",
    "KERNELS",
    "AtauProxyServer",
    "ProxyConfig",
    "ProxyMetricsStore",
    "TurnRingBuffer",
    "__version__",
    "accessible_volume",
    "canonical_sha384",
    "collision_blackbox_audit",
    "collision_null_variance",
    "collision_s_min",
    "collision_u_statistic",
    "create_proxy_server",
    "evaluate_section83_envelope",
    "kloster_functional",
    "kloster_knot_quadrature",
    "probs_from_logprobs",
    "run_self_test",
    "summarize_turn_envelopes",
    "tight_strict_upper_bound",
    "verify_layer_cake_parity",
]
