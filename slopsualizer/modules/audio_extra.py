import numpy as np
import pygame

from .base import Module


class AreaScopeModule(Module):
    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        x, y, w, h = rect
        color = ctx.resolve_color(self.spec, "color", "accent")
        wave = ctx.engine.get_waveform(min(w, 2048))
        if wave.size < 2:
            return
        pad = self.content_pad(rect, ctx)
        inner_w, inner_h = w - 2 * pad, h - 2 * pad
        steps = np.linspace(0, wave.size - 1, inner_w).astype(int)
        pts = [(x + pad + i, y + h / 2 - float(wave[steps[i]]) * inner_h / 2) for i in range(inner_w)]
        if len(pts) >= 2:
            poly = pts + [(pts[-1][0], y + h - pad), (pts[0][0], y + h - pad)]
            pygame.draw.polygon(surface, (*color, 90), poly)
            pygame.draw.lines(surface, color, False, pts, max(1, int(self.spec.get("line_width", 2))))


class SpectrumAreaModule(Module):
    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        x, y, w, h = rect
        color = ctx.resolve_color(self.spec, "color", "accent2")
        bins = 128
        spectrum = ctx.engine.get_spectrum(bins)
        pad = self.content_pad(rect, ctx)
        inner_w, inner_h = w - 2 * pad, h - 2 * pad
        steps = np.linspace(0, bins - 1, inner_w).astype(int)
        pts = [(x + pad + i, y + h - pad - float(spectrum[steps[i]]) * inner_h) for i in range(inner_w)]
        if len(pts) >= 2:
            poly = pts + [(pts[-1][0], y + h - pad), (pts[0][0], y + h - pad)]
            pygame.draw.polygon(surface, (*color, 90), poly)
            pygame.draw.lines(surface, color, False, pts, max(1, int(self.spec.get("line_width", 2))))


class WaterfallModule(Module):
    def __init__(self, spec):
        super().__init__(spec)
        self.bins = int(spec.get("bins", 64))
        self.history = []

    def update(self, dt, engine, ctx):
        self.history.insert(0, engine.get_spectrum(self.bins))
        max_rows = 200
        if len(self.history) > max_rows:
            del self.history[max_rows:]

    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        x, y, w, h = rect
        c1 = np.array(ctx.resolve_color(self.spec, "color", "accent"), dtype=np.float32)
        c2 = np.array(ctx.resolve_color(self.spec, "color2", "accent2"), dtype=np.float32)
        pad = self.content_pad(rect, ctx)
        inner_w, inner_h = w - 2 * pad, h - 2 * pad
        rows = min(len(self.history), int(inner_h))
        if rows == 0 or inner_w < 1 or inner_h < 1:
            return
        recent = np.clip(np.asarray(self.history[:rows])[:, :self.bins], 0.0, 1.0)
        t = np.arange(self.bins, dtype=np.float32) / max(1, self.bins - 1)
        img = c1 * (1 - t[:, None]) + c2 * t[:, None]  # (bins, 3)
        img = np.clip(recent[:, :, None] * img[None, :, :], 0, 255).astype(np.uint8)
        small = pygame.image.frombuffer(img.tobytes(), (self.bins, rows), "RGB")
        scaled = pygame.transform.smoothscale(small, (int(inner_w), int(inner_h)))
        surface.blit(scaled, (x + pad, y + pad))


class PeakBarsModule(Module):
    def __init__(self, spec):
        super().__init__(spec)
        self.peaks = None

    def update(self, dt, engine, ctx):
        bars = int(self.spec.get("bars", 32))
        spectrum = engine.get_spectrum(bars)
        if self.peaks is None or len(self.peaks) != bars:
            self.peaks = [0.0] * bars
        for i, mag in enumerate(spectrum):
            self.peaks[i] = max(float(mag), self.peaks[i] * (1.0 - dt * 0.6))

    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        x, y, w, h = rect
        bars = int(self.spec.get("bars", 32))
        spectrum = ctx.engine.get_spectrum(bars)
        color = ctx.resolve_color(self.spec, "color", "accent")
        peak_color = ctx.resolve_color(self.spec, "color2", "text")
        pad = self.content_pad(rect, ctx)
        inner_w, inner_h = w - 2 * pad, h - 2 * pad
        gap = max(1, int(inner_w * 0.02))
        bar_w = (inner_w - gap * (bars - 1)) / bars
        for i in range(bars):
            mag = float(spectrum[i])
            bh = max(2.0, mag * inner_h)
            bx = x + pad + i * (bar_w + gap)
            self.themed_shape(surface, color, (bx, y + h - pad - bh, bar_w, bh), ctx,
                              radius_override=int(bar_w) // 2, shape=self.spec.get("shape", "theme"))
            ph = (self.peaks[i] if self.peaks else 0) * inner_h
            pygame.draw.rect(surface, peak_color, (bx, y + h - pad - ph - 2, bar_w, 3))


class WaveHistoryModule(Module):
    def __init__(self, spec):
        super().__init__(spec)
        self.history = []

    def update(self, dt, engine, ctx):
        self.history.append(engine.get_waveform(256).mean())
        if len(self.history) > 600:
            del self.history[:len(self.history) - 600]

    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        x, y, w, h = rect
        color = ctx.resolve_color(self.spec, "color", "accent")
        pad = self.content_pad(rect, ctx)
        inner_w, inner_h = w - 2 * pad, h - 2 * pad
        n = min(len(self.history), inner_w)
        if n < 2:
            return
        recent = self.history[-n:]
        pts = [(x + pad + i, y + h / 2 - float(recent[i]) * inner_h / 2) for i in range(n)]
        pygame.draw.lines(surface, color, False, pts, max(1, int(self.spec.get("line_width", 2))))


class BassOrbModule(Module):
    def __init__(self, spec):
        super().__init__(spec)
        self.level = 0.0

    def update(self, dt, engine, ctx):
        spectrum = engine.get_spectrum(32)
        bass = float(spectrum[:4].max())
        self.level += (bass - self.level) * min(1.0, dt * 12)

    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        x, y, w, h = rect
        color = ctx.resolve_color(self.spec, "color", "accent2")
        d = min(w, h) * (float(self.spec.get("size", 0.25)) + 0.45 * self.level)
        self.themed_shape(surface, color, (x + w / 2 - d / 2, y + h / 2 - d / 2, d, d), ctx,
                          shape=self.spec.get("shape", "theme"))
