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
import re
import os
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
W, H, Y_OFF = 1280, 628, 86
FONT = os.path.join(ROOT, "art", "fonts", "TitilliumWeb-SemiBold.ttf")
BG = (31, 29, 27)
SCR_KEY = (6, 14, 4)   # the screens' holes: src/frame_hook.h FH_KEY (MPC 3 paints only into these, MPC's panels stay on top)
INK = "ece8e0"
ACC = "b080f5"
ACC_RGB = (176, 128, 245)
MACHINES = "abcd"
FW_BUTTONS = ["OCT -", "OCT +", "FX", "SEL", "ENV", "LFO", "EDIT", "GLO", "HOME", "SAVE", "ARP", "SEQ", "PLAY/STOP", "REC"]
# the FM-1 keyboard: 27 keys F3..G5, bit = semitone from F3. Top touch row = the black keys, the 16 pads = the white keys
BLACK = [1, 3, 5, 8, 10, 13, 15, 17, 20, 22, 25]
BLACK_NAMES = ["OP1", "OP2", "OP3", "OP4", "OP5", "OP6", "PIT", "GLO", "MONO", "POLY", "BAR"]
BLACK_GROUPS = [3, 2, 3, 2, 1]
WHITE = [0, 2, 4, 6, 7, 9, 11, 12, 14, 16, 18, 19, 21, 23, 24, 26]
QL_DEFAULT = ["KNOB 1", "KNOB 2", "KNOB 3", "KNOB 4", "SELECT", "MASTER", "PRESET", "ALGO"]
QL_KNOBS = [1, 2, 3, 4, 5, 7, 8]   # Q-Link 6 (MASTER) is the machine's level

# overlay markers (src/screens_ovl.c): 2 x 2 blocks at the page's top-left and bottom-right
MARK_TL = [(23, 7, 91), (91, 7, 23), (7, 91, 23), (23, 91, 7)]
MARK_TL2 = [(91, 61, 7), (7, 61, 91), (61, 91, 7), (91, 7, 61)]
# the machine pages with SCREEN on: one set per machine (A uses MARK_TL2), so the overlay knows whose screen to draw
MARK_ZOOM = [MARK_TL2, [(91, 61, 23), (23, 61, 91), (61, 91, 23), (91, 23, 91)], [(91, 91, 7), (7, 91, 61), (61, 7, 91), (7, 7, 91)],
             [(23, 91, 91), (91, 91, 23), (23, 23, 91), (61, 61, 7)]]
MARK_TL3 = [(61, 23, 91), (23, 61, 7), (91, 23, 61), (7, 91, 91)]   # MIXER: the overlay draws the four meters
MARK_COV = [(7, 23, 61), (61, 91, 91), (91, 61, 61), (23, 7, 23)]   # a loader in COVERS view: the overlay draws the covers
MARK_LDL = [(61, 7, 23), (23, 91, 61), (7, 61, 23), (91, 91, 61)]   # a loader in LIST view: nothing drawn, the overlay gives the wheel to the list
MARK_TAB = [(23, 61, 91), (91, 23, 23), (61, 91, 61), (7, 7, 61)]   # top right, LOADER tab only: Q-Link 1 scrolls the list there
MARK_BR = [(91, 23, 7), (7, 23, 91), (61, 7, 61), (7, 61, 61)]


