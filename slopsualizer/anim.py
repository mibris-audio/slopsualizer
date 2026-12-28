def clamp01(x):
    return max(0.0, min(1.0, x))


def ease_out_back(t):
    t = clamp01(t)
    c1 = 1.70158
    c3 = c1 + 1
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2


def ease_out_cubic(t):
    t = clamp01(t)
    return 1 - (1 - t) ** 3


def stagger_progress(elapsed, index, delay=0.12, duration=0.55):
    return clamp01((elapsed - index * delay) / duration)
