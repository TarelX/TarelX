#!/usr/bin/env python3
"""Generate the self-contained SVG artwork used by the GitHub profile."""
from functools import lru_cache
from html import escape
from pathlib import Path
from urllib.request import urlopen

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets"
CACHE = ROOT / ".cache" / "fonts"
FONT_REV = "0971bed9ebd93c249db44ee5a31ec097da47fe24"
FONT_BASE = f"https://raw.githubusercontent.com/google/fonts/{FONT_REV}/ofl"
FONTS = {
    "sans": ("spacegrotesk", "SpaceGrotesk[wght].ttf"),
    "zh": ("notosanssc", "NotoSansSC[wght].ttf"),
}

INK = "#142723"
PAPER = "#F3F0E6"
MINT = "#BAF5D2"
MUTED = "#A9BBB0"
ORANGE = "#FFAE82"
PURPLE = "#C9B7F3"


def fetch_fonts():
    CACHE.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(exist_ok=True)
    for family, filename in FONTS.values():
        target = CACHE / filename
        if not target.exists():
            url = f"{FONT_BASE}/{family}/{filename.replace('[', '%5B').replace(']', '%5D')}"
            target.write_bytes(urlopen(url, timeout=60).read())
        license_file = OUT / f"{family}-OFL.txt"
        if not license_file.exists():
            license_file.write_bytes(urlopen(f"{FONT_BASE}/{family}/OFL.txt", timeout=30).read())


@lru_cache(maxsize=None)
def font(family, weight):
    source = TTFont(CACHE / FONTS[family][1])
    return source, source.getGlyphSet(location={"wght": weight})


def text(value, x, y, size=24, color=INK, family="sans", weight=500, spacing=0):
    """Text as paths, with explicit glyph checks and baseline positioning."""
    source, glyphs = font(family, weight)
    cmap = source.getBestCmap()
    scale = size / source["head"].unitsPerEm
    cursor = 0
    paths = []
    for char in value:
        if ord(char) not in cmap:
            raise ValueError(f"Missing glyph {char!r} in {family}")
        glyph = glyphs[cmap[ord(char)]]
        pen = SVGPathPen(glyphs)
        glyph.draw(pen)
        data = pen.getCommands()
        if data:
            paths.append(f'<path transform="translate({cursor:.2f} 0)" d="{data}"/>')
        cursor += glyph.width + spacing / scale
    return f'<g fill="{color}" transform="translate({x} {y}) scale({scale:.6f} {-scale:.6f})">{"".join(paths)}</g>'


def zh(value, x, y, size=28, color=INK, weight=500):
    return text(value, x, y, size, color, "zh", weight)


def rect(x, y, w, h, fill, rx=0, stroke="none", sw=1):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'


def line(x1, y1, x2, y2, color, width=1, extra=""):
    return f'<path d="M{x1} {y1}L{x2} {y2}" fill="none" stroke="{color}" stroke-width="{width}" {extra}/>'


def circle(x, y, r, fill, stroke="none", sw=1, extra=""):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>'


def arrow(x, y, color=INK, scale=1):
    return f'<path d="M0 22L22 0M0 0H22V22" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" transform="translate({x} {y}) scale({scale})"/>'


def spark(x, y, size, color):
    return f'<path d="M0 {-size}Q0 0 {size} 0Q0 0 0 {size}Q0 0 {-size} 0Q0 0 0 {-size}Z" fill="{color}" transform="translate({x} {y})"/>'


def pill(label, x, y, width, fill, color=INK):
    return rect(x, y, width, 34, fill, 17) + text(label, x + 16, y + 23, 17, color)


def write(name, height, title, desc, parts, style=""):
    markup = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{height}" '
        f'viewBox="0 0 1200 {height}" role="img" aria-labelledby="title desc">'
        f'<title id="title">{escape(title)}</title><desc id="desc">{escape(desc)}</desc>'
        + (f'<style>{style}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>' if style else "")
        + "".join(parts) + "</svg>\n"
    )
    (OUT / name).write_text(markup, encoding="utf-8")
    print(f"{name}: {len(markup.encode()) / 1024:.1f} KiB")


