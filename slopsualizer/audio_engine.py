import sys
import threading
import time

import numpy as np
import soundfile as sf


def _import_sounddevice():
    try:
        import sounddevice as sd
        return sd
    except OSError as exc:
        raise RuntimeError(
            "PortAudio library not found. Install it for your OS "
            "(e.g. 'sudo apt-get install libportaudio2' on Debian/Ubuntu, "
            "'brew install portaudio' on macOS) and restart."
        ) from exc


def list_devices():
    sd = _import_sounddevice()
    return sd.query_devices()


def find_loopback_device(sd):
    for i, dev in enumerate(sd.query_devices()):
        name = dev["name"].lower()
        if dev["max_input_channels"] > 0 and any(
                k in name for k in ("loopback", "blackhole", "monitor", "stereo mix")):
            return i
    return None


def loopback_guidance():
    if sys.platform.startswith("win"):
        return ("Desktop audio on Windows needs the 'soundcard' package "
                "(pip install soundcard). If it is installed but no loopback device is "
                "found, install a virtual cable such as VB-Cable and select it as the device.")
    if sys.platform == "darwin":
        return ("No loopback device found. Install BlackHole (free, "
                "https://existential.audio/blackhole/) and select it as the audio device.")
    return ("No loopback device found. On Linux, enable the PulseAudio/PipeWire monitor source "
            "(e.g. 'pavucontrol > Recording', or load module 'module-alsa-sink' monitor), "
            "or pick your sound card's 'Monitor' input as the device.")


def engine_from_config(config):
    audio = config.data.get("audio", {})
    mode = audio.get("mode", "file")
    path = audio.get("path") or None
    if mode == "file" and not path:
        mode = "system"
    engine = AudioEngine(mode=mode, path=path,
                         device=audio.get("device"), loop=audio.get("loop", False),
                         device_name=audio.get("device_name"))
    engine.sensitivity = float(config.data.get("sensitivity", 4.0))
    return engine