# ================================================================================================ parameters
def params():
    P = []

    def add(**e):
        P.append(e)
    add(key="sel", name="Machine", options=["A", "B", "C", "D"], default=0, refresh_display=True)
    # every machine has its own block of parameters (the same order for A, B, C and D), so automation and MIDI learn
    # stay on that machine
    for mi, m in enumerate(MACHINES):
        M = m.upper()
        add(key=m + "_lvl", name=M + " LEVEL", min=0.0, max=1.0, default=0.8, dynamic_display=True,
            dynamic_name=True)   # says LIST while the LOADER tab is on screen (there every Q-Link scrolls the list)
        add(key=m + "_pan", name=M + " PAN", min=0.0, max=1.0, default=0.5, dynamic_display=True, dynamic_name=True)
        add(key=m + "_mute", name=M + " MUTE", options=["Off", "On"], default=0)
        add(key=m + "_solo", name=M + " SOLO", options=["Off", "On"], default=0)
        add(key=m + "_sel", name=M + " SELECT", options=["Off", "On"], default=1 if mi == 0 else 0)
        add(key=m + "_cap", name=M + " NAME", min=0.0, max=0.0, default=0.0, display="string")
        add(key=m + "_ver", name=M + " VERSION", min=0.0, max=0.0, default=0.0, display="string")
        add(key=m + "_play", name=M + " PLAYS", min=0.0, max=0.0, default=0.0, display="string")
        for i in QL_KNOBS:
            add(key="%s_ql%d" % (m, i), name="%s %s" % (M, QL_DEFAULT[i - 1]), min=0.0, max=1.0, default=0.5, dynamic_name=True,
                dynamic_display=True)
        for i in range(1, 9):
            add(key="%s_qn%d" % (m, i), name="%s Q-Link %d name" % (M, i), min=0.0, max=0.0, default=0.0, display="string")
        for b in range(14):
            add(key="%s_b%d" % (m, b), name="%s %s" % (M, FW_BUTTONS[b]), min=0.0, max=1.0, default=0.0, momentary=True,
                type="trigger")
        for k in range(27):
            add(key="%s_k%d" % (m, k), name="%s Key %d" % (M, k + 1), min=0.0, max=1.0, default=0.0, momentary=True, type="trigger")
        for k, n in [("go_ld", "Load Save"), ("go_zoom", "Screen"), ("go_keys", "Keys")]:
            add(key=m + "_" + k, name=M + " " + n, min=0.0, max=1.0, default=0.0, momentary=True, type="trigger",
                refresh_display=True)
        add(key=m + "_v", name=M + " view", options=["Main", "Zoom", "Keys", "Loader", "Covers"], default=0, refresh_display=True)
        # HOLD: tap it, then a button or key: that one stays pressed (a long press, or held while another is tapped)
        add(key=m + "_hold", name=M + " HOLD", options=["Off", "On"], default=0)
        add(key=m + "_holdcap", name=M + " HOLD text", min=0.0, max=0.0, default=0.0, display="string")
        add(key=m + "_name", name=M + " short name", min=0.0, max=0.0, default=0.0, display="string")
        add(key=m + "_unload", name=M + " Unload", min=0.0, max=1.0, default=0.0, momentary=True, type="trigger", refresh_display=True)
    add(key="v1", name="v1", options=["Main", "Loader", "Covers"], default=0, refresh_display=True)
    add(key="go_ld", name="Load Save", min=0.0, max=1.0, default=0.0, momentary=True, type="trigger", refresh_display=True)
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
    # the list cursor: one data-wheel click or Q-Link step = one row
    # 497 = the top row (2 short of the end, so the wheel always has room): the wheel turned right goes down the list, the bar follows the finger
    add(key="ld_sel", name="List", min=0.0, max=499.0, default=497.0, display="int", dynamic_display=True, nudge_pct=10,
        refresh_display=True)
    caps = {"cap_loadsave": "LOAD / SAVE", "cap_screen": "SCREEN", "cap_keys": "KEYS", "cap_level": "LEVEL",
            "cap_fw": "FIRMWARES", "cap_setups": "SETUPS", "cap_places": "PLACES", "cap_up": "UP", "cap_load": "LOAD",
            "cap_save": "SAVE", "cap_back": "BACK", "cap_newdir": "NEW FOLDER", "cap_all": "ALL", "cap_mute": "MUTE",
            "cap_solo": "SOLO", "cap_pan": "PAN", "cap_unload": "UNLOAD"}
    for b in range(14):
        caps["cap_b%d" % b] = FW_BUTTONS[b]
    for i, k in enumerate(BLACK):
        caps["cap_k%d" % k] = BLACK_NAMES[i]
    for i, k in enumerate(WHITE):
        caps["cap_k%d" % k] = str(i + 1)
    for m in MACHINES:
        caps["cap_" + m] = m.upper()
        caps["cap_%s_lvl" % m] = m.upper() + " LEVEL"
        caps["cap_%s_pan" % m] = m.upper() + " PAN"
    for k, v in caps.items():
        add(key=k, name=v, min=0.0, max=0.0, default=0.0, display="string", poll=False)
    # SCREENS' second Q-Link page: the selected machine's 8 controls (KNOB 1-4, SELECT, MASTER, PRESET, ALGO). They follow
    # the selection; names and values are the machine's own. Appended at the end (params.lock: never insert mid-list).
    for i in range(1, 9):
        add(key="e_ql%d" % i, name="SEL " + QL_DEFAULT[i - 1], min=0.0, max=1.0, default=0.8 if i == 6 else 0.5,
            dynamic_name=True, dynamic_display=True)
    for i in range(1, 9):
        add(key="e_qn%d" % i, name="SEL Q-Link %d name" % i, min=0.0, max=0.0, default=0.0, display="string")
    # 0.1.6: the loader's COVERS view (the firmwares' own screens as covers, flipped with the wheel) and favourites
    add(key="vl", name="Loader view", options=["Main", "Covers"], default=0, refresh_display=True)
    for k, n in [("ld_cov", "Covers / List"), ("ld_favf", "Favourites only"), ("ld_star", "Favourite")]:
        add(key=k, name=n, min=0.0, max=1.0, default=0.0, momentary=True, type="trigger", refresh_display=True)
    for k, n in [("cap_ldv", "View"), ("ld_i_title", "Name"), ("ld_i_ver", "Version"), ("ld_i_auth", "Author"),
                 ("ld_i_lic", "Licence"), ("ld_i_pos", "Position")]:
        add(key=k, name=n, min=0.0, max=0.0, default=0.0, display="string")
    for k, v in [("cap_fav", "FAV"), ("cap_favourite", "FAVOURITE")]:
        caps[k] = v
        add(key=k, name=v, min=0.0, max=0.0, default=0.0, display="string", poll=False)
    return P, caps


