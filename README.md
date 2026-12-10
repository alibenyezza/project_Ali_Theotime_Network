# Reliable Data Transfer under Bursty Loss

ESILV Computer Networks (MESIIN475226), final project, Topic 2. Ali Ben Yezza, Théotime Archas.

**Question:** with the same mean loss rate, does the ranking of Stop-and-Wait (SAW),
Go-Back-N (GBN) and Selective Repeat (SR) change when losses come in bursts instead
of one by one?

We wrote a small simulator of the three protocols in Python, with the same link as in
Project 1 (125-byte packets, 1 Mbit/s, 30 ms propagation delay, timeout = RTT + 5 ms
= 67 ms). Losses are either independent or follow the Gilbert-Elliott model (a GOOD
state with no loss and a BAD state where every packet is lost).

## Files

| File | Content |
|---|---|
| `simulator.py` | SAW, GBN and SR |
| `channel.py` | loss models: independent losses and Gilbert-Elliott |
| `validate.py` | checks: Project 1 Experiments 1 and 2 redone and compared with our Java results, SAW formula, loss model |
| `exp_a_burst.py` | experiment A: mean burst length (1 to 50 packets) at 1 %, 5 % and 10 % mean loss, N = 8 and 64 |
| `exp_b_window.py` | experiment B: window size N = 1 to 128, independent vs bursty losses |
| `results/` | CSV results (`java_results.csv` = our 180 Java runs of Project 1, Experiment 2) |
| `figures/` | figures used in the report |

## Metrics

Same definitions as in Project 1:
- throughput = numpkt x pktsize / time (Bytes/s)
- utilization = throughput / rate
- delay = time / numpkt (ms)

We also report two definitions from Lecture 1: the link utilization with
retransmissions (`link_busy` = link busy time / total time) and the mean delay of
a packet from its first sending to its delivery (`mean_delay_ms`), plus the number
of retransmissions per delivered packet.

## How to run

```
pip install -r requirements.txt
python validate.py
python exp_a_burst.py
python exp_b_window.py
```

Each script takes about one minute or less. Every point is the mean of 10 runs
(seeds 0 to 9) of 10 000 packets, as in Project 1; error bars are the standard
deviation.

## Main result

With independent losses, SR is much better than GBN when the window is large
(N = 64, 5 % loss: 65 kB/s vs 28 kB/s). With long bursts, GBN catches up with SR.
SAW only depends on the mean loss rate.
