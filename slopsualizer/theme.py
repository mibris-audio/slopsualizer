from dataclasses import dataclass


@dataclass
class Theme:
    name: str
    background: str = "#0b0b10"
    panel: str = "#14141c"
    panel_alpha: int = 200
    text: str = "#f2f2f5"
    accent: str = "#b388ff"
    accent2: str = "#8ab4ff"
    font: str = ""


THEMES = {
    "neon-dark": Theme(name="neon-dark", accent="#b388ff", accent2="#8ab4ff"),
    "paper-light": Theme(name="paper-light", background="#f4f1ea", panel="#ffffff",
                         panel_alpha=230, text="#1c1c22", accent="#d1495b", accent2="#2e5e8c"),
    "mono-sharp": Theme(name="mono-sharp", background="#000000", panel="#101010",
                        text="#e8e8e8", accent="#ffffff", accent2="#9a9a9a"),
    "soft-circle": Theme(name="soft-circle", background="#101018", panel="#1a1a26",
                         text="#eef0ff", accent="#ffb86b", accent2="#ff7edb"),
    "sunset": Theme(name="sunset", background="#1a0f14", panel="#2a1620",
                    text="#ffe9dd", accent="#ff8c42", accent2="#ff4d6d"),
    "ocean": Theme(name="ocean", background="#04121f", panel="#0a2233",
                   text="#e0f4ff", accent="#38e1ff", accent2="#4d7cff"),
    "amber-retro": Theme(name="amber-retro", background="#0d0a04", panel="#1c1508",
                         text="#ffe8b3", accent="#ffb000", accent2="#ff7b00"),
    "forest": Theme(name="forest", background="#07130b", panel="#0e2416",
                    text="#e6f5e9", accent="#6ee7a0", accent2="#2fbf71"),
    "rose": Theme(name="rose", background="#fdeef4", panel="#ffffff", panel_alpha=230,
                  text="#3d1226", accent="#e5488a", accent2="#7a5af8"),
}

SHAPE_THEMES = ["squircle", "circle", "sharp", "hexagon", "triangle"]


def get_theme(name: str) -> Theme:
    if name in THEMES:
        return THEMES[name]
    return Theme(name=name)