def ql_key(m, i):
    """the parameter on a machine's Q-Link i (1..8): 6 is MASTER, the machine's level"""
    return "%s_lvl" % m if i == 6 else "%s_ql%d" % (m, i)


# ================================================================================================ placement (default = the render)
def page_of(m):
    return m.upper()


def default_layout():
    L = []

    def c(id_, page, kind, x, y, w, h, views=("Main",), **kw):
        d = dict(id=id_, page=page, kind=kind, x=x, y=y, w=w, h=h, views=list(views))
        d.update(kw)
        L.append(d)
    # SCREENS: the four screens; the Q-Links are the four levels and pans
    c("SCR.strip", "SCREENS", "tray", 14, 6, 1252, 122)
    for i, m in enumerate(MACHINES):
        c("SCR.q%d" % (i + 1), "SCREENS", "strip", 22 + i * 155, 14, 143, 106, key=m + "_lvl", name_key="cap_%s_lvl" % m)
        c("SCR.q%d" % (i + 5), "SCREENS", "strip", 22 + (i + 4) * 155, 14, 143, 106, key=m + "_pan", name_key="cap_%s_pan" % m)
    c("SCR.tray", "SCREENS", "tray", 14, 138, 1252, 418)
    for k, m in enumerate(MACHINES):
        x = 25 + k * 313
        c("SCR.screen_" + m, "SCREENS", "screen", x, 150, 300, 300, key=m + "_sel")
        c("SCR.tile_" + m, "SCREENS", "name_tile", x, 462, 300, 86, key=m + "_sel", name_key=m + "_cap", sub_key=m + "_ver")
    c("SCR.loadsave", "SCREENS", "button", 20, 566, 1240, 52, key="go_ld", cap="cap_loadsave", tsize=32)
    # one page per machine, all alike: the FM-1's eight controls, its 14 buttons, its keyboard, its own parameters
    for m in MACHINES:
        page = page_of(m)
        p = m.upper()
        vs = ("Main", "Zoom", "Keys")
        c(p + ".strip", page, "tray", 14, 6, 1252, 122, vs)
        for i in range(1, 9):
            c("%s.q%d" % (p, i), page, "strip", 22 + (i - 1) * 155, 14, 143, 106, vs, key=ql_key(m, i), name_key="%s_qn%d" % (m, i))
        pv = ("Main", "Zoom")
        c(p + ".tray", page, "tray", 14, 138, 1252, 298, pv)
        c(p + ".b0", page, "button", 24, 148, 150, 134, pv, key=m + "_b0", cap="cap_b0", tsize=32)
        c(p + ".b1", page, "button", 24, 292, 150, 134, pv, key=m + "_b1", cap="cap_b1", tsize=32)
        for r in range(2):
            for col in range(6):
                b = 2 + r * 6 + col
                hide = col in (2, 3)   # under the machine's screen while SCREEN is on
                c("%s.b%d" % (p, b), page, "button", 190 + col * 178, 148 + r * 144, 168, 134, ("Main",) if hide else pv,
                  key="%s_b%d" % (m, b), cap="cap_b%d" % b, tsize=30 if b == 12 else 32)
        c(p + ".zoom_screen", page, "screen", 580, 148, 278, 278, ("Zoom",))
        # the machine's own firmware screen, always on its page (bigger than on SCREENS); place and size it in the editor
        c(p + ".fwscreen", page, "screen", 490, 150, 300, 300, ("Main",))
        # bottom row: the machine (tap: the Force's pads play it), LEVEL, HOLD, KEYS, LOAD / SAVE, SCREEN
        c(p + ".play", page, "name_tile", 20, 452, 200, 166, pv, key=m + "_sel", name_key=m + "_name", sub_key=m + "_ver")
        c(p + ".level", page, "value_tile", 228, 452, 200, 166, pv, key=m + "_lvl", cap="cap_level")
        c(p + ".hold", page, "button", 436, 452, 200, 166, pv, key=m + "_hold", cap=m + "_holdcap", tsize=32)
        c(p + ".keys", page, "button", 644, 452, 200, 166, pv, key=m + "_go_keys", cap="cap_keys", tsize=36)
        c(p + ".loadsave", page, "button", 852, 452, 200, 166, pv, key=m + "_go_ld", cap="cap_loadsave", tsize=30)
        c(p + ".screen", page, "button", 1060, 452, 200, 166, pv, key=m + "_go_zoom", cap="cap_screen", tsize=36)
        # KEYS view: the FM-1 keyboard. Top: the touch row (the black keys), bottom: the 16 pads (the white keys)
        kv = ("Keys",)
        c(p + ".ktray1", page, "tray", 14, 138, 1252, 192, kv)
        x, n = 24, 0
        for g in BLACK_GROUPS:
            for _ in range(g):
                k = BLACK[n]
                c("%s.k%d" % (p, k), page, "button", x, 150, 91, 168, kv, key="%s_k%d" % (m, k), cap="cap_k%d" % k, tsize=26)
                x += 97
                n += 1
            x += 10
        c(p + ".khold", page, "button", 1136, 150, 120, 80, kv, key=m + "_hold", cap=m + "_holdcap", tsize=26)
        c(p + ".kback", page, "button", 1136, 238, 120, 80, kv, key=m + "_go_keys", cap="cap_back", tsize=32)
        c(p + ".ktray2", page, "tray", 14, 342, 1252, 282, kv)
        for i, k in enumerate(WHITE):
            c("%s.k%d" % (p, k), page, "button", 24 + i * 77, 352, 70, 262, kv, key="%s_k%d" % (m, k), cap="cap_k%d" % k, tsize=28)
    # MIXER: one channel per machine
    c("MIX.tray", "MIXER", "tray", 14, 6, 1252, 618)
    for k, m in enumerate(MACHINES):
        x0 = 24 + k * 310
        c("MIX.name_" + m, "MIXER", "button", x0, 14, 300, 80, key=m + "_sel", cap=m + "_cap", tsize=28)
        c("MIX.panv_" + m, "MIXER", "value_tile", x0, 92, 300, 38, key=m + "_pan", cap="cap_pan", inline=True)
        c("MIX.pan_" + m, "MIXER", "pan", x0 + 10, 134, 280, 40, key=m + "_pan")
        c("MIX.fader_" + m, "MIXER", "fader", x0 + 44, 212, 92, 300, key=m + "_lvl")
        # the meter is drawn live by the screens overlay (layout/screens.txt "meters"), not by a parameter, so nothing is
        # recorded as automation; the skin draws its empty slot
        c("MIX.meter_" + m, "MIXER", "meter", x0 + 160, 212, 30, 300)
        c("MIX.mute_" + m, "MIXER", "button", x0 + 204, 212, 92, 146, key=m + "_mute", cap="cap_mute", tsize=26)
        c("MIX.solo_" + m, "MIXER", "button", x0 + 204, 366, 92, 146, key=m + "_solo", cap="cap_solo", tsize=26)
        c("MIX.level_" + m, "MIXER", "value_tile", x0, 532, 300, 84, key=m + "_lvl", cap="cap_level", inline=True)
    # LOADER (its own page, and LOAD / SAVE opens it over SCREENS and the machine pages)
    for page in ["SCREENS"] + [page_of(m) for m in MACHINES] + ["LOADER"]:
        p = page[:3] if page in ("SCREENS", "LOADER") else page[-1]
        v1 = ("Loader",) if page != "LOADER" else ("Main",)
        vc = ("Covers",)
        v = v1 + vc
        c(p + ".ld_tray", page, "tray", 14, 4, 690, 620, v)
        c(p + ".ld_path", page, "text_tile", 24, 12, 408, 60, v, key="ld_path", tsize=28)
        c(p + ".ld_cov", page, "button", 440, 12, 124, 60, v, key="ld_cov", cap="cap_ldv", tsize=28)
        c(p + ".ld_favf", page, "button", 572, 12, 122, 60, v, key="ld_favf", cap="cap_fav", tsize=28)
        c(p + ".ld_rows", page, "list", 24, 84, 640, 532, v1, key="ld_row", rows=7, th=68, gap=8, tsize=34)
        c(p + ".ld_scroll", page, "scroll", 670, 84, 30, 532, v, key="ld_sel")
        # COVERS: the overlay draws the covers in the dark box on the left (layout/screens.txt "covers"); the rest is the skin's
        c(p + ".ld_covbox", page, "screen", 30, 84, 300, 532, vc)
        c(p + ".ld_i_title", page, "readout", 342, 280, 318, 64, vc, key="ld_i_title", tsize=44, ink=True)
        c(p + ".ld_i_ver", page, "readout", 342, 108, 318, 48, vc, key="ld_i_ver", tsize=34)
        c(p + ".ld_i_auth", page, "readout", 342, 164, 318, 46, vc, key="ld_i_auth", tsize=30, dim=True)
        c(p + ".ld_i_lic", page, "readout", 342, 216, 318, 46, vc, key="ld_i_lic", tsize=30, dim=True)
        c(p + ".ld_star", page, "button", 352, 352, 300, 72, vc, key="ld_star", cap="cap_favourite", tsize=30)
        c(p + ".ld_i_pos", page, "readout", 342, 452, 318, 46, vc, key="ld_i_pos", tsize=28, dim=True)
        c(p + ".ld_tray2", page, "tray", 722, 4, 544, 620, v)
        for k, t in enumerate(["a", "b", "c", "d", "all"]):
            c(p + ".ld_t_" + t, page, "button", 732 + k * 106, 12, 98, 72, v, key="ld_t_" + t, cap="cap_" + t,
              tsize=34 if t != "all" else 28)
        c(p + ".ld_fw", page, "button", 732, 96, 260, 72, v, key="ld_m_fw", cap="cap_fw", tsize=30)
        c(p + ".ld_set", page, "button", 1002, 96, 254, 72, v, key="ld_m_set", cap="cap_setups", tsize=30)
        c(p + ".ld_places", page, "button", 732, 180, 260, 72, v, key="ld_places", cap="cap_places", tsize=30)
        c(p + ".ld_up", page, "button", 1002, 180, 254, 72, v, key="ld_up", cap="cap_up", tsize=30)
        c(p + ".ld_load", page, "button", 732, 264, 260, 176, v, key="ld_load", cap="cap_load", tsize=44)
        c(p + ".ld_save", page, "button", 1002, 264, 254, 176, v, key="ld_save", cap="cap_save", tsize=44)
        c(p + ".ld_back", page, "button", 732, 452, 260, 164, v, key="ld_back", cap="cap_back", tsize=34)
        c(p + ".ld_newdir", page, "button", 1002, 452, 254, 164, v, key="ld_newdir", cap="cap_newdir", tsize=30)
    return L


