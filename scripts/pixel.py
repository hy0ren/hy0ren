#!/usr/bin/env python3
"""8-bit drawing kit for the profile README.

`python3 scripts/pixel.py` redraws the static art in assets/.
generate_status.py imports it for the nightly stats card.

Everything is drawn as filled paths from the bitmaps below, so the pixel
font renders the same everywhere (GitHub can't load web fonts inside SVGs
and strips JavaScript). Motion is CSS inside each SVG: springs are sampled
into `linear()` easing curves from an Apple-style damping ratio + response.
"""
import math
import os
import random
from html import escape

# Palette: a Westwood dusk. Lit from the top left.
C = {
    "K": "#0B0717",  # ink / outline
    "N": "#1A0F33",  # plum night
    "n": "#2B1A4F",  # far ridge
    "m": "#3D2468",  # near ridge
    "W": "#FFF7FC",
    "w": "#C3B4EC",  # lavender
    "g": "#5F4C91",  # slate
    "B": "#3E7BFA",  # hoodie blue
    "b": "#2652B8",
    "L": "#6FF3F5",  # cyan
    "l": "#23A9B8",
    "P": "#FF5FA8",  # pink
    "p": "#B5307A",
    "G": "#FFE45E",  # lemon
    "Y": "#C9A41A",
    "V": "#57E3A0",  # mint
    "v": "#229065",
    "E": "#FF4D5E",
    "R": "#B4483F",  # Royce Hall brick
    "r": "#6D2530",
    "T": "#D2675A",
    "H": "#2B1A12",  # hair
    "S": "#D9A07A",  # skin
    "s": "#A9714F",
    "J": "#3B4C8F",  # jeans
    "j": "#26325F",
}

# 5x7 bitmap font.
_GLYPHS = """
A .###. #...# #...# ##### #...# #...# #...#
B ####. #...# #...# ####. #...# #...# ####.
C .###. #...# #.... #.... #.... #...# .###.
D ####. #...# #...# #...# #...# #...# ####.
E ##### #.... #.... ####. #.... #.... #####
F ##### #.... #.... ####. #.... #.... #....
G .###. #...# #.... #.### #...# #...# .####
H #...# #...# #...# ##### #...# #...# #...#
I .###. ..#.. ..#.. ..#.. ..#.. ..#.. .###.
J ..### ...#. ...#. ...#. #..#. #..#. .##..
K #...# #..#. #.#.. ##... #.#.. #..#. #...#
L #.... #.... #.... #.... #.... #.... #####
M #...# ##.## #.#.# #.#.# #...# #...# #...#
N #...# #...# ##..# #.#.# #..## #...# #...#
O .###. #...# #...# #...# #...# #...# .###.
P ####. #...# #...# ####. #.... #.... #....
Q .###. #...# #...# #...# #.#.# #..#. .##.#
R ####. #...# #...# ####. #.#.. #..#. #...#
S .#### #.... #.... .###. ....# ....# ####.
T ##### ..#.. ..#.. ..#.. ..#.. ..#.. ..#..
U #...# #...# #...# #...# #...# #...# .###.
V #...# #...# #...# #...# #...# .#.#. ..#..
W #...# #...# #...# #.#.# #.#.# #.#.# .#.#.
X #...# #...# .#.#. ..#.. .#.#. #...# #...#
Y #...# #...# .#.#. ..#.. ..#.. ..#.. ..#..
Z ##### ....# ...#. ..#.. .#... #.... #####
0 .###. #...# #..## #.#.# ##..# #...# .###.
1 ..#.. .##.. ..#.. ..#.. ..#.. ..#.. .###.
2 .###. #...# ....# ...#. ..#.. .#... #####
3 ####. ....# ....# .###. ....# ....# ####.
4 ...#. ..##. .#.#. #..#. ##### ...#. ...#.
5 ##### #.... ####. ....# ....# #...# .###.
6 .###. #.... #.... ####. #...# #...# .###.
7 ##### ....# ...#. ..#.. .#... .#... .#...
8 .###. #...# #...# .###. #...# #...# .###.
9 .###. #...# #...# .#### ....# ....# .###.
. ..... ..... ..... ..... ..... ..... ..#..
, ..... ..... ..... ..... ..... ..#.. .#...
! ..#.. ..#.. ..#.. ..#.. ..#.. ..... ..#..
? .###. #...# ....# ...#. ..#.. ..... ..#..
: ..... ..#.. ..... ..... ..... ..#.. .....
- ..... ..... ..... .###. ..... ..... .....
' ..#.. ..#.. ..... ..... ..... ..... .....
/ ....# ....# ...#. ..#.. .#... #.... #....
+ ..... ..#.. ..#.. ##### ..#.. ..#.. .....
$ ..#.. .#### #.#.. .###. ..#.# ####. ..#..
% ##..# ##..# ...#. ..#.. .#... #..## #..##
& .##.. #..#. #.#.. .#... #.#.# #..#. .##.#
( ...#. ..#.. .#... .#... .#... ..#.. ...#.
) .#... ..#.. ...#. ...#. ...#. ..#.. .#...
# .#.#. .#.#. ##### .#.#. ##### .#.#. .#.#.
@ .###. #...# #.### #.#.# #.### #.... .###.
= ..... ..... ##### ..... ##### ..... .....
★ ..#.. ..#.. ##### .###. .###. ##.## #...#
▼ ..... ##### ##### .###. .###. ..#.. .....
▶ #.... ##... ###.. ####. ###.. ##... #....
♥ ..... .#.#. ##### ##### .###. ..#.. .....
♪ ..##. ..#.# ..#.. ..#.. ###.. ###.. .....
● ..... .###. ##### ##### ##### .###. .....
"""
FONT = {line[0]: line[2:].split() for line in _GLYPHS.strip().splitlines()}
FONT[" "] = ["....."] * 7


# --- motion ------------------------------------------------------------------

def spring(damping=1.0, response=0.4, n=28):
    """Sample a damped spring (Apple's damping ratio + response) into CSS linear().

    damping 1.0 settles with no overshoot; < 1 bounces. Returns (seconds, easing).
    """
    w0 = 2 * math.pi / response

    def x(t):
        if damping >= 1:
            return 1 - math.exp(-w0 * t) * (1 + w0 * t)
        wd = w0 * math.sqrt(1 - damping ** 2)
        return 1 - math.exp(-damping * w0 * t) * (
            math.cos(wd * t) + damping * w0 / wd * math.sin(wd * t))

    settle = max(i * 0.002 for i in range(2000) if abs(1 - x(i * 0.002)) > 0.002)
    T = settle + 0.01
    pts = [0.0] + [x(T * i / n) for i in range(1, n)] + [1.0]
    return round(T, 3), "linear(" + ",".join(f"{v:.3f}".rstrip("0").rstrip(".") or "0" for v in pts) + ")"


