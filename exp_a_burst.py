"""Experiment A: does the burst length change the ranking of SAW, GBN and SR?

We keep the same mean loss rate and change only the mean burst length B
(B = 1 means independent losses). Window N = 8 (as in Project 1) and N = 64
(about the number of packets sent during one RTT).
10 runs (seeds) of 10 000 packets per point.
"""
import csv
import statistics

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from channel import GilbertElliott, IndependentLosses
from simulator import simulate

LOSSES = [0.01, 0.05, 0.10]
BURSTS = [1, 2, 5, 10, 20, 50]       # 1 = independent losses
WINDOWS = [8, 64]
SEEDS = range(10)
COLORS = {"SAW": "grey", "GBN": "tab:red", "SR": "tab:blue"}
MARKERS = {"SAW": "s", "GBN": "o", "SR": "^"}

# 1. run the simulations
rows = []
for loss in LOSSES:
    for B in BURSTS:
        for proto, N in [("SAW", 1), ("GBN", 8), ("SR", 8), ("GBN", 64), ("SR", 64)]:
            for seed in SEEDS:   # the same seeds for every protocol
                if B == 1:
                    channel = IndependentLosses(loss, seed)
                else:
                    channel = GilbertElliott(loss, B, seed)
                res = simulate(proto, N, channel)
                row = {"protocol": proto, "N": N, "loss": loss, "burst": B, "seed": seed}
                row.update(res)
                rows.append(row)
        print(f"loss {loss:.0%}, burst {B}: done")

with open("results/exp_a.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

# 2. mean and standard deviation over the 10 seeds
summary = {}
for r in rows:
    key = (r["protocol"], r["N"], r["loss"], r["burst"])
    if key not in summary:
        summary[key] = []
    summary[key].append(r)


def mean_std(proto, N, loss, B, metric):
    values = [r[metric] for r in summary[(proto, N, loss, B)]]
    return statistics.mean(values), statistics.stdev(values)


with open("results/exp_a_summary.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["protocol", "N", "loss", "burst", "throughput", "throughput_std", "utilization",
                     "link_busy", "delay_ms", "mean_delay_ms", "retx_per_packet", "loss_rate"])
    for (proto, N, loss, B) in summary:
        thr, thr_std = mean_std(proto, N, loss, B, "throughput")
        writer.writerow([proto, N, loss, B, round(thr), round(thr_std),
                         round(mean_std(proto, N, loss, B, "utilization")[0], 4),
                         round(mean_std(proto, N, loss, B, "link_busy")[0], 4),
                         round(mean_std(proto, N, loss, B, "delay_ms")[0], 2),
                         round(mean_std(proto, N, loss, B, "mean_delay_ms")[0], 1),
                         round(mean_std(proto, N, loss, B, "retx_per_packet")[0], 3),
                         round(mean_std(proto, N, loss, B, "loss_rate")[0], 4)])

# 3. figures
x_labels = ["indep."] + [str(B) for B in BURSTS[1:]]


def grid_figure(metric, ylabel, filename, scale=1.0, log=False):
    fig, axes = plt.subplots(2, 3, figsize=(13, 7), sharex=True)
    for i, N in enumerate(WINDOWS):
        for j, loss in enumerate(LOSSES):
            ax = axes[i][j]
            for proto in ["SAW", "GBN", "SR"]:
                n = 1 if proto == "SAW" else N
                means = [mean_std(proto, n, loss, B, metric)[0] * scale for B in BURSTS]
                stds = [mean_std(proto, n, loss, B, metric)[1] * scale for B in BURSTS]
                label = proto if proto == "SAW" else f"{proto} (N={N})"
                ax.errorbar(BURSTS, means, yerr=stds, color=COLORS[proto], marker=MARKERS[proto],
                            capsize=3, label=label)
            ax.set_xscale("log")
            if log:
                ax.set_yscale("log")
            ax.set_xticks(BURSTS)
            ax.set_xticklabels(x_labels)
            ax.set_title(f"N = {N}, mean loss {loss:.0%}")
            ax.grid(alpha=0.3)
            if i == 1:
                ax.set_xlabel("Mean burst length B (packets)")
            if j == 0:
                ax.set_ylabel(ylabel)
            ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig("figures/" + filename, dpi=150)
    plt.close(fig)


grid_figure("throughput", "Throughput (kB/s)", "figA1_throughput.png", scale=1 / 1000)
grid_figure("retx_per_packet", "Retransmissions per packet", "figA2_retransmissions.png", log=True)

fig, axes = plt.subplots(1, 2, figsize=(11, 4))
for ax, N in zip(axes, WINDOWS):
    for loss, style in zip(LOSSES, ["-", "--", ":"]):
        ratio = [mean_std("SR", N, loss, B, "throughput")[0] / mean_std("GBN", N, loss, B, "throughput")[0]
                 for B in BURSTS]
        ax.plot(BURSTS, ratio, "k" + style, marker="o", label=f"loss {loss:.0%}")
    ax.axhline(1, color="grey", lw=1)
    ax.set_xscale("log")
    ax.set_xticks(BURSTS)
    ax.set_xticklabels(x_labels)
    ax.set_title(f"SR throughput / GBN throughput, N = {N}")
    ax.set_xlabel("Mean burst length B (packets)")
    ax.grid(alpha=0.3)
    ax.legend()
axes[0].set_ylabel("SR / GBN")
fig.tight_layout()
fig.savefig("figures/figA3_sr_over_gbn.png", dpi=150)
print("results/exp_a.csv, results/exp_a_summary.csv and figures/figA1-A3 written")
