"""Loss models for the data packets.

Each model has a method is_lost(), called once for every packet sent on the
link: it returns True if the packet is lost, False otherwise.
"""
import random


class IndependentLosses:
    """Each packet is lost with probability p, independently of the others."""

    def __init__(self, p, seed):
        self.p = p
        self.rng = random.Random(seed)

    def is_lost(self):
        return self.rng.random() < self.p


class GilbertElliott:
    """Gilbert-Elliott model: the channel is either GOOD or BAD.

    GOOD: the packet goes through. BAD: the packet is lost.
    The channel can change state after each packet:
      P(BAD -> GOOD)  = r = 1 / burst   (so a burst lasts `burst` packets on average)
      P(GOOD -> BAD)  = q
    The channel is BAD a fraction q / (q + r) of the time. We want this to be
    the mean loss rate `loss`, so q = r * loss / (1 - loss).
    """

    def __init__(self, loss, burst, seed):
        self.rng = random.Random(seed)
        self.r = 1 / burst
        self.q = self.r * loss / (1 - loss)
        self.bad = self.rng.random() < loss   # first state: BAD with probability `loss`

    def is_lost(self):
        lost = self.bad
        if self.bad:
            if self.rng.random() < self.r:
                self.bad = False
        else:
            if self.rng.random() < self.q:
                self.bad = True
        return lost