def header():
    p = [rect(0, 0, 1200, 520, INK, 24)]
    # A quiet graph-paper field, clipped by generous exterior margins.
    for x in range(720, 1180, 36):
        p.append(line(x, 75, x, 455, "#213B31"))
    for y in range(96, 460, 36):
        p.append(line(710, y, 1165, y, "#213B31"))
    p += [circle(56, 45, 5, MINT), text("TARELX / OPEN WORKSHOP", 73, 52, 18, MINT, spacing=1.3),
          text("IDEAS INTO TOOLS", 923, 52, 16, MUTED, spacing=1.5),
          text("TarelX", 52, 195, 132, PAPER, weight=700, spacing=-7),
          zh("把想法，", 60, 280, 48, PAPER, 650),
          zh("做成好用的工具。", 60, 347, 48, PAPER, 650),
          rect(60, 367, 112, 5, MINT, 2),
          zh("探索 AI、开发工具与有趣的数字体验", 60, 414, 25, MUTED),
          pill("AI AGENTS", 60, 456, 130, "#2D4439", MINT),
          pill("DEV TOOLS", 202, 456, 141, "#2D4439", MINT),
          pill("CREATIVE CODE", 355, 456, 185, "#2D4439", MINT)]
    # A custom four-way cursor / X, surrounded by an open orbital system.
    p += [circle(939, 265, 154, "none", "#557565", 1),
          circle(939, 265, 116, "none", "#6F927D", 1, 'stroke-dasharray="3 9"'),
          line(758, 265, 1120, 265, "#46624F"), line(939, 84, 939, 446, "#46624F"),
          '<g transform="translate(939 265) rotate(-12)">',
          '<path d="M-99-99H-26V-55L0-29L26-55V-99H99V-26H55L29 0L55 26H99V99H26V55L0 29L-26 55V99H-99V26H-55L-29 0L-55-26H-99Z" fill="#BAF5D2"/>',
          circle(0, 0, 14, INK), '</g>',
          circle(809, 183, 13, ORANGE), circle(1068, 350, 11, PURPLE),
          rect(840, 417, 196, 37, PAPER, 18), text("BUILD. SHIP. REPEAT.", 858, 441, 15, INK, weight=600),
          spark(1106, 115, 18, MINT), spark(755, 394, 12, MINT),
          circle(1082, 197, 5, PAPER), circle(840, 379, 4, MINT)]
    write("header.svg", 520, "TarelX · 把想法，做成好用的工具。", "探索 AI、开发工具与有趣的数字体验。墨绿底色，薄荷绿四向光标与轨道组成的原创视觉。", p)


def section(name, number, english, chinese, right):
    p = [rect(0, 0, 1200, 82, PAPER, 13),
         text(number, 28, 51, 24, INK, weight=600), line(77, 25, 77, 57, "#B7C4B6"),
         zh(chinese, 101, 52, 29, INK, 650), text(english, 310, 50, 17, "#5C7064", spacing=1.1),
         zh(right, 827, 50, 18, "#5C7064"), spark(1152, 41, 10, INK)]
    write(name, 82, f"{chinese} / {english}", right, p)


def robot(x, y, color, variant=0):
    # Deliberately blocky, original pixel companions (not borrowed characters).
    p = [rect(x + 8, y + 68, 72, 10, "#203C32"), rect(x + 18, y + 56, 15, 14, color), rect(x + 53, y + 56, 15, 14, color),
         rect(x + 12, y + 20, 62, 38, color), rect(x + 4, y + 31, 8, 23, color), rect(x + 74, y + 31, 8, 23, color),
         rect(x + 20, y + 4, 46, 38, color), rect(x + 26, y + 16, 34, 15, INK),
         rect(x + 31, y + 20, 5, 5, PAPER), rect(x + 50, y + 20, 5, 5, PAPER),
         rect(x + 32, y + 42, 24, 6, INK)]
    if variant == 0:
        p += [rect(x + 40, y - 8, 6, 12, color), rect(x + 36, y - 12, 14, 6, PAPER)]
    elif variant == 1:
        p += [rect(x + 14, y + 4, 6, 24, INK), rect(x + 66, y + 4, 6, 24, INK), rect(x + 22, y - 3, 42, 7, PAPER)]
    else:
        p += [rect(x + 16, y, 12, 12, PAPER), rect(x + 59, y, 12, 12, PAPER)]
    return "".join(p)


