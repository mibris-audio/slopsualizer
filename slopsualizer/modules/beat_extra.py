import math

import pygame

from .base import Module


class BeatFlashModule(Module):
    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        x, y, w, h = rect
        phase = ctx.runtime.beat_phase() * float(self.spec.get("per_beat", 1))
        alpha = int(70 * math.exp(-phase * float(self.spec.get("decay", 5.0))))
        if alpha > 2:
            color = ctx.resolve_color(self.spec, "color", "accent")
            overlay = pygame.Surface((w, h), pygame.SRCALPHA)
            overlay.fill((*color, alpha))
            surface.blit(overlay, (x, y))


class MetronomeModule(Module):
    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        x, y, w, h = rect
        phase = ctx.runtime.beat_phase() * float(self.spec.get("per_beat", 1))
        swing = math.sin(phase * 2 * math.pi) * float(self.spec.get("swing", 0.6))
        cx, cy = x + w / 2, y + h - max(14, min(24, min(w, h) // 4))
        length = h * 0.7
        tip = (cx + swing * length * 0.8, cy - length)
        color = ctx.resolve_color(self.spec, "color", "accent")
        pygame.draw.line(surface, color, (cx, cy), tip, max(2, int(self.spec.get("line_width", 3))))
        d = max(6.0, min(w, h) * 0.04)
        pygame.draw.circle(surface, color, (int(cx), int(cy)), int(d))


class BeatDotsModule(Module):
    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        x, y, w, h = rect
        beats = int(self.spec.get("beats", 4))
        beat = ctx.runtime.beat_count() % beats
        phase = ctx.runtime.beat_phase() * float(self.spec.get("per_beat", 1))
        color = ctx.resolve_color(self.spec, "color", "accent")
        color_dim = ctx.resolve_color(self.spec, "color2", "text")
        pad = self.content_pad(rect, ctx)
        d = min((w - 2 * pad) / beats * 0.6, h - 2 * pad)
        for i in range(beats):
            cx = x + pad + (i + 0.5) * (w - 2 * pad) / beats
            cy = y + h / 2
            c = color if i == beat else tuple(int(c * 0.35) for c in color_dim)
            if i == beat:
                dd = d * (1.0 + 0.25 * math.exp(-phase * 5.0))
            else:
                dd = d
            self.themed_shape(surface, c, (cx - dd / 2, cy - dd / 2, dd, dd), ctx,
                              shape=self.spec.get("shape", "theme"))


class BarProgressModule(Module):
    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        x, y, w, h = rect
        beats = int(self.spec.get("beats", 4))
        bar_phase = (ctx.runtime.beat_count() % beats + ctx.runtime.beat_phase() * float(self.spec.get("per_beat", 1))) / beats
        color = ctx.resolve_color(self.spec, "color", "accent")
        pad = self.content_pad(rect, ctx)
        bw = (w - 2 * pad) * bar_phase
        pygame.draw.rect(surface, color, (x + pad, y + h / 2 - 4, max(1.0, bw), 8), border_radius=4)


class DoubleRingModule(Module):
    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        x, y, w, h = rect
        phase = ctx.runtime.beat_phase() * float(self.spec.get("per_beat", 1))
        color = ctx.resolve_color(self.spec, "color", "accent")
        cx, cy = x + w / 2, y + h / 2
        max_r = min(w, h) * float(self.spec.get("spread", 0.45))
        width = max(1, int(self.spec.get("line_width", 3)))
        for off in (0.0, 0.5):
            p = (phase + off) % 1.0
            r = max(2.0, max_r * p)
            a = int(255 * (1.0 - p))
            pygame.draw.ellipse(surface, (*color[:3], a) if len(color) == 3 else color,
                                (cx - r, cy - r, 2 * r, 2 * r), width)


class SpinCrossModule(Module):
    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        x, y, w, h = rect
        phase = ctx.runtime.beat_phase() * float(self.spec.get("per_beat", 1))
        turns = float(self.spec.get("turns_per_beat", 0.25))
        angle = phase * 360.0 * turns
        d = min(w, h) * float(self.spec.get("size", 0.6))
        color = ctx.resolve_color(self.spec, "color", "accent2")
        layer = pygame.Surface((int(d), int(d)), pygame.SRCALPHA)
        t = max(2, int(self.spec.get("line_width", 6)))
        pygame.draw.line(layer, color, (d / 2, 0), (d / 2, d), t)
        pygame.draw.line(layer, color, (0, d / 2), (d, d / 2), t)
        rotated = pygame.transform.rotate(layer, angle)
        surface.blit(rotated, (x + w / 2 - rotated.get_width() / 2, y + h / 2 - rotated.get_height() / 2))


class BounceModule(Module):
    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        x, y, w, h = rect
        phase = ctx.runtime.beat_phase() * float(self.spec.get("per_beat", 1))
        height = (1.0 - math.cos(phase * 2 * math.pi)) / 2
        lift = height * float(self.spec.get("lift", 0.5))
        d = min(w, h) * float(self.spec.get("size", 0.4))
        color = ctx.resolve_color(self.spec, "color", "accent")
        cx = x + w / 2
        cy = y + h - max(14, min(24, min(w, h) // 4)) - d / 2 - lift * (h - 2 * max(14, min(24, min(w, h) // 4)) - d)
        self.themed_shape(surface, color, (cx - d / 2, cy - d / 2, d, d), ctx,
                          shape=self.spec.get("shape", "theme"))


class StrobeModule(Module):
    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        x, y, w, h = rect
        phase = ctx.runtime.beat_phase() * float(self.spec.get("per_beat", 1))
        if phase < float(self.spec.get("duty", 0.1)):
            color = ctx.resolve_color(self.spec, "color", "text")
            overlay = pygame.Surface((w, h), pygame.SRCALPHA)
            overlay.fill((*color, 60))
            surface.blit(overlay, (x, y))
