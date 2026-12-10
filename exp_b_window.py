"""Experiment B: effect of the window size N, with independent and bursty losses.

Mean loss rate 5 %. Independent losses vs Gilbert-Elliott bursts of B = 10
packets. N from 1 to 128. 10 runs (seeds) of 10 000 packets per point.
"""
import csv
import statistics

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from channel import GilbertElliott, IndependentLosses
from simulator import PACKET_SIZE, RATE, RTT, T_TX, simulate

LOSS = 0.05
BURST = 10
WINDOWS = [1, 2, 4, 8, 16, 32, 64, 128]
SEEDS = range(10)
CHANNELS = ["independent", f"bursts (B = {BURST})"]

rows = []
for ch in CHANNELS:
    for N in WINDOWS:
        for proto in ["GBN", "SR"]:
            for seed in SEEDS:
                if ch == "independent":
                    channel = IndependentLosses(LOSS, seed)
                else:
                    channel = GilbertElliott(LOSS, BURST, seed)
                res = simulate(proto, N, channel)
                row = {"protocol": proto, "N": N, "channel": ch, "seed": seed}
                row.update(res)
                rows.append(row)
        print(f"{ch}, N = {N}: done")

with open("results/exp_b.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)


def mean_std(proto, N, ch, metric):
    values = [r[metric] for r in rows if r["protocol"] == proto and r["N"] == N and r["channel"] == ch]
    return statistics.mean(values), statistics.stdev(values)


# throughput without any loss: N packets per RTT, at most the link rate
PACKETS_PER_RTT = RTT / T_TX   # 62 packets
no_loss = [min(N * PACKET_SIZE / (RTT / 1000), RATE) for N in WINDOWS]

with open("results/exp_b_summary.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["channel", "N", "throughput_no_loss", "GBN_throughput", "SR_throughput", "SR_over_GBN",
                     "GBN_link_busy", "SR_link_busy", "GBN_retx_per_packet", "SR_retx_per_packet",
                     "GBN_mean_delay_ms", "SR_mean_delay_ms"])
    for ch in CHANNELS:
        for N, ideal in zip(WINDOWS, no_loss):
            gbn = mean_std("GBN", N, ch, "throughput")[0]
            sr = mean_std("SR", N, ch, "throughput")[0]
            writer.writerow([ch, N, round(ideal), round(gbn), round(sr), round(sr / gbn, 3),
                             round(mean_std("GBN", N, ch, "link_busy")[0], 4),
                             round(mean_std("SR", N, ch, "link_busy")[0], 4),
                             round(mean_std("GBN", N, ch, "retx_per_packet")[0], 3),
                             round(mean_std("SR", N, ch, "retx_per_packet")[0], 3),
                             round(mean_std("GBN", N, ch, "mean_delay_ms")[0], 1),
                             round(mean_std("SR", N, ch, "mean_delay_ms")[0], 1)])

fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
for ax, ch in zip(axes, CHANNELS):
    ax.plot(WINDOWS, [x / 1000 for x in no_loss], "k--", lw=1, label="no loss")
    for proto, color, marker in [("GBN", "tab:red", "o"), ("SR", "tab:blue", "^")]:
        means = [mean_std(proto, N, ch, "throughput")[0] / 1000 for N in WINDOWS]
        stds = [mean_std(proto, N, ch, "throughput")[1] / 1000 for N in WINDOWS]
        ax.errorbar(WINDOWS, means, yerr=stds, color=color, marker=marker, capsize=3, label=proto)
    ax.axvline(PACKETS_PER_RTT, color="grey", ls=":", lw=1)
    ax.text(PACKETS_PER_RTT * 1.05, 5, "N = 62\n(1 RTT of packets)", fontsize=8, color="grey")
    ax.set_xscale("log", base=2)
    ax.set_xticks(WINDOWS)
    ax.set_xticklabels([str(N) for N in WINDOWS])
    ax.set_title(f"Mean loss 5 %, {ch}")
    ax.set_xlabel("Window size N (packets)")
    ax.grid(alpha=0.3)
    ax.legend()
axes[0].set_ylabel("Throughput (kB/s)")
fig.tight_layout()
fig.savefig("figures/figB1_window.png", dpi=150)
print("results/exp_b.csv, results/exp_b_summary.csv and figures/figB1_window.png written")