def pixelcode():
    p = [rect(0, 0, 1200, 380, "#172E27", 22), text("01 / AGENT PLAYGROUND", 52, 49, 17, MINT, spacing=1.7),
         text("PixelCode", 50, 126, 68, PAPER, weight=600, spacing=-2),
         zh("把编程 Agent，", 54, 187, 30, PAPER, 550),
         zh("变成像素世界里的队友。", 54, 230, 30, PAPER, 550),
         text("LOCAL-FIRST / RUST + TAURI", 54, 279, 17, MUTED, spacing=1.1),
         rect(54, 309, 204, 40, MINT, 20), zh("探索项目", 76, 337, 21, INK, 650), arrow(215, 321, INK, .64)]
    p += [rect(655, 31, 511, 318, "#213F33", 16)]
    for x in range(675, 1160, 24):
        for y in range(53, 335, 24):
            p.append(rect(x, y, 2, 2, "#41654B"))
    p += [rect(746, 204, 330, 86, "#2D4C3D", 4),
          line(766, 204, 766, 289, "#44694F"), line(862, 204, 862, 289, "#44694F"),
          line(960, 204, 960, 289, "#44694F"), line(1055, 204, 1055, 289, "#44694F"),
          line(746, 233, 1076, 233, "#44694F"), line(746, 262, 1076, 262, "#44694F"),
          robot(764, 141, MINT), robot(876, 117, PURPLE, 1), robot(988, 141, ORANGE, 2),
          rect(851, 73, 140, 29, PAPER, 4), text("TEAM READY", 867, 94, 17, INK, weight=600),
          '<path d="M909 102L917 112L925 102" fill="#F3F0E6"/>',
          rect(731, 302, 367, 26, INK, 5), rect(738, 309, 112, 12, MINT, 2),
          rect(857, 309, 112, 12, PURPLE, 2), rect(976, 309, 112, 12, ORANGE, 2),
          spark(1114, 99, 13, MINT), spark(708, 167, 8, ORANGE)]
    write("card-pixelcode.svg", 380, "PixelCode · 把编程 Agent，变成像素世界里的队友。", "本地桌面应用，将已安装的 Claude Code、Codex 等编程 CLI 组织成像素风 AI 团队。右侧是原创像素机器人插画。", p)


def agentlamp():
    p = [rect(0, 0, 1200, 380, "#E6EBB4", 22), text("02 / AMBIENT INTELLIGENCE", 52, 49, 17, INK, spacing=1.5),
         text("AgentLamp", 50, 126, 67, INK, weight=600, spacing=-2.5),
         zh("AI 在忙，还是在等你？", 54, 187, 30, INK, 550),
         zh("看一眼，就知道。", 54, 230, 30, INK, 550),
         text("DESKTOP STATUS LIGHT / GO", 54, 279, 17, "#4C6348", spacing=1.1),
         rect(54, 309, 204, 40, INK, 20), zh("探索项目", 76, 337, 21, PAPER, 650), arrow(215, 321, PAPER, .64),
         circle(936, 184, 144, "none", "#BCC896"), circle(936, 184, 117, "none", "#BCC896", 1, 'stroke-dasharray="2 8"'),
         rect(866, 54, 140, 245, INK, 35), rect(880, 68, 112, 217, "#233C2C", 25),
         circle(936, 111, 25, "#754B3E"), circle(936, 176, 25, "#A99C4E"),
         circle(936, 241, 34, MINT, extra='opacity=".2"'), circle(936, 241, 25, MINT), circle(929, 233, 6, "#E8FFEF"),
         rect(926, 299, 20, 23, INK), rect(886, 322, 100, 9, INK, 4),
         line(790, 110, 859, 110, "#72845C", 1, 'stroke-dasharray="3 4"'), zh("异常", 721, 120, 22, INK),
         line(1013, 176, 1080, 176, "#72845C", 1, 'stroke-dasharray="3 4"'), zh("运行", 1094, 185, 22, INK),
         line(790, 241, 859, 241, "#72845C", 1, 'stroke-dasharray="3 4"'), zh("就绪", 721, 250, 22, INK),
         spark(1087, 78, 16, INK)]
    write("card-agentlamp.svg", 380, "AgentLamp · AI 在忙，还是在等你？看一眼，就知道。", "AI Agent 桌面状态灯，用红黄绿灯展示运行、等待与异常状态；纯软件，无需硬件。右侧为状态灯概念插画。", p)


