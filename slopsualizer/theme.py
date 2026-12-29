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
    shape: str = ""
    grid: tuple = (16, 9)


THEMES = {
    "neon-dark": Theme(name="neon-dark", accent="#b388ff", accent2="#8ab4ff"),
    "paper-light": Theme(name="paper-light", background="#f4f1ea", panel="#ffffff",
                         panel_alpha=230, text="#101014", accent="#b52a3c", accent2="#1f4a75"),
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
                  text="#2b0a1a", accent="#c22e6f", accent2="#5b3fd4"),
    "terminal-green": Theme(name="terminal-green", background="#030a05", panel="#07170c",
                            panel_alpha=210, text="#c8ffd8", accent="#4ade80", accent2="#bef264",
                            font="VT323-Regular.ttf", shape="sharp", grid=(32, 18)),
    "candy-pop": Theme(name="candy-pop", background="#1c0f33", panel="#2b1a4d",
                       panel_alpha=200, text="#fff2fb", accent="#ff8ad8", accent2="#8ad8ff",
                       font="Bangers-Regular.ttf", shape="circle", grid=(32, 18)),
    "blueprint": Theme(name="blueprint", background="#081426", panel="#0e2138",
                       panel_alpha=220, text="#e2f0ff", accent="#6fb7ff", accent2="#ffd166",
                       shape="hexagon", grid=(32, 18)),
    "ember": Theme(name="ember", background="#160a05", panel="#26110a", panel_alpha=205,
                   text="#ffe6d4", accent="#ff6b35", accent2="#ffb703", shape="squircle", grid=(32, 18)),
    "grape-soda": Theme(name="grape-soda", background="#150a20", panel="#221236",
                        panel_alpha=195, text="#f4ebff", accent="#c792ea", accent2="#82aaff",
                        shape="hexagon", grid=(32, 18)),
    "paper-mono": Theme(name="paper-mono", background="#f7f7f5", panel="#ffffff",
                        panel_alpha=235, text="#141414", accent="#c2255c", accent2="#3451b2",
                        font="DejaVuSansMono.ttf", shape="sharp"),
    "cyber-yellow": Theme(name="cyber-yellow", background="#0a0a02", panel="#151503",
                          panel_alpha=215, text="#fffbe0", accent="#ffee32", accent2="#ff2ea6",
                          font="PressStart2P-Regular.ttf", shape="sharp", grid=(32, 18)),
    "mint-paper": Theme(name="mint-paper", background="#eef7f2", panel="#ffffff",
                        panel_alpha=235, text="#0e2a1e", accent="#0e9f6e", accent2="#3b5bdb",
                        font="DejaVuSansMono.ttf", shape="circle", grid=(32, 18)),
    "nord": Theme(name="nord", background="#eceff4", panel="#dfe5ee", panel_alpha=225,
                  text="#2e3440", accent="#5e81ac", accent2="#b48ead",
                  font="DotGothic16-Regular.ttf", shape="squircle", grid=(16, 9)),
    "mono-invert": Theme(name="mono-invert", background="#ffffff", panel="#f2f2f2",
                         panel_alpha=240, text="#0a0a0a", accent="#0a0a0a", accent2="#6b6b6b",
                         font="MajorMonoDisplay-Regular.ttf", shape="diamond", grid=(48, 27)),
    "ultraviolet": Theme(name="ultraviolet", background="#0b0014", panel="#1a0330",
                         panel_alpha=200, text="#f0e6ff", accent="#a855f7", accent2="#22d3ee",
                         font="Silkscreen-Regular.ttf", shape="sharp", grid=(32, 18)),
}

SHAPE_THEMES = ["squircle", "circle", "sharp", "hexagon", "triangle", "diamond", "star"]


def get_theme(name: str) -> Theme:
    if name in THEMES:
        return THEMES[name]
    return Theme(name=name)
