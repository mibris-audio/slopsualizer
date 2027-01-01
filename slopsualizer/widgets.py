import pygame


def transfer_state(old_list, new_list):
    old_by_key = {(type(o).__name__, getattr(o, "label", None)): o for o in old_list}
    for new in new_list:
        old = old_by_key.get((type(new).__name__, getattr(new, "label", None)))
        if old is not None:
            attrs = ("open", "dragging", "focused", "value", "index", "editing")
            if type(new).__name__ == "TextInput":
                attrs = attrs + ("text",)
            for attr in attrs:
                if hasattr(old, attr) and hasattr(new, attr):
                    setattr(new, attr, getattr(old, attr))


def hex_to_rgb(value):
    value = value.lstrip("#")
    if len(value) != 6:
        return None
    try:
        return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))
    except ValueError:
        return None


def rgb_to_hex(rgb):
    return "#{:02x}{:02x}{:02x}".format(*(max(0, min(255, int(c))) for c in rgb))


class Widget:
    def __init__(self, x, y, w, h):
        self.rect = pygame.Rect(x, y, w, h)
        self.hover = False
        self.anim = 0.0

    def update(self, dt, mouse_pos):
        target = 1.0 if self.rect.collidepoint(mouse_pos) else 0.0
        self.anim += (target - self.anim) * min(1.0, dt * 14)

    def handle(self, event):
        return False

    def draw(self, surf, font, colors):
        pass