class AudioEngine:
    def __init__(self, mode="file", path=None, samplerate=None, blocksize=1024,
                 device=None, loop=False, device_name=None):
        self.mode = mode
        self.path = path
        self.blocksize = blocksize
        self.device = device
        self.device_name = device_name
        self.loop = loop
        self.stream = None
        self.lock = threading.Lock()
        self.ring = None
        self.ring_pos = 0
        self.samplerate = samplerate or 44100
        self._file = None
        self._sd = None
        self.running = False
        self.finished = False
        self.sensitivity = 4.0
        self._spec_cache = None
        self._wave_cache = None
        self._recorder = None
        self._loop_thread = None
        self.paused = False
        self.position = 0
        self._start_time = None

    def stop_playback(self):
        self.position = 0
        self.finished = False
        if self._file is not None:
            self._file.seek(0)
        if self.stream is not None and not self.paused:
            try:
                self.stream.stop()
                self.stream.start()
            except Exception:
                pass
        self._start_time = time.time()
        with self.lock:
            if getattr(self, "ring", None) is not None:
                self.ring[:] = 0
            self.ring_pos = 0
            self._spec_cache = None
            self._wave_cache = None

    def set_paused(self, paused):
        self.paused = paused
        if self.stream is not None:
            try:
                if paused:
                    self.stream.stop()
                else:
                    self.stream.start()
            except Exception:
                pass

    def start(self):
        sd = _import_sounddevice()
        self._sd = sd
        if self.mode == "file":
            self._open_file()
            self.ring = np.zeros(self.samplerate * 2, dtype=np.float32)
            self.stream = sd.OutputStream(
                samplerate=self.samplerate,
                channels=self._file.channels,
                blocksize=self.blocksize,
                device=self.device,
                callback=self._playback_callback,
            )
        elif self.mode == "system":
            if sys.platform.startswith("win"):
                self._start_system_windows()
                return
            device = self.device
            if device is None:
                device = find_loopback_device(sd)
            if device is None:
                raise RuntimeError(loopback_guidance())
            info = sd.query_devices(device, kind="input")
            self.samplerate = int(info["default_samplerate"])
            channels = max(1, min(2, int(info["max_input_channels"])))
            self.ring = np.zeros(self.samplerate * 2, dtype=np.float32)
            self.stream = sd.InputStream(
                samplerate=self.samplerate,
                channels=channels,
                blocksize=self.blocksize,
                device=device,
                callback=self._input_callback,
            )
        else:
            if self.device is not None:
                info = sd.query_devices(self.device, kind="input")
            else:
                info = sd.query_devices(kind="input")
            self.samplerate = int(info["default_samplerate"])
            self.ring = np.zeros(self.samplerate * 2, dtype=np.float32)
            self.stream = sd.InputStream(
                samplerate=self.samplerate,
                channels=1,
                blocksize=self.blocksize,
                device=self.device,
                callback=self._input_callback,
            )
        self.running = True
        self._start_time = time.time()
        self.stream.start()

    def _start_system_windows(self):
        try:
            import soundcard as sc
        except ImportError:
            raise RuntimeError(loopback_guidance())
        mics = list(sc.all_microphones(include_loopback=True))
        mic = None
        if self.device_name and self.device_name != "default":
            mic = next((m for m in mics if m.name == self.device_name), None)
        if mic is None:
            try:
                speaker = sc.default_speaker().name
            except Exception:
                speaker = ""
            base = speaker.split("(")[0].strip().lower()
            if base:
                mic = next((m for m in mics if base in m.name.lower()), None)
        if mic is None:
            mic = next((m for m in mics if "loopback" in m.name.lower()), None)
        if mic is None:
            mic = mics[0] if mics else None
        if mic is None:
            raise RuntimeError(loopback_guidance())
        self.samplerate = int(getattr(mic, "samplerate", 48000) or 48000)
        self.ring = np.zeros(self.samplerate * 2, dtype=np.float32)
        self._recorder = mic.recorder(samplerate=self.samplerate, channels=2)
        self._recorder.__enter__()
        self.running = True
        self._loop_thread = threading.Thread(target=self._loopback_loop, daemon=True)
        self._loop_thread.start()

    def _loopback_loop(self):
        import time as _time
        block = max(self.blocksize, 4096)
        while self.running:
            if self.paused:
                _time.sleep(0.05)
                continue
            try:
                data = self._recorder.record(numframes=block)
            except Exception:
                break
            self._push(np.asarray(data, dtype=np.float32).mean(axis=1))

    def _open_file(self):
        self._file = sf.SoundFile(self.path)
        self.samplerate = self._file.samplerate

    def stop(self):
        self.running = False
        if self.stream is not None:
            try:
                self.stream.stop()
                self.stream.close()
            except Exception:
                pass
            self.stream = None
        if getattr(self, "_recorder", None) is not None:
            try:
                self._recorder.__exit__(None, None, None)
            except Exception:
                pass
            self._recorder = None
        if self._file is not None:
            self._file.close()
            self._file = None

    def _playback_callback(self, outdata, frames, time_info, status):
        data = self._file.read(frames, dtype="float32", always_2d=True)
        finished = data.shape[0] < frames
        if finished:
            outdata[:data.shape[0]] = data
            outdata[data.shape[0]:] = 0
        else:
            outdata[:] = data
        self._push(data.mean(axis=1))
        self.position += data.shape[0]
        if finished:
            if self.loop:
                self._file.seek(0)
                self.position = 0
            else:
                self.finished = True
                raise self._sd.CallbackStop()

    def progress(self):
        if self._file is not None and self._file.frames > 0:
            return min(1.0, self.position / self._file.frames)
        return 0.0

    def duration(self):
        if self._file is not None:
            return self._file.frames / max(1, self.samplerate)
        return 0.0

    def elapsed_time(self):
        if self._file is not None:
            return self.position / max(1, self.samplerate)
        if self._start_time is not None:
            return time.time() - self._start_time
        return 0.0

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
            if self._wave_cache is not None and self._wave_cache[0] == self.ring_pos and self._wave_cache[1] == n:
                return self._wave_cache[2]
            idx = ((self.ring_pos + np.arange(-n, 0)) % len(self.ring)).astype(np.int64)
            out = self.ring[idx].copy()
            self._wave_cache = (self.ring_pos, n, out)
            return out

    def get_spectrum(self, bins):
        with self.lock:
            if self._spec_cache is not None and self._spec_cache[0] == self.ring_pos and self._spec_cache[1] == bins:
                return self._spec_cache[2]
        n = 8192
        wave = self.get_waveform(n)
        if wave.size == 0 or not np.any(wave):
            return np.zeros(bins, dtype=np.float32)
        windowed = wave * np.hanning(len(wave))
        spectrum = np.abs(np.fft.rfft(windowed))
        freqs = np.fft.rfftfreq(len(wave), 1.0 / self.samplerate)
        edges = np.logspace(np.log10(20.0), np.log10(self.samplerate / 2.0), bins + 1)
        mag = np.zeros(bins, dtype=np.float32)
        for i in range(bins):
            lo, hi = edges[i], edges[i + 1]
            sel = (freqs >= lo) & (freqs < hi)
            if np.any(sel):
                mag[i] = spectrum[sel].max()
        mag = mag / (len(wave) / 4 + 1e-9)
        mag = np.clip(mag * self.sensitivity, 0, 1)
        with self.lock:
            self._spec_cache = (self.ring_pos, bins, mag)
        return mag
