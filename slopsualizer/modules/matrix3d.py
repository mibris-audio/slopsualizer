import math

from .base import Module


class Matrix3DModule(Module):
    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        x, y, w, h = rect
        cols = int(self.spec.get("cols", 24))
        rows = int(self.spec.get("rows", 12))
        mode = self.spec.get("mode", "wave")
        c1 = ctx.resolve_color(self.spec, "color", "accent")
        c2 = ctx.resolve_color(self.spec, "color2", "accent2")
        turns = float(self.spec.get("turns_per_beat", 0.5))
        angle = 2 * math.pi * ctx.runtime.elapsed() * ctx.runtime.bpm / 60.0 * turns
        tilt = float(self.spec.get("tilt", 0.5))
        phase = ctx.runtime.beat_phase()
        spectrum = ctx.engine.get_spectrum(max(cols, 8)) if mode != "pulse" else None
        pad = max(8, min(20, min(w, h) // 6))
        base = float(self.spec.get("dot_size", 5))
        amp = float(self.spec.get("amplitude", 0.5))
        cos_a, sin_a = math.cos(angle), math.sin(angle)
        cos_t, sin_t = math.cos(tilt), math.sin(tilt)
        span_x, span_y = w - 2 * pad, h - 2 * pad
        for gx in range(cols):
            nx = gx / (cols - 1) * 2 - 1
            smag = float(spectrum[int(gx / (cols - 1) * (len(spectrum) - 1))]) if spectrum is not None else 0.0
            for gy in range(rows):
                ny = gy / (rows - 1) * 2 - 1
                if mode == "spectrum":
                    z = smag * amp
                elif mode == "wave":
                    z = smag * amp * math.sin(nx * 4 - phase * 2 * math.pi + ny * 1.5)
                else:
                    d2 = nx * nx + ny * ny
                    z = amp * math.exp(-d2 * 3.0) * math.exp(-phase * 4.0)
                rx = nx * cos_a - z * sin_a
                rz = nx * sin_a + z * cos_a
                ry = z * cos_t - ny * sin_t
                rz2 = z * sin_t + ny * cos_t
                scale = 2.2 / (2.2 + rz2)
                px = (rx * scale + 1) / 2
                py = (ry * scale + 1) / 2
                if not (0 <= px < 1 and 0 <= py < 1):
                    continue
                depth = (rz2 + 1) / 2
                bright = max(0.0, min(1.0, depth * 0.6 + max(0.0, z) * 0.6))
                color = tuple(int(c1[k] + (c2[k] - c1[k]) * bright) for k in range(3))
                d = base * (0.6 + 0.6 * max(depth, max(0.0, z)))
                cx = x + pad + px * span_x
                cy = y + pad + py * span_y
                self.themed_shape(surface, color, (cx - d / 2, cy - d / 2, d, d), ctx,
                                  shape=self.spec.get("shape", "theme"))
