import threading

import numpy as np
import soundfile as sf


class AudioEngine:
    def __init__(self, mode="file", path=None, samplerate=None, blocksize=1024, channels=2):
        self.mode = mode
        self.path = path
        self.blocksize = blocksize
        self.stream = None
        self.lock = threading.Lock()
        self.ring = None
        self.ring_pos = 0
        self.samplerate = samplerate or 44100
        self._file = None
        self._file_sr = None
        self.running = False

    def start(self):
        import sounddevice as sd
        self._sd = sd
        if self.mode == "file":
            self._file = sf.SoundFile(self.path)
            self._file_sr = self._file.samplerate
            self.samplerate = self._file_sr
            self.ring = np.zeros(self.samplerate * 2, dtype=np.float32)
            self.stream = self._sd.OutputStream(
                samplerate=self.samplerate,
                channels=self._file.channels,
                blocksize=self.blocksize,
                callback=self._playback_callback,
            )
        else:
            info = self._sd.query_devices(kind="input")
            self.samplerate = int(info["default_samplerate"])
            self.ring = np.zeros(self.samplerate * 2, dtype=np.float32)
            self.stream = self._sd.InputStream(
                samplerate=self.samplerate,
                channels=1,
                blocksize=self.blocksize,
                callback=self._input_callback,
            )
        self.running = True
        self.stream.start()

    def stop(self):
        self.running = False
        if self.stream is not None:
            self.stream.stop()
            self.stream.close()
            self.stream = None
        if self._file is not None:
            self._file.close()
            self._file = None

    def _playback_callback(self, outdata, frames, time_info, status):
        data, finished = self._file.read(frames, dtype="float32", always_2d=True)
        if data.shape[0] < frames:
            outdata[:data.shape[0]] = data
            outdata[data.shape[0]:] = 0
        else:
            outdata[:] = data
        mono = data.mean(axis=1)
        self._push(mono)
        if finished:
            raise self._sd.CallbackStop()

    def _input_callback(self, indata, frames, time_info, status):
        self._push(indata[:, 0].copy())

    def _push(self, samples):
        n = len(samples)
        cap = len(self.ring)
        with self.lock:
            end = self.ring_pos + n
            if end <= cap:
                self.ring[self.ring_pos:end] = samples
            else:
                first = cap - self.ring_pos
                self.ring[self.ring_pos:] = samples[:first]
                self.ring[:end - cap] = samples[first:]
            self.ring_pos = end % cap

    def get_waveform(self, n):
        with self.lock:
            if self.ring is None:
                return np.zeros(n, dtype=np.float32)
            idx = ((self.ring_pos + np.arange(-n, 0)) % len(self.ring)).astype(np.int64)
            return self.ring[idx].copy()

    def get_spectrum(self, bins):
        n = 4096
        wave = self.get_waveform(n)
        if wave.size == 0 or not np.any(wave):
            return np.zeros(bins, dtype=np.float32)
        windowed = wave * np.hanning(n)
        spectrum = np.abs(np.fft.rfft(windowed))
        spectrum = spectrum[: bins * 8]
        edges = np.linspace(0, len(spectrum), bins + 1).astype(int)
        mag = np.array([spectrum[edges[i]:edges[i + 1]].max() if edges[i] < edges[i + 1] else 0
                        for i in range(bins)], dtype=np.float32)
        mag = mag / (n / 4 + 1e-9)
        mag = np.clip(mag * 4, 0, 1)
        return mag
