"""Set the README specimens from the shipped fonts with FreeType and HarfBuzz."""
from math import sin, cos, pi
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/images"
OUT.mkdir(exist_ok=True, parents=True)
S = 3
INK, PAPER, GOLD, RUST = "#102f2c", "#faf4e7", "#e7bc80", "#90402a"
LIGHT, TEXT, MEDIUM, ITALIC = "Display-Light", "Text-Regular", "Text-Medium", "Text-Italic"


def canvas(height, color):
    global page, draw
    page = Image.new("RGB", (S * 1600, S * height), color)
    draw = ImageDraw.Draw(page)


def rule(x1, y1, x2, y2, color, width=1):
    draw.line(tuple(round(v*S) for v in (x1, y1, x2, y2)), color, round(width*S))


def set_line(x, y, copy, face, size, color, features="", anchor="ls", space=0):
    font = ImageFont.truetype(ROOT / f"fonts/ttf/Quarela{face}.ttf", int(size*S))
    tags = features.split()
    if space:
        for ch in copy:
            draw.text((round(x*S), y*S), ch, color, font, anchor=anchor, features=tags)
            x += font.getlength(ch)/S + space
    else:
        bounds = draw.textbbox((x*S, y*S), copy, font, anchor=anchor, features=tags)
        assert bounds[0]>=0 and bounds[2]<=page.width, (copy, bounds)
        draw.text((x*S, y*S), copy, color, font, anchor=anchor, features=tags)


def save(name):
    page.resize((1600, page.height//S), Image.Resampling.LANCZOS).save(OUT / name, optimize=True)


def cover():
    canvas(610, INK)
    # A fan of ellipses, each pivoting about the same point.
    for i in range(57):
        a = (i-28) * pi/113
        rx, ry = 307, 125
        points = []
        for j in range(481):
            t = j*pi/240
            u, v = rx*(1+cos(t)), ry*sin(t)
            points.append((round((1302+u*cos(a)-v*sin(a))*S),
                           round((305+u*sin(a)+v*cos(a))*S)))
        draw.line(points, "#c89e68", 3)
    set_line(79, 83, "DISPLAY  /  TEXT", MEDIUM, 23, GOLD, space=4)
    rule(80, 115, 1204, 115, "#947e5c")
    set_line(61, 402, "Quarela", LIGHT, 327, PAPER, "ss01")
    rule(80, 494, 1204, 494, "#947e5c")
    set_line(80, 550, "JoaEinsson", ITALIC, 32, PAPER)
    set_line(1204, 550, "2.0", TEXT, 29, GOLD, anchor="rs")
    save("quarela.png")


def alternates():
    canvas(512, PAPER)
    for x, title in [(65,"DEFAULT"),(620,"SS01  /  SS02"),(1192,"SS03")]:
        set_line(x, 71, title, MEDIUM, 24, RUST, space=3)
    rule(65, 102, 1535, 102, "#b7a88d")
    for x, tags in [(57,""),(612,"ss01 ss02")]:
        set_line(x, 253, "ARQG", LIGHT, 159, INK, tags)
        set_line(x+5, 409, "a grey day", TEXT, 94, INK, tags)
    for y, sample in [(259,"QÉ"),(426,"RÃ")]:
        set_line(1190, y, sample, LIGHT, 163, RUST, "ss03")
    save("alternates.png")


if __name__ == "__main__":
    cover()
    alternates()
