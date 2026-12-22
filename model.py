"""Where should the next euro of acquisition go?

Usage:  python model.py
        python model.py --set churn=0.45 --set hurdle=1.0
"""
import argparse
import csv
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("--set", action="append", default=[], help="name=value")
args = ap.parse_args()

P = {r["name"]: float(r["value"]) for r in csv.DictReader(open("assumptions.csv"))}
for item in args.set:
    key, value = item.split("=", 1)
    if key not in P:
        raise SystemExit(f"Unknown assumption: {key}")
    P[key] = float(value)

# 1. Lifetime value: discounted contribution of one customer
ltv = P["price"] * P["margin"] * (1 + P["discount"]) / (P["discount"] + P["churn"])

# 2. Response curve per channel: customers = a * spend ^ b (diminishing returns)
rows = list(csv.DictReader(open("weekly_spend.csv")))
curves = {}
for name in sorted({r["channel"] for r in rows}):
    spend = np.array([float(r["spend_eur"]) for r in rows if r["channel"] == name])
    customers = np.array([float(r["customers"]) for r in rows if r["channel"] == name])
    b, log_a = np.polyfit(np.log(spend), np.log(customers), 1)
    curves[name] = (np.exp(log_a), min(b, 0.9), spend.mean())


def gain(channel, eur):
    """Extra customers per year from spending eur more on this channel."""
    if channel in curves:
        a, b, now = curves[channel]
        return 52 * a * ((now + eur / 52) ** b - now ** b)
    return min(eur / P[f"{channel}_cac"], P[f"{channel}_cap"])


# 3. Give each block to the channel with the best LTV / marginal CAC
channels = list(curves) + ["referral", "affiliate"]
spent = dict.fromkeys(channels, 0.0)
left, block = P["budget"], P["block"]
while left >= block:
    ratios = {c: ltv * (gain(c, spent[c] + block) - gain(c, spent[c])) / block for c in channels}
    best = max(ratios, key=ratios.get)
    if ratios[best] < P["hurdle"]:
        break
    spent[best] += block
    left -= block

print(f"Lifetime value per customer: EUR {ltv:.0f}\n")
print(f"{'channel':<10}{'spend':>10}{'customers':>11}{'avg CAC':>9}{'next block CAC':>16}")
for c in channels:
    n = gain(c, spent[c])
    step = gain(c, spent[c] + block) - gain(c, spent[c])
    avg = f"{spent[c] / n:.0f}" if n else "-"
    nxt = f"{block / step:.0f}" if step > 0.01 else "cap reached"
    print(f"{c:<10}{spent[c]:>10,.0f}{n:>11,.0f}{avg:>9}{nxt:>16}")
print(f"\nNot spent (held back until tests justify it): EUR {left:,.0f}")
