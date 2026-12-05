#!/usr/bin/env python3
"""FM1EXXL release files.   python3 tools/package.py <version>      (after ./build.sh)

  dist/FM1EXXL-<version>-mpc-armv7.zip           the plugin (the wrapper's release.py: install.sh, uninstall.sh, INSTALL.md,
                                                 mpc-plugin.json), catalog-checked; install.sh / uninstall.sh must pass sh -n
  dist/FM1EXXL-engines-<version>-mpc-armv7.zip   the engines pack: FM1EXXL/engines/*.fm1x, credits and licences;
                                                 unzip it to the top of a USB drive or SD card (or into the plugin folder)
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import zipfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
MPC = os.path.join(ROOT, "third_party", "mpc-vst-plugins", "tools")
NAME = "L'Cronx - VST - FM1EXXL"
GROUPS = [("A-C", "ABC"), ("D-G", "DEFG"), ("H-L", "HIJKL"), ("M-O", "MNO"), ("P-S", "PQRS"), ("T-Z", "TUVWXYZ0123456789")]


def run(cmd):
    print("$", " ".join(cmd))
    subprocess.run(cmd, check=True, cwd=ROOT)


def group_of(name):
    for g, letters in GROUPS:
        if name[:1].upper() in letters:
            return g
    return "T-Z"


def main():
    ver = sys.argv[1]
    dist = os.path.join(ROOT, "dist")
    os.makedirs(dist, exist_ok=True)
    zip_core = os.path.join(dist, "FM1EXXL-%s-mpc-armv7.zip" % ver)
    if os.path.exists(zip_core):
        os.remove(zip_core)
    run([sys.executable, os.path.join(MPC, "release.py"), "--so", "build/arm/fm1exxl.so", "--skin", "build/skin/" + NAME,
         "--entry", "build/pluginlist-entry.xml", "--version", ver, "--extra", "layout/screens.txt:fm1exxl/screens.txt",
         "--user-data", "fm1exxl/user", "--repo", "sunskiefer/FM1EXXL", "--license", "GPL-3.0-or-later", "--id", "fm1exxl",
         "--about", "Four FM-1 firmwares at once, running natively on the Force, the selected one played from the Force's pads, "
                    "with their screens on the plugin page and their controls on the Q-Links.", "-o", "dist"])
    made = [f for f in os.listdir(dist) if f.startswith("FM1EXXL-%s" % ver) and f.endswith(".zip") and "engines" not in f]
    if not made:
        sys.exit("release.py made no zip")
    if made[0] != os.path.basename(zip_core):
        os.replace(os.path.join(dist, made[0]), zip_core)
    # the L'Cronx apostrophe rule: both scripts must parse
    tmp = os.path.join(ROOT, "build", "zipcheck")
    shutil.rmtree(tmp, ignore_errors=True)
    with zipfile.ZipFile(zip_core) as z:
        z.extractall(tmp)
        names = z.namelist()
    for script in ("install.sh", "uninstall.sh"):
        p = [n for n in names if n.endswith("/" + script)]
        if not p:
            sys.exit("no %s in the zip" % script)
        subprocess.run(["sh", "-n", os.path.join(tmp, p[0])], check=True)
        print("sh -n %s: OK" % script)
    run([sys.executable, os.path.join(MPC, "catalog_check.py"), zip_core, "--catalog", "--expect-id", "fm1exxl",
         "--expect-repo", "sunskiefer/FM1EXXL"])
    if "--no-engines" in sys.argv:   # the engines pack has its own version (pack 0.2.0: /home/claude/pack020)
        return
    # the engines pack
    zip_eng = os.path.join(dist, "FM1EXXL-engines-%s-mpc-armv7.zip" % ver)
    rows = json.load(open(os.path.join(ROOT, "engines_src", "engines.json")))
    with zipfile.ZipFile(zip_eng, "w", zipfile.ZIP_DEFLATED) as z:
        for r in rows:
            f = os.path.join(ROOT, "dist", "engines", r["slug"] + ".fm1x")
            if not os.path.exists(f):
                sys.exit("engine missing: " + f)
            z.write(f, "FM1EXXL/engines/%s.fm1x" % r["slug"])   # one folder: the wheel scrolls one list
            lic = os.path.join(ROOT, "build", "lic", r["slug"] + ".txt")
            if os.path.exists(lic):
                z.write(lic, "FM1EXXL/LICENSES/%s.txt" % r["slug"])
        z.write(os.path.join(ROOT, "engines_src", "ENGINES.md"), "FM1EXXL/ENGINES.md")
        z.write(os.path.join(ROOT, "engines_src", "SOURCE.md"), "FM1EXXL/SOURCE.md")
        z.write(os.path.join(ROOT, "docs", "ENGINES_PACK_README.md"), "FM1EXXL/README.md")
        z.write(os.path.join(ROOT, "third_party", "w2c2-LICENSE.txt"), "FM1EXXL/LICENSES/w2c2-runtime.txt")
    for f in (zip_core, zip_eng):
        h = hashlib.sha256(open(f, "rb").read()).hexdigest()
        print("%s  %.1f MB  sha256 %s" % (os.path.basename(f), os.path.getsize(f) / 1048576, h))


if __name__ == "__main__":
    main()
