#!/usr/bin/env python3
"""FM1EXXL build generator.   python3 tools/gen.py   (from the repo root)

ONE source of placement: art/layout.json (every control: id, page, x, y, w, h in page pixels 1280 x 628). It is written
from the approved render the first time and never overwritten after; the panel editor (panel_editor/) exports a new one.
From it this script writes:  params.json  src/param_ids.h  layout.conf  vst.json  art/tiles/*.png  art/bg/*.png
                             docs/layout_map.csv  panel_editor/FM1EXXL-panel-editor.html
Look: VARIANT style (warm dark tiles lit from the top, recessed trays, soft shadows), accent purple #b080f5.
Text sizes: Meta4MPCXXL rule (tile rows 26 px bold and up; names 34-36 px; values 30 px).
"""
import json
import os
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
W, H, Y_OFF = 1280, 628, 86
FONT = os.path.join(ROOT, "art", "fonts", "TitilliumWeb-SemiBold.ttf")
BG = (31, 29, 27)
INK = "ece8e0"
ACC = "b080f5"
ACC_RGB = (176, 128, 245)
MACHINES = "abcd"
FW_BUTTONS = ["OCT -", "OCT +", "FX", "SELECT", "ENV", "LFO", "EDIT", "GLOBAL", "HOME", "SAVE", "ARP", "SEQ", "PLAY", "REC"]
ZOOM_COLS = (2, 3, 4)        # PARAMETERS: the button columns the single screen covers while SCREEN is on

# overlay markers (src/screens_ovl.c): 2 x 2 blocks at the page's top-left and bottom-right
MARK_TL = [(23, 7, 91), (91, 7, 23), (7, 91, 23), (23, 91, 7)]
MARK_TL2 = [(91, 61, 7), (7, 61, 91), (61, 91, 7), (91, 7, 61)]
MARK_BR = [(91, 23, 7), (7, 23, 91), (61, 7, 61), (7, 61, 61)]


# ================================================================================================ parameters
def params():
    P = []

    def add(**e):
        P.append(e)
    add(key="sel", name="Machine", options=["A", "B", "C", "D"], default=0, refresh_display=True)
    for i in range(1, 9):
        add(key="ql%d" % i, name="Q-Link %d" % i, min=0.0, max=1.0, default=0.5, dynamic_name=True, dynamic_display=True)
    for m in MACHINES:
        M = m.upper()
        add(key=m + "_ch", name=M + " MIDI CH", min=1.0, max=16.0, default=float(MACHINES.index(m) + 1), display="int",
            refresh_display=True)
        add(key=m + "_lvl", name=M + " LEVEL", min=0.0, max=1.0, default=0.8, dynamic_display=True)
        add(key=m + "_sel", name=M + " SELECT", options=["Off", "On"], default=1 if m == "a" else 0)
        add(key=m + "_cap", name=M + " NAME", min=0.0, max=0.0, default=0.0, display="string")
        add(key=m + "_ver", name=M + " VERSION", min=0.0, max=0.0, default=0.0, display="string")
        add(key=m + "_chcap", name=M + " CHANNEL", min=0.0, max=0.0, default=0.0, display="string")
    for i in range(1, 9):
        add(key="qn%d" % i, name="Q-Link %d name" % i, min=0.0, max=0.0, default=0.0, display="string")
    for b in range(14):
        add(key="btn%d" % b, name=FW_BUTTONS[b], min=0.0, max=1.0, default=0.0, momentary=True, type="trigger")
    add(key="zoom", name="Screen", options=["Off", "On"], default=0, refresh_display=True)
    add(key="ld_open", name="Load Save", options=["Off", "On"], default=0, refresh_display=True)
    add(key="v1", name="v1", options=["Main", "Loader"], default=0)
    add(key="v2", name="v2", options=["Main", "Zoom", "Loader"], default=0)
    add(key="v3", name="v3", options=["Main", "Loader"], default=0)
    add(key="ld_m_fw", name="Firmwares", options=["Off", "On"], default=1)
    add(key="ld_m_set", name="Setups", options=["Off", "On"], default=0)
    for t in ["a", "b", "c", "d", "all"]:
        add(key="ld_t_" + t, name="Target " + t.upper(), options=["Off", "On"], default=1 if t == "a" else 0)
    for k, n in [("ld_places", "Places"), ("ld_up", "Up"), ("ld_load", "Load"), ("ld_save", "Save"),
                 ("ld_newdir", "New Folder"), ("ld_back", "Back")]:
        add(key=k, name=n, min=0.0, max=1.0, default=0.0, momentary=True, type="trigger", refresh_display=True)
    add(key="ld_path", name="Folder", min=0.0, max=0.0, default=0.0, display="string")
    for r in range(1, 8):
        add(key="ld_row_%d" % r, name="Row %d" % r, min=0.0, max=1.0, default=0.0, display="string")
    add(key="ld_sel", name="List", min=0.0, max=1.0, default=0.0, dynamic_display=True, refresh_display=True)
    for c in range(1, 17):
        add(key="ch_%d" % c, name="Channel %d" % c, options=["Off", "On"], default=1 if c == 1 else 0)
    # fixed captions (live text, so a label can be changed without redrawing art)
    caps = {"cap_loadsave": "LOAD / SAVE", "cap_screen": "SCREEN", "cap_level": "LEVEL", "cap_fw": "FIRMWARES",
            "cap_setups": "SETUPS", "cap_places": "PLACES", "cap_up": "UP", "cap_load": "LOAD", "cap_save": "SAVE",
            "cap_back": "BACK", "cap_newdir": "NEW FOLDER", "cap_all": "ALL"}
    for b in range(14):
        caps["cap_b%d" % b] = FW_BUTTONS[b]
    for m in MACHINES:
        caps["cap_" + m] = m.upper()
    for c in range(1, 17):
        caps["cap_n%d" % c] = str(c)
    for k, v in caps.items():
        add(key=k, name=v, min=0.0, max=0.0, default=0.0, display="string", poll=False)
    return P, caps


