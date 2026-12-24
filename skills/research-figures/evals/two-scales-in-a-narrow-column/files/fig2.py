import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

d = pd.read_csv("market.csv")
x = np.arange(len(d))
fig, ax = plt.subplots(figsize=(10, 7))
ax.plot(x, np.log(d.egg_price / d.egg_price[:12].mean()), color="red", lw=3)
ax.set_ylabel("log deviation")
ax.grid(True)
ax2 = ax.twinx()
ax2.plot(x, d.eggs_sold, color="green", lw=3)
ax2.set_ylabel("Q")
ax.set_xticks(x[::3], d.month[::3], rotation=45)
ax.text(17, 0.42, "peak +62%", color="red")
plt.title("Figure 2: Egg market results (source: own calculations)")
plt.savefig("fig2.png")
