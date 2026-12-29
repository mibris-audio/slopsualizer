import math

import pygame

from .base import Module


def wireframe(preset):
    if preset == "pyramid":
        v = [(0, 1, 0), (-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)]
        e = [(0, 1), (0, 2), (0, 3), (0, 4), (1, 2), (2, 3), (3, 4), (4, 1)]
    elif preset == "octahedron":
        v = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]
        e = [(0, 2), (0, 4), (0, 3), (0, 5), (1, 2), (1, 4), (1, 3), (1, 5),
             (2, 4), (4, 3), (3, 5), (5, 2)]
    else:
        v = [(sx, sy, sz) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
        e = [(0, 1), (0, 2), (0, 4), (1, 3), (1, 5), (2, 3), (2, 6),
             (3, 7), (4, 5), (4, 6), (5, 7), (6, 7)]
    return v, e


class Spin3DModule(Module):
    def __init__(self, spec):
        super().__init__(spec)
        self.verts, self.edges = wireframe(spec.get("shape3d", "cube"))

    def update(self, dt, engine, ctx):
        preset = self.spec.get("shape3d", "cube")
        if getattr(self, "_preset", None) != preset:
            self.verts, self.edges = wireframe(preset)
            self._preset = preset

    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        x, y, w, h = rect
        color = ctx.resolve_color(self.spec, "color", "accent")
        color2 = ctx.resolve_color(self.spec, "color2", "accent2")
        turns = float(self.spec.get("turns_per_beat", 0.5))
        angle = 2 * math.pi * ctx.runtime.elapsed() * ctx.runtime.bpm / 60.0 * turns
        tilt = 0.6
        cx, cy = x + w / 2, y + h / 2
        scale = min(w, h) * 0.32
        cos_a, sin_a = math.cos(angle), math.sin(angle)
        cos_t, sin_t = math.cos(tilt), math.sin(tilt)
        proj = []
        for (px, py, pz) in self.verts:
            rx = px * cos_a - pz * sin_a
            rz = px * sin_a + pz * cos_a
            ry = py * cos_t - rz * sin_t
            rz2 = py * sin_t + rz * cos_t
            s = 2.2 / (2.2 + rz2)
            proj.append((cx + rx * s * scale, cy + ry * s * scale, rz2))
        lw = max(1, int(self.spec.get("line_width", 2)))
        for a, b in self.edges:
            depth = (proj[a][2] + proj[b][2]) / 2
            t = max(0.0, min(1.0, (depth + 1) / 2))
            c = tuple(int(color[k] + (color2[k] - color[k]) * t) for k in range(3))
            pygame.draw.line(surface, c, proj[a][:2], proj[b][:2], lw)
        d = max(2.0, float(self.spec.get("dot_size", 4)))
        for p in proj:
            pygame.draw.circle(surface, color2, (int(p[0]), int(p[1])), int(d / 2))
