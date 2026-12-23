# Contributing to `atau-proxy`

Thank you for contributing to `atau-proxy`.

## Design Principles

1. **Zero External Dependencies**: Python 3.10+ standard library only for both runtime and tests.
2. **Exact Mathematical Fidelity**: All layer-cake quadrature checks must maintain `< 1e-12` parity against direct sums, and Section 8.3 envelopes must remain provably sound under arbitrary unobserved tail allocations.
3. **Zero-CDN Live HUD**: `atau_proxy/hud.py` must remain 100% offline with zero external URLs, scripts, fonts, or stylesheets.
4. **Loopback Safety**: Default host binding must remain `127.0.0.1`; never log credentials or `Authorization` headers.

## Running Tests & Self-Test

```bash
python3 -m unittest discover -s tests -v
python3 -m atau_proxy self-test --json
```
