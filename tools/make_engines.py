#!/usr/bin/env python3
"""Build FM1EXXL engine files (.fm1x) for the Force (ARMv7) from FM-1 host-build firmware modules (.rfm1).

    python3 tools/make_engines.py SRC_DIR [OUT_DIR] [--only slug,slug]

SRC_DIR holds the .rfm1 modules (EFM Rack's res/ folder: firmware compiled from each author's open source with its
host patch, see engines_src/SOURCES.md). Each module is translated to C by w2c2 (wasm -> C, no interpreter, no JIT),
a small shim is added (fixed C entry point fm1x_engine(), WASI stubs, firmware faults stop only that machine) and the
lot is compiled with Zig for armv7-a hard-float, glibc <= 2.31 (ENGINE_ARCH=aarch64: Gen2, 64-bit, glibc <= 2.36). One engine = one file, loaded by the plugin at run
time with dlopen(). Output: OUT_DIR/<slug>.fm1x (default dist/engines) and OUT_DIR/engines.json (names, credits).
"""
import json
import os
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
W2C2 = os.environ.get("W2C2", "/home/claude/w2c2/b/w2c2/w2c2")
W2C2_INC = os.environ.get("W2C2_INC", "/home/claude/w2c2/w2c2")
ZIG = os.environ.get("ZIG", "python3 -m ziglang").split()
# ENGINE_ARCH=aarch64: the Gen2 (64-bit) engines (MPC Live III, XL, One G2, Key 37 G2; glibc <= 2.36 here, the device has 2.39)
ARCH = os.environ.get("ENGINE_ARCH", "armv7")
TGT = (["-target", "aarch64-linux-gnu.2.36", "-ffp-contract=off"] if ARCH == "aarch64" else
       ["-target", "arm-linux-gnueabihf.2.31", "-mcpu=generic+v7a+vfp3d16-d32-neon+thumb2", "-ffp-contract=off"])
CF = [os.environ.get("ENGINE_OPT", "-O2"), "-fPIC", "-fvisibility=hidden", "-ffunction-sections", "-fdata-sections", "-w", "-DNDEBUG"]

# Display names (what PICK and the tiles show). Default: NAME VERSION from the file name.
NAMES = {
    "after-images-3.1": "AFTER IMAGES 3.1", "amb-1.3.2-rack": "AMB-1 1.3.2", "choralroot-0.46-clean": "CHORALROOT 0.46",
    "dungeontracker-1.5": "DUNGEON TRACKER 1.5", "fmini-2.6.0": "FMINI-1 2.6.0", "fmkick-0.5.1": "FM-KICK 0.5.1",
    "fmkick-0.5.1-rack": "FM-KICK 0.5.1 R", "fomni-0.5": "OMNI 0.5", "grimm-2.0.2": "GR!MM 2.0.2",
    "mutabledreams-2.4": "MUTABLE DREAMS 2.4", "niagaradrift-0.3.1": "NIAGARA DRIFT 0.3.1", "polly-0.6.4-rack": "POLLY 0.6.4",
    "zen1-1.2": "ZEN-1 1.2",
}
# The export names the shim wires up, in this order (the host calls them by number: src/engine_api.h FN_*).
EXPORTS = ["_initialize", "rfm1_version", "rfm1_get", "rfm1_alloc", "rfm1_free", "rfm1_layout", "rfm1_options",
           "rfm1_boot_options", "rfm1_init", "rfm1_tick", "rfm1_frame", "rfm1_idle", "rfm1_audio", "rfm1_midi_in",
           "rfm1_midi_out_take", "rfm1_halted", "rfm1_flash_stage", "rfm1_flash", "rfm1_flash_dirty", "rfm1_flash_sync",
           "rfm1_labels_epoch", "rfm1_label", "rfm1_rack_sync"]


def mangle(name):   # w2c2's identifier escaping: anything but [A-Za-z0-9] -> X<hex>
    return "".join(c if c.isalnum() else "X%02X" % ord(c) for c in name)


