"""Creates weekly_spend.csv: SYNTHETIC data for a fictional subscription business."""
import csv
import numpy as np

rng = np.random.default_rng(7)
# channel: (typical weekly spend in EUR, typical cost per customer, elasticity)
CHANNELS = {"search": (8000, 150, 0.60), "social": (3000, 220, 0.50)}

with open("weekly_spend.csv", "w", newline="") as f:
    out = csv.writer(f)
    out.writerow(["week", "channel", "spend_eur", "customers"])
    for name, (spend, cac, b) in CHANNELS.items():
        for week in range(1, 53):
            s = spend * rng.uniform(0.6, 1.4)
            n = (spend / cac) * (s / spend) ** b * rng.lognormal(0, 0.08)
            out.writerow([week, name, round(s), round(n)])