SETTLE = spring(1.0, 0.45)      # default: critically damped, no overshoot
BOUNCE = spring(0.72, 0.5)      # only for things carrying momentum (falls, hops, pops)
SINE = "cubic-bezier(.45,0,.55,1)"  # idle loops
FX = ".fx{transform-box:fill-box;transform-origin:50% 100%}.fc{transform-box:fill-box;transform-origin:50% 50%}"

BASE_CSS = (
    FX +
    f"@keyframes pulse{{50%{{opacity:.3}}}}.pulse{{animation:pulse 1.6s {SINE} infinite}}"
    f"@keyframes rise{{from{{transform:translateY(14px);opacity:0}}to{{transform:none;opacity:1}}}}"
    f".rise{{animation:rise {SETTLE[0]}s {SETTLE[1]} both}}"
    f"@keyframes pop{{from{{transform:scale(0)}}to{{transform:none}}}}"
    f".pop{{animation:pop {BOUNCE[0]}s {BOUNCE[1]} both}}"
    "@keyframes tw{from{opacity:1}to{opacity:.15}}.tw{animation:tw 2s ease-in-out infinite alternate}"
    "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
)


def text_width(s, scale):
    return (len(s) * 6 - 1) * scale


class Svg:
    def __init__(self, w, h, label, css=""):
        self.w, self.h, self.label, self.css = w, h, label, css
        self.out, self.defs = [], []

    def rect(self, x, y, w, h, fill):
        self.out.append((fill, f"M{x} {y}h{w}v{h}h{-w}z"))

    def group(self, cls="", style="", clip=None):
        attrs = (f' class="{cls}"' if cls else "") + (f' style="{style}"' if style else "")
        attrs += f' clip-path="url(#{clip})"' if clip else ""
        self.out.append(f"<g{attrs}>")

    def end(self):
        self.out.append("</g>")

    def clip(self, cid, x, y, w, h):
        self.defs.append(f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath>')

    def sprite(self, rows, x, y, s, pal=C):
        """Draw a bitmap; '.' is transparent. Merges horizontal runs into one rect."""
        for r, row in enumerate(rows):
            i = 0
            while i < len(row):
                j = i
                while j < len(row) and row[j] == row[i]:
                    j += 1
                if row[i] != ".":
                    self.rect(x + i * s, y + r * s, (j - i) * s, s, pal[row[i]])
                i = j

    def text(self, s, x, y, scale, fill, shadow=None, align="left", each=None):
        """Pixel text. each(k) -> (class, style) wraps glyph k for per-letter motion."""
        s = s.upper()
        if align == "center":
            x -= text_width(s, scale) // 2
        elif align == "right":
            x -= text_width(s, scale)
        for k, ch in enumerate(s):
            gx = x + k * 6 * scale
            if each and ch != " ":
                self.group(*each(k))
            if shadow:  # light from the top left, so shadows fall down-right
                self.sprite(FONT.get(ch, FONT["?"]), gx + scale, y + scale, scale, {"#": shadow})
            self.sprite(FONT.get(ch, FONT["?"]), gx, y, scale, {"#": fill})
            if each and ch != " ":
                self.end()

    def render(self):
        label = escape(self.label)
        defs = f"<defs>{''.join(self.defs)}</defs>" if self.defs else ""
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
            f'viewBox="0 0 {self.w} {self.h}" shape-rendering="crispEdges" role="img" '
            f'aria-label="{label}"><title>{label}</title>{defs}'
            f"<style>{BASE_CSS}{self.css}</style>" + "".join(self._merged()) + "</svg>\n"
        )

    def _merged(self):
        """Fold consecutive same-colour rects into one <path>; keeps paint order."""
        fill, d = None, []
        for item in self.out + [None]:
            if isinstance(item, tuple) and item[0] == fill:
                d.append(item[1])
                continue
            if d:
                yield f'<path fill="{fill}" d="{"".join(d)}"/>'
            fill, d = item if isinstance(item, tuple) else (None, None)
            d = [d] if d else []
            if isinstance(item, str):
                yield item


def window(svg, x, y, w, h, fill=C["N"], edge=C["w"], rule=C["p"], p=4, shadow=True):
    """RPG dialog box: notched ink frame, light edge, coloured rule, flat fill."""
    if shadow:
        svg.rect(x + 2 * p, y + 2 * p, w, h, C["K"])
    svg.rect(x + p, y, w - 2 * p, h, C["K"])
    svg.rect(x, y + p, w, h - 2 * p, C["K"])
    svg.rect(x + 2 * p, y + p, w - 4 * p, h - 2 * p, edge)
    svg.rect(x + p, y + 2 * p, w - 2 * p, h - 4 * p, edge)
    svg.rect(x + 2 * p, y + 2 * p, w - 4 * p, h - 4 * p, rule)
    svg.rect(x + 3 * p, y + 3 * p, w - 6 * p, h - 6 * p, fill)


def blocks(svg, x, y, filled, total, w=18, h=12, gap=4, color="G", shade="Y", delay=0.0):
    """Segmented meter. Filled blocks spring in one after another."""
    for i in range(total):
        bx = x + i * (w + gap)
        svg.rect(bx, y, w, h, C["g"])
        if i < filled:
            svg.group("pop fc", f"animation-delay:{delay + i * 0.06:.2f}s")
            svg.rect(bx, y, w, h, C[color])
            svg.rect(bx, y + h - 4, w, 4, C[shade])
            svg.end()


def header(svg, title, sub):
    svg.text(title, 48, 40, 6, C["W"], shadow=C["K"],
             each=lambda k: ("rise", f"animation-delay:{k * 0.03:.2f}s"))
    svg.group("rise", "animation-delay:.35s")
    svg.text(sub, 48, 98, 2, C["w"])
    svg.end()


def ring(r, inner, ch, gaps=0, span=None):
    """Pixel ring on a 2r grid. gaps splits it into dashes; span=(a0,a1) keeps an arc (radians)."""
    rows = []
    for y in range(2 * r):
        row = ""
        for x in range(2 * r):
            dx, dy = x - r + 0.5, y - r + 0.5
            d, a = math.hypot(dx, dy), math.atan2(dy, dx)
            ok = inner <= d <= r
            if ok and gaps:
                ok = int((a + math.pi) / (2 * math.pi) * gaps * 2) % 2 == 0
            if ok and span:
                ok = span[0] <= a <= span[1]
            row += ch if ok else "."
        rows.append(row)
    return rows


# --- sprites -----------------------------------------------------------------

