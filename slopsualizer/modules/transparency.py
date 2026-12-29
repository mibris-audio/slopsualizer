import pygame

from .base import Module


class TransparencyModule(Module):
    """Punches a see-through hole into the program window at its panel rect."""

    def draw(self, surface, rect, ctx):
        x, y, w, h = (int(round(v)) for v in rect)
        accent = ctx.resolve_color(None, "accent", "accent")
        text = ctx.resolve_color(None, "text", "text")
        # faint outline + label so the hole is visible even when per-pixel
        # window transparency is unsupported by the platform
        pygame.draw.rect(surface, (*accent, 90), (x, y, w, h), width=2, border_radius=10)
        f = self.fit_font(ctx, "see-through", w - 24, h - 16)
        t = f.render("see-through", True, (*text, 110))
        surface.blit(t, (x + w / 2 - t.get_width() / 2, y + h / 2 - t.get_height() / 2))
