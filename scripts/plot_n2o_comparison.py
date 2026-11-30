"""Plot scope 1 N2O at Marselisborg (2019): three emission-factor methods
against the measured whole-plant emission."""

import matplotlib.pyplot as plt
import pandas as pd

table = pd.read_csv("results/n2o_method_comparison.csv")
methods = table[~table["method"].str.startswith("D.")]
measured = table.loc[table["method"].str.startswith("D."), "t_n2o"].iloc[0]

fig, ax = plt.subplots(figsize=(7, 4.5))
bars = ax.bar(methods["method"], methods["t_n2o"], color="#4C72B0", width=0.6)
ax.axhline(measured, color="#C44E52", linestyle="--", linewidth=2,
           label=f"Measured: {measured:.2f} t N$_2$O/yr")

for bar, ratio in zip(bars, methods["ratio_to_measured"]):
    ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.2,
            f"{ratio:.2f}x measured", ha="center", va="bottom", fontsize=10)

ax.set_ylabel("Scope 1 N$_2$O emission (t N$_2$O/yr)")
ax.set_title("Marselisborg WWTP, 2019: emission-factor methods vs measured N$_2$O")
ax.set_ylim(0, methods["t_n2o"].max() * 1.15)
ax.legend(loc="upper left")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig("figures/n2o_method_comparison.png", dpi=200)
print("Saved figures/n2o_method_comparison.png")