PAGES = ["SCREENS"] + [page_of(m) for m in MACHINES] + ["MIXER", "LOADER"]
VIEW_PARAM = dict({"SCREENS": "v1", "MIXER": None, "LOADER": "vl"}, **{page_of(m): m + "_v" for m in MACHINES})
VIEWS = dict({"SCREENS": ["Main", "Loader", "Covers"], "MIXER": ["Main"], "LOADER": ["Main", "Covers"]},
             **{page_of(m): ["Main", "Keys", "Loader", "Covers"] for m in MACHINES})   # the machine's screen is always on Main
# SCREENS has two Q-Link pages: levels and pans, then the selected machine's engine controls
SCREENS_QL2 = ("SEL ENGINE", ["e_ql%d" % i for i in range(1, 9)])
QLINK_TITLE = {"SCREENS": "SCREENS"}
QLINKS = dict({"SCREENS": [m + "_lvl" for m in MACHINES] + [m + "_pan" for m in MACHINES],
               "MIXER": [m + "_lvl" for m in MACHINES] + [m + "_pan" for m in MACHINES], "LOADER": ["ld_sel"]},
              **{page_of(m): [ql_key(m, i) for i in range(1, 9)] for m in MACHINES})
# the loader's controls never take the data wheel's focus, so the wheel always moves the list (ld_sel)
WHEEL_ONLY = "ld_sel"


