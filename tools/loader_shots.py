#!/usr/bin/env python3
"""docs/media/page_loader_main.png and page_loader_covers.png: the LOADER page drawn from the built skin (TUI.json and its
pictures), with example text in the readouts and, in COVERS, the cover flow drawn the way src/screens_ovl.c draws it.

  python3 tools/loader_shots.py <engines pack folder with FM1EXXL/covers>
"""
import json, math, os, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIN = os.path.join(ROOT, "build", "skin", "L'Cronx - VST - FM1EXXL", "Plugin Skins")
FONT = os.path.join(ROOT, "third_party", "mpc-vst-plugins", "tools", "html_art", "fonts", "TitilliumWeb-%s.ttf")
OUT = os.path.join(ROOT, "docs", "media")
LCD = 240


def load(name):
    return Image.open(os.path.join(SKIN, name)).convert("RGBA")


def text(im, box, s, style):
    x, y, w, h = box
    f = ImageFont.truetype(FONT % style["font"]["style"], int(style["font"]["height"]))
    c = style["colour"]
    col = tuple(int(c[i:i + 2], 16) for i in (2, 4, 6))
    d = ImageDraw.Draw(im)
    tw = d.textlength(s, font=f)
    asc, desc = f.getmetrics()
    d.text((x + (w - tw) / 2, y + (h - (asc + desc)) / 2), s, font=f, fill=col)


def page(view, vals, on):
    d = json.load(open(os.path.join(SKIN, "TUI.json")))["pageData"]
    defs = {e["key"]: e["value"] for e in d["componentDefinitions"]["localComponentDefinitions"]}
    keys = [p["key"] for p in json.load(open(os.path.join(ROOT, "params.json")))["params"]]
    vl = "Parameter %d" % keys.index("vl")
    tab = [t for t in d["tabs"] if t["tabName"] == "LOADER"][0]
    im = Image.new("RGBA", (1280, 628), (0, 0, 0, 255))
    for c in defs[tab["componentName"]]["componentsData"]:
        b = c["bounds"]
        vis = [h for h in b.get("additionalInvalidatingHandles", []) if h.startswith("IndexedEnabling/") and h.endswith(vl)]
        if vis and not any(h.split("/")[1] == str(view) for h in vis):
            continue
        x, y, w, h = map(int, b["bounds"].split())
        cd = c["componentData"]
        hm = {m["key"]: keys[int(m["value"].split()[1])] for m in c["handle remapping"]["map"]
              if m["value"].startswith("Parameter ")}
        if cd["type"] == "Image":
            im.alpha_composite(load(cd["data"]["image"]), (x, y))
            continue
        for sub in defs.get(cd["type"], {}).get("componentsData", []):
            sd = sub["componentData"]
            sx, sy, sw, sh = map(int, sub["bounds"]["bounds"].split())
            k = hm.get(sd["data"].get("handleName", ""))
            if sd["type"] == "Image":
                im.alpha_composite(load(sd["data"]["image"]), (x + sx, y + sy))
            elif sd["type"] == "Button":
                img = sd["data"]["onImage"] if k in on else sd["data"]["offImage"]
                if "hit" not in img:
                    im.alpha_composite(load(img), (x + sx, y + sy))
            elif sd["type"] == "Knob":
                strip = load(sd["data"]["filmStrip"])
                n = sd["data"]["numFrames"]
                fh = strip.height // n
                fr = min(n - 1, max(0, int(round(vals.get(k + ":norm", 0) * (n - 1)))))
                im.alpha_composite(strip.crop((0, fr * fh, strip.width, fr * fh + fh)), (x + sx, y + sy))
            elif sd["type"] == "Label" and k in vals and sd["data"]["textStyle"]["font"]["height"] > 2:
                text(im, (x + sx, y + sy, sw, sh), vals[k], sd["data"]["textStyle"])
    return im