# ================================================================================================ placement (default = the render)
def default_layout():
    L = []

    def c(id_, page, kind, x, y, w, h, **kw):
        d = dict(id=id_, page=page, kind=kind, x=x, y=y, w=w, h=h)
        d.update(kw)
        L.append(d)
    for page, view in (("SCREENS", "Main"), ("PARAMETERS", "Main")):
        c("%s.strip" % page[:3], page, "tray", 14, 6, 1252, 122, view=view)
        for i in range(8):
            c("%s.q%d" % (page[:3], i + 1), page, "strip", 22 + i * 155, 14, 143, 106, view=view, key="ql%d" % (i + 1),
              name_key="qn%d" % (i + 1))
    # SCREENS
    c("SCR.tray", "SCREENS", "tray", 14, 138, 1252, 418, view="Main")
    for k, m in enumerate(MACHINES):
        x = 25 + k * 313
        c("SCR.screen_" + m, "SCREENS", "screen", x, 150, 300, 300, view="Main", key=m + "_sel")
        c("SCR.tile_" + m, "SCREENS", "name_tile", x, 462, 300, 86, view="Main", key=m + "_sel", name_key=m + "_cap",
          sub_key=m + "_ver")
    c("SCR.loadsave", "SCREENS", "button", 20, 566, 1240, 52, view="Main", key="ld_open", cap="cap_loadsave", tsize=32)
    # PARAMETERS
    c("PAR.tray", "PARAMETERS", "tray", 14, 138, 1252, 298, view="Main")
    for b in range(14):
        r, col = divmod(b, 7)
        c("PAR.btn%d" % b, "PARAMETERS", "button", 24 + col * 177, 148 + r * 144, 167, 134, view="Main", key="btn%d" % b,
          cap="cap_b%d" % b, tsize=30, zoom_hide=col in ZOOM_COLS)
    c("PAR.zoom_screen", "PARAMETERS", "screen", 504, 148, 278, 278, view="Zoom")
    c("PAR.level", "PARAMETERS", "value_tile", 20, 452, 400, 166, view="Main", key="ql8", cap="cap_level")
    c("PAR.loadsave", "PARAMETERS", "button", 440, 452, 400, 166, view="Main", key="ld_open", cap="cap_loadsave", tsize=36)
    c("PAR.screen", "PARAMETERS", "button", 860, 452, 400, 166, view="Main", key="zoom", cap="cap_screen", tsize=36)
    # MIDI
    c("MID.pick_tray", "MIDI", "tray", 14, 4, 1252, 98, view="Main")
    for i, m in enumerate(MACHINES):
        c("MID.pick_" + m, "MIDI", "button", 24 + i * 232, 12, 222, 82, view="Main", key=m + "_sel", cap=m + "_chcap", tsize=36)
    c("MID.loadsave", "MIDI", "button", 956, 12, 300, 82, view="Main", key="ld_open", cap="cap_loadsave", tsize=32)
    c("MID.grid_tray", "MIDI", "tray", 14, 112, 1252, 512, view="Main")
    for n in range(16):
        r, col = divmod(n, 8)
        c("MID.ch%d" % (n + 1), "MIDI", "button", 24 + col * 155, 122 + r * 250, 145, 236, view="Main", key="ch_%d" % (n + 1),
          cap="cap_n%d" % (n + 1), tsize=72)
    # LOADER (its own page, and the panel LOAD / SAVE opens on the other three)
    for page in ("SCREENS", "PARAMETERS", "MIDI", "LOADER"):
        p = page[:3]
        v = "Loader" if page != "LOADER" else "Main"
        c(p + ".ld_tray", page, "tray", 14, 4, 690, 620, view=v)
        c(p + ".ld_path", page, "text_tile", 24, 12, 670, 60, view=v, key="ld_path", tsize=30)
        c(p + ".ld_rows", page, "list", 24, 84, 650, 532, view=v, key="ld_row", rows=7, th=68, gap=8, tsize=34)
        c(p + ".ld_scroll", page, "scroll", 684, 84, 14, 532, view=v, key="ld_sel")
        c(p + ".ld_tray2", page, "tray", 722, 4, 544, 620, view=v)
        for k, t in enumerate(["a", "b", "c", "d", "all"]):
            c(p + ".ld_t_" + t, page, "button", 732 + k * 106, 12, 98, 72, view=v, key="ld_t_" + t,
              cap="cap_" + (t if t != "all" else "all"), tsize=34 if t != "all" else 28)
        c(p + ".ld_fw", page, "button", 732, 96, 260, 72, view=v, key="ld_m_fw", cap="cap_fw", tsize=30)
        c(p + ".ld_set", page, "button", 1002, 96, 254, 72, view=v, key="ld_m_set", cap="cap_setups", tsize=30)
        c(p + ".ld_places", page, "button", 732, 180, 260, 72, view=v, key="ld_places", cap="cap_places", tsize=30)
        c(p + ".ld_up", page, "button", 1002, 180, 254, 72, view=v, key="ld_up", cap="cap_up", tsize=30)
        c(p + ".ld_load", page, "button", 732, 264, 260, 176, view=v, key="ld_load", cap="cap_load", tsize=44)
        c(p + ".ld_save", page, "button", 1002, 264, 254, 176, view=v, key="ld_save", cap="cap_save", tsize=44)
        c(p + ".ld_back", page, "button", 732, 452, 260, 164, view=v, key="ld_back", cap="cap_back", tsize=34)
        c(p + ".ld_newdir", page, "button", 1002, 452, 254, 164, view=v, key="ld_newdir", cap="cap_newdir", tsize=30)
    return L


