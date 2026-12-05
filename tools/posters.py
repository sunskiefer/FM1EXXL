#!/usr/bin/env python3
"""FM1EXXL Facebook-post images in the SurgeXXL poster style (sunskiefer.github.io img/poster-NN): _1 hero, _2 best bits,
perspective_vertical, perspective_horizontal. Pages are the built skin (tools/studio.py preview) with live text drawn as
MPC draws it and real firmware screens (build/screens/*.png). Whole pages only, never sliced.   python3 tools/posters.py"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import gen  # noqa: E402

FONT = gen.FONT
ACC = gen.ACC_RGB
INK = (236, 232, 224)
OUT = os.path.join(ROOT, "docs", "media")
PREV = os.path.join(ROOT, "build", "preview")
F = lambda s: ImageFont.truetype(FONT, s)  # noqa: E731

MACH = [("A", "X0X", "1.3", "x0x-1.3"), ("B", "GHOULBOX", "2.4", "ghoulbox-2.4"), ("C", "SLOOP", "2.8.5", "sloop-2.8.5"),
        ("D", "MELODEE", "1.6.1", "melodee-1.6.1")]
STRIP = [("BUZZ", "67"), ("WHL", "63"), ("DLVL", "71"), ("REL", "18"), ("SELECT", "64"), ("TEMPO", "72"), ("PART", "64"),
         ("LEVEL", "80%")]
SEL = 1


def text_c(d, xy, s, size, fill, anchor="mm"):
    d.text(xy, s, font=F(size), fill=fill, anchor=anchor)


def compose(page, view, with_screens=True):
    """the plugin page as the Force shows it: the skin, its live text, the firmware screens"""
    files = {"SCREENS": {"Main": "page_0.png", "Loader": "page_0_mode57-1.png"},
             "PARAMETERS": {"Main": "page_1.png", "Zoom": "page_1_mode58-1.png", "Loader": "page_1_mode58-2.png"},
             "MIDI": {"Main": "page_2.png", "Loader": "page_2_mode59-1.png"}, "LOADER": {"Main": "page_3.png"}}
    im = Image.open(os.path.join(PREV, files[page][view])).convert("RGB")
    # the preview marks live-text boxes in blue: paint those 1 px frames back with the tile colour underneath
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b = px[x, y]
            if b > 150 and r < 120 and g < 160 and b - r > 80:
                px[x, y] = px[x - 1, y] if x else (31, 29, 27)
    d = ImageDraw.Draw(im)
    L = json.load(open(os.path.join(ROOT, "art", "layout.json")))["controls"]
    _, caps = gen.params()
    for c in L:
        if not gen.in_view(c, page, view) or c.get("hidden"):
            continue
        x, y, w, h = c["x"], c["y"], c["w"], c["h"]
        k = c["kind"]
        if k == "strip":
            q = int(c["key"][2:]) - 1
            text_c(d, (x + w // 2, y + 34), STRIP[q][0][:7], 32, INK)
            text_c(d, (x + w // 2, y + 80), STRIP[q][1], 30, ACC)
        elif k == "screen" and with_screens:
            m = MACH[SEL if "zoom" in c["id"] else "abcd".index(c["id"][-1])]
            s = Image.open(os.path.join(ROOT, "build", "screens", m[3] + ".png")).resize((w, h), Image.NEAREST)
            im.paste(s, (x, y))
            if m == MACH[SEL] and "zoom" not in c["id"]:
                d.rectangle([x - 4, y - 4, x + w + 3, y + h + 3], outline=ACC, width=4)
        elif k == "name_tile":
            m = MACH["abcd".index(c["key"][0])]
            if m == MACH[SEL]:
                d.rounded_rectangle([x + 1, y + 1, x + w - 2, y + h - 7], 12, outline=ACC, width=3)
            text_c(d, (x + w // 2, y + 28), "%s  %s" % (m[0], m[1]), 28, INK)
            text_c(d, (x + w // 2, y + 62), m[2], 26, ACC)
        elif k == "value_tile":
            text_c(d, (x + w // 2, y + h // 2 - 26), caps[c["cap"]], 36, INK)
            text_c(d, (x + w // 2, y + h // 2 + 26), "80%", 34, ACC)
        elif k == "text_tile":
            text_c(d, (x + w // 2, y + h // 2 - 3), "USB1  >  FM1EXXL  >  ENGINES", 30, INK)
        elif k == "button":
            cap = c["cap"]
            if cap.endswith("_chcap"):
                m = "abcd".index(cap[0])
                t = "%s  CH %d" % (cap[0].upper(), m + 1)
            else:
                t = caps.get(cap, "")
            on = (c["key"] in ("b_sel", "ch_2", "ld_t_b", "ld_m_fw"))
            if on:
                tile = Image.open(os.path.join(ROOT, "art", "tiles", "tile_%dx%d_on.png" % (w, h))).convert("RGBA")
                im.paste(tile, (x, y), tile)
            text_c(d, (x + w // 2, y + h // 2 - 3), t, c.get("tsize", 30), INK)
        elif k == "list":
            rows = ["..  BACK", "D-G  >", "FIMBA 0.7.0", "FMINI-1 2.6.0", "FM-KICK 0.5.1", "FREITAKT 1.0.1", "GABBERKIX 1.1.0"]
            th, gap = c["th"], c["gap"]
            for r, t in enumerate(rows[:c["rows"]]):
                yy = y + r * (th + gap)
                if r == 3:
                    tile = Image.open(os.path.join(ROOT, "art", "tiles", "tile_%dx%d_on.png" % (w, th))).convert("RGBA")
                    im.paste(tile, (x, yy), tile)
                text_c(d, (x + w // 2, yy + th // 2 - 3), t, c.get("tsize", 34), INK)
    return im


def coeffs(src, dst):
    import numpy as np
    A, B = [], []
    for (x, y), (X, Y) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -X * x, -X * y]); B.append(X)
        A.append([0, 0, 0, x, y, 1, -Y * x, -Y * y]); B.append(Y)
    return list(np.linalg.solve(np.array(A, float), np.array(B, float)))


def tilt(im, k=0.11, lean=0.14):
    """the page turned slightly away (the poster look): right edge smaller, a little lean"""
    w, h = im.size
    dst = [(0, 0), (w, int(h * k)), (w, int(h * (1 - k))), (0, h)]
    ox = int(w * lean)
    dst = [(dst[0][0], dst[0][1]), (dst[1][0] - ox, dst[1][1]), (dst[2][0] - ox, dst[2][1]), (dst[3][0], dst[3][1])]
    out_w = w - ox
    rgba = im.convert("RGBA")
    t = rgba.transform((out_w, h), Image.PERSPECTIVE, coeffs([(0, 0), (w, 0), (w, h), (0, h)], dst), Image.BICUBIC)
    return t


def framed(im, pad=10):
    w, h = im.size
    f = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(f).rounded_rectangle([0, 0, w + 2 * pad - 1, h + 2 * pad - 1], 18, fill=(12, 11, 10, 255), outline=(70, 66, 60, 255), width=3)
    f.paste(im, (pad, pad))
    return f


def shadowed(canvas, img, xy, blur=24, off=(0, 26)):
    m = Image.new("L", canvas.size, 0)
    a = img.split()[3] if img.mode == "RGBA" else Image.new("L", img.size, 255)
    m.paste(a, (xy[0] + off[0], xy[1] + off[1]))
    canvas.paste((0, 0, 0), (0, 0), m.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: v * 0.75))
    canvas.paste(img, xy, img if img.mode == "RGBA" else None)


def background(w, h, grid=False):
    bg = Image.new("RGB", (w, h), (14, 13, 12))
    d = ImageDraw.Draw(bg)
    for y in range(h):   # a faint purple glow behind the pages
        t = max(0.0, 1 - abs(y - h * 0.62) / (h * 0.5))
        d.line([(0, y), (w, y)], fill=(int(14 + 16 * t), int(13 + 9 * t), int(12 + 26 * t)))
    if grid:
        for x in range(0, w, 40):
            d.line([(x, 0), (x, h)], fill=(26, 25, 24))
        for y in range(0, h, 40):
            d.line([(0, y), (w, y)], fill=(26, 25, 24))
    return bg


def title(d, x, y, size, anchor="la"):
    f = F(size)
    a = "FM1E"
    d.text((x, y), a, font=f, fill=(250, 248, 244), anchor=anchor)
    d.text((x + f.getlength(a), y), "XXL", font=f, fill=ACC, anchor=anchor)


def scaled(im, w):
    return im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)


def main():
    os.makedirs(OUT, exist_ok=True)
    # the pages as the Force shows them, every screen with a firmware running (docs/media/page_*.png)
    P = lambda n: Image.open(os.path.join(OUT, "page_%s.png" % n)).convert("RGB")  # noqa: E731
    pages = {"scr": P("screens_main"), "eng": P("screens_engine"), "par": P("b_main_screen"), "pa": P("a_main_screen"),
             "midi": P("mixer_main"), "load": P("loader_main")}
    W, H = 1080, 1350
    # _1 hero
    im = background(W, H)
    d = ImageDraw.Draw(im)
    d.text((60, 70), "L'CRONX  ·  AKAI FORCE", font=F(30), fill=(200, 196, 188))
    title(d, 56, 104, 150)
    d.text((56, 300), "“", font=F(120), fill=ACC)
    d.text((112, 316), "Four FM-1 firmwares.", font=F(62), fill=(250, 248, 244))
    d.text((112, 384), "At once. On the Force.", font=F(62), fill=(250, 248, 244))
    d.text((112, 470), "190 firmwares running natively, their screens and their knobs on your Q-Links", font=F(27), fill=(200, 196, 188))
    back = framed(scaled(pages["load"], 700))
    mid = framed(scaled(pages["par"], 760))
    front = framed(scaled(pages["scr"], 830))
    shadowed(im, tilt(back, 0.08, 0.10), (300, 545))
    shadowed(im, tilt(mid, 0.08, 0.10), (170, 680))
    shadowed(im, tilt(front, 0.07, 0.08), (40, 815))
    d = ImageDraw.Draw(im)
    d.text((60, 1290), "MPC OS VST2  ·  Akai Force", font=F(32), fill=(236, 232, 224))
    d.text((W - 60, 1290), "by L'Cronx", font=F(32), fill=(236, 232, 224), anchor="ra")
    im.save(os.path.join(OUT, "FM1EXXL_1.jpg"), quality=93)
    # _2 best bits
    im = background(W, H, grid=True)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([60, 60, 330, 118], 6, outline=ACC, width=3)
    d.text((195, 89), "THE BEST BITS", font=F(30), fill=ACC, anchor="mm")
    title(d, W - 60 - F(64).getlength("FM1EXXL"), 58, 64)
    panel = framed(scaled(pages["eng"], 860))
    shadowed(im, panel, ((W - panel.width) // 2, 170), blur=16, off=(0, 14))
    d = ImageDraw.Draw(im)
    bits = [("190 FM-1 firmwares, natively", "compiled from each author's own source, nothing emulated"),
            ("Four at once", "machines A-D, the Force's pads play the selected one"),
            ("Their screens, live", "all four on SCREENS, each one big on its own page"),
            ("Q-Links are the knobs", "per machine, or the selected engine's from SCREENS"),
            ("Load and save anywhere", "any drive or folder, 190 factory setups, no save limit")]
    y = 170 + panel.height + 60
    for i, (a, b) in enumerate(bits):
        d.rounded_rectangle([60, y, 112, y + 52], 8, fill=ACC)
        d.text((86, y + 26), str(i + 1), font=F(34), fill=(20, 16, 30), anchor="mm")
        d.text((140, y - 4), a, font=F(40), fill=(250, 248, 244))
        d.text((140, y + 44), b, font=F(26), fill=(200, 196, 188))
        y += 108
    d.text((60, 1290), "FM-1 firmwares by their authors", font=F(28), fill=(200, 196, 188))
    d.text((W - 60, 1290), "by L'Cronx", font=F(32), fill=(236, 232, 224), anchor="ra")
    im.save(os.path.join(OUT, "FM1EXXL_2.jpg"), quality=93)
    # perspective_vertical
    im = background(W, H)
    d = ImageDraw.Draw(im)
    title(d, W // 2 - F(110).getlength("FM1EXXL") // 2, 70, 110)
    d.text((W // 2, 230), "4 x FM-1 FIRMWARE  ·  AKAI FORCE", font=F(34), fill=(200, 196, 188), anchor="mm")
    for i, (k, x0, y0, wd) in enumerate([("midi", 330, 300, 680), ("pa", 230, 470, 730), ("par", 130, 650, 790), ("scr", 30, 840, 860)]):
        shadowed(im, tilt(framed(scaled(pages[k], wd)), 0.07, 0.09), (x0, y0))
    im.save(os.path.join(OUT, "FM1EXXL_perspective_vertical.jpg"), quality=93)
    # perspective_horizontal
    W2, H2 = 1200, 630
    im = background(W2, H2)
    d = ImageDraw.Draw(im)
    title(d, 50, 40, 86)
    d.text((54, 150), "Four FM-1 firmwares at once,", font=F(38), fill=(250, 248, 244))
    d.text((54, 196), "natively on the Force.", font=F(38), fill=(250, 248, 244))
    d.text((54, 268), "Their screens. Their knobs", font=F(26), fill=(200, 196, 188))
    d.text((54, 302), "on your Q-Links.", font=F(26), fill=(200, 196, 188))
    d.text((54, 570), "by L'Cronx", font=F(30), fill=(236, 232, 224))
    shadowed(im, tilt(framed(scaled(pages["par"], 600)), 0.07, 0.09), (560, 60))
    shadowed(im, tilt(framed(scaled(pages["scr"], 660)), 0.07, 0.09), (470, 250))
    im.save(os.path.join(OUT, "FM1EXXL_perspective_horizontal.jpg"), quality=93)
    print("posters in docs/media")


if __name__ == "__main__":
    main()
