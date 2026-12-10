# -*- coding: utf-8 -*-
"""把 assets/ 里的小人帧打进 window-gardener，输出 dist/窗口园丁-非凡之爱.exe。
用法：python tools/build.py [MinGW 的 bin 目录]
默认 MinGW 目录：D:/tools/w64devkit/w64devkit/bin
"""
import os, re, sys, struct, ctypes, subprocess
from ctypes import wintypes

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD = os.path.join(ROOT, "build")
DIST = os.path.join(ROOT, "dist")
BIN = sys.argv[1] if len(sys.argv) > 1 else r"D:/tools/w64devkit/w64devkit/bin"
if not os.path.isfile(os.path.join(BIN, "g++.exe")):
    BIN = os.path.join(ROOT, "..", "_tools", "mingw64", "bin")
os.makedirs(BUILD, exist_ok=True)
os.makedirs(DIST, exist_ok=True)

BASES = {
    "idle": 1000, "crawl": 1100, "climb": 1200, "tend": 1300,
    "water": 1400, "drop": 1500, "dangle": 1600, "hold": 1700,
    "fall": 1800, "rest": 1900,
    "plants": 2000, "wall": 2100, "sleep": 2200,
    "pet1": 2300, "pet2": 2400, "ledge": 2500, "leap": 2600,
    "swat": 2700, "pounce": 2800, "reach": 2900, "jump": 3000, "stalk": 3100,
    "tailcan": 3400, "pee": 3500, "swing": 3600, "flung": 3700, "bfly": 3300,
}

def natural(fn):
    m = re.search(r'(\d+)', fn)
    return (int(m.group(1)) if m else 0, fn)

blobs, objs = [], []
os.makedirs(os.path.join(BUILD, "objs"), exist_ok=True)
for act, base in BASES.items():
    d = os.path.join(ROOT, "assets", act)
    if not os.path.isdir(d):
        continue
    files = sorted((f for f in os.listdir(d) if f.lower().endswith(".png")), key=natural)
    for i, fn in enumerate(files):
        rid = base + i + 1
        rel = "assets/" + act + "/" + fn
        obj = "build/objs/r%d.o" % rid
        r = subprocess.run([os.path.join(BIN, "ld.exe"), "-r", "-b", "binary", rel, "-o", obj],
                           cwd=ROOT, capture_output=True, text=True)
        if r.returncode != 0:
            print("ld fail", rel, r.stderr); sys.exit(1)
        blobs.append((rid, "_binary_" + re.sub(r'[^A-Za-z0-9]', '_', rel)))
        objs.append("objs/r%d.o" % rid)
print("blobs", len(blobs))

with open(os.path.join(BUILD, "blobs.cpp"), "w", encoding="utf-8") as f:
    f.write('#include <cstring>\n')
    for rid, sym in blobs:
        f.write('extern "C" unsigned char %s_start[];\n' % sym)
        f.write('extern "C" unsigned char %s_end[];\n' % sym)
    f.write('\nstruct AssetBlob { int id; const unsigned char* data; int size; };\n')
    f.write('static const AssetBlob kBlobs[] = {\n')
    for rid, sym in blobs:
        f.write('    { %d, %s_start, (int)(%s_end - %s_start) },\n' % (rid, sym, sym, sym))
    f.write('};\n')
    f.write('bool GetAssetBlob(int id, const unsigned char*& p, int& sz) {\n')
    f.write('    for (const auto& b : kBlobs) if (b.id == id) { p = b.data; sz = b.size; return true; }\n')
    f.write('    return false;\n}\n')

with open(os.path.join(BUILD, "objs.rsp"), "w", encoding="ascii") as f:
    for o in objs:
        f.write(o + "\n")

cmd = [os.path.join(BIN, "g++.exe"), "-std=c++17", "-O2", "-mwindows", "-municode", "-s",
       os.path.join(ROOT, "src", "main.cpp"), os.path.join(BUILD, "blobs.cpp"), "@objs.rsp",
       "-o", os.path.join(BUILD, "pet.exe"),
       "-ldwmapi", "-lgdi32", "-luser32", "-ladvapi32", "-lshell32", "-lwinmm", "-lwinhttp",
       "-static", "-static-libgcc", "-static-libstdc++"]
env = dict(os.environ); env["PATH"] = BIN + ";" + env.get("PATH", "")
r = subprocess.run(cmd, cwd=BUILD, capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
if r.returncode != 0:
    print(r.stdout[-4000:]); print(r.stderr[-4000:]); sys.exit(1)

def inject_icon(path, ico_path):
    data = open(ico_path, "rb").read()
    _, typ, count = struct.unpack_from("<HHH", data, 0)
    entries, off = [], 6
    for i in range(count):
        w, h, cc, rsv, planes, bpp, size, offset = struct.unpack_from("<BBBBHHII", data, off)
        entries.append((w, h, cc, rsv, planes, bpp, size, offset)); off += 16
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.BeginUpdateResourceW.argtypes = [wintypes.LPCWSTR, wintypes.BOOL]
    k32.BeginUpdateResourceW.restype = wintypes.HANDLE
    k32.UpdateResourceW.argtypes = [wintypes.HANDLE, wintypes.LPVOID, wintypes.LPVOID,
                                    wintypes.WORD, wintypes.LPVOID, wintypes.DWORD]
    k32.UpdateResourceW.restype = wintypes.BOOL
    k32.EndUpdateResourceW.argtypes = [wintypes.HANDLE, wintypes.BOOL]
    k32.EndUpdateResourceW.restype = wintypes.BOOL
    h = k32.BeginUpdateResourceW(path, False)
    for i, (w, hh, cc, rsv, planes, bpp, size, offset) in enumerate(entries):
        k32.UpdateResourceW(h, ctypes.c_void_p(3), ctypes.c_void_p(i + 1), 0,
                            ctypes.c_char_p(data[offset:offset+size]), size)
    grp = struct.pack("<HHH", 0, 1, count)
    for i, (w, hh, cc, rsv, planes, bpp, size, offset) in enumerate(entries):
        grp += struct.pack("<BBBBHHIH", w, hh, cc, rsv, planes, bpp, size, i + 1)
    k32.UpdateResourceW(h, ctypes.c_void_p(14), ctypes.c_void_p(1), 0, ctypes.c_char_p(grp), len(grp))
    k32.EndUpdateResourceW(h, False)

inject_icon(os.path.join(BUILD, "pet.exe"), os.path.join(ROOT, "icon.ico"))
out = os.path.join(DIST, "\u7a97\u53e3\u56ed\u4e01-\u975e\u51e1\u4e4b\u7231.exe")
import shutil
shutil.copyfile(os.path.join(BUILD, "pet.exe"), out)
print("built", out, os.path.getsize(out))