DANIEL = [  # 16x25: hoodie, drawstrings, sneakers
    "....KKKKKKKK....",
    "...KHHHHHHHHK...",
    "..KHHHHHHHHHHK..",
    "..KHHHHHHHHHHK..",
    "..KHHHHHHHHHHHK.",
    "..KHHSHHSSHHHK..",
    "..KHSSSSSSSSsK..",
    "..KSSKSSSSKSsK..",
    "..KSSKSSSSKSsK..",
    "..KSSSSSSSSSsK..",
    "..KSSSSKKSSssK..",
    "...KsSSSSSSsK...",
    "....KKsssssK....",
    "..KBBGBBBBGBbK..",
    ".KBBBGBBBBGBbbK.",
    "KBBKBBBBBBBBKbbK",
    "KBBKBBBBBBBBKbbK",
    "KBBKBBBBBBBbKbbK",
    "KSSKbbbbbbbbKssK",
    ".KKKJJJJJJJJKKK.",
    "...KJJJJJjjjK...",
    "...KJJJKKJjjK...",
    "...KJJJKKjjjK...",
    "..KWWWWKKWWwwK..",
    "..KKKKKKKKKKKK..",
]

ROCKET = [
    ".......KK.......",
    "......KWWK......",
    "......KWWK......",
    ".....KWWWwK.....",
    ".....KWLLwK.....",
    ".....KWLLwK.....",
    ".....KWWWwK.....",
    ".....KPPPpK.....",
    ".....KWWWwK.....",
    "....KKWWWwKK....",
    "...KPKWWWwKPK...",
    "...KPKWWWwKPK...",
    "...KPPKKKKPPK...",
    "...KKKGGGGKKK...",
]
FLAME = ["......GWWG......", ".......GG......."]

COIN = ["..KKKK..", ".KGGGGK.", "KGGWGGYK", "KGWGGGYK", "KGGGGGYK", "KGGGGYYK", ".KYYYYK.", "..KKKK.."]

CLOUD = [
    "......mmmm..............",
    "....mmwwwwmm...mmmm.....",
    "..mmwwwwwwwwmmmwwwwmm...",
    ".mwwwwwwwwwwwwwwwwwwwm..",
    "mmmmmmmmmmmmmmmmmmmmmmmm",
]

ROYCE = [  # Royce Hall's twin towers, windows lit
    "...G........G...",
    "..KYK......KYK..",
    ".KRRRK....KRRRK.",
    ".KRGRK....KRGRK.",
    ".KRGRK....KRGRK.",
    ".KRRRK....KRRRK.",
    ".KRRRKKKKKKRRRK.",
    ".KRGRKRRRRKRGRK.",
    ".KRGRKRGGRKRGRK.",
    ".KRRRKRRRRKRRRK.",
    ".KRRRKKrrKKRRRK.",
    ".KRGRKrrrrKRGRK.",
    ".KRGRKrrrrKRGRK.",
    ".KRRRKrrrrKRRRK.",
    "KKKKKKKKKKKKKKKK",
    "KwwwwwwwwwwwwwwK",
]

KEYBOARD = [
    "................",
    "................",
    ".......K........",
    "........K.......",
    "........K.......",
    "KKKKKKKKKKKKKKKK",
    "KPLGVPLGVPLGVPLK",
    "KgWWgWWgWWgWWggK",
    "KgwwgwwgwwgwwggK",
    "KggggggggggggggK",
    "KgggWWgWWgWWgGgK",
    "KgggwwgwwgwwgYgK",
    "KggggggggggggggK",
    "KgWWWWWWWWWWWggK",
    "KgwwwwwwwwwwwggK",
    "KKKKKKKKKKKKKKKK",
]

SERVER = [  # a cloud with a server rack in it
    "................",
    ".....KKKK.......",
    "....KWWWWK.KK...",
    "..KKWWWWWWKWWK..",
    ".KWWWWWWWWWWWWK.",
    "KWWWWWWWWWWWWwwK",
    "KWWWWWWWWWWWwwwK",
    ".KKKKKKKKKKKKKK.",
    ".......K........",
    "...KKKKKKKKKK...",
    "...KgVgwwwwgK...",
    "...KggggggggK...",
    "...KKKKKKKKKK...",
    "...KgLgwwwwgK...",
    "...KKKKKKKKKK...",
    "................",
]

NSEOUL = [  # N Seoul Tower on Namsan
    ".......E........",
    ".......K........",
    ".......K........",
    "......KwK.......",
    ".....KWWWK......",
    "....KWLLLWK.....",
    "....KKKKKKK.....",
    ".....KWWwK......",
    "......KWK.......",
    "......KWK.......",
    "......KWK.......",
    "......KWK.......",
    ".....KWWwK......",
    "...KKKKKKKKK....",
    "..KVVVVVVVVVVK..",
    ".KVVVVVVVVVVVVK.",
]

MIC = [
    "...KKKKKK...",
    "..KwWWWWwK..",
    "..KWgWgWwK..",
    "..KWWWWWwK..",
    "..KWgWgWwK..",
    "..KWWWWWwK..",
    "..KwWWWWwK..",
    ".K.KKKKKK.K.",
    ".K........K.",
    "..K......K..",
    "...KKKKKK...",
    ".....KK.....",
    ".....KK.....",
    "...KKKKKK...",
]

ROBOT = [  # top-down spinner bot, camera in the middle
    "..KKKKKKKKKK..",
    ".KggggggggggK.",
    "KKgwwwwwwwwgKK",
    "KKgwPPPPPPwgKK",
    "KKgwPLLLLPwgKK",
    "KKgwPPPPPPwgKK",
    "KKgwwwwwwwwgKK",
    ".KggggggggggK.",
    "..KKKKKKKKKK..",
]

TROPHY = [
    "KKKKKKKKKK",
    "KGGWGGGGYK",
    "KGWGGGGGYK",
    ".KGGGGGYK.",
    "..KGGGYK..",
    "...KGYK...",
    "....KK....",
    "...KYYK...",
    "..KKKKKK..",
]


def moon(r=6):
    rows = []
    for y in range(2 * r):
        row = ""
        for x in range(2 * r):
            dx, dy = x - r + 0.5, y - r + 0.5
            if dx * dx + dy * dy > r * r:
                row += "."
            elif (x, y) in {(4, 3), (5, 3), (7, 7), (3, 8), (4, 8)} or dx + dy > r * 0.9:
                row += "w"
            else:
                row += "W"
        rows.append(row)
    return rows


# --- hero --------------------------------------------------------------------