class FoldHeader(Widget):
    def __init__(self, x, y, w, text, folded, on_toggle):
        super().__init__(x, y, w, 26)
        self.text = text
        self.label = text
        self.folded = folded
        self.on_toggle = on_toggle

    def handle(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.rect.collidepoint(event.pos):
            self.folded = not self.folded
            self.on_toggle(self.folded)
            return True
        return False

    def draw(self, surf, font, colors):
        f = pygame.font.Font(None, 18)
        arrow = "v" if not self.folded else ">"
        a = f.render(arrow, True, colors["accent"])
        surf.blit(a, (self.rect.x + 2, self.rect.y + 4))
        t = f.render(self.text.upper(), True, colors["accent"])
        surf.blit(t, (self.rect.x + 18, self.rect.y + 4))
        pygame.draw.line(surf, (*colors["accent"], 90),
                         (self.rect.x, self.rect.bottom - 1), (self.rect.right, self.rect.bottom - 1), 1)


class Label(Widget):
    def __init__(self, x, y, w, text, size=18, color_key="text"):
        super().__init__(x, y, w, 24)
        self.text = text
        self.size = size
        self.color_key = color_key

    def draw(self, surf, font, colors):
        f = pygame.font.Font(None, self.size)
        surf.blit(f.render(self.text, True, colors[self.color_key]), (self.rect.x, self.rect.y))


class Button(Widget):
    def __init__(self, x, y, w, h, label, on_click, accent=False):
        super().__init__(x, y, w, h)
        self.label = label
        self.on_click = on_click
        self.accent = accent

    def handle(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.rect.collidepoint(event.pos):
            self.on_click()
            return True
        return False

    def draw(self, surf, font, colors):
        grow = int(self.anim * 3)
        r = self.rect.inflate(grow, grow)
        base = colors["accent"] if self.accent else colors["panel2"]
        pygame.draw.rect(surf, base, r, border_radius=10)
        if self.anim > 0.3:
            pygame.draw.rect(surf, colors["text"], r, width=1, border_radius=10)
        f = pygame.font.Font(None, 20)
        text = f.render(self.label, True, colors["bg"] if self.accent else colors["text"])
        surf.blit(text, (r.centerx - text.get_width() // 2, r.centery - text.get_height() // 2))


class Toggle(Widget):
    def __init__(self, x, y, w, label, value, on_change):
        super().__init__(x, y, w, 30)
        self.label = label
        self.value = value
        self.on_change = on_change

    def handle(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.rect.collidepoint(event.pos):
            self.value = not self.value
            self.on_change(self.value)
            return True
        return False

    def draw(self, surf, font, colors):
        f = pygame.font.Font(None, 19)
        surf.blit(f.render(self.label, True, colors["text"]), (self.rect.x, self.rect.y + 6))
        sw = pygame.Rect(self.rect.right - 44, self.rect.y + 4, 44, 22)
        knob_t = self.anim if not self.value else 1.0
        pygame.draw.rect(surf, colors["accent"] if self.value else colors["panel2"], sw, border_radius=11)
        kx = sw.x + 3 + int((sw.width - 24) * (1.0 if self.value else 0.0))
        pygame.draw.circle(surf, colors["bg"], (kx + 9, sw.centery), 8)


class Slider(Widget):
    def __init__(self, x, y, w, label, minimum, maximum, value, on_change, fmt="{}", step=None):
        super().__init__(x, y, w, 44)
        self.label = label
        self.minimum = minimum
        self.maximum = maximum
        self.value = value
        self.on_change = on_change
        self.fmt = fmt
        self.step = step
        self.dragging = False
        self.editing = False
        self.text = ""

    def _snap(self, v):
        if isinstance(self.minimum, int) and isinstance(self.maximum, int) and self.step is None:
            return int(round(v))
        if self.step is not None:
            v = round(v / self.step) * self.step
            v = round(v, 10)
        return v

    def _set_from_x(self, mx):
        t = max(0.0, min(1.0, (mx - self.rect.x) / self.rect.width))
        self.value = self._snap(self.minimum + t * (self.maximum - self.minimum))
        self.value = max(self.minimum, min(self.maximum, self.value))
        self.on_change(self.value)

    def _commit_text(self):
        try:
            v = float(self.text)
        except ValueError:
            self.editing = False
            return
        self.value = self._snap(max(self.minimum, min(self.maximum, v)))
        if isinstance(self.minimum, int) and isinstance(self.maximum, int) and self.step is None:
            self.value = int(self.value)
        self.on_change(self.value)
        self.editing = False

    def handle(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.rect.collidepoint(event.pos):
            if event.pos[0] >= self.rect.right - 56:
                self.editing = True
                self.text = self.fmt.format(self.value).replace("{", "").replace("}", "")
                self.text = str(self.value)
            else:
                self.editing = False
                self.dragging = True
                self._set_from_x(event.pos[0])
            return True
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.dragging = False
        if event.type == pygame.MOUSEMOTION and self.dragging and not self.editing:
            self._set_from_x(event.pos[0])
            return True
        if self.editing and event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN, pygame.K_ESCAPE):
                if event.key == pygame.K_RETURN:
                    self._commit_text()
                else:
                    self.editing = False
            elif event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            elif event.unicode and (event.unicode.isdigit() or event.unicode in ".-"):
                if len(self.text) < 10:
                    self.text += event.unicode
            return True
        return False

    def draw(self, surf, font, colors):
        f = pygame.font.Font(None, 18)
        label = f"{self.label}: "
        if self.editing:
            val = self.text + "|"
        else:
            val = self.fmt.format(self.value)
        surf.blit(f.render(label, True, colors["text"]), (self.rect.x, self.rect.y))
        vw = f.render(val, True, colors["accent"] if self.editing else colors["text"])
        surf.blit(vw, (self.rect.right - vw.get_width(), self.rect.y))
        track = pygame.Rect(self.rect.x, self.rect.y + 24, self.rect.width, 8)
        pygame.draw.rect(surf, colors["panel2"], track, border_radius=4)
        t = (self.value - self.minimum) / max(1e-9, self.maximum - self.minimum)
        fill = pygame.Rect(self.rect.x, self.rect.y + 24, int(self.rect.width * t), 8)
        pygame.draw.rect(surf, colors["accent"], fill, border_radius=4)
        pygame.draw.circle(surf, colors["text"], (fill.right, track.centery), 7)


class Dropdown(Widget):
    def __init__(self, x, y, w, label, options, index, on_change):
        super().__init__(x, y, w, 34)
        self.label = label
        self.options = options
        self.index = index
        self.on_change = on_change
        self.open = False

    @property
    def current(self):
        return self.options[self.index] if self.options else ""

    def handle(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.open:
                item_h = 26
                for i in range(len(self.options)):
                    ir = pygame.Rect(self.rect.x, self.rect.bottom + i * item_h, self.rect.width, item_h)
                    if ir.collidepoint(event.pos):
                        self.index = i
                        self.open = False
                        self.on_change(self.options[i])
                        return True
                self.open = False
                return self.rect.collidepoint(event.pos)
            if self.rect.collidepoint(event.pos):
                self.open = True
                return True
        return False

    def draw(self, surf, font, colors):
        f = pygame.font.Font(None, 17)
        surf.blit(f.render(self.label, True, colors["muted"]), (self.rect.x, self.rect.y - 16))
        pygame.draw.rect(surf, colors["panel2"], self.rect, border_radius=8)
        val = f.render(str(self.current), True, colors["text"])
        surf.blit(val, (self.rect.x + 10, self.rect.centery - val.get_height() // 2))
        pygame.draw.polygon(surf, colors["text"], [
            (self.rect.right - 18, self.rect.centery - 3),
            (self.rect.right - 8, self.rect.centery - 3),
            (self.rect.right - 13, self.rect.centery + 4),
        ])
        if self.open:
            item_h = 26
            for i, opt in enumerate(self.options):
                ir = pygame.Rect(self.rect.x, self.rect.bottom + i * item_h, self.rect.width, item_h)
                pygame.draw.rect(surf, colors["panel2"], ir, border_radius=6)
                if ir.collidepoint(pygame.mouse.get_pos()):
                    pygame.draw.rect(surf, colors["accent"], ir, width=1, border_radius=6)
                surf.blit(f.render(str(opt), True, colors["text"]), (ir.x + 10, ir.centery - 8))


class ColorInput(Widget):
    def __init__(self, x, y, w, label, value, on_change):
        super().__init__(x, y, w, 34)
        self.label = label
        self.value = value
        self.on_change = on_change
        self.focused = False

    def handle(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.focused = self.rect.collidepoint(event.pos)
            return self.focused
        if self.focused and event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN or event.key == pygame.K_ESCAPE:
                self.focused = False
            elif event.key == pygame.K_BACKSPACE:
                self.value = self.value[:-1]
            elif len(self.value) < 7 and event.unicode and (event.unicode.isalnum() or event.unicode == "#"):
                self.value += event.unicode
            rgb = hex_to_rgb(self.value)
            if rgb is not None:
                self.on_change(self.value if self.value.startswith("#") else "#" + self.value)
            return True
        return False

    def draw(self, surf, font, colors):
        f = pygame.font.Font(None, 17)
        surf.blit(f.render(self.label, True, colors["muted"]), (self.rect.x, self.rect.y - 16))
        pygame.draw.rect(surf, colors["panel2"], self.rect, border_radius=8)
        if self.focused:
            pygame.draw.rect(surf, colors["accent"], self.rect, width=1, border_radius=8)
        rgb = hex_to_rgb(self.value) or (200, 200, 200)
        swatch = pygame.Rect(self.rect.x + 6, self.rect.y + 6, 22, 22)
        pygame.draw.rect(surf, rgb, swatch, border_radius=5)
        val = f.render(self.value, True, colors["text"])
        surf.blit(val, (swatch.right + 8, self.rect.centery - val.get_height() // 2))


class TextInput(Widget):
    def __init__(self, x, y, w, label, value, on_change):
        super().__init__(x, y, w, 34)
        self.label = label
        self.value = value
        self.on_change = on_change
        self.focused = False

    def handle(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.focused = self.rect.collidepoint(event.pos)
            return self.focused
        if self.focused and event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN, pygame.K_ESCAPE):
                self.focused = False
                self.on_change(self.value)
            elif event.key == pygame.K_BACKSPACE:
                self.value = self.value[:-1]
                self.on_change(self.value)
            elif event.unicode and event.unicode.isprintable():
                self.value += event.unicode
                self.on_change(self.value)
            return True
        return False

    def draw(self, surf, font, colors):
        f = pygame.font.Font(None, 17)
        surf.blit(f.render(self.label, True, colors["muted"]), (self.rect.x, self.rect.y - 16))
        pygame.draw.rect(surf, colors["panel2"], self.rect, border_radius=8)
        if self.focused:
            pygame.draw.rect(surf, colors["accent"], self.rect, width=1, border_radius=8)
        val = f.render(self.value, True, colors["text"])
        surf.blit(val, (self.rect.x + 10, self.rect.centery - val.get_height() // 2))
        if self.focused and (pygame.time.get_ticks() // 530) % 2 == 0:
            cx = self.rect.x + 12 + val.get_width()
            pygame.draw.line(surf, colors["text"], (cx, self.rect.centery - 9),
                             (cx, self.rect.centery + 9), 2)