def in_view(c, page, view):
    return c["page"] == page and view in c.get("views", [c.get("view", "Main")])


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
            d.rectangle([box[0], box[1], box[2] - 1, box[3] - 1], fill=SCR_KEY + (255,))
        elif c["kind"] == "meter":   # the MIXER meters are painted here too (over the hole colour)
            ImageDraw.Draw(im).rectangle([box[0], box[1], box[2] - 1, box[3] - 1], fill=SCR_KEY + (255,))
        elif c["kind"] == "scroll":
            ImageDraw.Draw(im).rounded_rectangle(box, 6, fill=(14, 13, 12, 255))
    if page == "SCREENS" and view == "Main":
        markers(im, MARK_TL)
    if page in ("A", "B", "C", "D") and view == "Main":   # the overlay draws this machine's screen in its box
        markers(im, MARK_ZOOM["ABCD".index(page)])
    if page == "MIXER":
        markers(im, MARK_TL3)
    if view == "Covers":
        markers(im, MARK_COV)
    elif view == "Loader" or (page == "LOADER" and view == "Main"):
        markers(im, MARK_LDL)
    if page == "LOADER":   # top right: the LOADER tab itself (MPC gives it the first page's Q-Links)
        px = im.load()
        for k in range(4):
            px[W - 2 + (k & 1), k >> 1] = MARK_TAB[k] + (255,)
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


