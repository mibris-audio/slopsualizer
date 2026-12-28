import math

from .base import Module


def shape_points(preset, n=220):
    pts = []
    if preset == "cube":
        for i in range(6):
            for j in range(6):
                f = (i / 5 * 2 - 1, j / 5 * 2 - 1)
                pts += [(f[0], f[1], -1), (f[0], f[1], 1), (f[0], -1, f[1]), (f[0], 1, f[1]),
                        (-1, f[0], f[1]), (1, f[0], f[1])]
    elif preset == "sphere":
        for i in range(n):
            y = 1 - (i / (n - 1)) * 2
            r = math.sqrt(max(0.0, 1 - y * y))
            theta = i * 2.399963
            pts.append((r * math.cos(theta), y, r * math.sin(theta)))
    elif preset == "pyramid":
        for i in range(10):
            for j in range(10):
                a = i / 9 * 2 - 1
                b = j / 9 * 2 - 1
                pts.append((a, b, -1))
                h = 1 - max(abs(a), abs(b))
                pts.append((a * (1 - h), h, b * (1 - h)))
    else:
        for i in range(18):
            for j in range(12):
                u = i / 17 * 2 * math.pi
                v = j / 11 * 2 * math.pi
                R, r = 0.7, 0.3
                pts.append(((R + r * math.cos(v)) * math.cos(u),
                            r * math.sin(v),
                            (R + r * math.cos(v)) * math.sin(u)))
    return pts


class Matrix3DModule(Module):
    def __init__(self, spec):
        super().__init__(spec)
        self.points = shape_points(spec.get("shape3d", "cube"))

    def update(self, dt, engine, ctx):
        preset = self.spec.get("shape3d", "cube")
        if getattr(self, "_preset", None) != preset:
            self.points = shape_points(preset)
            self._preset = preset

    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        x, y, w, h = rect
        cols = int(self.spec.get("cols", 24))
        rows = int(self.spec.get("rows", 12))
        c1 = ctx.resolve_color(self.spec, "color", "accent")
        c2 = ctx.resolve_color(self.spec, "color2", "accent2")
        turns = float(self.spec.get("turns_per_beat", 0.5))
        angle = 2 * math.pi * ctx.runtime.elapsed() * ctx.runtime.bpm / 60.0 * turns
        tilt = float(self.spec.get("tilt", 0.5))
        pad = max(8, min(20, min(w, h) // 6))
        cw = (w - 2 * pad) / cols
        ch = (h - 2 * pad) / rows
        cos_a, sin_a = math.cos(angle), math.sin(angle)
        cos_t, sin_t = math.cos(tilt), math.sin(tilt)
        base = float(self.spec.get("dot_size", 5))
        for (px, py, pz) in self.points:
            rx = px * cos_a - pz * sin_a
            rz = px * sin_a + pz * cos_a
            ry = py * cos_t - rz * sin_t
            rz2 = py * sin_t + rz * cos_t
            scale = 2.2 / (2.2 + rz2)
            gx = (rx * scale + 1) / 2
            gy = (ry * scale + 1) / 2
            if not (0 <= gx < 1 and 0 <= gy < 1):
                continue
            depth = (rz2 + 1) / 2
            color = tuple(int(c1[k] + (c2[k] - c1[k]) * depth) for k in range(3))
            d = base * (0.6 + 0.6 * depth)
            cx = x + pad + gx * (w - 2 * pad)
            cy = y + pad + gy * (h - 2 * pad)
            self.themed_shape(surface, color, (cx - d / 2, cy - d / 2, d, d), ctx,
                              shape=self.spec.get("shape", "theme"))
