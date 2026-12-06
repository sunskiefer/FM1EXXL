#!/usr/bin/env python3
"""FM1EXXL release files.   python3 tools/package.py <version>      (after ./build.sh)

  dist/FM1EXXL-<version>-mpc-armv7.zip           the plugin for the Force and the Gen1 MPCs (install.sh, uninstall.sh, INSTALL.md,
                                                 mpc-plugin.json), catalog-checked; install.sh / uninstall.sh must pass sh -n
  dist/FM1EXXL-<version>-mpc-aarch64.zip         the same for the Gen2 MPCs (ARCH=aarch64 ./build.sh first)
  dist/FM1EXXL-<version>-mpc-sdk.zip             MPC OS 3.10.1 and later: one plugin folder with both builds, copied by hand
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
REL = os.path.join(ROOT, "third_party", "mpc-release-tools")   # the catalog's packaging tools (armv7, aarch64 and sdk zips)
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
    # one zip per build (Gen1 armv7, Gen2 aarch64) and the SDK-format zip for MPC OS 3.10.1 and later (both builds in one folder),
    # made with the catalog's packaging tools (third_party/mpc-release-tools)
    zips = {}
    archs = (("armv7", "build/arm/fm1exxl.so"), ("aarch64", "build/arm64/fm1exxl.so"))
    if "--armv7-only" in sys.argv:   # a Force test build: the Gen2 and SDK zips come with the release
        archs = archs[:1]
    for arch, so in archs:
        z = os.path.join(dist, "FM1EXXL-%s-mpc-%s.zip" % (ver, arch))
        if os.path.exists(z):
            os.remove(z)
        if not os.path.exists(os.path.join(ROOT, so)):
            sys.exit("%s missing: build it first (%s./build.sh)" % (so, "ARCH=aarch64 " if arch == "aarch64" else ""))
        run([sys.executable, os.path.join(REL, "release.py"), "--so", so, "--skin", "build/skin/" + NAME,
             "--entry", "build/pluginlist-entry.xml", "--version", ver, "--extra", "layout/screens.txt:fm1exxl/screens.txt",
             "--user-data", "fm1exxl/user", "--repo", "sunskiefer/FM1EXXL", "--license", "GPL-3.0-or-later", "--id", "fm1exxl",
             "--about", "Four FM-1 firmwares at once, running natively, the selected one played from the pads, "
                        "with their screens on the plugin page and their controls on the Q-Links.", "-o", "dist"])
        if not os.path.exists(z):
            sys.exit("release.py made no %s" % z)
        zips[arch] = z
    zip_sdk = os.path.join(dist, "FM1EXXL-%s-mpc-sdk.zip" % ver)
    if os.path.exists(zip_sdk):
        os.remove(zip_sdk)
    if "aarch64" in zips:
        run([sys.executable, os.path.join(REL, "sdk_zip.py"), zip_sdk, zips["armv7"], zips["aarch64"]])
    # the L'Cronx apostrophe rule: every installer script must parse
    for arch, zp in zips.items():
        tmp = os.path.join(ROOT, "build", "zipcheck", arch)
        shutil.rmtree(tmp, ignore_errors=True)
        with zipfile.ZipFile(zp) as z:
            z.extractall(tmp)
            names = z.namelist()
        for script in ("install.sh", "uninstall.sh"):
            p = [n for n in names if n.endswith("/" + script)]
            if not p:
                sys.exit("no %s in %s" % (script, zp))
            subprocess.run(["sh", "-n", os.path.join(tmp, p[0])], check=True)
            print("sh -n %s (%s): OK" % (script, arch))
        run([sys.executable, os.path.join(REL, "catalog_check.py"), zp, "--catalog", "--expect-id", "fm1exxl",
             "--expect-repo", "sunskiefer/FM1EXXL"])
    for f in list(zips.values()) + ([zip_sdk] if "aarch64" in zips else []):
        h = hashlib.sha256(open(f, "rb").read()).hexdigest()
        print("%s  %.1f MB  sha256 %s" % (os.path.basename(f), os.path.getsize(f) / 1048576, h))
    zip_core = zips["armv7"]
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
