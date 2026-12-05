#!/usr/bin/env bash
# Build FM1EXXL for the Force / MPC OS Gen1 (armv7-a hard-float, glibc <= 2.31). ARM only, no desktop build.
#   ./build.sh            the plugin (skin + fm1exxl.so) into build/package/
#   ./build.sh engines    also the engine files from the vendored .rfm1 modules (RFM1_DIR, default engines_src/rfm1)
# Needs: python3 + Pillow + Playwright/Chrome (skin art), Zig (pip install ziglang), w2c2 for engines (W2C2=...).
set -euo pipefail
cd "$(dirname "$0")"
MPC_VST="${MPC_VST:-$PWD/third_party/mpc-vst-plugins}"
ZIG="${ZIG:-python3 -m ziglang}"
NAME="L'Cronx - VST - FM1EXXL"
python3 tools/gen.py
python3 tools/factory.py >/dev/null
python3 tools/editor.py >/dev/null
if [ "${1:-}" = "engines" ]; then python3 tools/make_engines.py "${RFM1_DIR:-engines_src/rfm1}" dist/engines; fi
mkdir -p build/arm
rm -rf build/skin
SHADOW_TITLE_FONT="$PWD/art/fonts/TitilliumWeb-SemiBold.ttf" SHADOW_ART="$MPC_VST/tools/html_art.py" python3 "$MPC_VST/tools/gen_vst.py" vst.json
TGT="-target arm-linux-gnueabihf.2.31 -mcpu=generic+v7a+vfp3d16-d32-neon+thumb2 -ffp-contract=off"
COMMON="-O2 -fPIC -fvisibility=hidden -ffunction-sections -fdata-sections -DNDEBUG -Wall -Wshadow -Wno-unused-function"
$ZIG c++ $TGT $COMMON -std=gnu++17 -fno-exceptions -fno-rtti -Isrc -Ibuild -I"$MPC_VST/wrapper" -c src/fm1exxl.cc -o build/arm/fm1exxl.o
$ZIG cc $TGT $COMMON -std=gnu11 -Isrc -c src/screens_ovl.c -o build/arm/screens_ovl.o
$ZIG cc $TGT $COMMON -std=gnu11 -w -Ibuild -c "$MPC_VST/wrapper/vst2_wrap.c" -o build/arm/vst2_wrap.o
printf '{\n  global: VSTPluginMain;\n  local: *;\n};\n' > build/arm/exports.map
$ZIG c++ $TGT -shared -fPIC -Wl,--no-undefined -Wl,--version-script=build/arm/exports.map -Wl,--gc-sections -Wl,-s \
  build/arm/fm1exxl.o build/arm/screens_ovl.o build/arm/vst2_wrap.o -lm -ldl -lpthread -o build/arm/fm1exxl.so
# the thread bodies must be in the binary (a compiler dropping code after undefined behaviour is what broke XYZ 0.0.1)
for s in "FM1EXXL screens starting" "FM1EXXL's page found" "fm1x_engine" "PLACES"; do
  grep -q "$s" build/arm/fm1exxl.so || { echo "missing in fm1exxl.so: $s"; exit 1; }
done
PKG="build/package/$NAME"
rm -rf build/package && mkdir -p "$PKG/fm1exxl/user"
cp -r "build/skin/$NAME/." "$PKG/"
cp build/arm/fm1exxl.so "$PKG/"
cp layout/screens.txt "$PKG/fm1exxl/screens.txt"
[ "${1:-}" = "engines" ] && python3 tools/credits.py "${EFM_DIR:-../src_efm/repo}" >/dev/null || true
echo "-> $PKG"
