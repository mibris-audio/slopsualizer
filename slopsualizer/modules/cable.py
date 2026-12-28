import math

import pygame

from .base import Module


class CableModule(Module):
    def anchors(self, ctx):
        return [m for m in ctx.config.modules
                if m.get("type") == "anchor" and m.get("enabled", True)]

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
        center = (x + w / 2, y + h / 2)
        anchors = self.anchors(ctx)
        if len(anchors) < 2:
            f = ctx.get_font(16)
            t = f.render("needs 2 anchor modules", True, ctx.resolve_color(self.spec, "color", "accent"))
            surface.blit(t, (x + w / 2 - t.get_width() / 2, y + h / 2 - t.get_height() / 2))
            return
        def dist(m):
            r = ctx.cell_rect(m["cell"]["col"], m["cell"]["row"])
            return math.hypot(r[0] + r[2] / 2 - center[0], r[1] + r[3] / 2 - center[1])
        a_spec, b_spec = sorted(anchors, key=dist)[:2]
        ra = ctx.cell_rect(a_spec["cell"]["col"], a_spec["cell"]["row"])
        rb = ctx.cell_rect(b_spec["cell"]["col"], b_spec["cell"]["row"])
        a = (ra[0] + ra[2] / 2, ra[1] + ra[3] / 2)
        b = (rb[0] + rb[2] / 2, rb[1] + rb[3] / 2)
        dist_ab = math.hypot(b[0] - a[0], b[1] - a[1])
        sag_px = dist_ab * float(self.spec.get("sag", 0.15))
        pts = self.cable_points(a, b, sag_px)
        color = ctx.resolve_color(self.spec, "color", "accent")
        glow = ctx.resolve_color(self.spec, "color2", "accent2")
        width = max(1, int(self.spec.get("line_width", 2)))
        pygame.draw.lines(surface, tuple(int(c * 0.4) for c in color), False, pts, width)
        phase = ctx.runtime.beat_phase()
        pulse = pts[int(phase * (len(pts) - 1))]
        for r, alpha in ((14, 40), (8, 90), (4, 255)):
            pygame.draw.circle(surface, (*glow[:3], alpha) if len(glow) == 3 else glow,
                               (int(pulse[0]), int(pulse[1])), r)