def hero():
    W, H, P, GROUND = 960, 440, 4, 376
    DX, DY = 640, GROUND - len(DANIEL) * 8  # Daniel's top-left
    drop_t, drop_e = spring(0.7, 0.55)
    css = (
        f"@keyframes drop{{from{{transform:translateY(-140px);opacity:0}}to{{transform:none;opacity:1}}}}"
        f".drop{{animation:drop {drop_t}s {drop_e} both}}"
        f"@keyframes breathe{{50%{{transform:translateY(-5px)}}}}.breathe{{animation:breathe 1.8s {SINE} infinite}}"
        # a hop every 6s: crouch, launch (ease-out), fall (ease-in), squash, spring back
        "@keyframes jump{0%,76%{transform:none}"
        "80%{transform:scale(1.07,.9);animation-timing-function:cubic-bezier(.2,.8,.3,1)}"
        "87%{transform:translateY(-64px) scale(.95,1.07);animation-timing-function:cubic-bezier(.7,0,.9,.4)}"
        f"94%{{transform:scale(1.1,.86);animation-timing-function:{BOUNCE[1]}}}100%{{transform:none}}}}"
        ".jump{animation:jump 6s linear infinite}"
        "@keyframes jshadow{0%,80%,94%,100%{transform:none}87%{transform:scaleX(.55);opacity:.5}}"
        ".jshadow{animation:jshadow 6s cubic-bezier(.45,0,.55,1) infinite}"
        "@keyframes coin{0%,84%{opacity:0;transform:none}"
        "85%{opacity:1;animation-timing-function:cubic-bezier(.2,.8,.3,1)}"
        "93%{opacity:1;transform:translateY(-72px)}98%,100%{opacity:0;transform:translateY(-80px)}}"
        ".coin{opacity:0;animation:coin 6s linear infinite}"
        f"@keyframes spin{{50%{{transform:scaleX(.15)}}}}.spinx{{animation:spin .5s {SINE} infinite}}"
        # speech bubble lines: enter from below, leave upward, one after another
        "@keyframes msg{0%{opacity:0;transform:translateY(8px)}4%,17%{opacity:1;transform:none}"
        "21%,100%{opacity:0;transform:translateY(-8px)}}"
        f".msg{{opacity:0;animation:msg 15s {SINE} infinite both}}.m0{{opacity:1}}"
        "@keyframes shoot{0%,72%{opacity:0;transform:none}73%{opacity:1;"
        "animation-timing-function:cubic-bezier(.2,.7,.4,1)}82%,100%{opacity:0;transform:translate(-300px,150px)}}"
        ".shoot{opacity:0;animation:shoot 9s linear infinite}"
        "@keyframes launch{0%,45%{transform:none;animation-timing-function:cubic-bezier(.55,0,.95,.45)}"
        "80%{transform:translateY(-440px)}80.1%,100%{transform:none}}.rocket{animation:launch 10s infinite}"
        "@keyframes puff{0%,45%{opacity:0;transform:scale(.3)}50%{opacity:.9}70%,100%{opacity:0;transform:scale(1.8)}}"
        ".puff{opacity:0;animation:puff 10s ease-out infinite}"
        "@keyframes flick{50%{opacity:.4}}.flick{animation:flick .18s steps(1) infinite}"
        "@keyframes drift{from{transform:none}to{transform:translateX(-1240px)}}"
        ".drift{animation:drift linear infinite}"
    )
    svg = Svg(W, H, "Pixel-art title screen: Daniel Mastick, software engineer, standing on Royce "
              "Hall brick under a dusk sky over the San Gabriel Mountains. UCLA CS class of 2027, "
              "previously NASA JPL and AWS.", css)
    svg.rect(0, 0, W, H, C["N"])

    # far: stars, a shooting star, the moon, drifting clouds, a JPL rocket
    rnd = random.Random(7)
    for i in range(80):
        x, y = rnd.randrange(0, W, P), rnd.randrange(0, 290, P)
        svg.group("tw", f"animation-duration:{1.6 + rnd.random() * 2.4:.2f}s;"
                        f"animation-delay:-{rnd.random() * 3:.2f}s")
        if rnd.random() < 0.15:
            svg.rect(x - P, y, 3 * P, P, C["L"])
            svg.rect(x, y - P, P, 3 * P, C["L"])
        else:
            svg.rect(x, y, P, P, rnd.choice([C["w"], C["g"], C["P"]]))
        svg.end()
    svg.group("shoot")
    for k in range(7):
        svg.rect(900 - k * 8, 40 + k * 4, 8, 4, [C["W"], C["W"], C["L"], C["L"], C["l"], C["g"], C["g"]][k])
    svg.end()
    svg.sprite(moon(), 480, 36, P)

    for k, (y, dur) in enumerate([(70, 90), (150, 70), (40, 110), (210, 80)]):
        svg.group("drift", f"animation-duration:{dur}s;animation-delay:-{dur * (k * 0.27 + 0.1):.1f}s")
        svg.sprite(CLOUD, W + 40, y, P)
        svg.end()

    svg.group("rocket")
    svg.sprite(ROCKET, 856, 300, 3)
    svg.group("flick")
    svg.sprite(FLAME, 856, 300 + 14 * 3, 3)
    svg.end()
    svg.end()
    for k in range(4):  # launch smoke
        svg.group("puff fc", f"animation-delay:{k * 0.12:.2f}s")
        svg.sprite(ring(4, 0, "w"), 860 + (k - 1.5) * 18, 330 + (k % 2) * 6, 3)
        svg.end()

    for seed, color, lo, hi in [(3, C["n"], 70, 170), (11, C["m"], 20, 84)]:
        rr, h = random.Random(seed), (lo + hi) // 2
        for x in range(0, W, P):
            h = max(lo, min(hi, h + rr.choice((-P, 0, 0, P, -P * 2, P * 2))))
            svg.rect(x, GROUND - h, P, h, color)
    rnd = random.Random(5)  # Pasadena lights at the foot of the hills
    for i in range(30):
        svg.group("tw", f"animation-duration:{1.2 + rnd.random() * 2:.2f}s;"
                        f"animation-delay:-{rnd.random() * 2:.2f}s")
        svg.rect(rnd.randrange(0, W, P), rnd.randrange(GROUND - 16, GROUND - 4, P), P, P,
                 rnd.choice([C["G"], C["G"], C["P"], C["L"]]))
        svg.end()

    # middle: Royce Hall brick, and Daniel standing on it
    svg.rect(0, GROUND, W, H - GROUND, C["r"])
    for row in range(4):
        y = GROUND + row * 16
        for bx in range(-16 if row % 2 else 0, W, 32):
            svg.rect(bx, y + 4, 28, 12, C["R"])
            svg.rect(bx, y + 4, 28, 4, C["T"])
    svg.rect(0, GROUND, W, 4, C["T"])

    svg.group("jshadow fc")
    svg.rect(DX + 16, GROUND + 4, 112, 8, C["K"])
    svg.end()
    svg.group("coin")
    svg.group("spinx fc")
    svg.sprite(COIN, DX + 48, DY - 8, 4)
    svg.end()
    svg.end()
    svg.group("jump fx")
    svg.group("breathe")
    svg.sprite(DANIEL, DX, DY, 8)
    svg.end()
    svg.end()

    # speech bubble with rotating lines
    bx, by, bw, bh = DX - 56, DY - 92, 240, 56
    window(svg, bx, by, bw, bh, fill=C["W"], edge=C["W"], rule=C["W"], shadow=False)
    svg.sprite(["KWWWWK", ".KWWK.", "..KK.."], DX + 56, by + bh - 4, 4)
    for k, line in enumerate(["BUILDING HELIOS", "WON GEMINI HACK", "SHIPPED AT AWS",
                              "EX NASA JPL", "NOW IN SEOUL"]):
        svg.group(f"msg m{k}", f"animation-delay:{k * 3}s")
        svg.text(line, bx + bw // 2, by + 21, 2, C["K"], align="center")
        svg.end()

    # close: the title, dropped in letter by letter
    svg.group("rise")
    svg.text("PLAYER 1", 48, 48, 3, C["L"], shadow=C["K"])
    svg.end()
    for word, y, base in [("DANIEL", 88, 0.15), ("MASTICK", 160, 0.45)]:
        svg.text(word, 48, y, 8, C["W"], shadow=C["K"],
                 each=lambda k, b=base: ("drop", f"animation-delay:{b + k * 0.06:.2f}s"))
    svg.group("rise", "animation-delay:1s")
    svg.text("SOFTWARE ENGINEER", 48, 244, 3, C["P"], shadow=C["K"])
    svg.end()
    svg.group("rise", "animation-delay:1.15s")
    svg.text("UCLA CS 2027. EX NASA JPL + AWS.", 48, 278, 2, C["w"], shadow=C["K"])
    svg.end()
    svg.group("rise", "animation-delay:1.4s")
    svg.group("pulse")
    svg.text("▶ PRESS START", 48, 318, 3, C["G"], shadow=C["K"])
    svg.end()
    svg.end()
    return svg.render()


# --- world map ---------------------------------------------------------------

LEVELS = [
    # name, icon, lines, highlight, when, state
    ("UCLA", ROYCE, ["B.S. COMP SCI", "HEAD TA, 300+"], "SHARPE FELLOW", "GRAD 2027", "home"),
    ("NASA JPL", ROCKET + ["." * 16] * 2, ["SWE INTERN", "SSO PLATFORM"], "$200K/YR SAVED", "2025", "clear"),
    ("CORSAIR", KEYBOARD, ["SOFTWARE DEV", "MARKET INTEL"], "250+ HRS/YR", "2026", "clear"),
    ("AWS", SERVER, ["SDE INTERN", "STAGING BAR"], "300+ AUTHORS", "SUMMER 2026", "clear"),
    ("YONSEI", NSEOUL, ["CV RESEARCH", "SMART GLASSES"], "607 TESTS", "SEOUL, NOW", "now"),
]


def world_map():
    W, H, PERIOD, HOLD, WALK = 960, 412, 16.0, 1.6, 1.4
    xs = [96 + 192 * i for i in range(len(LEVELS))]
    pct = lambda t: f"{t / PERIOD * 100:.2f}%"

    # mini Daniel's route: hold at each stage, walk to the next, exit right, re-enter left
    frames, t = [], 0.0
    for i, cx in enumerate(xs):
        frames += [(t, cx, 1), (t + HOLD, cx, 1)]
        t += HOLD + WALK
    frames += [(t - WALK + 1.2, 1010, 0), (t - WALK + 1.21, -60, 0), (PERIOD, xs[0], 1)]
    walk = "".join(f"{pct(tt)}{{transform:translateX({x - 16}px);opacity:{o}}}" for tt, x, o in frames)
    css = (f"@keyframes walk{{{walk}}}.walker{{animation:walk {PERIOD}s {SINE} infinite}}"
           f"@keyframes bob{{to{{transform:translateY(-4px)}}}}.bob{{animation:bob .3s {SINE} infinite alternate}}"
           f"@keyframes float{{50%{{transform:translateY(-4px)}}}}")
    for i in range(len(LEVELS)):
        a = i * (HOLD + WALK)
        css += (f"@keyframes hop{i}{{0%,{pct(a)}{{transform:none;animation-timing-function:cubic-bezier(.2,.8,.3,1)}}"
                f"{pct(a + 0.22)}{{transform:translateY(-18px);animation-timing-function:{BOUNCE[1]}}}"
                f"{pct(a + 1.0)},100%{{transform:none}}}}.hop{i}{{animation:hop{i} {PERIOD}s linear infinite}}"
                f"@keyframes glow{i}{{0%,{pct(max(0, a - 0.01))}{{opacity:0}}{pct(a + 0.1)},{pct(a + HOLD)}{{opacity:1}}"
                f"{pct(a + HOLD + 0.3)},100%{{opacity:0}}}}.glow{i}{{opacity:0;animation:glow{i} {PERIOD}s {SINE} infinite}}")

    svg = Svg(W, H, "World map of where Daniel has studied and worked. 1-1 UCLA: B.S. computer "
              "science, head TA for CS 31/32 (300+ students), Sharpe Fellow, graduating 2027. 1-2 NASA "
              "JPL: software engineering intern in 2025, built an SSO intake platform saving an "
              "estimated $200K a year. 1-3 Corsair: software developer in 2026, market-intelligence "
              "dashboard saving 250+ hours a year. 1-4 AWS: SDE intern in summer 2026, shipped the "
              "Enhanced Staging Bar to 300+ AWS.com authors. 1-5 Yonsei University, Seoul: "
              "computer-vision research on smart-glasses privacy, ongoing.", css)
    svg.rect(0, 0, W, H, C["N"])
    rnd = random.Random(2)
    for i in range(40):
        svg.group("tw", f"animation-duration:{2 + rnd.random() * 2:.2f}s;animation-delay:-{rnd.random() * 3:.2f}s")
        svg.rect(rnd.randrange(0, W, 4), rnd.randrange(0, H, 4), 4, 4, rnd.choice([C["g"], C["n"], C["w"]]))
        svg.end()
    header(svg, "WORLD MAP", "WHERE I'VE STUDIED AND SHIPPED")

    for x in range(xs[0], xs[-1], 16):  # the trail
        svg.rect(x, 252, 8, 8, C["p"])

    for i, (name, icon, lines, hi, when, state) in enumerate(LEVELS):
        cx = xs[i]
        tag = f"1-{i + 1}" + {"clear": " ★", "now": " ▼"}.get(state, "")
        svg.group("pulse" if state == "now" else "")
        svg.text(tag, cx, 128, 2, C["G"], align="center")
        svg.end()
        svg.group(f"hop{i}")
        svg.group("", f"animation:float 2.4s {SINE} infinite;animation-delay:-{i * 0.5}s")
        svg.sprite(icon, cx - 32, 152, 4)
        svg.end()
        svg.end()
        svg.rect(cx - 48, 216, 96, 20, C["r"])
        svg.rect(cx - 44, 220, 40, 12, C["R"])
        svg.rect(cx + 4, 220, 40, 12, C["R"])
        svg.rect(cx - 48, 216, 96, 4, C["T"])
        svg.group(f"glow{i}")
        svg.rect(cx - 48, 216, 96, 4, C["L"])
        svg.rect(cx - 52, 236, 104, 4, C["l"])
        svg.end()
        svg.text(name, cx, 284, 3, C["W"], shadow=C["K"], align="center")
        for k, line in enumerate(lines):
            svg.text(line, cx, 318 + k * 20, 2, C["w"], align="center")
        svg.text(hi, cx, 358, 2, C["G"], align="center")
        svg.text(when, cx, 384, 2, C["g"], align="center")

    svg.group("walker")
    svg.group("bob")
    svg.sprite(DANIEL, 0, 262 - len(DANIEL) * 2, 2)
    svg.end()
    svg.end()
    return svg.render()


# --- project cartridges ------------------------------------------------------

def scene_helios(svg, x, y, w, h):
    svg.css += (".spin{animation:sp 16s linear infinite}.spinr{animation:sp 10s linear infinite reverse}"
                "@keyframes sp{to{transform:rotate(360deg)}}"
                f"@keyframes core{{50%{{transform:scale(1.15)}}}}.core{{animation:core 1.8s {SINE} infinite}}"
                "@keyframes on{0%,100%{opacity:.25}10%,40%{opacity:1}}.on{animation:on 3s ease-in-out infinite}")
    svg.rect(x, y, w, h, C["K"])
    for gx in range(x + 8, x + w, 16):
        for gy in range(y + 8, y + h, 16):
            svg.rect(gx, gy, 2, 2, C["n"])
    cx, cy = x + w // 2, y + h // 2
    for r, inner, ch, gaps, s, cls in [(18, 16, "l", 14, 4, "spin"), (12, 10, "L", 6, 4, "spinr")]:
        svg.group(f"{cls} fc")
        svg.sprite(ring(r, inner, ch, gaps), cx - r * s, cy - r * s, s)
        svg.end()
    svg.group("core fc")
    svg.sprite(ring(6, 0, "L"), cx - 24, cy - 24, 4)
    svg.sprite(ring(4, 0, "W"), cx - 16, cy - 16, 4)
    svg.end()
    for k, agent in enumerate(["CLAUDE", "CODEX", "QWEN"]):
        svg.group("on", f"animation-delay:{k * 0.9:.1f}s")
        svg.text("●", x + 16, y + 28 + k * 30, 2, C["V"])
        svg.end()
        svg.text(agent, x + 34, y + 28 + k * 30, 2, C["w"])
    svg.text("M5 ULTRA", x + w - 16, y + 28, 2, C["w"], align="right")
    svg.text("111 GB", x + w - 16, y + 58, 2, C["L"], align="right")
    svg.text("OFFLINE", x + w - 16, y + 88, 2, C["w"], align="right")


def scene_riff(svg, x, y, w, h):
    svg.css += ("@keyframes eq{from{transform:scaleY(.18)}to{transform:none}}"
                f".eq{{animation:eq ease-in-out infinite alternate}}"
                "@keyframes note{0%{opacity:0;transform:none}20%{opacity:1}100%{opacity:0;transform:translateY(-44px)}}"
                ".note{opacity:0;animation:note 3s cubic-bezier(.2,.7,.4,1) infinite}")
    svg.rect(x, y, w, h, C["K"])
    rnd = random.Random(4)
    base = y + h - 16
    for i in range(15):
        bx = x + 24 + i * 24
        svg.group("eq fx", f"animation-duration:{0.45 + rnd.random() * 0.6:.2f}s;"
                           f"animation-delay:-{rnd.random():.2f}s")
        for sgm in range(11):
            svg.rect(bx, base - (sgm + 1) * 8, 16, 6, C["L"] if sgm < 5 else C["G"] if sgm < 8 else C["P"])
        svg.end()
    for k in range(3):
        svg.group("note", f"animation-delay:{k:.0f}s")
        svg.text("♪", x + 60 + k * 120, y + 44, 3, C["P"])
        svg.end()
    svg.sprite(TROPHY, x + w - 56, y + 12, 4)


def scene_aida(svg, x, y, w, h):
    beat = [0, 0, 0, 0, 0, 1, 2, 1, 0, 0, 0, -1, 6, 11, -4, 0, 0, 0, 1, 2, 2, 1, 0, 0, 0]
    svg.css += ("@keyframes ecg{to{transform:translateX(-400px)}}.ecg{animation:ecg 4s linear infinite}"
                "@keyframes beat{0%,40%,100%{transform:none}8%{transform:scale(1.22)}16%{transform:scale(.96)}"
                "24%{transform:scale(1.12)}}.beat{animation:beat 1.2s ease-out infinite}"
                "@keyframes book{0%,30%{opacity:0;transform:scale(.4)}"
                f"38%{{opacity:1;transform:none;animation-timing-function:{BOUNCE[1]}}}85%{{opacity:1}}100%{{opacity:0}}}}"
                ".book{opacity:0;animation:book 4s linear infinite}")
    svg.rect(x, y, w, h, C["K"])
    pw = 268
    for gx in range(x, x + pw, 20):
        svg.rect(gx, y, 1, h, C["n"])
    for gy in range(y, y + h, 20):
        svg.rect(x, gy, pw, 1, C["n"])
    svg.clip("ecgclip", x, y, pw, h)
    svg.group("", clip="ecgclip")
    svg.group("ecg")
    mid, prev = y + h // 2 + 10, 0
    for k in range(4 * 2 * 25):
        v = beat[k % 25]
        top, bot = mid - max(v, prev) * 4, mid - min(v, prev) * 4
        svg.rect(x + k * 4, top, 4, bot - top + 4, C["V"])
        prev = v
    svg.end()
    svg.end()
    svg.rect(x + pw, y, 4, h, C["g"])
    svg.group("beat fc")
    svg.text("♥", x + pw + 34, y + 18, 8, C["P"], shadow=C["p"])
    svg.end()
    svg.group("book fc")
    svg.rect(x + pw + 16, y + 100, 104, 32, C["V"])
    svg.text("BOOKED", x + pw + 68, y + 110, 2, C["K"], align="center")
    svg.end()


def scene_wisper(svg, x, y, w, h):
    phrase = "SHIP IT TODAY."
    svg.css += ("@keyframes wave{0%,100%{opacity:0}30%{opacity:1}}.wave{opacity:0;animation:wave 1.5s ease-in-out infinite}"
                "@keyframes typ{0%{opacity:0}6%,78%{opacity:1}84%,100%{opacity:0}}"
                ".typ{opacity:0;animation:typ 5s steps(1) infinite}")
    svg.rect(x, y, w, h, C["n"])
    mx, my = x + 28, y + 40
    svg.sprite([row.replace("K", "w") if i > 6 else row for i, row in enumerate(MIC)], mx, my, 5)
    hx, hy = mx + 30, my + 18  # centre of the mic head
    for k, r in enumerate([10, 15, 20]):
        svg.group("wave", f"animation-delay:{k * 0.25:.2f}s")
        svg.sprite(ring(r, r - 2, "L", span=(-0.8, 0.8)), hx - r * 4, hy - r * 4, 4)
        svg.end()
    tx = x + 176
    svg.text("HOLD KEY, TALK:", tx, y + 40, 2, C["w"])
    svg.text(phrase, tx, y + 72, 2, C["W"],
             each=lambda k: ("typ", f"animation-delay:{k * 0.12:.2f}s"))
    svg.group("pulse")
    svg.rect(tx, y + 92, 12, 4, C["L"])
    svg.end()
    svg.text("WHISPER, LOCAL", tx, y + 116, 2, C["G"])


def scene_aloud(svg, x, y, w, h):
    lines = ["THE CURRENT WORD", "LIGHTS UP AS IT", "IS SPOKEN ALOUD."]
    px, py = x + 24, y + 16
    words = []
    for li, line in enumerate(lines):
        col = 0
        for wd in line.split():
            words.append((px + 12 + col * 12 - 4, py + 18 + li * 34 - 4, len(wd) * 12 + 6))
            col += len(wd) + 1
    period, n = len(words) * 0.5, len(words)
    kf = ""
    for i, (wx, wy, ww) in enumerate(words):
        a, b = i / n * 100, (i + 0.7) / n * 100
        tf = f"transform:translate({wx}px,{wy}px) scaleX({ww / 10:.2f})"
        kf += f"{a:.2f}%,{b:.2f}%{{{tf};animation-timing-function:{SETTLE[1]}}}"
    kf += f"100%{{transform:translate({words[0][0]}px,{words[0][1]}px) scaleX({words[0][2] / 10:.2f})}}"
    svg.css += (f"@keyframes hl{{{kf}}}.hl{{transform-origin:0 0;animation:hl {period:.1f}s infinite}}"
                f"@keyframes sw{{0%,100%{{opacity:.2}}50%{{opacity:1}}}}")
    svg.rect(x, y, w, h, C["K"])
    svg.rect(px, py, w - 48, h - 32, C["W"])
    svg.rect(px, py + h - 36, w - 48, 4, C["w"])
    svg.group("hl")
    svg.rect(0, 0, 10, 22, C["G"])
    svg.end()
    for li, line in enumerate(lines):
        svg.text(line, px + 12, py + 18 + li * 34, 2, C["K"])
    svg.text("1.5X", x + w - 36, py + 86, 2, C["p"], align="right")


def scene_auton(svg, x, y, w, h):
    svg.css += (f"@keyframes patrol{{from{{transform:none}}to{{transform:translateX(150px)}}}}"
                f".patrol{{animation:patrol 2.6s {SINE} infinite alternate}}"
                "@keyframes blade{to{transform:rotate(360deg)}}.blade{animation:blade .3s linear infinite}"
                "@keyframes lock{0%,100%{transform:scale(1.25);opacity:.3}50%{transform:none;opacity:1}}"
                f".lock{{animation:lock 1.3s {SINE} infinite}}")
    svg.rect(x, y, w, h, C["K"])
    for gx in range(x, x + w, 24):
        svg.rect(gx, y, 2, h, C["n"])
    for gy in range(y, y + h, 24):
        svg.rect(x, gy, w, 2, C["n"])
    svg.rect(x, y, w, 4, C["E"])
    svg.rect(x, y + h - 4, w, 4, C["E"])
    ry = y + h // 2 - 14
    svg.group("patrol")
    svg.sprite(ROBOT, x + 24, ry, 3)
    svg.group("blade fc")
    svg.rect(x + 24 + 46, ry - 10, 8, 48, C["W"])
    svg.rect(x + 24 + 50, ry - 10, 4, 48, C["w"])
    svg.end()
    svg.end()
    ox, oy = x + w - 92, y + h // 2 - 20
    svg.rect(ox, oy, 40, 40, C["p"])
    svg.rect(ox, oy, 40, 6, C["P"])
    svg.group("lock fc")
    for dx, dy in [(-12, -12), (44, -12), (-12, 44), (44, 44)]:
        sx, sy = ox + dx, oy + dy
        svg.rect(sx, sy, 8, 2, C["L"])
        svg.rect(sx + (6 if dx > 0 else 0), sy, 2, 8, C["L"])
    svg.end()
    svg.group("pulse")
    svg.text("TARGET LOCK", x + 16, y + 16, 2, C["L"])
    svg.end()


PROJECTS = [
    # slug, title, accent, tagline, two lines, chips, scene, badge
    ("helios", "HELIOS", "L", "LOCAL LLM LAB + AGENT HARNESS",
     ["RUNS QWEN OFFLINE ON A MAC STUDIO", "AND DISPATCHES CODING AGENTS."],
     ["NODE", "LLAMA.CPP", "MLX"], scene_helios, None),
    ("riff", "RIFF", "P", "AI MUSIC STUDIO",
     ["TURNS HUMS + LYRICS INTO SONG", "BLUEPRINTS AND LYRIA RENDERS."],
     ["REACT", "GEMINI", "LYRIA"], scene_riff, "GEMINI HACK WIN"),
    ("aida", "AIDA", "V", "HEALTH DATA TO A DOCTOR VISIT",
     ["PLAIN-LANGUAGE HEALTH SUMMARIES", "+ A VOICE AGENT THAT BOOKS."],
     ["EXPO", "NEXT.JS", "MONGODB"], scene_aida, None),
    ("wisperflow", "WISPERFLOW", "G", "VOICE DICTATION, ANY APP",
     ["HOLD A KEY, SPEAK, AND WHISPER", "TYPES IT. AUDIO NEVER LEAVES."],
     ["PYTHON", "WHISPER"], scene_wisper, None),
    ("aloud", "ALOUD", "B", "TEXT-TO-SPEECH READER",
     ["WORD-BY-WORD HIGHLIGHTS, PDFS,", "0.5-3X. NO SERVER, NO ACCOUNT."],
     ["JS", "WEB SPEECH", "PDF.JS"], scene_aloud, None),
    ("auton", "FLAGSHIP AUTON", "E", "AUTONOMOUS COMBAT ROBOT",
     ["A CAMERA FINDS THE OPPONENT;", "THE SPINNER BOT DRIVES ITSELF."],
     ["PYTHON", "OPENCV", "ROBOTICS"], scene_auton, None),
]


def cartridge(slug, title, accent, tagline, lines, chips, scene, badge):
    W, H = 480, 372
    svg = Svg(W, H, f"{title.title()}: {tagline.lower()}. {' '.join(lines).lower()} "
              f"Built with {', '.join(chips)}.{' ' + badge.title() + '.' if badge else ''} Click to open the repo.")
    svg.rect(0, 0, W, H, C["N"])
    # cartridge shell: shadow, notched body lit from the top left, grip ridges
    svg.rect(24, 20, W - 32, H - 28, C["K"])
    svg.rect(16, 16, W - 32, H - 32, C["K"])
    svg.rect(20, 12, W - 40, H - 24, C["K"])
    svg.rect(20, 16, W - 40, H - 32, C["m"])
    svg.rect(20, 16, W - 40, 4, C["g"])
    svg.rect(20, 16, 4, H - 32, C["g"])
    for k in range(4):
        svg.rect(W - 64 + k * 8, 24, 4, 12, C["n"])
    svg.rect(40, 28, 40, 4, C[accent])
    lx, ly, lw, lh = 40, 44, W - 80, 156
    svg.rect(lx - 4, ly - 4, lw + 8, lh + 8, C["K"])
    svg.clip("label", lx, ly, lw, lh)
    svg.group("", clip="label")
    scene(svg, lx, ly, lw, lh)
    svg.end()
    if badge:
        bw = text_width(badge, 2) + 36
        svg.group("pop fc", "animation-delay:.6s")
        svg.rect(lx + lw - bw - 4, ly + lh - 18, bw, 28, C["K"])
        svg.rect(lx + lw - bw, ly + lh - 22, bw, 28, C["G"])
        svg.text("★ " + badge, lx + lw - bw + 10, ly + lh - 12, 2, C["K"])
        svg.end()
    svg.text(title, 40, 220, 4, C[accent], shadow=C["K"],
             each=lambda k: ("rise", f"animation-delay:{k * 0.03:.2f}s"))
    svg.text(tagline, 40, 258, 2, C["W"])
    for k, line in enumerate(lines):
        assert text_width(line, 2) <= lw, line
        svg.text(line, 40, 282 + k * 20, 2, C["w"])
    cx = 40
    for chip in chips:
        cw = text_width(chip, 2) + 16
        svg.rect(cx, 326, cw, 24, C["K"])
        svg.text(chip, cx + 8, 331, 2, C[accent])
        cx += cw + 8
    svg.group("pulse")
    svg.text("▶ PLAY", W - 40, 331, 2, C["W"], align="right")
    svg.end()
    assert cx < W - 120, f"{slug} chips too wide"
    return svg.render()


# --- inventory ---------------------------------------------------------------

SKILLS = [
    ("TYPESCRIPT", 92), ("PYTHON", 90), ("REACT", 88),
    ("NODE.JS", 86), ("JAVA", 82), ("LLM AGENTS", 90),
    ("SWIFT", 76), ("POSTGRESQL", 80), ("DJANGO", 78),
    ("KOTLIN", 70), ("CUDA", 68), ("OPENCV", 74),
]


def inventory():
    W, H = 960, 540
    svg = Svg(W, H, "Inventory of tools Daniel builds with, out of 99: " +
              ", ".join(f"{n.title()} {lv}" for n, lv in SKILLS) + ".")
    svg.rect(0, 0, W, H, C["N"])
    header(svg, "INVENTORY", "WHAT I BUILD WITH, OUT OF 99")
    for i, (name, lv) in enumerate(SKILLS):
        x, y = 48 + (i % 3) * 296, 136 + (i // 3) * 98
        window(svg, x, y, 272, 82)
        svg.text(name, x + 24, y + 22, 3, C["W"])
        blocks(svg, x + 24, y + 52, round(lv / 10), 10, w=14, gap=4, delay=0.3 + i * 0.08)
        svg.group("rise", f"animation-delay:{0.4 + i * 0.08:.2f}s")
        svg.text(f"{lv}", x + 248, y + 52, 2, C["G"], align="right")
        svg.end()
    return svg.render()


# --- buttons -----------------------------------------------------------------

def button(label, delay):
    W, H = 300, 80
    svg = Svg(W, H, label.replace("▶ ", ""),
              "@keyframes shine{0%{transform:translateX(-90px)}35%,100%{transform:translateX(380px)}}"
              f".shine{{opacity:.35;animation:shine 4s cubic-bezier(.4,0,.2,1) infinite;animation-delay:{delay}s}}")
    svg.rect(12, 12, W - 16, H - 16, C["K"])
    svg.rect(4, 0, W - 16, H - 12, C["K"])
    svg.rect(0, 4, W - 8, H - 20, C["K"])
    svg.rect(4, 4, W - 16, H - 20, C["p"])
    svg.rect(4, 4, W - 20, H - 24, C["P"])
    svg.clip("face", 4, 4, W - 20, H - 24)
    svg.group("", clip="face")
    svg.group("shine")
    svg.sprite(["..WW", ".WW.", "WW.."], 0, 4, 20)
    svg.end()
    svg.end()
    svg.rect(4, 4, W - 20, 4, C["W"])
    svg.text(label, (W - 8) // 2, (H - 12) // 2 - 10, 3, C["K"], align="center")
    return svg.render()


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(__file__), "..", "assets")
    art = {
        "hero.svg": hero(),
        "world-map.svg": world_map(),
        "inventory.svg": inventory(),
        "btn-email.svg": button("▶ EMAIL", 0),
        "btn-site.svg": button("▶ WEBSITE", 0.25),
        "btn-linkedin.svg": button("▶ LINKEDIN", 0.5),
    }
    art.update({f"cart-{p[0]}.svg": cartridge(*p) for p in PROJECTS})
    for name, data in art.items():
        with open(os.path.join(out, name), "w") as f:
            f.write(data)
        print(f"{name}: {len(data) // 1024} KB")
