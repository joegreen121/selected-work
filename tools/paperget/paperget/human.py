"""Human input model.

Synthetic pointer, scroll and keyboard activity whose statistics match a person
rather than a program.  Three properties separate the two in practice:

1. Trajectory.  A hand follows a curved path with a bell-shaped velocity
   profile (fast middle, slow ends), usually overshooting a distant target and
   correcting.  A program jumps, or interpolates straight at constant speed.
2. Timing.  Human inter-event intervals are right-skewed (log-normal): mostly
   short, with an occasional long pause.  Programs use constants or uniform
   jitter, which has no tail and a flat histogram.
3. Idleness.  A person reading a page keeps moving slightly and scrolls back to
   re-read.  A program is motionless between actions.

Everything is generated per call, so no two visits repeat a path.
"""

from __future__ import annotations

import math
import random
import time
from dataclasses import dataclass


# --------------------------------------------------------------------------- #
#  timing distributions
# --------------------------------------------------------------------------- #

def lognorm(median, sigma=0.35, cap=None):
    """Right-skewed delay in seconds, centred on `median`.

    sigma is the spread in log space: 0.2 is tight, 0.6 is loose.  Human
    inter-key and inter-action intervals fit this shape closely.
    """
    v = random.lognormvariate(math.log(max(median, 1e-4)), sigma)
    if cap is not None:
        v = min(v, cap)
    return max(v, 0.0)


def pause(median, sigma=0.35, cap=None):
    """Sleep for a log-normal interval and return how long it was."""
    d = lognorm(median, sigma, cap)
    time.sleep(d)
    return d


def coin(p):
    return random.random() < p


# --------------------------------------------------------------------------- #
#  pointer trajectories
# --------------------------------------------------------------------------- #

@dataclass
class Point:
    x: float
    y: float


def _bezier(p0, p1, p2, p3, t):
    u = 1.0 - t
    a, b, c, d = u * u * u, 3 * u * u * t, 3 * u * t * t, t * t * t
    return Point(
        a * p0.x + b * p1.x + c * p2.x + d * p3.x,
        a * p0.y + b * p1.y + c * p2.y + d * p3.y,
    )


def _ease(t):
    """Minimum-jerk position profile.

    The curve a human limb follows point to point; its derivative is a smooth
    bell, so the pointer accelerates and decelerates instead of travelling at a
    constant rate.
    """
    return 10 * t ** 3 - 15 * t ** 4 + 6 * t ** 5


def fitts_duration(distance, width=40.0):
    """Movement time in seconds from Fitts's law, with per-move variation.

    t = a + b * log2(1 + d/w); constants are typical for mouse pointing.
    """
    if distance < 1:
        return lognorm(0.04, 0.3)
    index = math.log2(1.0 + distance / max(width, 1.0))
    return max(0.05, (0.08 + 0.115 * index) * random.lognormvariate(0.0, 0.18))