def cover(path):
    if path and os.path.exists(path):
        c = Image.open(path).convert("RGB")
        s = min(c.size)
        return c.crop(((c.width - s) // 2, (c.height - s) // 2, (c.width + s) // 2, (c.height + s) // 2)).resize((LCD, LCD), Image.NEAREST)
    return Image.new("RGB", (LCD, LCD), (24, 22, 30))


def flow(box, covers, cur):
    """src/screens_ovl.c render_covers(), the flow at rest on entry cur"""
    bx, by, bw, bh = box
    land = Image.new("RGB", (bw, bh), (0x10, 0x0f, 0x12))
    px = land.load()
    S = min(bw - 64, bh * 45 // 100, LCD)
    mid = bh // 2
    pos = float(cur)
    for pas in (3, 2, 1, 0):
        for i in range(cur - 3, cur + 5):
            if i < 0 or i >= len(covers):
                continue
            dd = i - pos; a = abs(dd)
            ring = 0 if a < .5 else 1 if a < 1.5 else 2 if a < 2.5 else 3
            if ring != pas or a > 2.6:
                continue
            t1 = min(a, 1); t2 = 0 if a < 1 else a - 1
            w = S * (1 - .11 * t1 - .25 * t2); h = S * (1 - .61 * t1 - .19 * t2)
            off = (S * .5 + S * .39 * .5 + 8) * t1 + (S * .39 * .5 + S * .2 * .5 + 4) * t2
            cy = mid + int(-off if dd < 0 else off)
            inset = int(w * .13 * t1); dark = .45 * t1 + .25 * t2
            keep = int(256 * (1 - dark))
            src = cover(covers[i]).load()
            w, h = int(w), int(h)
            y0 = cy - h // 2
            for r in range(h):
                yy = y0 + r
                if yy < 0 or yy >= bh:
                    continue
                f = r / (h - 1) if h > 1 else 0
                ins = int(inset * ((1 - f) if dd < 0 else f))
                rw = w - 2 * ins
                if rw < 2:
                    continue
                x0 = bw // 2 - rw // 2
                sr = r * LCD // h
                for xx in range(rw):
                    X = x0 + xx
                    if 0 <= X < bw:
                        R, G, B = src[xx * LCD // rw, sr]
                        px[X, yy] = (R * keep >> 8, G * keep >> 8, B * keep >> 8)
            if ring == 0:
                d = ImageDraw.Draw(land)
                d.rectangle([bw // 2 - w // 2 - 4, cy - h // 2 - 4, bw // 2 - w // 2 + w + 3, cy - h // 2 + h + 3], outline=(0xb0, 0x80, 0xf5), width=4)
    return land


def meta(p):
    m = {}
    if os.path.exists(p):
        for line in open(p):
            if "=" in line:
                k, v = line.rstrip("\n").split("=", 1)
                m[k] = v
    return m


def main():
    pack = sys.argv[1]
    cdir = os.path.join(pack, "FM1EXXL", "covers")
    edir = os.path.join(pack, "FM1EXXL", "engines")
    stems = sorted(f[:-5] for f in os.listdir(edir) if f.endswith(".fm1x"))
    caps = {p["key"]: p["name"] for p in json.load(open(os.path.join(ROOT, "params.json")))["params"] if p["key"].startswith("cap_")}
    cur = stems.index("coralflower-0.7.1") if "coralflower-0.7.1" in stems else len(stems) // 3
    names = [meta(os.path.join(cdir, s + ".txt")).get("name", s.upper()) for s in stems]
    base = dict(caps)
    base.update({"ld_path": "USB > FM1EXXL > ENGINES", "cap_ldv": "COVERS", "ld_sel:norm": 1 - cur / (len(stems) - 1)})
    # LIST
    top = cur - 2
    v = dict(base)
    for r in range(7):
        i = top + r
        v["ld_row_%d" % (r + 1)] = ("* " if i == cur + 2 else "") + "%s %s" % (names[i], meta(os.path.join(cdir, stems[i] + ".txt")).get("version", ""))
    on = {"ld_row_3"}
    os.makedirs(OUT, exist_ok=True)
    page(0, v, on).convert("RGB").save(os.path.join(OUT, "page_loader_main.png"))
    # COVERS
    m = meta(os.path.join(cdir, stems[cur] + ".txt"))
    v = dict(base)
    v.update({"cap_ldv": "LIST", "ld_i_title": m.get("name", ""), "ld_i_ver": m.get("version", ""),
              "ld_i_auth": m.get("author", ""), "ld_i_lic": m.get("licence", ""), "ld_i_pos": "%d / %d" % (cur + 1, len(stems))})
    im = page(1, v, {"ld_star"})
    box = [int(x) for x in open(os.path.join(ROOT, "layout", "screens.txt")).read().split("covers ")[1].split()[:4]]
    covers = [os.path.join(cdir, s + ".png") for s in stems]
    im.paste(flow(box, covers, cur), (box[0], box[1]))
    im.convert("RGB").save(os.path.join(OUT, "page_loader_covers.png"))
    print("wrote page_loader_main.png and page_loader_covers.png")


if __name__ == "__main__":
    main()
