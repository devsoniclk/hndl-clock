"""Mosca's inequality: data is exposed if  x + y > z
x = years the data must stay secret (shelf life)
y = years needed to migrate the system to post-quantum crypto
z = years until a cryptographically relevant quantum computer (CRQC) exists

z is uncertain, so it is given either as fixed scenarios or as a cumulative
probability curve [(years_from_now, P(CRQC exists by then)), ...] that you
choose from your own threat-intelligence source.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Optional, Sequence, Tuple

QUANTUM_VULNERABLE = {"rsa", "ecdsa", "ecdh", "ed25519", "x25519", "dh", "dsa", "ecc"}
QUANTUM_WEAKENED = {"aes-128", "sha-1", "3des"}


@dataclass
class Asset:
    name: str
    shelf_life: float          # x, years
    migration: float           # y, years
    crypto: str = "rsa"
    owner: str = ""
    notes: str = ""

    @property
    def horizon(self) -> float:
        return self.shelf_life + self.migration


@dataclass
class Result:
    asset: Asset
    vulnerable: bool
    scenarios: List[Tuple[float, bool, float]] = field(default_factory=list)  # (z, exposed, slack)
    probability: Optional[float] = None
    start_by: Optional[float] = None   # years from now to start migrating (worst scenario)

    @property
    def status(self) -> str:
        if not self.vulnerable:
            return "SAFE-ALGO"
        if self.probability is not None:
            p = self.probability
            return "CRITICAL" if p >= 0.5 else "HIGH" if p >= 0.2 else "MEDIUM" if p >= 0.05 else "LOW"
        if any(e for _, e, _ in self.scenarios):
            return "CRITICAL" if all(e for _, e, _ in self.scenarios) else "HIGH"
        return "LOW"


def interpolate_cdf(curve: Sequence[Tuple[float, float]], t: float) -> float:
    """P(CRQC exists within t years), linear between points, flat outside."""
    pts = sorted(curve)
    if not pts:
        raise ValueError("empty probability curve")
    for (_, p) in pts:
        if not 0.0 <= p <= 1.0:
            raise ValueError("probabilities must be within [0, 1]")
    if any(b[1] < a[1] for a, b in zip(pts, pts[1:])):
        raise ValueError("cumulative probabilities must not decrease")
    if t <= pts[0][0]:
        return pts[0][1] if t == pts[0][0] else (pts[0][1] * t / pts[0][0] if pts[0][0] > 0 else pts[0][1])
    for (t0, p0), (t1, p1) in zip(pts, pts[1:]):
        if t0 <= t <= t1:
            return p0 if t1 == t0 else p0 + (p1 - p0) * (t - t0) / (t1 - t0)
    return pts[-1][1]


def assess(asset: Asset, scenarios: Sequence[float] = (), curve: Sequence[Tuple[float, float]] = ()) -> Result:
    if asset.shelf_life < 0 or asset.migration < 0:
        raise ValueError(f"{asset.name}: shelf_life and migration must be >= 0")
    algo = asset.crypto.lower()
    # Only Shor-breakable public-key algorithms count as exposed. Grover-weakened
    # symmetric algorithms (QUANTUM_WEAKENED) need larger keys, not a race against z.
    vulnerable = algo in QUANTUM_VULNERABLE
    r = Result(asset=asset, vulnerable=vulnerable)
    if not vulnerable:
        return r
    for z in scenarios:
        r.scenarios.append((z, asset.horizon > z, z - asset.horizon))
    if curve:
        r.probability = interpolate_cdf(curve, asset.horizon)
    if scenarios:
        r.start_by = min(scenarios) - asset.horizon
    return r
