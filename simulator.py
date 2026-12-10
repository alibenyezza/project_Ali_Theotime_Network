"""Simulator of Stop-and-Wait, Go-Back-N and Selective Repeat on one link.

Same link as in Project 1 (course Java simulator): 125-byte packets,
1 Mbit/s (125 000 bytes/s), 30 ms propagation delay. Only data packets can be
lost, ACKs always arrive. When a packet is sent, a timer of 67 ms starts; if
the packet is not acknowledged before the end of the timer, it is sent again
(GBN sends again the whole window).

The simulation is event driven: future events are kept in a list sorted by
time (heapq) and handled one after the other.
"""
import heapq

PACKET_SIZE = 125                    # bytes (data and ACK)
RATE = 125000                        # bytes per second
PROP_DELAY = 30.0                    # ms
T_TX = PACKET_SIZE / RATE * 1000     # 1 ms to put one packet on the link
RTT = 2 * T_TX + 2 * PROP_DELAY      # 62 ms: data packet + ACK
TIMEOUT = RTT + 5                    # 67 ms, same rule as the Java simulator


def simulate(protocol, N, channel, num_packets=10000):
    """Send num_packets packets with protocol "SAW", "GBN" or "SR" and window N.

    channel is a loss model from channel.py. Returns a dict of results.
    """
    if protocol == "SAW":
        N = 1                        # Stop-and-Wait = window of 1
    sr = protocol == "SR"

    events = []
    # values changed inside the small functions below
    state = {
        "counter": 0,                # keeps events with the same time in order
        "next_seq": 0,               # next new packet
        "link_free_at": 0.0,
        "sent": 0,
        "lost": 0,
    }

    def add_event(time, kind, seq=0, timer=0):
        state["counter"] += 1
        heapq.heappush(events, (time, state["counter"], kind, seq, timer))

    # sender
    base = 0                         # oldest packet not acknowledged
    acked = [False] * num_packets    # SR: packets acknowledged one by one
    timer_id = [0] * num_packets     # a timeout counts only if it is the packet's last timer
    first_sent = [0.0] * num_packets
    to_resend = []
    # receiver
    expected = 0                     # next packet expected in order
    buffer = [False] * num_packets   # SR: packets received out of order
    delivered = [0.0] * num_packets  # time each packet is delivered in order

    def send(now, seq):
        state["sent"] += 1
        if timer_id[seq] == 0:
            first_sent[seq] = now
        timer_id[seq] += 1
        if channel.is_lost():
            state["lost"] += 1
        else:
            add_event(now + T_TX + PROP_DELAY, "data", seq)
        add_event(now + TIMEOUT, "timeout", seq, timer_id[seq])

    def try_to_send(now):
        if state["link_free_at"] > now:
            return                   # the link is busy
        seq = None
        while to_resend:             # retransmissions first
            s = to_resend.pop(0)
            if s >= base and not acked[s]:
                seq = s
                break
        if seq is None and state["next_seq"] < num_packets and state["next_seq"] < base + N:
            seq = state["next_seq"]
            state["next_seq"] += 1
        if seq is None:
            return
        send(now, seq)
        state["link_free_at"] = now + T_TX
        add_event(state["link_free_at"], "link_free")

    def resend_later(s):
        if s not in to_resend:
            to_resend.append(s)

    try_to_send(0.0)
    end_time = None
    while events:
        now, _, kind, seq, timer = heapq.heappop(events)

        if kind == "link_free":
            try_to_send(now)

        elif kind == "data":                 # a data packet reaches the receiver
            if sr:
                if expected <= seq < expected + N and not buffer[seq]:
                    buffer[seq] = True
                    while expected < num_packets and buffer[expected]:
                        delivered[expected] = now
                        expected += 1
                add_event(now + T_TX + PROP_DELAY, "ack", seq)
            else:
                if seq == expected:          # GBN: only the expected packet is kept
                    delivered[seq] = now
                    expected += 1
                if expected > 0:             # ACK of the last packet received in order
                    add_event(now + T_TX + PROP_DELAY, "ack", expected - 1)

        elif kind == "ack":                  # an ACK reaches the sender
            if sr:
                if seq >= base and not acked[seq]:
                    acked[seq] = True
                    while base < num_packets and acked[base]:
                        base += 1
            elif seq >= base:
                base = seq + 1
            if base == num_packets:
                end_time = now
                break
            try_to_send(now)

        elif kind == "timeout":
            if timer != timer_id[seq] or seq < base or acked[seq]:
                continue                     # old timer, or packet already acknowledged
            if sr:
                resend_later(seq)            # SR: only this packet
            else:
                for s in range(base, state["next_seq"]):   # GBN: the whole window
                    timer_id[s] += 1         # cancel their timers, restarted when sent again
                    resend_later(s)
            try_to_send(now)

    delays = [delivered[s] - first_sent[s] for s in range(num_packets)]
    throughput = num_packets * PACKET_SIZE / (end_time / 1000)
    return {
        "time_ms": end_time,
        # Project 1 definitions
        "throughput": throughput,                     # bytes per second
        "utilization": throughput / RATE,             # useful packets only
        "delay_ms": end_time / num_packets,           # time / numpkt
        # Lecture 1 definitions
        "link_busy": state["sent"] * T_TX / end_time,  # link busy time / total time, with retransmissions
        "mean_delay_ms": sum(delays) / num_packets,   # first sending -> delivery in order
        # retransmissions and losses
        "retx_per_packet": (state["sent"] - num_packets) / num_packets,
        "loss_rate": state["lost"] / state["sent"],
    }
