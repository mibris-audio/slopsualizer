import time


def bpm_from_taps(times):
    times = sorted(times)
    if len(times) < 2:
        return None
    diffs = [b - a for a, b in zip(times, times[1:]) if 0.05 < b - a < 3.0]
    if not diffs:
        return None
    return 60.0 / (sum(diffs) / len(diffs))


class RuntimeState:
    def __init__(self, bpm=120.0):
        self.bpm = float(bpm)
        self.start_time = time.time()
        self.overrides = {"main": "", "all_modules": ""}
        self.paused = True  # the program starts paused: no music on load
        self._pause_start = self.start_time
        self._paused_total = 0.0

    def set_paused(self, paused):
        now = time.time()
        if paused and not self.paused:
            self._pause_start = now
        elif not paused and self.paused:
            self._paused_total += now - self._pause_start
            self._pause_start = None
        self.paused = paused

    def elapsed(self):
        now = time.time()
        e = now - self.start_time - self._paused_total
        if self.paused and self._pause_start is not None:
            e -= now - self._pause_start
        return max(0.0, e)

    def beat_phase(self):
        return (self.elapsed() * self.bpm / 60.0) % 1.0

    def beat_count(self):
        return int(self.elapsed() * self.bpm / 60.0)
