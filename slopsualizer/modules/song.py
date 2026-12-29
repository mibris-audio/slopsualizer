import time

import pygame

from .base import Module

FONT5x7 = {
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00010", "00100", "01000", "11111"],
    "3": ["11111", "00010", "00100", "00010", "00001", "10001", "01110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
    ":": ["00000", "00100", "00100", "00000", "00100", "00100", "00000"],
}


def fmt_ms(seconds):
    seconds = max(0, int(seconds))
    return f"{seconds // 60}:{seconds % 60:02d}"


class SongProgressModule(Module):
    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        x, y, w, h = rect
        color = ctx.resolve_color(self.spec, "color", "accent")
        pad = self.content_pad(rect, ctx)
        p = ctx.engine.progress()
        bw = max(1.0, (w - 2 * pad) * p)
        pygame_bar = (x + pad, y + h / 2 - 5, bw, 10)
        self.themed_shape(surface, color, pygame_bar, ctx, radius_override=5)


class SongTimerModule(Module):
    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        x, y, w, h = rect
        color = ctx.resolve_color(self.spec, "color", "text")
        label = f"{fmt_ms(ctx.engine.elapsed_time())}/{fmt_ms(ctx.engine.duration())}"
        font = self.fit_font(ctx, label, w - 24, h - 16,
                             bool(self.spec.get("bold", False)), bool(self.spec.get("italic", False)))
        rendered = font.render(label, True, color)
        align = self.spec.get("align", "center")
        if align == "left":
            tx = x + 16
        elif align == "right":
            tx = x + w - 16 - rendered.get_width()
        else:
            tx = x + w / 2 - rendered.get_width() / 2
        surface.blit(rendered, (tx, y + h / 2 - rendered.get_height() / 2))


class ClockTextModule(Module):
    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        x, y, w, h = rect
        color = ctx.resolve_color(self.spec, "color", "text")
        text = time.strftime("%H:%M:%S")
        font = self.fit_font(ctx, text, w - 24, h - 16,
                             bool(self.spec.get("bold", False)), bool(self.spec.get("italic", False)))
        rendered = font.render(text, True, color)
        align = self.spec.get("align", "center")
        if align == "left":
            tx = x + 16
        elif align == "right":
            tx = x + w - 16 - rendered.get_width()
        else:
            tx = x + w / 2 - rendered.get_width() / 2
        surface.blit(rendered, (tx, y + h / 2 - rendered.get_height() / 2))


class DotClock:
    @staticmethod
    def draw_dots(surface, rect, ctx, label, spec):
        x, y, w, h = rect
        color = ctx.resolve_color(spec, "color", "accent")
        color2 = ctx.resolve_color(spec, "color2", "accent2")
        chars = list(label)
        cw, chh = 6, 8
        total_w = len(chars) * cw - 1
        cols, rows = total_w, 7
        from .base import content_pad_for
        pad = content_pad_for(rect, ctx, spec)
        gw = (w - 2 * pad) / cols
        gh = (h - 2 * pad) / rows
        d = min(gw, gh) * float(spec.get("dot_size", 0.8))
        for ci, ch in enumerate(chars):
            glyph = FONT5x7.get(ch, FONT5x7[":"])
            for r in range(7):
                for c in range(5):
                    if glyph[r][c] == "1":
                        gx = ci * cw + c
                        t = r / 6.0
                        col = tuple(int(color[k] + (color2[k] - color[k]) * t) for k in range(3))
                        cx = x + pad + (gx + 0.5) * gw
                        cy = y + pad + (r + 0.5) * gh
                        pygame.draw.circle(surface, col, (int(cx), int(cy)), max(1, int(d / 2)))


class ClockDotsModule(Module):
    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        DotClock.draw_dots(surface, rect, ctx, time.strftime("%H:%M:%S"), self.spec)


class SongDotsModule(Module):
    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        DotClock.draw_dots(surface, rect, ctx, fmt_ms(ctx.engine.elapsed_time()), self.spec)
