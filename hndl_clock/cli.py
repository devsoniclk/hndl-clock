from __future__ import annotations
import argparse, json, sys
from . import __version__
from .io import load_assets, parse_curve
from .model import assess

ORDER = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3, "SAFE-ALGO": 4}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="hndl-clock", description="Quantum harvest-now-decrypt-later exposure calculator (Mosca's inequality x + y > z).")
    ap.add_argument("inventory", help="CSV or JSON with name, shelf_life, migration, crypto")
    ap.add_argument("--crqc-years", default="", help="comma list of scenario years until a CRQC, e.g. 8,12,20")
    ap.add_argument("--curve", default="", help="your CDF: years:prob pairs, e.g. 5:0.05,10:0.3,15:0.6")
    ap.add_argument("--format", choices=["table", "json"], default="table")
    ap.add_argument("--fail-on", choices=["critical", "high", "medium", "never"], default="never")
    ap.add_argument("--version", action="version", version=__version__)
    a = ap.parse_args(argv)
    scen = [float(x) for x in a.crqc_years.split(",") if x.strip()]
    curve = parse_curve(a.curve) if a.curve else []
    if not scen and not curve:
        ap.error("give --crqc-years and/or --curve (your own CRQC timeline assumptions)")
    results = sorted((assess(x, scen, curve) for x in load_assets(a.inventory)), key=lambda r: ORDER[r.status])
    if a.format == "json":
        print(json.dumps([{"name": r.asset.name, "crypto": r.asset.crypto, "horizon_years": r.asset.horizon,
                           "status": r.status, "probability_exposed": r.probability, "start_migration_within_years": r.start_by,
                           "scenarios": [{"crqc_years": z, "exposed": e, "slack_years": s} for z, e, s in r.scenarios]} for r in results], indent=2))
    else:
        print(f"{'STATUS':10} {'ASSET':28} {'ALGO':8} {'x+y':>5} {'P(exposed)':>10} {'start by':>9}")
        for r in results:
            p = "-" if r.probability is None else f"{r.probability:.0%}"
            s = "-" if r.start_by is None else ("OVERDUE" if r.start_by < 0 else f"{r.start_by:.1f}y")
            print(f"{r.status:10} {r.asset.name[:28]:28} {r.asset.crypto[:8]:8} {r.asset.horizon:5.1f} {p:>10} {s:>9}")
        print("\nx+y = shelf life + migration time. 'start by' uses your earliest CRQC scenario. Timelines are your assumptions, not predictions.")
    gate = {"critical": 0, "high": 1, "medium": 2, "never": -1}[a.fail_on]
    return 1 if any(ORDER[r.status] <= gate for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())
