import pygame


class Module:
    def __init__(self, spec):
        self.spec = spec

    def update(self, dt, engine, ctx):
        pass

    def draw(self, surface, rect, ctx):
        pass

    def draw_panel(self, surface, rect, ctx):
        theme = ctx.config.theme
        x, y, w, h = rect
        radius = theme.corner_radius_for(w, h)
        panel = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.rect(panel, (*ctx.resolve_color(None, "panel"), theme.panel_alpha),
                         panel.get_rect(), border_radius=radius)
        surface.blit(panel, (x, y))
        return radius

    def themed_shape(self, surface, color, rect, ctx, radius_override=None):
        theme = ctx.config.theme
        x, y, w, h = (int(round(v)) for v in rect)
        if theme.corner == "circle":
            pygame.draw.ellipse(surface, color, (x, y, w, h))
            return
        radius = radius_override if radius_override is not None else theme.corner_radius_for(w, h)
        pygame.draw.rect(surface, color, (x, y, w, h), border_radius=int(radius))
