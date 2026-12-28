from dataclasses import dataclass, field


@dataclass
class Theme:
    name: str
    background: str = "#0b0b10"
    panel: str = "#14141c"
    panel_alpha: int = 200
    text: str = "#f2f2f5"
    accent: str = "#7cf7c4"
    accent2: str = "#8ab4ff"
    corner: str = "squircle"
    corner_radius: int = 24
    font: str = ""

    def corner_radius_for(self, w: int, h: int) -> int:
        if self.corner == "sharp":
            return 0
        if self.corner == "circle":
            return min(w, h) // 2
        base = self.corner_radius
        if self.corner == "squircle":
            return max(4, min(base, min(w, h) // 3))
        return base


THEMES = {
    "neon-dark": Theme(
        name="neon-dark",
        background="#0b0b10",
        panel="#14141c",
        text="#f2f2f5",
        accent="#7cf7c4",
        accent2="#8ab4ff",
        corner="squircle",
    ),
    "paper-light": Theme(
        name="paper-light",
        background="#f4f1ea",
        panel="#ffffff",
        panel_alpha=230,
        text="#1c1c22",
        accent="#d1495b",
        accent2="#2e5e8c",
        corner="squircle",
    ),
    "mono-sharp": Theme(
        name="mono-sharp",
        background="#000000",
        panel="#101010",
        text="#e8e8e8",
        accent="#ffffff",
        accent2="#9a9a9a",
        corner="sharp",
    ),
    "soft-circle": Theme(
        name="soft-circle",
        background="#101018",
        panel="#1a1a26",
        text="#eef0ff",
        accent="#ffb86b",
        accent2="#ff7edb",
        corner="circle",
    ),
}


def get_theme(name: str) -> Theme:
    if name in THEMES:
        return THEMES[name]
    return Theme(name=name)