def path(start, end, target_width=40.0):
    """Pointer path as [(x, y, sleep_before_point), ...].

    Curvature scales with distance, control points are offset to one side at
    random, long moves overshoot and correct, every sample carries tremor.
    """
    p0 = Point(*start)
    p3 = Point(*end)
    dx, dy = p3.x - p0.x, p3.y - p0.y
    dist = math.hypot(dx, dy)

    if dist < 2:
        return [(p3.x, p3.y, lognorm(0.02, 0.3))]

    duration = fitts_duration(dist, target_width)
    # 70-110 Hz: the sampling rate of a real mouse as the browser sees it.
    steps = max(6, int(duration * random.uniform(70, 110)))

    # Curve: perpendicular offset of a few percent of the distance, random side.
    side = random.choice((-1.0, 1.0))
    bow = dist * random.uniform(0.04, 0.16) * side
    nx, ny = -dy / dist, dx / dist
    c1 = Point(
        p0.x + dx * random.uniform(0.15, 0.40) + nx * bow,
        p0.y + dy * random.uniform(0.15, 0.40) + ny * bow,
    )
    c2 = Point(
        p0.x + dx * random.uniform(0.60, 0.88) + nx * bow * random.uniform(0.4, 1.0),
        p0.y + dy * random.uniform(0.60, 0.88) + ny * bow * random.uniform(0.4, 1.0),
    )

    # Overshoot: aim past a distant target, then correct back onto it.
    overshoot = dist > 220 and coin(0.55)
    aim = p3
    if overshoot:
        over = random.uniform(0.02, 0.06)
        aim = Point(p3.x + dx * over, p3.y + dy * over)

    # A mouse reports at a near-constant rate, so the samples are spaced evenly
    # in *time* and the eased profile decides how far the pointer got by each
    # report.  Spacing them evenly along the path instead would cancel the
    # easing out and produce constant speed.
    pts = []
    tremor = min(1.3, 0.25 + dist / 1400.0)
    frame = duration / steps
    for i in range(1, steps + 1):
        t = _ease(i / steps)
        p = _bezier(p0, c1, c2, aim, t)
        # Tremor fades as the hand closes on the target and stabilises.
        wobble = tremor * (1.0 - 0.7 * t)
        pts.append((p.x + random.gauss(0, wobble),
                    p.y + random.gauss(0, wobble),
                    max(frame * random.uniform(0.92, 1.08), 0.002)))

    # Mid-flight hesitation: attention wobble, present in most real traces.
    if dist > 300 and coin(0.25):
        k = random.randrange(len(pts) // 3, 2 * len(pts) // 3)
        x, y, dt = pts[k]
        pts[k] = (x, y, dt + lognorm(0.09, 0.4, cap=0.5))

    if overshoot:
        span = math.hypot(aim.x - p3.x, aim.y - p3.y)
        correction = fitts_duration(span, 18)
        back = max(4, int(correction * 90))
        ax, ay = pts[-1][0], pts[-1][1]
        pts.append((ax, ay, lognorm(0.055, 0.3)))  # dwell before correcting
        for i in range(1, back + 1):
            t = _ease(i / back)
            pts.append((ax + (p3.x - ax) * t + random.gauss(0, 0.35),
                        ay + (p3.y - ay) * t + random.gauss(0, 0.35),
                        max(correction / back * random.uniform(0.9, 1.1), 0.002)))
    else:
        pts[-1] = (p3.x + random.gauss(0, 0.6),
                   p3.y + random.gauss(0, 0.6),
                   pts[-1][2])

    return pts


def drift(origin, radius=26.0):
    """A small aimless excursion, the sort a hand makes while reading."""
    x, y = origin
    out = []
    for _ in range(random.randrange(2, 6)):
        angle = random.uniform(0, 2 * math.pi)
        r = random.uniform(2, radius)
        out.append((x + math.cos(angle) * r,
                    y + math.sin(angle) * r,
                    lognorm(0.12, 0.5, cap=0.8)))
    return out


# --------------------------------------------------------------------------- #
#  reading and scrolling
# --------------------------------------------------------------------------- #

READING_WPM = (180, 320)    # silent reading, adult, technical prose
SKIM_WPM = (600, 1100)


def read_time(words, skim=False):
    low, high = SKIM_WPM if skim else READING_WPM
    wpm = random.uniform(low, high)
    return max(0.35, (words / wpm) * 60.0 * random.lognormvariate(0.0, 0.2))


def scroll_plan(total_px, viewport, skim=False):
    """A read-through as [(wheel_delta_px, dwell_after), ...].

    A person scrolls in bursts of a few notches, dwells to read what arrived,
    and sometimes goes back up to re-read.  Burst size and dwell are drawn per
    step, and dwell follows from how much new text appeared.
    """
    plan = []
    pos = 0
    notch = 100           # px per wheel notch, Chrome default
    guard = 0
    while pos < max(0, total_px - viewport) and guard < 600:
        guard += 1
        if coin(0.09) and pos > viewport:
            back = random.randrange(1, 3) * notch
            plan.append((-back, lognorm(1.1, 0.5, cap=6.0)))
            pos -= back
            continue
        delta = random.randrange(2, 6) * notch + random.randrange(-18, 19)
        # ~11 words per 100 px of a typical single-column layout.
        words = (delta / 100.0) * 11.0
        plan.append((delta, read_time(words, skim) + lognorm(0.2, 0.6, cap=2.0)))
        pos += delta
        if coin(0.06):
            plan.append((0, lognorm(2.6, 0.6, cap=12.0)))   # distracted
    return plan


# --------------------------------------------------------------------------- #
#  keyboard
# --------------------------------------------------------------------------- #

_HOME = set("asdfjkl")
_SLOW = set("qpzx/[]")


def keystrokes(text, typo_rate=0.015):
    """Per-character [(key, delay_before), ...] with occasional typo+backspace.

    Delay depends on the character class, so the inter-key histogram comes out
    multi-modal the way a real one is instead of a single spike.
    """
    out = []
    for i, ch in enumerate(text):
        if ch == " ":
            base = 0.09
        elif ch in _HOME:
            base = 0.085
        elif ch in _SLOW:
            base = 0.20
        elif ch.isupper():
            base = 0.19             # shift chord
        elif ch.isdigit():
            base = 0.17             # number row
        elif not ch.isalnum():
            base = 0.21             # punctuation and symbols
        else:
            base = 0.115
        if i and text[i - 1] == ch:
            base *= 0.72            # same-key repeats are quick
        if coin(typo_rate) and ch.isalpha():
            neighbour = random.choice("qwertyuiopasdfghjklzxcvbnm")
            out.append((neighbour, lognorm(base, 0.4)))
            out.append(("Backspace", lognorm(0.26, 0.4)))   # noticing takes time
        out.append((ch, lognorm(base, 0.42, cap=1.2)))
        if ch in ".?!" and coin(0.4):
            out.append(("", lognorm(0.35, 0.5, cap=1.5)))   # pure pause
    return out
