#!/usr/bin/env python3
"""FM1EXXL skin touch-up, run by gen_vst.py after the skin is built (vst.json "skin_post").

The Force's data wheel turns the control that has the focus. On the loader, every row, button and target tile could
take the focus away from the list, and then the wheel did nothing to the list (0.1.0). Here every loader control except
the list itself (ld_sel: its scroll bar) is set to never take the focus, so the wheel always scrolls the list.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main(skin_dir):
    keys = [p["key"] for p in json.load(open(os.path.join(ROOT, "params.json")))["params"]]
    loader = {"Parameter %d" % i for i, k in enumerate(keys) if k.startswith("ld_") and k != "ld_sel"}
    tui = os.path.join(skin_dir, "Plugin Skins", "TUI.json")
    d = json.load(open(tui))
    n = [0]

    def walk(o):
        if isinstance(o, dict):
            hr, b = o.get("handle remapping"), o.get("bounds")
            hm = hr.get("map", []) if isinstance(hr, dict) else []
            if isinstance(b, dict) and b.get("acceptsHWFocus") == "Yes" and any(m.get("value") in loader for m in hm):
                o["bounds"]["acceptsHWFocus"] = "No"
                n[0] += 1
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(d)
    json.dump(d, open(tui, "w"), indent=1)
    print("skin_post: %d loader controls no longer take the data wheel's focus" % n[0])
    # Q-Link pages: every tab's main page first, in tab order, then the extra Q-Link pages (SCREENS' SEL ENGINE). With SEL
    # ENGINE second in the list, the tabs after it can be matched one entry early (the 7th tab, LOADER, got the MIXER's
    # levels and pans: the first page's Q-Links). The Tab / SubTab numbers are unchanged.
    for name in ("Q-Links.json", "Q-Links - 8by1.json"):
        qp = os.path.join(skin_dir, "Plugin Skins", name)
        if not os.path.exists(qp):
            continue
        q = json.load(open(qp))
        for mode in ("Screen Mode Q-Links", "Program Mode Q-Links"):
            m = q.get(mode, {}).get("map")
            if isinstance(m, list) and m and isinstance(m[0], dict) and "Tab" in m[0]:
                m.sort(key=lambda e: (e.get("SubTab", 1) > 1, e.get("Tab", 0), e.get("SubTab", 1)))
        json.dump(q, open(qp, "w"), indent=1)
        print("skin_post: %s: Q-Link pages in tab order, extra pages last" % name)
    return 0 if n[0] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
