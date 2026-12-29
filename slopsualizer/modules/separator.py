import pygame

from .base import Module


class SeparatorModule(Module):
    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        x, y, w, h = (int(round(v)) for v in rect)
        c1 = ctx.resolve_color(self.spec, "color", "accent")
        c2 = ctx.resolve_color(self.spec, "color2", "accent2")
        if not c2:
            c2 = c1
        horizontal = self.spec.get("orientation", "horizontal") == "horizontal"
        thick = max(2, int(self.spec.get("line_width", 4)))
        pad = max(8, min(20, min(w, h) // 6))
        if horizontal:
            ly = y + h // 2
            x0, x1 = x + pad, x + w - pad
            steps = max(2, x1 - x0)
            for i in range(steps):
                t = i / (steps - 1)
                col = tuple(int(c1[k] + (c2[k] - c1[k]) * t) for k in range(3))
                pygame.draw.line(surface, col, (x0 + i, ly - thick // 2), (x0 + i, ly + thick // 2 + thick % 2), 1)
        else:
            lx = x + w // 2
            y0, y1 = y + pad, y + h - pad
            steps = max(2, y1 - y0)
            for i in range(steps):
                t = i / (steps - 1)
                col = tuple(int(c1[k] + (c2[k] - c1[k]) * t) for k in range(3))
                pygame.draw.line(surface, col, (lx - thick // 2, y0 + i), (lx + thick // 2 + thick % 2, y0 + i), 1)