def display(slug):
    if slug in NAMES:
        return NAMES[slug]
    m = re.match(r"(.+?)-(\d[\w.]*)$", slug)
    return (m.group(1).replace("-", " ").upper() + " " + m.group(2)) if m else slug.upper()


def shim(slug, header):
    ex = {}
    for name in EXPORTS:
        m = re.search(r"^(\w+) m3_engExport\d+_%s\(m3_engInstance\*i((?:,U32 l\d+)*)\);" % re.escape(mangle(name)), header, re.M)
        if m:
            ex[name] = (m.group(1), m.group(2).count("U32"))
    imports = re.findall(r"^(U32|U64|void) (i\d+_wasiX5F\w+)\(wasmModuleInstance\*((?:,U32|,U64)*)\);", header, re.M)
    out = ['#include <setjmp.h>', '#include <pthread.h>', '#include <stdlib.h>', '#include <string.h>', '#include "eng.h"',
           '#define API __attribute__((visibility("default")))',
           'typedef struct { m3_engInstance in; jmp_buf *jb; int dead; } Eng;',
           'static pthread_key_t g_key; static pthread_once_t g_once = PTHREAD_ONCE_INIT;',
           'static void mk(void) { pthread_key_create(&g_key, 0); }',
           # a firmware fault (bad memory access, unreachable) lands here: jump back to the call, the machine goes quiet
           'void trap(Trap t) { (void)t; jmp_buf *jb = (jmp_buf *)pthread_getspecific(g_key); if (jb) longjmp(*jb, 1); abort(); }',
           'static U8 *mem_of(wasmModuleInstance *m) { return ((m3_engInstance *)m)->m0->data; }']
    for ret, fn, args in imports:
        a = [t for t in args.split(",") if t]
        params = "".join(", %s a%d" % (t, k) for k, t in enumerate(a))
        if "fdX5Fwrite" in fn:   # fd_write(fd, iovs, n, nwritten): swallow the text, report it written
            body = ('U8 *b = mem_of(m); U32 t = 0, k; for (k = 0; k < a2; k++) { U32 l; memcpy(&l, b + a1 + 8 * k + 4, 4); t += l; } '
                    'memcpy(b + a3, &t, 4); return 0;')
        elif "fdX5Fread" in fn:
            body = "return 8;"     # EBADF
        elif "fdX5Fseek" in fn:
            body = "return 70;"    # ESPIPE
        elif ret == "void":
            body = "return;"
        else:
            body = "return 0;"
        out.append("%s %s(wasmModuleInstance *m%s) { (void)m; %s }" % (ret, fn, params, body))
    out.append("static int has(int f) { switch (f) {")
    for k, name in enumerate(EXPORTS):
        if name in ex:
            out.append("  case %d:" % k)
    out.append("    return 1; default: return 0; } }")
    out.append("static U32 call_(Eng *e, int f, U32 a, U32 b, U32 c, U32 d) { (void)a; (void)b; (void)c; (void)d; switch (f) {")
    for k, name in enumerate(EXPORTS):
        if name not in ex:
            continue
        ret, n = ex[name]
        args = "".join(", " + "abcd"[j] for j in range(n))
        fn = "m3_engExport%d_%s" % (len(mangle(name)), mangle(name))
        hdr = re.search(r"\bm3_engExport\d+_%s\(" % re.escape(mangle(name)), header)
        fn = hdr.group(0)[:-1]
        out.append("  case %d: %s%s(&e->in%s);%s" % (k, "return " if ret != "void" else "", fn, args,
                                                     " return 0;" if ret == "void" else ""))
    out.append("  default: return 0; } }")
    out += [
        'static void *create(void) { pthread_once(&g_once, mk); Eng *e = (Eng *)calloc(1, sizeof(Eng)); if (!e) return 0;',
        '  jmp_buf jb; void *prev = pthread_getspecific(g_key); pthread_setspecific(g_key, &jb);',
        '  if (setjmp(jb)) { pthread_setspecific(g_key, prev); free(e); return 0; }',
        '  m3_engInstantiate(&e->in, NULL); pthread_setspecific(g_key, prev); return e; }',
        'static void destroy(void *p) { Eng *e = (Eng *)p; if (!e) return; m3_engFreeInstance(&e->in); free(e); }',
        'static U8 *memory(void *p, U32 *size) { Eng *e = (Eng *)p; if (size) *size = (U32)e->in.m0->size; return e->in.m0->data; }',
        'static int dead(void *p) { return ((Eng *)p)->dead; }',
        'static int call(void *p, int f, int a, int b, int c, int d) { Eng *e = (Eng *)p; if (!e || e->dead) return 0;',
        '  jmp_buf jb; void *prev = pthread_getspecific(g_key); pthread_setspecific(g_key, &jb);',
        '  if (setjmp(jb)) { e->dead = 1; pthread_setspecific(g_key, prev); return 0; }',
        '  int r = (int)call_(e, f, (U32)a, (U32)b, (U32)c, (U32)d); pthread_setspecific(g_key, prev); return r; }',
        '#include "../../../src/engine_api.h"',
        'static const fm1x_api API_ = { FM1X_ABI, %s, create, destroy, memory, call, has, dead };' % json.dumps(display(slug)),
        'API const fm1x_api *fm1x_engine(void) { pthread_once(&g_once, mk); return &API_; }',
    ]
    return "\n".join(out) + "\n"


