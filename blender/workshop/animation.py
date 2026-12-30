"""Timing: how long each film runs, how machines speed up and slow down, and what a loop needs so that nobody sees it close."""
import math

FILMS = {}


def film(size, seconds=8, rate=12, samples=32, cuts=("wide",)):
    """Registers a scene. The function builds it for one cut and returns at(t), which puts every part where it is at moment t of the loop, 0 to 1."""
    def keep(make):
        FILMS[make.__name__] = dict(make=make, size=size, seconds=seconds, rate=rate, samples=samples, cuts=cuts)
        return make
    return keep


def ease(a, b, t):
    """0 before a, 1 after b. Motors ramp up and down, so the middle is fastest and both ends have no jerk."""
    x = min(max((t - a) / (b - a), 0), 1)
    return x * x * x * (x * (x * 6 - 15) + 10)


def hold(a, b, c, d, t):
    """Rises from a to b, stays, and is gone again from c to d."""
    return ease(a, b, t) * (1 - ease(c, d, t))


def wave(t, turns=1, start=0.0):
    return math.sin(math.tau * (t * turns + start))


def mix(a, b, k):
    return tuple(p + (q - p) * k for p, q in zip(a, b))


def route(stops, t):
    """Where something is that moves from stop to stop. stops: (moment, value, ...) in order, and the last one repeats the first."""
    for (a, *p), (b, *q) in zip(stops, stops[1:]):
        if a <= t <= b:
            return mix(p, q, ease(a, b, t) if b > a else 1)
    return tuple(stops[-1][1:])
