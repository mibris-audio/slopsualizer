import pygame

from .base import Module


class TitleModule(Module):
    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        x, y, w, h = rect
        color = ctx.resolve_color(self.spec, "color", "text")
        font = ctx.get_font(int(self.spec.get("font_size", 64)),
                            bool(self.spec.get("bold", False)), bool(self.spec.get("italic", False)))
        rendered = font.render(ctx.title_text, True, color)
        align = self.spec.get("align", "center")
        radius = ctx.config.theme.corner_radius_for(w, h)
        tx = x + w / 2 - rendered.get_width() / 2
        if align == "left":
            tx = x + max(16, radius // 2)
        elif align == "right":
            tx = x + w - max(16, radius // 2) - rendered.get_width()
        ty = y + h / 2 - rendered.get_height() / 2
        surface.blit(rendered, (tx, ty))
