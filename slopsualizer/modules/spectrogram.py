import numpy as np
import pygame

from .base import Module


class SpectrogramModule(Module):
    def __init__(self, spec):
        super().__init__(spec)
        self.bins = int(spec.get("bins", 64))
        from collections import deque
        self.history = deque(maxlen=512)

    def update(self, dt, engine, ctx):
        self.history.append(engine.get_spectrum(self.bins))

    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        x, y, w, h = rect
        c1 = np.array(ctx.resolve_color(self.spec, "color", "accent2"), dtype=np.float32)
        c2 = np.array(ctx.resolve_color(self.spec, "color2", "accent"), dtype=np.float32)
        pad = self.content_pad(rect, ctx)
        inner_w, inner_h = w - 2 * pad, h - 2 * pad
        cols = min(len(self.history), inner_w)
        if cols == 0 or inner_w < 1 or inner_h < 1:
            return
        recent = np.asarray(list(self.history)[-cols:])  # (cols, bins)
        recent = np.clip(recent[:, :self.bins], 0.0, 1.0)
        t = np.arange(self.bins, dtype=np.float32) / max(1, self.bins - 1)
        img = c1 * (1 - t[:, None]) + c2 * t[:, None]  # (bins, 3)
        img = np.clip(recent[:, :, None] * img[None, :, :], 0, 255).astype(np.uint8)
        small = pygame.image.frombuffer(img.tobytes(), (cols, self.bins), "RGB")
        scaled = pygame.transform.smoothscale(small, (int(inner_w), int(inner_h)))
        surface.blit(scaled, (x + pad, y + pad))