def run(cmd, cwd):
    r = subprocess.run(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if r.returncode:
        raise RuntimeError(" ".join(cmd[:6]) + "...\n" + r.stdout[-2000:])
    return r.stdout


def build(src, out):
    slug = os.path.basename(src)[:-5]
    d = os.path.join(ROOT, "build", "engines" if ARCH == "armv7" else "engines-" + ARCH, slug)
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    shutil.copy2(src, os.path.join(d, "eng.wasm"))
    run([W2C2, "-f", "40", "eng.wasm", "eng.c"], d)
    header = open(os.path.join(d, "eng.h")).read()
    open(os.path.join(d, "shim.c"), "w").write(shim(slug, header))
    srcs = sorted(f for f in os.listdir(d) if f.endswith(".c"))
    objs = []
    for f in srcs:
        o = f[:-2] + ".o"
        run(ZIG + ["cc"] + TGT + CF + ["-I" + W2C2_INC, "-I.", "-c", f, "-o", o], d)
        objs.append(o)
    open(os.path.join(d, "exports.map"), "w").write("{\n  global: fm1x_engine;\n  local: *;\n};\n")
    dst = os.path.join(out, slug + ".fm1x")
    run(ZIG + ["cc"] + TGT + ["-shared", "-fPIC", "-Wl,--no-undefined", "-Wl,--version-script=exports.map",
                              "-Wl,--gc-sections", "-Wl,-s"] + objs + ["-lpthread", "-o", dst], d)
    for o in objs + [f for f in os.listdir(d) if f.endswith(".c") and f != "shim.c"]:
        os.remove(os.path.join(d, o))   # keep the build folder small: shim.c and eng.h stay for reference
    return slug, os.path.getsize(dst)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    only = None
    for a in sys.argv[1:]:
        if a.startswith("--only="):
            only = set(a[7:].split(","))
    src_dir = args[0]
    out = os.path.abspath(args[1] if len(args) > 1 else os.path.join(ROOT, "dist", "engines"))
    os.makedirs(out, exist_ok=True)
    files = sorted(os.path.join(src_dir, f) for f in os.listdir(src_dir) if f.endswith(".rfm1"))
    if only:
        files = [f for f in files if os.path.basename(f)[:-5] in only]
    ok, bad = [], []
    with ThreadPoolExecutor(max_workers=int(os.environ.get("JOBS", "2"))) as pool:
        futs = {pool.submit(build, f, out): f for f in files}
        for fut, f in futs.items():
            try:
                slug, size = fut.result()
                ok.append(slug)
                print("OK   %-28s %7.0f KB  %s" % (slug, size / 1024, display(slug)), flush=True)
            except Exception as e:  # noqa: BLE001
                bad.append(os.path.basename(f))
                print("FAIL %s\n%s" % (os.path.basename(f), e), flush=True)
    print("built %d, failed %d" % (len(ok), len(bad)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
