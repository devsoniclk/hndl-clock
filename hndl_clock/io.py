from __future__ import annotations
import csv, json
from pathlib import Path
from typing import List
from .model import Asset

FIELDS = {"name", "shelf_life", "migration", "crypto", "owner", "notes"}


def load_assets(path: str) -> List[Asset]:
    p = Path(path)
    if p.suffix.lower() == ".json":
        rows = json.loads(p.read_text())
        rows = rows.get("assets", rows) if isinstance(rows, dict) else rows
    else:
        with p.open(newline="") as fh:
            rows = list(csv.DictReader(fh))
    out = []
    for i, row in enumerate(rows, 1):
        unknown = set(row) - FIELDS
        if unknown:
            raise ValueError(f"row {i}: unknown fields {sorted(unknown)}")
        try:
            out.append(Asset(name=str(row["name"]), shelf_life=float(row["shelf_life"]),
                             migration=float(row["migration"]), crypto=str(row.get("crypto") or "rsa"),
                             owner=str(row.get("owner") or ""), notes=str(row.get("notes") or "")))
        except KeyError as e:
            raise ValueError(f"row {i}: missing field {e}") from None
    return out


def parse_curve(text: str):
    """'5:0.05,10:0.3,15:0.6' -> [(5,0.05),(10,0.3),(15,0.6)]"""
    pts = []
    for part in text.split(","):
        t, p = part.split(":")
        pts.append((float(t), float(p)))
    return pts
