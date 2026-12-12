#!/usr/bin/env python3
"""Monthly running cost at several user counts, after free quotas.

  python3 cost_model.py model.json

The script holds no prices: they go stale. Put the ones you just looked up, with
their source, in model.json:

{
  "currency": "$",
  "scales": [1000, 10000, 100000],
  "segments": {"free": 0.97, "paid": 0.03},
  "net_revenue_per_paid_user": 2.12,
  "lines": [
    {"name": "Database reads", "price": 0.03, "per": 100000, "free": 1500000,
     "use": {"free": 240, "paid": 480}, "source": "https://..."},
    {"name": "Store account", "fixed": 8.25, "source": "https://..."}
  ]
}

scales    monthly active users
segments  share of users in each group; must add up to 1
use       units one user of that group consumes in a month
free      units a month at no cost, for the whole project (daily quota x 30)
"""
import json
import sys


def money(x, cur):
    return f"{cur}{x:,.2f}" if x < 100 else f"{cur}{x:,.0f}"


def main():
    if len(sys.argv) != 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        return 0 if len(sys.argv) == 2 else 2
    with open(sys.argv[1], encoding="utf-8") as f:
        m = json.load(f)
    cur, scales, seg = m.get("currency", "$"), m["scales"], m["segments"]
    if abs(sum(seg.values()) - 1) > 1e-6:
        sys.exit("segments must add up to 1")

    print("| Cost | " + " | ".join(f"{s:,} users" for s in scales) + " |")
    print("|---" * (len(scales) + 1) + "|")
    totals = [0.0] * len(scales)
    for line in m["lines"]:
        unknown = set(line.get("use", {})) - set(seg)
        if unknown:
            sys.exit(f"{line['name']}: unknown segment {', '.join(sorted(unknown))}")
        row = []
        for i, users in enumerate(scales):
            if "fixed" in line:
                cost = line["fixed"]
            else:
                units = sum(users * seg[s] * n for s, n in line["use"].items())
                cost = max(0.0, units - line.get("free", 0)) / line["per"] * line["price"]
            totals[i] += cost
            row.append(money(cost, cur))
        print(f"| {line['name']} | " + " | ".join(row) + " |")
    print("| **Total** | " + " | ".join(f"**{money(t, cur)}**" for t in totals) + " |")
    print("| Per active user | " + " | ".join(f"{cur}{t / s:.4f}" for t, s in zip(totals, scales)) + " |")
    net = m.get("net_revenue_per_paid_user")
    if net:
        revenue = [s * seg["paid"] * net for s in scales]
        print("| Net subscription revenue | " + " | ".join(money(r, cur) for r in revenue) + " |")
        print("| Cost as share of revenue | " + " | ".join(f"{t / r:.0%}" for t, r in zip(totals, revenue)) + " |")
        print("| Paid share needed to cover this cost | "
              + " | ".join(f"{t / (s * net):.1%}" for t, s in zip(totals, scales)) + " |")


if __name__ == "__main__":
    sys.exit(main())
