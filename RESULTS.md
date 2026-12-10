# Results

Numbers for the report and the slides. Mean of 10 runs of 10 000 packets,
same link and default values as Project 1 (30 ms, 125 000 B/s, 125 B, N = 8).
Throughput in kB/s in the figures of experiments A and B (the link carries at
most 125 kB/s), in Bytes/s in the validation, as in Project 1.

## Metrics (`README.md`)

- Project 1 definitions: throughput = numpkt x pktsize / time, utilization =
  throughput / rate, delay = time / numpkt.
- Lecture 1 definitions (slide 28): utilization = link busy time / total time,
  *including retransmissions* (`link_busy`), and delay = time from the first
  sending of a packet to its delivery (`mean_delay_ms`).
- The two delays are different things: for SAW at 5 % loss, time / numpkt is
  65.6 ms (one packet every 65.6 ms), but a packet needs only 34.6 ms on
  average to arrive (1 ms to send + 30 ms + the timeouts of lost tries).
  Project 1 delay is in fact 1 / throughput; we use the Lecture 1 delay in the
  figures and tables about delay.

## Validation (`validate.py`, `figures/fig0_validation.png`)

- Project 1, Experiment 1 (no loss, N = 8), same table as in Project 1:

  | | SAW (ours = Java) | GBN N = 8 (ours = Java) |
  |---|---|---|
  | Throughput (Bytes/s) | 2016.13 | 16127.58 |
  | Utilization | 1.61 % | 12.90 % |
  | Delay (ms) | 62.00 | 7.75 |

  Lecture 1 gives the same SAW utilization: U = Ttx / (Ttx + 2 Tprop + Tack)
  = 1 / 62 = 1.61 %.
- SAW follows the formula `T = RTT + TIMEOUT * p / (1 - p)` per packet
  (5 % loss: 65.61 ms simulated, 65.53 ms formula).
- Gilbert-Elliott model: asked 5 % loss and bursts of 10 packets, measured
  4.90 % and 9.77 packets.
- Project 1, Experiment 2 (errP = 0 to 1e-4, i.e. 0 to 1.25 % of packets; we
  compare with our 180 Java runs of Project 1): SAW and SR are within 0.4 % of
  the Java simulator. `fig0_validation.png` is the graph asked in Project 1
  (X = bit error rate, Y = throughput, one line per protocol) with our
  simulator added.
- The Java simulator multiplies errP by the packet size in *bytes*, so
  errP = 1e-4 gives a packet error rate of 1.25 %.
- GBN is different: the Java GBN is faster than ours and resends far fewer
  packets. At errP = 1e-4 (p = 1.25 %): GBN takes 78 281 ms in Java and
  83 342 ms with our simulator (+6.5 %), while SR takes 82 785 ms in Java and
  82 985 ms with ours (+0.2 %). So in the Java simulator GBN is even faster
  than SR, which is what we found in Project 1. We looked at a Java trace
  (`results/java_gbn_bug_trace.txt`, default Project 1 values): packet 429 is
  corrupted, but packet 430 is accepted as the next packet in order. So we
  think the Java GBN receiver sometimes accepts packets out of order, which a
  GBN receiver should never do (Lecture 1, slide 25: the receiver discards
  out-of-order frames).

## Experiment A: burst length (`figA1`, `figA2`, `figA3`)

SR throughput divided by GBN throughput:

| N | Mean loss | Independent | B = 5 | B = 50 |
|---|---|---|---|---|
| 64 | 10 % | 3.69 | 1.46 | 1.00 |
| 64 | 5 % | 2.33 | 1.20 | 1.00 |
| 64 | 1 % | 1.21 | 1.02 | 1.00 |
| 8 | 10 % | 1.14 | 0.98 | 1.00 |

- N = 64, 5 % loss: GBN goes from 28 kB/s (independent) to 111 kB/s (B = 50);
  SR from 65 to 111 kB/s.
- GBN retransmissions per packet: 3.30 (independent) down to 0.12 (B = 50).
  SR always resends about one packet per lost packet (0.054 at 5 % loss).
- GBN mean delay (Lecture 1 definition): 252 ms (independent) down to 39 ms
  (B = 50).
- Link utilization (Lecture 1, with retransmissions), N = 64, 5 % loss,
  independent losses: GBN keeps the link busy 96 % of the time but only 22 %
  is useful data (Project 1 utilization); SR: 55 % busy, 52 % useful. With
  B = 50: GBN 99 % busy, 89 % useful. GBN's problem is not idle time, it is
  the link filled with useless copies.
- SAW does not change with B (1.9 kB/s at 5 % loss): it only depends on the
  mean loss rate.
- Why: GBN pays for each *loss event* (it resends the whole window), SR pays
  for each *lost packet*. With the same number of lost packets grouped in
  bursts, there are fewer loss events, so GBN loses much less time.
- Both protocols are faster with bursts: several losses in the same window
  cost only one timeout.
- Unexpected: with N = 8 and bursts, GBN is 1 to 2 % faster than SR. Our
  hypothesis: in our model the channel changes state after each packet sent,
  so GBN's extra retransmissions during a burst make the burst end sooner (in
  packets). This would be a limit of a per-packet loss model; we did not test
  it with a time-based model.

## Experiment B: window size, 5 % loss (`figB1`)

| N | 1 | 8 | 32 | 64 | 128 |
|---|---|---|---|---|---|
| SR / GBN, independent | 1.00 | 1.05 | 1.51 | 2.33 | 3.78 |
| SR / GBN, bursts B = 10 | 1.00 | 0.99 | 1.00 | 1.08 | 1.30 |

- Independent losses: GBN stops improving after N = 32 (26 to 28 kB/s),
  because it spends the link on resending whole windows. SR keeps improving.
- Bursty losses: GBN and SR are almost equal up to N = 32.
- The choice between GBN and SR matters only with a large window (close to
  62 packets, the number of packets sent in one RTT) and non-bursty losses.

## Link with Project 1 and Lecture 1

- Same simulator parameters, same default values, same 10 runs x 10 000
  packets and the same error rates as Project 1; the validation redoes
  Experiments 1 and 2 of Project 1.
- Same protocol rules as Lecture 1: SAW = one frame then wait for its ACK;
  GBN = cumulative ACKs, receiver discards out-of-order frames, on timeout the
  sender resends the lost frame and everything after it; SR = individual
  ACKs, receiver buffers out-of-order frames, only the missing frame is resent.
- Lecture 1 only shows the "ACK lost" case for SAW; like the Java simulator,
  we never lose ACKs.
- New compared with Project 1: the loss model (bursts) and larger windows.

## Limits

- ACKs are never lost, no fast retransmit, fixed timeout.
- One link only (Project 1 parameters).
- With long bursts (B = 50) there are only a few bursts in 10 000 packets, so
  the measured loss rate varies (up to 5.9 % instead of 5 %) and the error bars are
  larger.