def two_lines(text, w, h, size):
    """split a caption at the space nearest its middle when both halves fit the tile at this size; else None"""
    words = text.split(" ")
    best = None
    for i in range(1, len(words)):
        a, b = " ".join(words[:i]), " ".join(words[i:])
        if text_fits(a, w, size) and text_fits(b, w, size) and h >= size * 2.6:
            d = abs(len(a) - len(b)) + (100 if b.startswith("/") else 0)   # "LOAD /" + "SAVE", not "LOAD" + "/ SAVE"
            if best is None or d < best[0]:
                best = (d, (a, b))
    return best[1] if best else None


def baked_caption(w, h, on, lines, size, tiles):
    """the tile picture with a fixed two-line caption drawn on it (Titillium, the Meta4 size it was given)"""
    base = Image.open(os.path.join(ROOT, tiles(w, h, on))).convert("RGBA")
    d = ImageDraw.Draw(base)
    f = ImageFont.truetype(FONT, int(size))
    lh = size * 1.12
    y0 = h / 2 - lh / 2
    for i, t in enumerate(lines):
        d.text((w / 2, y0 + i * lh), t, font=f, fill="#" + INK, anchor="mm")
    name = "art/tiles/cap_%dx%d_%s_%s.png" % (w, h, "_".join(re.sub("[^A-Za-z0-9]", "", t) for t in lines), "on" if on else "off")
    base.save(os.path.join(ROOT, name))
    return name


