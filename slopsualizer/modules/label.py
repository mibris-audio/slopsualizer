import math


from .base import Module


class LabelModule(Module):
    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        x, y, w, h = rect
        theme = ctx.config.theme
        effect = self.spec.get("effect", "none")
        phase = ctx.runtime.beat_phase()
        scale = 1.0
        color = ctx.resolve_color(self.spec, "color", "text")
        if effect == "pulse":
            scale = 1.0 + 0.18 * math.exp(-phase * 4.0)
        elif effect == "gradient":
            color2 = ctx.resolve_color(self.spec, "color2", "accent")
            t = 0.5 - 0.5 * math.cos(2 * math.pi * phase)
            color = tuple(int(color[k] + (color2[k] - color[k]) * t) for k in range(3))
        elif effect == "blink":
            if phase > 0.25:
                return
        font = ctx.get_font(max(8, int(self.spec.get("font_size", 40) * scale)),
                            bool(self.spec.get("bold", False)), bool(self.spec.get("italic", False)),
                            font_name=self.spec.get("font", ""))
        rendered = font.render(self.spec.get("text", "text"), True, color)
        align = self.spec.get("align", "center")
        tx = x + w / 2 - rendered.get_width() / 2
        if align == "left":
            tx = x + max(16, min(24, min(w, h) // 4))
        elif align == "right":
            tx = x + w - max(16, min(24, min(w, h) // 4)) - rendered.get_width()
        surface.blit(rendered, (tx, y + h / 2 - rendered.get_height() / 2))
