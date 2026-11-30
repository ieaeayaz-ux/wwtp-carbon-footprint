"""Waterfall chart: from the operator's reported net footprint (S0) to the
GHG Protocol gross footprint (S3), Marselisborg WWTP 2019."""

import matplotlib.pyplot as plt
import pandas as pd

s = pd.read_csv("results/plant_footprint_scenarios.csv").set_index("scenario")

steps = [
    ("Reported net\n(operator, S0)", s.loc["S0", "net"]),
    ("Measured N$_2$O\ninstead of factor", s.loc["S1", "net"] - s.loc["S0", "net"]),
    ("Consistent\nAR6 GWPs", s.loc["S2", "net"] - s.loc["S1", "net"]),
    ("Avoided emissions\nreported separately", -s.loc["S3", "avoided_3B"]),
]
total = s.loc["S3", "gross_1_2_3A"]

fig, ax = plt.subplots(figsize=(8, 4.8))
level = 0
for i, (label, value) in enumerate(steps):
    bottom = 0 if i == 0 else (level if value >= 0 else level + value)
    color = "#8C8C8C" if i == 0 else ("#C44E52" if value >= 0 else "#55A868")
    ax.bar(i, abs(value), bottom=bottom, color=color, width=0.6)
    ax.text(i, bottom + abs(value) + 0.005, f"{value:+.3f}" if i else f"{value:.3f}",
            ha="center", va="bottom", fontsize=10)
    level = value if i == 0 else level + value

ax.bar(len(steps), total, color="#4C72B0", width=0.6)
ax.text(len(steps), total + 0.005, f"{total:.3f}", ha="center", va="bottom", fontsize=10)

ax.set_xticks(range(len(steps) + 1))
ax.set_xticklabels([label for label, _ in steps] + ["Gross footprint\n(GHG Protocol, S3)"], fontsize=9)
ax.set_ylabel("kg CO$_2$e per m$^3$ wastewater")
ax.set_title("Marselisborg WWTP, 2019: from reported net to gross carbon footprint")
ax.set_ylim(0, total * 1.12)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig("figures/plant_footprint_waterfall.png", dpi=200)
print("Saved figures/plant_footprint_waterfall.png")