def fader_art(w, h):
    cap = "art/tiles/fader_cap_%dx44.png" % w
    im = Image.new("RGBA", (w, 44), (0, 0, 0, 0))
    shadow(im, (2, 2, w - 2, 38), 8, off=3, blur=3, alpha=160)
    body(im, (2, 2, w - 2, 38), 8, OFF_TOP, OFF_BOT, OFF_EDGE)
    ImageDraw.Draw(im).line([(14, 20), (w - 14, 20)], fill=ACC_RGB + (255,), width=4)
    im.save(os.path.join(ROOT, cap))
    base = "art/tiles/fader_slot_%dx%d.png" % (w, h)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle([w // 2 - 8, 0, w // 2 + 8, h - 1], 8, fill=(14, 13, 12, 255))
    im.save(os.path.join(ROOT, base))
    return cap, base


def pan_art(w, h):
    cap = "art/tiles/pan_cap_%d.png" % h
    im = Image.new("RGBA", (40, h), (0, 0, 0, 0))
    shadow(im, (2, 2, 38, h - 6), 8, off=3, blur=3, alpha=160)
    body(im, (2, 2, 38, h - 6), 8, OFF_TOP, OFF_BOT, OFF_EDGE)
    ImageDraw.Draw(im).line([(20, 8), (20, h - 12)], fill=ACC_RGB + (255,), width=4)
    im.save(os.path.join(ROOT, cap))
    base = "art/tiles/pan_slot_%dx%d.png" % (w, h)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, h // 2 - 7, w - 1, h // 2 + 7], 7, fill=(14, 13, 12, 255))
    d.line([(w // 2, h // 2 - 12), (w // 2, h // 2 + 12)], fill=(90, 86, 80, 255), width=2)
    im.save(os.path.join(ROOT, base))
    return cap, base


def meter_art(w, h, frames=40):
    """a filmstrip: frame i lit to i/(frames-1), bottom up, accent with a red top"""
    name = "art/tiles/meter_%dx%d_%d.png" % (w, h, frames)
    im = Image.new("RGBA", (w, h * frames), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for f in range(frames):
        y0 = f * h
        d.rounded_rectangle([0, y0, w - 1, y0 + h - 1], 6, fill=(14, 13, 12, 255))
        top = int(h - (h - 8) * f / (frames - 1))
        for y in range(h - 6, top, -7):
            col = (230, 90, 90, 255) if y < h * 0.18 else ACC_RGB + (255,)
            d.rectangle([5, y0 + y - 3, w - 6, y0 + y], fill=col)
    im.save(os.path.join(ROOT, name))
    return name, frames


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
                cx, cy = c["x"] + c["w"] // 2, c["y"] + Y_OFF + c["h"] // 2
                k = c["kind"]
                if k == "strip" and page == "SCREENS" and c["id"].startswith("SCR.q"):
                    # the same strip slot on both Q-Link pages: levels / pans, then the selected engine's Q-Link
                    i = int(c["id"][5:])
                    for bank, key, nk in ((QLINK_TITLE["SCREENS"], c["key"], c["name_key"]),
                                          (SCREENS_QL2[0], "e_ql%d" % i, "e_qn%d" % i)):
                        out.append(conf_line("readout", cx=cx, cy=c["y"] + Y_OFF + int(c["h"] * 0.31), w=c["w"] - 8, h=40, label="",
                                             key=nk, box=0, tsize=34 if c["h"] >= 96 else 30, tweight=700, talign="center",
                                             tcolor=INK, banks=bank, when=when))
                        out.append(conf_line("readout", cx=cx, cy=c["y"] + Y_OFF + int(c["h"] * 0.73), w=c["w"] - 8, h=36, label="",
                                             key=key, box=0, tsize=30 if c["h"] >= 96 else 28, tweight=700, talign="center",
                                             tcolor=ACC, banks=bank, when=when))
                    continue
                if k == "strip":   # name over value, placed by the tile's own height
                    big = c["h"] >= 96
                    out.append(conf_line("readout", cx=cx, cy=c["y"] + Y_OFF + int(c["h"] * 0.31), w=c["w"] - 8, h=40, label="",
                                         key=c["name_key"], box=0, tsize=34 if big else 30, tweight=700, talign="center", tcolor=INK, when=when))
                    out.append(conf_line("readout", cx=cx, cy=c["y"] + Y_OFF + int(c["h"] * 0.73), w=c["w"] - 8, h=36, label="",
                                         key=c["key"], box=0, tsize=30 if big else 28, tweight=700, talign="center", tcolor=ACC, when=when))
                elif k == "name_tile":
                    out.append(conf_line("readout", cx=cx, cy=c["y"] + Y_OFF + c["h"] // 2 - 16, w=c["w"] - 12, h=42, label="", key=c["name_key"],
                                         box=0, tsize=28, tweight=700, talign="center", tcolor=INK, when=when))
                    out.append(conf_line("readout", cx=cx, cy=c["y"] + Y_OFF + c["h"] // 2 + 20, w=c["w"] - 12, h=34, label="", key=c["sub_key"],
                                         box=0, tsize=26, tweight=700, talign="center", tcolor=ACC, when=when))
                    out.append(conf_line("button", cx=cx, cy=cy, w=c["w"], h=c["h"], label="", key=c["key"],
                                         img=tiles(c["w"], c["h"], False, True), img_on=tiles(c["w"], c["h"], True, True), when=when))
                elif k == "screen":
                    if c.get("key"):
                        out.append(conf_line("button", cx=cx, cy=cy, w=c["w"], h=c["h"], label="", key=c["key"],
                                             img=tiles(c["w"], c["h"], False, True), img_on=tiles(c["w"], c["h"], True, True), when=when))
                elif k == "value_tile":
                    if c.get("inline"):
                        out.append(conf_line("readout", cx=c["x"] + c["w"] // 2 - 50, cy=cy, w=c["w"] // 2, h=44, label="", key=c["cap"],
                                             box=0, tsize=30, tweight=700, talign="center", tcolor=INK, when=when))
                        out.append(conf_line("readout", cx=c["x"] + c["w"] - 70, cy=cy, w=120, h=44, label="", key=c["key"],
                                             box=0, tsize=30, tweight=700, talign="center", tcolor=ACC, when=when))
                    else:
                        out.append(conf_line("readout", cx=cx, cy=c["y"] + Y_OFF + c["h"] // 2 - 26, w=c["w"] - 12, h=48, label="",
                                             key=c["cap"], box=0, tsize=36, tweight=700, talign="center", tcolor=INK, when=when))
                        out.append(conf_line("readout", cx=cx, cy=c["y"] + Y_OFF + c["h"] // 2 + 26, w=c["w"] - 12, h=44, label="",
                                             key=c["key"], box=0, tsize=34, tweight=700, talign="center", tcolor=ACC, when=when))
                elif k == "text_tile":
                    out.append(conf_line("readout", cx=cx, cy=cy, w=c["w"] - 16, h=c["h"] - 10, label="", key=c["key"], box=0,
                                         tsize=c.get("tsize", 30), tweight=700, talign="center", tcolor=INK, when=when))
                elif k == "readout":
                    col = INK if c.get("ink") else "a8a49c" if c.get("dim") else ACC
                    out.append(conf_line("readout", cx=cx, cy=cy, w=c["w"], h=c["h"], label="", key=c["key"], box=0,
                                         tsize=c.get("tsize", 30), tweight=700, talign="center", tcolor=col, when=when))
                elif k == "button":
                    cap = c["cap"]
                    if cap in caps and not text_fits(caps[cap], c["w"], c.get("tsize", 30)):
                        two = two_lines(caps[cap], c["w"], c["h"], c.get("tsize", 30))
                        if two:
                            imgs = [baked_caption(c["w"], c["h"], on, two, c.get("tsize", 30), tiles) for on in (False, True)]
                            out.append(conf_line("button", cx=cx, cy=cy, w=c["w"], h=c["h"], label="", key=c["key"],
                                                 img=imgs[0], img_on=imgs[1], when=when))
                            continue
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
                    sh = c["h"] - 40
                    out.append(conf_line("slider_v", cx=cx, cy=c["y"] + Y_OFF + sh // 2, w=c["w"], h=sh, label="", key=c["key"], ns=0,
                                         vs=1, bw=48, img=scroll_art(c["w"], sh, True), base=scroll_art(c["w"], sh, False), when=when))
                elif k == "fader":
                    capi, base = fader_art(c["w"], c["h"])
                    out.append(conf_line("slider_v", cx=cx, cy=cy, w=c["w"], h=c["h"], label="", key=c["key"], ns=0, vs=1,
                                         bw=c["w"] + 8, img=capi, base=base, when=when))
                elif k == "pan":
                    capi, base = pan_art(c["w"], c["h"])
                    out.append(conf_line("slider_h", cx=cx, cy=cy, w=c["w"], h=c["h"], label="", key=c["key"], ns=0, vs=1,
                                         bw=c["w"], img=capi, base=base, when=when))
        out.append('qlinks "%s" = %s' % (page, ",".join(QLINKS[page])))
        if page == "SCREENS":
            out.append('qlinks "%s" = %s' % (SCREENS_QL2[0], ",".join(SCREENS_QL2[1])))
        out.append("")
    return "\n".join(out), problems


def machine_pages_from_a(L):
    """one machine page layout: A's controls, copied to B, C and D (ids, pages and each machine's own parameters)"""
    A = [c for c in L if c["page"] == "A"]
    out = [c for c in L if c["page"] not in ("B", "C", "D")]
    for m in "bcd":
        M = m.upper()
        for c in A:
            d = json.loads(json.dumps(c))
            d["id"] = M + c["id"][1:]
            d["page"] = M
            for k in ("key", "name_key", "sub_key", "cap"):
                if isinstance(d.get(k), str) and d[k].startswith("a_"):
                    d[k] = m + d[k][1:]
            out.append(d)
    return out


def write_screens_txt(L):
    """layout/screens.txt: the overlay's boxes, from the layout (the SCREENS strip, machine A's screen, the MIXER meters)"""
    fw = next((c for c in L if c["id"] == "A.fwscreen"), None)
    p = os.path.join(ROOT, "layout", "screens.txt")
    t = open(p).read()
    if fw:
        t = re.sub(r"(?m)^zoom .*$", "zoom %d %d %d %d" % (fw["x"], fw["y"], fw["w"], fw["h"]), t)
    cb = next((c for c in L if c["id"] == "LOA.ld_covbox"), None)   # the loader's COVERS column (the same on every page)
    if cb:
        line = "covers %d %d %d %d" % (cb["x"], cb["y"], cb["w"], cb["h"])
        t = re.sub(r"(?m)^covers .*$", line, t) if re.search(r"(?m)^covers ", t) else t.rstrip("\n") + "\n" + line + "\n"
    sb = next((c for c in L if c["id"] == "LOA.ld_scroll"), None)   # the list's scroll bar: the overlay taps it so the wheel scrolls
    if sb:
        line = "scroll %d %d %d %d" % (sb["x"], sb["y"], sb["w"], sb["h"])
        t = re.sub(r"(?m)^scroll .*$", line, t) if re.search(r"(?m)^scroll ", t) else t.rstrip("\n") + "\n" + line + "\n"
    open(p, "w").write(t)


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
    L = [c for c in json.load(open(lay_path))["controls"] if not c.get("deleted")]   # deleted in the editor: gone
    L = machine_pages_from_a(L)
    write_screens_txt(L)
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
            f.write("%s,%s,%s,%s,%d,%d,%d,%d,%s,%s\n" % (c["id"], c["page"], "|".join(c.get("views", ["Main"])), c["kind"], c["x"], c["y"], c["w"], c["h"],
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
