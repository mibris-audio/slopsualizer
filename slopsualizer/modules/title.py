import pygame

from .base import Module


class TitleModule(Module):
    def draw(self, surface, rect, ctx):
        cfg = ctx.config
        theme = cfg.theme
        x, y, w, h = rect
        radius = theme.corner_radius_for(w, h)
        panel = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.rect(panel, (*cfg.resolve_color("panel"), theme.panel_alpha),
                         panel.get_rect(), border_radius=radius)
        surface.blit(panel, (x, y))
        color = cfg.resolve_color(self.spec.get("color", "text"))
        font = ctx.get_font(int(self.spec.get("font_size", 64)))
        text = ctx.title_text
        rendered = font.render(text, True, color)
        align = self.spec.get("align", "center")
        tx = x + w / 2 - rendered.get_width() / 2
        if align == "left":
            tx = x + max(16, radius // 2)
        elif align == "right":
            tx = x + w - max(16, radius // 2) - rendered.get_width()
        ty = y + h / 2 - rendered.get_height() / 2
        surface.blit(rendered, (tx, ty))
