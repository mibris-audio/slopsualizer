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
        alpha = int(self.spec.get("panel_alpha", theme.panel_alpha))
        panel = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.rect(panel, (*ctx.resolve_color(None, "panel"), alpha),
                         panel.get_rect(), border_radius=radius)
        surface.blit(panel, (x, y))
        return radius

    def themed_shape(self, surface, color, rect, ctx, radius_override=None, shape=None):
        theme = ctx.config.theme
        corner = shape or "theme"
        if corner == "theme":
            corner = theme.corner
        x, y, w, h = (int(round(v)) for v in rect)
        if corner == "circle":
            pygame.draw.ellipse(surface, color, (x, y, max(1, w), max(1, h)))
            return
        radius = radius_override if radius_override is not None else theme.corner_radius_for(w, h)
        if corner == "sharp":
            radius = 0
        elif corner == "squircle":
            radius = max(4, min(theme.corner_radius, min(w, h) // 3))
        pygame.draw.rect(surface, color, (x, y, max(1, w), max(1, h)), border_radius=int(radius))
