"""Checks of our simulator against Project 1 and Lecture 1.

1. Project 1, Experiment 1 (no loss, N = 8): throughput, utilization and
   delay of SAW and GBN must be the same as with the Java simulator.
   SAW utilization must also follow Lecture 1: U = Ttx / (Ttx + 2 Tprop + Tack).
2. Stop-and-Wait with losses: each packet needs on average p / (1 - p) failed
   tries (each costs one timeout) and one good try (one RTT), so the time per
   packet should be RTT + TIMEOUT * p / (1 - p).
3. Gilbert-Elliott channel: the measured loss rate and burst length must be
   the ones we asked for.
4. Project 1, Experiment 2: throughput of SAW, GBN and SR for errP = 0 to
   1e-4, compared with our Java results (results/java_results.csv, 10 runs per
   point). In the Java simulator errP is multiplied by the packet size in
   bytes, so the packet error probability is p = errP * 125.
"""
import csv
import statistics

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from channel import GilbertElliott, IndependentLosses
from simulator import PROP_DELAY, RATE, RTT, T_TX, TIMEOUT, simulate

# Java results of Project 1: one row per run
java = {}
with open("results/java_results.csv") as f:
    for r in csv.DictReader(f):
        key = (r["protocol"], float(r["errP"]))
        if key not in java:
            java[key] = []
        java[key].append(r)

print("1. Project 1, Experiment 1 (no loss, N = 8)")
print("   protocol      throughput (B/s)   utilization (%)   delay (ms)")
for proto in ["SAW", "GBN"]:
    res = simulate(proto, 8, IndependentLosses(0, 0))
    java_time = statistics.mean([float(r["time_ms"]) for r in java[(proto, 0.0)]])
    java_thr = 10000 * 125 / (java_time / 1000)
    print(f"   {proto} ours     {res['throughput']:10.2f}        {100 * res['utilization']:6.2f}"
          f"          {res['delay_ms']:6.2f}")
    print(f"   {proto} Java     {java_thr:10.2f}        {100 * java_thr / RATE:6.2f}"
          f"          {java_time / 10000:6.2f}")
print(f"   Lecture 1, SAW: U = Ttx / (Ttx + 2 Tprop + Tack) = {100 * T_TX / (2 * T_TX + 2 * PROP_DELAY):.2f} %")

print("2. Stop-and-Wait vs formula (time per packet, 10 seeds)")
for p in [0.01, 0.05, 0.10]:
    times = [simulate("SAW", 1, IndependentLosses(p, s))["time_ms"] / 10000 for s in range(10)]
    formula = RTT + TIMEOUT * p / (1 - p)
    print(f"   p = {p:.0%}: ours {statistics.mean(times):.2f} ms, formula {formula:.2f} ms")

print("3. Gilbert-Elliott channel (1 000 000 packets)")
for loss, B in [(0.05, 2), (0.05, 10), (0.10, 50)]:
    channel = GilbertElliott(loss, B, 1)
    states = [channel.is_lost() for _ in range(1000000)]
    bursts = 0
    for i in range(len(states)):
        if states[i] and (i == 0 or not states[i - 1]):
            bursts += 1
    print(f"   asked loss {loss:.0%} B = {B}: measured loss {sum(states) / len(states):.2%}, "
          f"mean burst {sum(states) / bursts:.2f}")

print("4. Project 1, Experiment 2 (independent losses, N = 8)")
ERRP = [0, 2e-5, 4e-5, 6e-5, 8e-5, 1e-4]   # error rates used in Project 1
table = []
for proto in ["SAW", "GBN", "SR"]:
    for errp in ERRP:
        p = errp * 125
        runs = [simulate(proto, 8, IndependentLosses(p, s)) for s in range(10)]
        our_time = statistics.mean([r["time_ms"] for r in runs])
        our_tx = 1 + statistics.mean([r["retx_per_packet"] for r in runs])
        jruns = java[(proto, errp)]
        java_time = statistics.mean([float(r["time_ms"]) for r in jruns])
        java_tx = statistics.mean([float(r["data_sent"]) for r in jruns]) / 10000
        table.append({"protocol": proto, "errP": errp, "p": p,
                      "our_time_ms": round(our_time), "java_time_ms": round(java_time),
                      "difference_%": round(100 * (our_time - java_time) / java_time, 2),
                      "our_throughput": round(10000 * 125 / (our_time / 1000), 2),
                      "java_throughput": round(10000 * 125 / (java_time / 1000), 2),
                      "our_tx_per_packet": round(our_tx, 4), "java_tx_per_packet": round(java_tx, 4)})
        print(f"   {proto} errP={errp:g}: ours {our_time:.0f} ms, Java {java_time:.0f} ms")

with open("results/validation.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=table[0].keys())
    writer.writeheader()
    writer.writerows(table)

# same graph as Project 1 (X = bit error rate errP, Y = throughput), plus our simulator
colors = {"SAW": "grey", "GBN": "tab:red", "SR": "tab:blue"}
markers = {"SAW": "s", "GBN": "o", "SR": "^"}
fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
for proto in ["SAW", "GBN", "SR"]:
    rows = [r for r in table if r["protocol"] == proto]
    x = [r["errP"] for r in rows]
    axes[0].plot(x, [r["our_throughput"] for r in rows], color=colors[proto],
                 marker=markers[proto], label=f"{proto} (ours)")
    axes[0].plot(x, [r["java_throughput"] for r in rows], ls="none", marker=markers[proto],
                 markersize=10, mfc="none", color=colors[proto], label=f"{proto} (Java)")
    axes[1].plot(x, [r["our_tx_per_packet"] for r in rows], color=colors[proto],
                 marker=markers[proto], label=f"{proto} (ours)")
    axes[1].plot(x, [r["java_tx_per_packet"] for r in rows], ls="none", marker=markers[proto],
                 markersize=10, mfc="none", color=colors[proto], label=f"{proto} (Java)")
axes[0].set_title("Throughput: our simulator vs Java simulator")
axes[0].set_ylabel("Throughput (Bytes/s)")
axes[1].set_title("Data packets sent per delivered packet")
axes[1].set_ylabel("Transmissions per packet")
for ax in axes:
    ax.set_xlabel("Bit error rate errP (packet error p = errP x 125)")
    ax.ticklabel_format(axis="x", style="sci", scilimits=(0, 0))
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8, ncol=2)
fig.tight_layout()
fig.savefig("figures/fig0_validation.png", dpi=150)
print("results/validation.csv and figures/fig0_validation.png written")