PAGES = ["SCREENS", "PARAMETERS", "MIDI", "LOADER"]
VIEW_PARAM = {"SCREENS": "v1", "PARAMETERS": "v2", "MIDI": "v3", "LOADER": None}
VIEWS = {"SCREENS": ["Main", "Loader"], "PARAMETERS": ["Main", "Zoom", "Loader"], "MIDI": ["Main", "Loader"], "LOADER": ["Main"]}
QLINKS = {"SCREENS": ["ql%d" % i for i in range(1, 9)], "PARAMETERS": ["ql%d" % i for i in range(1, 9)],
          "MIDI": ["a_ch", "b_ch", "c_ch", "d_ch"], "LOADER": ["ld_sel"]}


def in_view(c, page, view):
    if c["page"] != page:
        return False
    if c["view"] == view:
        return True
    # the PARAMETERS main controls stay while SCREEN is on, except the buttons under the single screen
    return page == "PARAMETERS" and view == "Zoom" and c["view"] == "Main" and not c.get("zoom_hide")


# ================================================================================================ art (VARIANT style)
def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def shadow(im, box, r, off=5, blur=7, alpha=170):
    x0, y0, x1, y1 = box
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([x0, y0 + off, x1, y1 + off], r, fill=alpha)
    im.paste(Image.new("RGBA", im.size, (8, 7, 6, 255)), (0, 0), m.filter(ImageFilter.GaussianBlur(blur)))


