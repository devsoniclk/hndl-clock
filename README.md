# hndl-clock

**How long until your encrypted data becomes readable to a quantum computer?**

Attackers can record encrypted traffic and archives today and decrypt them once a cryptographically relevant quantum computer (CRQC) exists: *harvest now, decrypt later*. Michele Mosca framed the risk as one inequality:

```
x + y > z   →   you are already exposed
x = years the data must stay secret
y = years you need to migrate to post-quantum cryptography
z = years until a CRQC exists
```

`hndl-clock` applies that inequality to a whole data inventory, using **your** CRQC timeline assumptions (fixed scenarios and/or a probability curve), and tells you which systems are overdue for migration.

```bash
pip install git+https://github.com/devsoniclk/hndl-clock
hndl-clock examples/inventory.csv --crqc-years 10,15,25 --curve 5:0.02,10:0.15,15:0.4,20:0.6
```

```
STATUS     ASSET                        ALGO       x+y P(exposed)  start by
CRITICAL   patient-records-archive      rsa       29.0        60%   OVERDUE
CRITICAL   firmware-signing             ecdsa     20.0        60%   OVERDUE
LOW        payment-tls-frontend         ecdh       3.0         1%      7.0y
SAFE-ALGO  internal-backups             aes-256   10.0          -         -
```

The probabilities above come from the illustrative curve in the command, not from a forecast.

## Inventory format

CSV or JSON with `name, shelf_life, migration, crypto` (+ optional `owner, notes`). `crypto` values `rsa, ecdsa, ecdh, ed25519, x25519, dh, dsa, ecc` are treated as Shor-breakable. Symmetric algorithms are reported as `SAFE-ALGO` (Grover only calls for larger keys).

## Options

| flag | meaning |
|---|---|
| `--crqc-years 8,12,20` | fixed scenarios; `start by` uses the earliest |
| `--curve 5:0.05,10:0.3` | your cumulative probability of a CRQC by year t; gives P(exposed) |
| `--format json` | machine-readable output |
| `--fail-on critical\|high\|medium` | non-zero exit for CI/governance gates |

The tool deliberately ships **no** default timeline: pick one from a source you trust and record it with the result.

Pairs with [pqc-scan](https://github.com/devsoniclk/pqc-scan) (find the crypto) and [shor-cost](https://github.com/devsoniclk/shor-cost) (reason about z). Zero dependencies, Python 3.9+. MIT.

## Tests

```bash
python3 -m unittest discover -s tests
```
