from .base import Module


class DotEqModule(Module):
    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        x, y, w, h = rect
        cols = int(self.spec.get("cols", 24))
        rows = int(self.spec.get("rows", 12))
        spectrum = ctx.engine.get_spectrum(cols)
        c1 = ctx.resolve_color(self.spec, "color", "accent")
        c2 = ctx.resolve_color(self.spec, "color2", "accent2")
        pad = max(8, min(20, min(w, h) // 6))
        cw = (w - 2 * pad) / cols
        ch = (h - 2 * pad) / rows
        base = float(self.spec.get("dot_size", 5))
        for c in range(cols):
            mag = min(1.0, float(spectrum[c]))
            lit = int(mag * rows)
            for r in range(rows):
                on = r < lit
                t = r / max(1, rows - 1)
                color = tuple(int(c1[k] + (c2[k] - c1[k]) * t) for k in range(3))
                if not on:
                    color = tuple(int(v * 0.3) for v in color)
                d = base if on else base * 0.4
                cx = x + pad + (c + 0.5) * cw
                cy = y + h - pad - (r + 0.5) * ch
                self.themed_shape(surface, color, (cx - d / 2, cy - d / 2, d, d), ctx,
                                  shape=self.spec.get("shape", "theme"))
