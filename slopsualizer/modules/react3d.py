import math

import pygame

from .base import Module
from .spin3d import wireframe


def sphere_points(n=160):
    pts = []
    for i in range(n):
        y = 1 - (i / (n - 1)) * 2
        r = math.sqrt(max(0.0, 1 - y * y))
        theta = i * 2.399963
        pts.append((r * math.cos(theta), y, r * math.sin(theta)))
    return pts


class React3DModule(Module):
    def __init__(self, spec):
        super().__init__(spec)
        self._preset = None
        self.verts = []
        self.edges = []

    def _build(self, preset):
        if preset == "sphere":
            self.verts = sphere_points()
            self.edges = []
        else:
            self.verts, self.edges = wireframe(preset)
        self._preset = preset

    def update(self, dt, engine, ctx):
        preset = self.spec.get("shape3d", "sphere")
        if self._preset != preset:
            self._build(preset)

    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        if not self.verts:
            self._build(self.spec.get("shape3d", "sphere"))
        x, y, w, h = rect
        color = ctx.resolve_color(self.spec, "color", "accent")
        color2 = ctx.resolve_color(self.spec, "color2", "accent2")
        turns = float(self.spec.get("turns_per_beat", 0.5))
        react = float(self.spec.get("react", 0.6))
        angle = 2 * math.pi * ctx.runtime.elapsed() * ctx.runtime.bpm / 60.0 * turns
        phase = ctx.runtime.beat_phase()
        beat = math.exp(-phase * 4.0)
        spectrum = ctx.engine.get_spectrum(32)
        cx, cy = x + w / 2, y + h / 2
        scale = min(w, h) * 0.32
        cos_a, sin_a = math.cos(angle), math.sin(angle)
        tilt = 0.6
        cos_t, sin_t = math.cos(tilt), math.sin(tilt)
        proj = []
        for i, (px, py, pz) in enumerate(self.verts):
            band = float(spectrum[int(i / len(self.verts) * (len(spectrum) - 1))])
            rad = 1.0 + react * band + 0.25 * beat
            vx, vy, vz = px * rad, py * rad, pz * rad
            rx = vx * cos_a - vz * sin_a
            rz = vx * sin_a + vz * cos_a
            ry = vy * cos_t - rz * sin_t
            rz2 = vy * sin_t + rz * cos_t
            s = 2.2 / (2.2 + rz2)
            proj.append((cx + rx * s * scale, cy + ry * s * scale, rz2))
        lw = max(1, int(self.spec.get("line_width", 1)))
        for a, b in self.edges:
            depth = (proj[a][2] + proj[b][2]) / 2
            t = max(0.0, min(1.0, (depth + 1) / 2))
            c = tuple(int(color[k] + (color2[k] - color[k]) * t) for k in range(3))
            pygame.draw.line(surface, c, proj[a][:2], proj[b][:2], lw)
        d = max(2.0, float(self.spec.get("dot_size", 5)))
        for p in proj:
            depth = max(0.0, min(1.0, (p[2] + 1) / 2))
            c = tuple(int(color[k] + (color2[k] - color[k]) * depth) for k in range(3))
            pygame.draw.circle(surface, c, (int(p[0]), int(p[1])), int(d / 2))