def inkos():
    p = [rect(0, 0, 1200, 380, "#EDE5F4", 22), text("03 / STORIES, REIMAGINED", 52, 49, 17, "#5C437A", spacing=1.5),
         text("InkOS", 50, 126, 70, INK, weight=600, spacing=-2),
         zh("从故事灵感，", 54, 187, 30, INK, 550), zh("到有章可循的创作。", 54, 230, 30, INK, 550),
         text("AI WRITING / TYPESCRIPT", 54, 279, 17, "#78698A", spacing=1.1),
         rect(54, 309, 204, 40, INK, 20), zh("探索项目", 76, 337, 21, PAPER, 650), arrow(215, 321, PAPER, .64),
         circle(927, 187, 143, "none", "#CEBEDC"),
         '<g transform="translate(770 49) rotate(-9 142 142)">', rect(18, 16, 274, 269, "#C9B7DC", 12),
         rect(7, 7, 274, 269, "#DBCCE8", 12), rect(0, 0, 274, 269, "#FFFCF6", 12),
         text("STORY / 001", 25, 40, 17, "#78698A", spacing=1), line(25, 58, 249, 58, "#DDCFDF"),
         zh("每个故事", 24, 107, 32, INK, 650), zh("都有下一章。", 24, 151, 32, INK, 650),
         rect(25, 179, 213, 7, "#C8B3D8", 3), rect(25, 199, 175, 7, "#DDD1E6", 3),
         rect(25, 219, 196, 7, "#DDD1E6", 3), text("I.", 25, 255, 17, "#78698A"), '</g>',
         rect(1016, 204, 116, 95, INK, 14), spark(1074, 243, 21, PURPLE), text("WRITE", 1048, 284, 17, PAPER),
         circle(1095, 87, 23, PURPLE), spark(1095, 87, 12, INK), spark(730, 294, 15, "#8E73AE")]
    write("card-inkos.svg", 380, "InkOS · 从故事灵感，到有章可循的创作。", "AI 小说创作与改编工作台，包含故事分析、工作流与版本化产物管理。基于上游 InkOS 的扩展。右侧为原创书页插画。", p)


def footer():
    p = [rect(0, 0, 1200, 238, INK, 22), text("THE NEXT CHAPTER", 53, 44, 16, MINT, spacing=1.7),
         zh("下一个好点子，正在路上。", 51, 112, 44, PAPER, 650),
         zh("更多作品与随想，放在我的个人主页。", 54, 164, 25, MUTED),
         text("TARELX.GITHUB.IO", 54, 207, 18, MINT, spacing=1.6),
         circle(1081, 119, 57, MINT), arrow(1062, 100, INK, 1.7)]
    write("footer.svg", 238, "下一个好点子，正在路上。访问 TarelX 的个人主页。", "更多作品与随想：tarelx.github.io", p)


if __name__ == "__main__":
    fetch_fonts()
    header()
    section("section-projects.svg", "01", "SELECTED WORK", "精选作品", "从一个想法，到一个作品")
    pixelcode()
    agentlamp()
    inkos()
    section("section-toolbox.svg", "02", "THE TOOLBOX", "工具箱", "让工作流，少一点阻力")
    footer()
