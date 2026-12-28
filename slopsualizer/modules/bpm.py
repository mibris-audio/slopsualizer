import pygame

from .base import Module


class BpmModule(Module):
    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        x, y, w, h = rect
        color = ctx.resolve_color(self.spec, "color", "text")
        font = ctx.get_font(int(self.spec.get("font_size", 48)),
                            bool(self.spec.get("bold", False)), bool(self.spec.get("italic", False)))
        label = f"{int(round(ctx.runtime.bpm))}BPM"
        rendered = font.render(label, True, color)
        surface.blit(rendered, (x + w / 2 - rendered.get_width() / 2, y + h / 2 - rendered.get_height() / 2))

    def draw_hud(self, surface, rect, ctx):
        x, y, w, h = rect
        bw = 34
        minus = pygame.Rect(x + w // 2 - 60, y + h - 40, bw, 26)
        plus = pygame.Rect(x + w // 2 + 26, y + h - 40, bw, 26)
        for r, label, delta in ((minus, "-", -1), (plus, "+", 1)):
            pygame.draw.rect(surface, ctx.resolve_color(self.spec, "color", "accent"), r, border_radius=8)
            f = pygame.font.Font(None, 22)
            t = f.render(label, True, ctx.resolve_color(None, "background", "#000000"))
            surface.blit(t, (r.centerx - t.get_width() // 2, r.centery - t.get_height() // 2))
        ctx.hud_buttons.append((minus, lambda: self._bump(ctx, -1)))
        ctx.hud_buttons.append((plus, lambda: self._bump(ctx, 1)))

    def _bump(self, ctx, delta):
        ctx.runtime.bpm = max(20, min(300, ctx.runtime.bpm + delta))