def body(im, box, r, top, bot, edge, sel=False):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    g = Image.new("RGBA", (w, h))
    gd = ImageDraw.Draw(g)
    for y in range(h):
        gd.line([(0, y), (w, y)], fill=lerp(top, bot, y / max(1, h - 1)) + (255,))
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], r, fill=255)
    im.paste(g, (x0, y0), m)
    ImageDraw.Draw(im).rounded_rectangle([x0, y0, x1 - 1, y1 - 1], r, outline=edge, width=3 if sel else 2)
    hl = Image.new("L", (w, h), 0)
    ImageDraw.Draw(hl).rounded_rectangle([2, 2, w - 3, h - 3], max(1, r - 2), outline=130, width=2)
    cut = Image.new("L", (w, h), 0)
    ImageDraw.Draw(cut).rectangle([0, 0, w, h // 2], fill=255)
    hl = ImageChops.multiply(hl, cut).point(lambda v: v // 2)
    im.paste(Image.new("RGBA", (w, h), (255, 250, 240, 255)), (x0, y0), hl)


OFF_TOP, OFF_BOT, OFF_EDGE = (70, 67, 62), (44, 42, 38), (20, 19, 17, 255)
ON_TOP, ON_BOT = (86, 70, 118), (52, 38, 86)


def tile_png(w, h, on, path):
    """a button picture: the tile with its shadow, transparent around it (the button's w x h box)."""
    pad = 0
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    box = (pad + 1, pad + 1, w - 1, h - 6)
    shadow(im, box, 12, off=4, blur=4, alpha=150)
    if on:
        body(im, box, 12, ON_TOP, ON_BOT, ACC_RGB + (255,), True)
    else:
        body(im, box, 12, OFF_TOP, OFF_BOT, OFF_EDGE)
    im.save(path)


def overlay_png(w, h, on, path):
    """a hit plate over a two-line tile: off almost clear, on a purple wash with the accent edge"""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if on:
        d.rounded_rectangle([1, 1, w - 2, h - 7], 12, fill=ACC_RGB + (60,), outline=ACC_RGB + (255,), width=3)
    else:
        d.rounded_rectangle([1, 1, w - 2, h - 7], 12, fill=(255, 255, 255, 3))
    im.save(path)


def scroll_art(w, h, cap):
    """the loader's scroll bar: a dark recessed track (base) and a purple thumb (cap)"""
    name = "art/tiles/scroll_%s_%dx%d.png" % ("cap" if cap else "track", w, h)
    if cap:
        im = Image.new("RGBA", (w, 48), (0, 0, 0, 0))
        ImageDraw.Draw(im).rounded_rectangle([0, 0, w - 1, 47], w // 2, fill=ACC_RGB + (255,), outline=(220, 200, 255, 255))
    else:
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(im).rounded_rectangle([0, 0, w - 1, h - 1], w // 2, fill=(14, 13, 12, 255))
    im.save(os.path.join(ROOT, name))
    return name


def tray(im, box, r=16):
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([x0, y0 + 2, x1, y1 + 2], r, fill=(52, 49, 45, 255))
    d.rounded_rectangle([x0, y0, x1, y1], r, fill=(22, 21, 19, 255), outline=(14, 13, 12, 255), width=2)


def markers(im, tl):
    px = im.load()
    for k in range(4):
        px[k & 1, k >> 1] = tl[k] + (255,)
        px[W - 2 + (k & 1), H - 2 + (k >> 1)] = MARK_BR[k] + (255,)


def background(L, page, view, path):
    im = Image.new("RGBA", (W, H), BG + (255,))
    cs = [c for c in L if in_view(c, page, view)]
    for c in cs:
        if c["kind"] == "tray" and not c.get("hidden"):
            tray(im, (c["x"], c["y"], c["x"] + c["w"], c["y"] + c["h"]))
    for c in cs:
        if c.get("hidden"):
            continue
        box = (c["x"], c["y"], c["x"] + c["w"], c["y"] + c["h"])
        if c["kind"] in ("strip", "name_tile", "value_tile", "text_tile"):
            shadow(im, box, 12)
            body(im, box, 12, OFF_TOP, OFF_BOT, OFF_EDGE)
        elif c["kind"] == "screen":
            d = ImageDraw.Draw(im)
            d.rectangle([box[0] - 3, box[1] - 3, box[2] + 2, box[3] + 2], fill=(10, 10, 10, 255), outline=(60, 57, 52, 255), width=2)
        elif c["kind"] == "scroll":
            ImageDraw.Draw(im).rounded_rectangle(box, 6, fill=(14, 13, 12, 255))
    if page == "SCREENS" and view == "Main":
        markers(im, MARK_TL)
    if page == "PARAMETERS" and view == "Zoom":
        markers(im, MARK_TL2)
    im.convert("RGB").save(path)


# ================================================================================================ layout.conf
def conf_line(kind, **kw):
    parts = [kind]
    for k, v in kw.items():
        if v is None:
            continue
        if isinstance(v, str) and (" " in v or v == "" or k == "label"):
            parts.append('%s="%s"' % (k, v))
        else:
            parts.append("%s=%s" % (k, v))
    return " ".join(parts)


def text_fits(text, w, size):
    f = ImageFont.truetype(FONT, int(size))
    return f.getlength(text) <= w - 16


def build_conf(L, caps, tiles):
    out = ["# FM1EXXL layout. GENERATED by tools/gen.py from art/layout.json (the one placement file; panel editor exports it).",
           "# Look: VARIANT style, accent #b080f5. Text: Meta4MPCXXL sizes (tile rows >= 26 px bold).",
           "label_scale=1.7",
           "theme_bg=1f1d1b", "theme_panel=161513", "theme_line=0e0d0c", "theme_ink=" + INK, "theme_ink_dim=a8a49c",
           "theme_accent=" + ACC, "theme_accent_hi=c9a6ff", "theme_btn_on=" + ACC, "theme_tile_on=342256", "theme_lcd=0a0a0a",
           "theme_box=161513",
           "qlinks_track = " + ",".join(QLINKS["SCREENS"]), ""]
    problems = []
    for page in PAGES:
        out.append("[tab %s]" % page)
        vp = VIEW_PARAM[page]
        for view in VIEWS[page]:
            when = ("%s:%s" % (vp, view)) if vp else None
            out.append(conf_line("art", file="art/bg/%s_%s.png" % (page.lower(), view.lower()), x=0, y=Y_OFF, w=W, h=H,
                                 fit="stretch", when=when))
        for view in VIEWS[page]:
            when = ("%s:%s" % (vp, view)) if vp else None
            for c in [c for c in L if in_view(c, page, view) and not c.get("hidden")]:
                if vp and c["view"] != view and not (page == "PARAMETERS" and view == "Zoom"):
                    continue
                cx, cy = c["x"] + c["w"] // 2, c["y"] + Y_OFF + c["h"] // 2
                k = c["kind"]
                if k == "strip":   # name above, value below (the Q-Link's live name and value)
                    out.append(conf_line("readout", cx=cx, cy=c["y"] + Y_OFF + 34, w=c["w"] - 8, h=44, label="", key=c["name_key"],
                                         box=0, tsize=34, tweight=700, talign="center", tcolor=INK, when=when))
                    out.append(conf_line("readout", cx=cx, cy=c["y"] + Y_OFF + 80, w=c["w"] - 8, h=40, label="", key=c["key"],
                                         box=0, tsize=30, tweight=700, talign="center", tcolor=ACC, when=when))
                elif k == "name_tile":
                    out.append(conf_line("readout", cx=cx, cy=c["y"] + Y_OFF + 28, w=c["w"] - 12, h=42, label="", key=c["name_key"],
                                         box=0, tsize=28, tweight=700, talign="center", tcolor=INK, when=when))
                    out.append(conf_line("readout", cx=cx, cy=c["y"] + Y_OFF + 62, w=c["w"] - 12, h=34, label="", key=c["sub_key"],
                                         box=0, tsize=26, tweight=700, talign="center", tcolor=ACC, when=when))
                    tw, th = c["w"], c["h"]
                    out.append(conf_line("button", cx=cx, cy=cy, w=tw, h=th, label="", key=c["key"],
                                         img=tiles(tw, th, False, True), img_on=tiles(tw, th, True, True), when=when))
                elif k == "screen":
                    if c.get("key"):   # tap a screen: select that machine (the overlay draws over this plate)
                        out.append(conf_line("button", cx=cx, cy=cy, w=c["w"], h=c["h"], label="", key=c["key"],
                                             img=tiles(c["w"], c["h"], False, True), img_on=tiles(c["w"], c["h"], True, True), when=when))
                elif k == "value_tile":
                    out.append(conf_line("readout", cx=cx, cy=c["y"] + Y_OFF + c["h"] // 2 - 26, w=c["w"] - 12, h=48, label="",
                                         key=c["cap"], box=0, tsize=36, tweight=700, talign="center", tcolor=INK, when=when))
                    out.append(conf_line("readout", cx=cx, cy=c["y"] + Y_OFF + c["h"] // 2 + 26, w=c["w"] - 12, h=44, label="",
                                         key=c["key"], box=0, tsize=34, tweight=700, talign="center", tcolor=ACC, when=when))
                elif k == "text_tile":
                    out.append(conf_line("readout", cx=cx, cy=cy, w=c["w"] - 16, h=c["h"] - 10, label="", key=c["key"], box=0,
                                         tsize=c.get("tsize", 30), tweight=700, talign="center", tcolor=INK, when=when))
                elif k == "button":
                    cap = c["cap"]
                    if cap in caps and not text_fits(caps[cap], c["w"], c.get("tsize", 30)):
                        problems.append("%s: caption %r does not fit %d px at %s px" % (c["id"], caps[cap], c["w"], c.get("tsize")))
                    out.append(conf_line("button", cx=cx, cy=cy, w=c["w"], h=c["h"], label="", key=c["key"], get=cap,
                                         tsize=c.get("tsize", 30), tweight=700, tcolor=INK, talign="center",
                                         img=tiles(c["w"], c["h"], False), img_on=tiles(c["w"], c["h"], True), when=when))
                elif k == "list":
                    th, gap, rows = c["th"], c["gap"], c["rows"]
                    out.append(conf_line("list", x=c["x"], y=c["y"] + Y_OFF, w=c["w"], h=c["h"], cols=1, rows=rows, th=th, gap=gap,
                                         key=c["key"], img=tiles(c["w"], th, False), img_on=tiles(c["w"], th, True),
                                         tsize=c.get("tsize", 34), tweight=700, tcolor=INK, talign="center", when=when))
                elif k == "scroll":
                    sh = c["h"] - 40   # the slider's touch box is 34 px taller than its track (value text): keep it inside the page
                    out.append(conf_line("slider_v", cx=cx, cy=c["y"] + Y_OFF + sh // 2, w=c["w"], h=sh, label="", key=c["key"], ns=0, vs=1,
                                         bw=40, img=scroll_art(c["w"], sh, True), base=scroll_art(c["w"], sh, False), when=when))
        out.append('qlinks "%s" = %s' % (page, ",".join(QLINKS[page])))
        out.append("")
    return "\n".join(out), problems


# ================================================================================================ main
def main():
    os.chdir(ROOT)
    P, caps = params()
    cpath = os.path.join(ROOT, "art", "captions.json")   # caption changes exported from the panel editor
    if os.path.exists(cpath):
        caps.update({k: v for k, v in json.load(open(cpath)).items() if k in caps})
        for p in P:
            if p["key"] in caps:
                p["name"] = caps[p["key"]]
    lay_path = os.path.join(ROOT, "art", "layout.json")
    if not os.path.exists(lay_path):
        json.dump({"note": "FM1EXXL placement: page pixels (1280 x 628). Edit with the panel editor; tools/gen.py reads this.",
                   "controls": default_layout()}, open(lay_path, "w"), indent=1)
    L = json.load(open(lay_path))["controls"]
    json.dump({"name": "FM1EXXL", "params": P}, open("params.json", "w"), indent=1)
    keys = [p["key"] for p in P]
    with open("src/param_ids.h", "w") as f:
        f.write("/* GENERATED by tools/gen.py: parameter indices (the order of params.json) */\n#pragma once\nenum {\n")
        for i, k in enumerate(keys):
            f.write("    P_%s = %d,\n" % (k.upper(), i))
        f.write("    P_COUNT = %d\n};\nstatic const char *const PKEY[P_COUNT] = {\n" % len(keys))
        f.write(",\n".join('    "%s"' % k for k in keys) + "\n};\n")
        f.write("static const char *const PCAP[P_COUNT] = {\n")
        f.write(",\n".join('    %s' % (json.dumps(caps[k]) if k in caps else "0") for k in keys) + "\n};\n")
    os.makedirs("art/tiles", exist_ok=True)
    os.makedirs("art/bg", exist_ok=True)
    made = {}

    def tiles(w, h, on, clear=False):
        name = "art/tiles/%s_%dx%d_%s.png" % ("plate" if clear else "tile", w, h, "on" if on else "off")
        if name not in made:
            (overlay_png if clear else tile_png)(w, h, on, name)
            made[name] = 1
        return name
    for page in PAGES:
        for view in VIEWS[page]:
            background(L, page, view, "art/bg/%s_%s.png" % (page.lower(), view.lower()))
    conf, problems = build_conf(L, caps, tiles)
    open("layout.conf", "w").write(conf + "\n")
    with open("docs/layout_map.csv", "w") as f:
        f.write("id,page,view,kind,x,y,w,h,parameter,caption\n")
        for c in L:
            f.write("%s,%s,%s,%s,%d,%d,%d,%d,%s,%s\n" % (c["id"], c["page"], c["view"], c["kind"], c["x"], c["y"], c["w"], c["h"],
                                                          c.get("key", ""), caps.get(c.get("cap", ""), "")))
    # numbered overlays: every control's id on each page and view, to point at one ("move PAR.btn3 to 30,150")
    os.makedirs("docs/overlay", exist_ok=True)
    f_id = ImageFont.truetype(FONT, 15)
    for page in PAGES:
        for view in VIEWS[page]:
            im = Image.open("art/bg/%s_%s.png" % (page.lower(), view.lower())).convert("RGBA")
            d = ImageDraw.Draw(im)
            for c in L:
                if not in_view(c, page, view) or c["kind"] == "tray":
                    continue
                d.rectangle([c["x"], c["y"], c["x"] + c["w"] - 1, c["y"] + c["h"] - 1], outline=ACC_RGB + (255,), width=2)
                d.rectangle([c["x"] + 2, c["y"] + 2, c["x"] + 4 + f_id.getlength(c["id"]) + 4, c["y"] + 20], fill=(0, 0, 0, 200))
                d.text((c["x"] + 5, c["y"] + 3), c["id"], font=f_id, fill=(255, 255, 255, 255))
            im.convert("RGB").save("docs/overlay/%s_%s.png" % (page.lower(), view.lower()))
    print("params %d, controls %d, tiles %d" % (len(P), len(L), len(made)))
    for p in problems:
        print("TEXT FIT:", p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
