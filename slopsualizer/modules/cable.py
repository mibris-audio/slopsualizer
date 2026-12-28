import math

import pygame

from .base import Module


class CableModule(Module):
    def cable_points(self, a, b, sag_px, n=64):
        pts = []
        for i in range(n):
            t = i / (n - 1)
            x = a[0] + (b[0] - a[0]) * t
            y = a[1] + (b[1] - a[1]) * t + sag_px * 4 * t * (1 - t)
            pts.append((x, y))
        return pts

    def draw(self, surface, rect, ctx):
        x, y, w, h = rect
        a = (x + w / 2, y + h / 2)
        anchor2 = self.spec.get("anchor2", {"col": 1, "row": 0})
        br = ctx.cell_rect(anchor2["col"], anchor2["row"])
        b = (br[0] + br[2] / 2, br[1] + br[3] / 2)
        dist = math.hypot(b[0] - a[0], b[1] - a[1])
        sag_px = dist * float(self.spec.get("sag", 0.15))
        pts = self.cable_points(a, b, sag_px)
        color = ctx.resolve_color(self.spec, "color", "accent")
        glow = ctx.resolve_color(self.spec, "color2", "accent2")
        width = max(1, int(self.spec.get("line_width", 2)))
        pygame.draw.lines(surface, tuple(int(c * 0.4) for c in color), False, pts, width)
        phase = ctx.runtime.beat_phase()
        pulse = pts[int(phase * (len(pts) - 1))]
        for r, alpha in ((14, 40), (8, 90), (4, 255)):
            pygame.draw.circle(surface, (*glow[:3], alpha) if len(glow) == 3 else glow, (int(pulse[0]), int(pulse[1])), r)
        d = 10
        self.themed_shape(surface, color, (a[0] - d / 2, a[1] - d / 2, d, d), ctx, shape=self.spec.get("shape", "theme"))
        self.themed_shape(surface, color, (b[0] - d / 2, b[1] - d / 2, d, d), ctx, shape=self.spec.get("shape", "theme"))
