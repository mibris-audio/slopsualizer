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
    if corner == "diamond":
        return [(x + w / 2, y), (x + w, y + h / 2), (x + w / 2, y + h), (x, y + h / 2)]
    if corner == "star":
        import math
        cx, cy = x + w / 2, y + h / 2
        pts = []
        for i in range(10):
            r = (min(w, h) / 2) * (1.0 if i % 2 == 0 else 0.45)
            a = -math.pi / 2 + i * math.pi / 5
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        return pts
    return None


def shade(color, f):
    return tuple(max(0, min(255, int(c * f))) for c in color[:3])


def draw_cube(surface, color, x, y, w, h):
    s = min(w, h)
    front = (x, y + s * 0.25, s * 0.7, s * 0.7)
    pygame.draw.rect(surface, shade(color, 1.0), front)
    top = [(front[0], front[1]), (front[0] + s * 0.3, front[1] - s * 0.25),
           (front[0] + front[2] + s * 0.3, front[1] - s * 0.25), (front[0] + front[2], front[1])]
    pygame.draw.polygon(surface, shade(color, 1.25), top)
    side = [(front[0] + front[2], front[1]), (front[0] + front[2] + s * 0.3, front[1] - s * 0.25),
            (front[0] + front[2] + s * 0.3, front[1] + front[3] - s * 0.25), (front[0] + front[2], front[1] + front[3])]
    pygame.draw.polygon(surface, shade(color, 0.6), side)


def content_pad_for(rect, ctx, spec, corner=None):
    x, y, w, h = rect
    if corner is None:
        shape = spec.get("panel_shape", "theme")
        corner = shape if shape not in ("", "theme") else ctx.config.shape_theme
    base = max(10, min(24, min(w, h) // 4))
    insets = {"hexagon": 0.18, "triangle": 0.22, "diamond": 0.25, "star": 0.28,
              "circle": 0.10, "cube": 0.12, "squircle": 0.03, "sharp": 0.0}
    si = insets.get(corner, 0.03) * min(w, h)
    scale = float(spec.get("scale", 1.0))
    return int(base + si + (1.0 - scale) * min(w, h) * 0.5)


class Module:
    def __init__(self, spec):
        self.spec = spec

    def update(self, dt, engine, ctx):
        pass

    def reset(self):
        type(self).__init__(self, self.spec)

    def draw(self, surface, rect, ctx):
        pass

    def panel_corner(self, ctx):
        shape = self.spec.get("panel_shape", "theme")
        if shape in ("", "theme"):
            shape = ctx.config.shape_theme
        return shape

    def draw_shape(self, surface, color, x, y, w, h, corner):
        poly = shape_polygon(corner, x, y, w, h)
        if poly is not None:
            pygame.draw.polygon(surface, color, poly)
        elif corner == "circle":
            pygame.draw.ellipse(surface, color, (x, y, w, h))
        else:
            radius = 0 if corner == "sharp" else max(4, min(24, min(w, h) // 3))
            pygame.draw.rect(surface, color, (x, y, w, h), border_radius=radius)

    def draw_panel(self, surface, rect, ctx):
        x, y, w, h = (int(round(v)) for v in rect)
        corner = self.panel_corner(ctx)
        ov = ctx.config.data.get("overrides", {})
        if ov.get("panel_alpha_on") and ov.get("panel_alpha", "") != "":
            alpha = int(ov["panel_alpha"])
        else:
            alpha = int(self.spec.get("panel_alpha", ctx.config.theme.panel_alpha))
        panel = pygame.Surface((w, h), pygame.SRCALPHA)
        self.draw_shape(panel, (*ctx.resolve_color(None, "panel"), alpha), 0, 0, w, h, corner)
        surface.blit(panel, (x, y))
        return corner

    def content_pad(self, rect, ctx):
        return content_pad_for(rect, ctx, self.spec, self.panel_corner(ctx))

    def content_pad_legacy(self, rect, ctx):
        x, y, w, h = rect
        base = max(10, min(24, min(w, h) // 4))
        corner = self.panel_corner(ctx)
        insets = {"hexagon": 0.18, "triangle": 0.22, "diamond": 0.25, "star": 0.28,
                  "circle": 0.10, "cube": 0.12, "squircle": 0.03, "sharp": 0.0}
        si = insets.get(corner, 0.03) * min(w, h)
        scale = float(self.spec.get("scale", 1.0))
        return int(base + si + (1.0 - scale) * min(w, h) * 0.5)

    def fit_font(self, ctx, text, max_w, max_h, bold=False, italic=False, scale=1.0):
        size = max(8, int(int(self.spec.get("font_size", 40)) * scale))
        fn = self.spec.get("font", "")
        f = ctx.get_font(size, bold, italic, font_name=fn)
        tw, th = f.size(text)
        if (tw > max_w or th > max_h) and tw > 0 and th > 0:
            k = min(max_w / tw, max_h / th, 1.0)
            size = max(8, int(size * k))
            f = ctx.get_font(size, bold, italic, font_name=fn)
        return f

    def themed_shape(self, surface, color, rect, ctx, radius_override=None, shape=None):
        corner = shape or resolve_shape(ctx, self.spec)
        x, y, w, h = (int(round(v)) for v in rect)
        w, h = max(1, w), max(1, h)
        if corner == "cube":
            draw_cube(surface, color, x, y, w, h)
            return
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
