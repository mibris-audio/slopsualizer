import time


class RuntimeState:
    def __init__(self, bpm=120.0):
        self.bpm = float(bpm)
        self.start_time = time.time()
        self.overrides = {"main": "", "all_modules": ""}

    def beat_phase(self):
        return (self.elapsed() * self.bpm / 60.0) % 1.0

    def beat_count(self):
        return int(self.elapsed() * self.bpm / 60.0)

    def elapsed(self):
        return time.time() - self.start_time
