import pygame


def resolve_shape(ctx, spec=None):
    shape = (spec or {}).get("shape", "theme")
    if shape == "theme":
        shape = ctx.config.shape_theme
    return shape


def shape_polygon(corner, x, y, w, h):
    if corner == "hexagon":
        return [(x + w * 0.25, y), (x + w * 0.75, y), (x + w, y + h / 2),
                (x + w * 0.75, y + h), (x + w * 0.25, y + h), (x, y + h / 2)]
    if corner == "triangle":
        return [(x + w / 2, y), (x + w, y + h), (x, y + h)]
    return None


class Module:
    def __init__(self, spec):
        self.spec = spec

    def update(self, dt, engine, ctx):
        pass

    def draw(self, surface, rect, ctx):
        pass

    def draw_panel(self, surface, rect, ctx):
        x, y, w, h = (int(round(v)) for v in rect)
        corner = ctx.config.shape_theme
        alpha = int(self.spec.get("panel_alpha", ctx.config.theme.panel_alpha))
        panel = pygame.Surface((w, h), pygame.SRCALPHA)
        color = (*ctx.resolve_color(None, "panel"), alpha)
        poly = shape_polygon(corner, 0, 0, w, h)
        if poly is not None:
            pygame.draw.polygon(panel, color, poly)
        elif corner == "circle":
            pygame.draw.ellipse(panel, color, (0, 0, w, h))
        else:
            radius = 0 if corner == "sharp" else max(4, min(24, min(w, h) // 3))
            pygame.draw.rect(panel, color, (0, 0, w, h), border_radius=radius)
        surface.blit(panel, (x, y))
        return corner

    def themed_shape(self, surface, color, rect, ctx, radius_override=None, shape=None):
        corner = shape or resolve_shape(ctx, self.spec)
        x, y, w, h = (int(round(v)) for v in rect)
        w, h = max(1, w), max(1, h)
        poly = shape_polygon(corner, x, y, w, h)
        if poly is not None:
            pygame.draw.polygon(surface, color, poly)
            return
        if corner == "circle":
            pygame.draw.ellipse(surface, color, (x, y, w, h))
            return
        if radius_override is not None:
            radius = int(radius_override)
        elif corner == "sharp":
            radius = 0
        else:
            radius = max(4, min(24, min(w, h) // 3))
        pygame.draw.rect(surface, color, (x, y, w, h), border_radius=radius)
