# -*- coding: utf-8 -*-
"""生成 window-gardener 小人版全部动作帧。"""
import os, math, glob
from person import Person, SS
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'assets')

# 每个动作的画布尺寸（沿用原猫素材，保证程序里的几何假设不变）
SIZES = {
    'idle': (219, 230), 'crawl': (304, 268), 'climb': (345, 419),
    'tend': (252, 296), 'water': (257, 253), 'drop': (232, 225),
    'dangle': (271, 276), 'hold': (215, 352), 'fall': (260, 250),
    'rest': (208, 219), 'sleep': (362, 212), 'pet1': (223, 235),
    'pet2': (221, 234), 'ledge': (431, 425), 'leap': (381, 421),
    'swat': (217, 214), 'pounce': (234, 221), 'reach': (227, 258),
    'jump': (380, 250), 'stalk': (277, 191), 'tailcan': (268, 243),
    'pee': (230, 217), 'swing': (448, 439), 'flung': (268, 257),
    'wall': (271, 426),
}
HEIGHT = 205.0
TOPA = {'dangle', 'hold', 'swing'}

def pose(**kw):
    p = dict(lean=0, rot=0, dx=0, dy=0, flare=0.12, lift=0, open=1.0,
             arm_l=(-4, -2), arm_r=(9, 16), leg_l=(6, 2), leg_r=(-6, -2),
             mic=False, mic_ang=-22, can=False, can_ang=0,
             head_tilt=0, cuff_l=True, cuff_r=True)
    p.update(kw)
    return p

def A(name, frames, pad=None, dx=0):
    if name in NEW:
        frames = resample(frames, NEW[name], name in LOOP)
    W, H = SIZES[name]
    if pad is None:
        pad = (H - HEIGHT - 4) if name in TOPA else 34
    d = os.path.join(OUT, name)
    os.makedirs(d, exist_ok=True)
    for old in glob.glob(os.path.join(d, '*.png')):
        os.remove(old)
    for i, ps in enumerate(frames):
        ps = dict(ps)
        ps['dx'] = ps.get('dx', 0) + dx
        p = Person(W, H, height=HEIGHT, pad=pad)
        p.draw(ps)
        p.save(os.path.join(d, 'f%02d.png' % (i + 1)))
    print('%-8s %2d frames' % (name, len(frames)))



NEW = {'idle': 12, 'crawl': 12, 'climb': 8, 'tend': 8, 'water': 12, 'drop': 8,
       'fall': 6, 'dangle': 8, 'hold': 8, 'rest': 6,
       'pet1': 6, 'pet2': 6, 'stalk': 8, 'wall': 20}
LOOP = {'idle', 'crawl', 'wall', 'sleep', 'rest', 'dangle', 'hold', 'pet1', 'pet2', 'stalk', 'fall'}


def smoothstep(t):
    return t * t * (3 - 2 * t)


def blend_pose(a, b, t):
    out = {}
    for k in a:
        va, vb = a[k], b[k]
        if isinstance(va, bool) or isinstance(vb, bool):
            out[k] = va if t < 0.5 else vb
        elif isinstance(va, (int, float)) and isinstance(vb, (int, float)):
            out[k] = va + (vb - va) * t
        elif isinstance(va, tuple) and isinstance(vb, tuple):
            out[k] = tuple(x + (y - x) * t for x, y in zip(va, vb))
        else:
            out[k] = va if t < 0.5 else vb
    return out


def resample(keys, n, loop):
    m = len(keys)
    out = []
    for i in range(n):
        if loop:
            u = i / float(m)
            k0 = int(u * m) % m
            k1 = (k0 + 1) % m
            f = u * m - int(u * m)
        else:
            u = i / float(n - 1) if n > 1 else 0.0
            pos = u * (m - 1)
            k0 = int(pos)
            k1 = min(k0 + 1, m - 1)
            f = pos - k0
        out.append(blend_pose(keys[k0], keys[k1], smoothstep(f)))
    return out

# ---------------- idle ----------------
idle = [
    pose(dy=0.0, flare=0.10, lean=0.0, arm_l=(-4, -2), arm_r=(9, 16), mic=True),
    pose(dy=2.0, flare=0.13, lean=0.8, arm_l=(-5, -1), arm_r=(10, 17), mic=True, head_tilt=0.8),
    pose(dy=3.5, flare=0.16, lean=1.2, arm_l=(-6, 0), arm_r=(11, 18), mic=True, head_tilt=1.4),
    pose(dy=2.0, flare=0.13, lean=0.8, arm_l=(-5, -1), arm_r=(10, 17), mic=True, head_tilt=0.8),
]
A('idle', idle)

# ---------------- crawl（在窗沿上走） ----------------
crawl = [
    pose(lean=7, flare=0.24, dx=-3, leg_l=(26, 14), leg_r=(-20, -4), arm_l=(-26, -14), arm_r=(30, 24)),
    pose(lean=5, flare=0.20, dx=0, dy=2, leg_l=(8, 2), leg_r=(-4, 0), arm_l=(-8, -4), arm_r=(10, 12)),
    pose(lean=7, flare=0.24, dx=3, leg_l=(-20, -4), leg_r=(26, 14), arm_l=(30, 24), arm_r=(-26, -14)),
    pose(lean=5, flare=0.20, dx=0, dy=2, leg_l=(-4, 0), leg_r=(8, 2), arm_l=(10, 12), arm_r=(-8, -4)),
]
A('crawl', crawl)

# ---------------- climb（攀上窗沿的 4 帧） ----------------
climb = [
    pose(lean=14, flare=0.30, dy=-6, arm_l=(-150, -160), arm_r=(-130, -150), leg_l=(40, 70), leg_r=(-10, 20)),
    pose(lean=8, flare=0.24, dy=14, arm_l=(-165, -170), arm_r=(-150, -165), leg_l=(25, 50), leg_r=(15, 40)),
    pose(lean=-2, flare=0.18, dy=34, arm_l=(-100, -80), arm_r=(-120, -100), leg_l=(12, 24), leg_r=(-4, 8)),
    pose(lean=0, flare=0.14, dy=44, arm_l=(-20, -8), arm_r=(-30, -14), leg_l=(6, 2), leg_r=(-6, -2)),
]
A('climb', climb)

# ---------------- tend（蹲下伸手摸花） ----------------
tend = [
    pose(lean=4, flare=0.18, dy=0, arm_r=(55, 55), leg_l=(12, 6), leg_r=(-10, -4)),
    pose(lean=10, flare=0.22, dy=-6, arm_r=(90, 80), leg_l=(22, 16), leg_r=(-16, -10)),
    pose(lean=14, flare=0.28, dy=-9, arm_r=(108, 96), leg_l=(26, 20), leg_r=(-20, -12), head_tilt=3),
    pose(lean=12, flare=0.24, dy=-7, arm_r=(102, 90), leg_l=(22, 16), leg_r=(-18, -10), head_tilt=2),
]
A('tend', tend)

# ---------------- water（拿水壶浇水） ----------------
water = [
    pose(lean=-2, can=True, can_ang=0, arm_r=(60, 40), mic=False, flare=0.16),
    pose(lean=-4, can=True, can_ang=5, arm_r=(90, 55), mic=False, flare=0.18, dy=1),
    pose(lean=-6, can=True, can_ang=10, arm_r=(110, 62), mic=False, flare=0.22, dy=2),
    pose(lean=-6, can=True, can_ang=12, arm_r=(112, 64), mic=False, flare=0.22, dy=2),
    pose(lean=-4, can=True, can_ang=8, arm_r=(100, 60), mic=False, flare=0.20, dy=1),
    pose(lean=-2, can=True, can_ang=4, arm_r=(75, 45), mic=False, flare=0.18),
]
A('water', water)

# ---------------- drop / fall ----------------
drop = [
    pose(lean=-4, rot=0, flare=0.30, arm_l=(-110, -120), arm_r=(120, 130), leg_l=(30, 60), leg_r=(-24, -50), dy=10),
    pose(lean=2, rot=0, flare=0.34, arm_l=(-130, -100), arm_r=(135, 110), leg_l=(-10, 20), leg_r=(18, 40), dy=4),
    pose(lean=0, rot=0, flare=0.26, arm_l=(-70, -90), arm_r=(80, 100), leg_l=(20, 40), leg_r=(-14, -30), dy=0),
    pose(lean=0, rot=0, flare=0.18, arm_l=(-20, -10), arm_r=(24, 30), leg_l=(10, 4), leg_r=(-8, -2), dy=-4),
]
A('drop', drop)

fall = [
    pose(lean=-6, rot=0, flare=0.34, arm_l=(-120, -140), arm_r=(130, 140), leg_l=(24, 46), leg_r=(-26, -46)),
    pose(lean=6, rot=0, flare=0.30, arm_l=(-100, -80), arm_r=(110, 90), leg_l=(-16, -30), leg_r=(20, 36)),
]
A('fall', fall)

# ---------------- dangle / hold（挂在沿上） ----------------
dangle = [
    pose(arm_l=(-150, -156), arm_r=(150, 156), leg_l=(8, 4), leg_r=(-6, -2), flare=0.20, dy=0),
    pose(arm_l=(-146, -152), arm_r=(154, 150), leg_l=(-4, -2), leg_r=(6, 2), flare=0.22, dy=1),
    pose(arm_l=(-154, -150), arm_r=(146, 152), leg_l=(4, 2), leg_r=(-8, -4), flare=0.20, dy=2),
    pose(arm_l=(-148, -154), arm_r=(152, 148), leg_l=(8, 4), leg_r=(-4, -2), flare=0.18, dy=1),
]
A('dangle', dangle)

hold = [
    pose(arm_l=(-148, -154), arm_r=(148, 154), leg_l=(6, 2), leg_r=(-6, -2), flare=0.24, dy=0),
    pose(arm_l=(-144, -150), arm_r=(152, 148), leg_l=(-3, -1), leg_r=(3, 1), flare=0.26, dy=2),
    pose(arm_l=(-152, -148), arm_r=(144, 150), leg_l=(5, 2), leg_r=(-5, -2), flare=0.24, dy=1),
    pose(arm_l=(-146, -152), arm_r=(150, 146), leg_l=(-2, -1), leg_r=(4, 2), flare=0.22, dy=3),
]
A('hold', hold)

# ---------------- rest / sleep ----------------
rest = [
    pose(lean=6, dy=-8, flare=0.20, arm_l=(-30, -10), arm_r=(26, 40), leg_l=(62, 90), leg_r=(-52, -80), head_tilt=6),
    pose(lean=7, dy=-9, flare=0.18, arm_l=(-28, -8), arm_r=(24, 38), leg_l=(60, 88), leg_r=(-50, -78), head_tilt=7),
]
A('rest', rest)

def render_sleep():
    W, H = SIZES['sleep']
    frames = [
        pose(lean=0, flare=0.22, arm_l=(-18, -28), arm_r=(18, 28), leg_l=(18, 36), leg_r=(-14, -30)),
        pose(lean=0, flare=0.24, arm_l=(-20, -32), arm_r=(20, 32), leg_l=(20, 40), leg_r=(-16, -34)),
        pose(lean=0, flare=0.21, arm_l=(-16, -26), arm_r=(16, 26), leg_l=(17, 34), leg_r=(-13, -28)),
        pose(lean=0, flare=0.20, arm_l=(-18, -28), arm_r=(18, 28), leg_l=(18, 36), leg_r=(-14, -30)),
    ]
    for i, ps in enumerate(frames):
        base = Person(500, 500, height=HEIGHT, pad=4)
        base.draw(ps)
        img = base.img.rotate(90, expand=True, resample=Image.BICUBIC)
        bb = img.getbbox()
        img = img.crop(bb)
        canvas = Image.new('RGBA', (W * SS, H * SS), (0, 0, 0, 0))
        x = int((W * SS - img.width) / 2)
        y = (H - 2) * SS - img.height
        canvas.alpha_composite(img, (x, y))
        canvas.resize((W, H), Image.LANCZOS).save(os.path.join(OUT, 'sleep', 'f%02d.png' % (i + 1)))
    print('sleep     4 frames')

render_sleep()


# ---------------- pet1 / pet2 ----------------
pet1 = [
    pose(lean=4, dy=-2, flare=0.22, arm_l=(-40, -60), arm_r=(30, 80), head_tilt=1),
    pose(lean=6, dy=-3, flare=0.24, arm_l=(-44, -66), arm_r=(35, 90), head_tilt=3),
    pose(lean=4, dy=-2, flare=0.22, arm_l=(-40, -60), arm_r=(30, 80), head_tilt=1),
]
A('pet1', pet1)

pet2 = [
    pose(lean=0, flare=0.16, arm_l=(-6, -2), arm_r=(40, 120), head_tilt=-2, mic=True),
    pose(lean=-1, flare=0.18, arm_l=(-8, -2), arm_r=(44, 126), head_tilt=-3, mic=True, dy=1),
    pose(lean=0, flare=0.16, arm_l=(-6, -2), arm_r=(40, 120), head_tilt=-2, mic=True),
]
A('pet2', pet2)

# ---------------- ledge（翻上窗沿 6 帧） ----------------
ledge = [
    pose(lean=4, arm_l=(-150, -156), arm_r=(150, 156), leg_l=(18, 30), leg_r=(-12, -24), flare=0.26, dy=0),
    pose(lean=2, arm_l=(-148, -154), arm_r=(148, 154), leg_l=(20, 40), leg_r=(-10, -20), flare=0.24, dy=16),
    pose(lean=6, arm_l=(-120, -100), arm_r=(122, 102), leg_l=(60, 100), leg_r=(-10, 20), flare=0.28, dy=36),
    pose(lean=10, arm_l=(-70, -40), arm_r=(74, 44), leg_l=(70, 120), leg_r=(-8, 30), flare=0.30, dy=52),
    pose(lean=6, arm_l=(-30, -10), arm_r=(34, 14), leg_l=(40, 70), leg_r=(-16, -8), flare=0.24, dy=40),
    pose(lean=0, arm_l=(-4, -2), arm_r=(9, 16), leg_l=(6, 2), leg_r=(-6, -2), flare=0.16, dy=20),
]
A('ledge', ledge)

# ---------------- leap（起跳抓沿 3 帧） ----------------
leap = [
    pose(lean=8, dy=-16, flare=0.24, arm_l=(-20, -6), arm_r=(24, 10), leg_l=(40, 80), leg_r=(-34, -70)),
    pose(lean=2, dy=10, flare=0.30, arm_l=(-130, -150), arm_r=(130, 150), leg_l=(-10, 10), leg_r=(14, 30)),
    pose(lean=6, dy=26, flare=0.26, arm_l=(-150, -156), arm_r=(150, 156), leg_l=(16, 30), leg_r=(-12, -24)),
]
A('leap', leap)

# ---------------- butterfly: swat / pounce / reach / jump / stalk ----------------
swat = [
    pose(lean=-4, flare=0.18, arm_r=(-40, -70), arm_l=(-8, -2), head_tilt=-2),
    pose(lean=6, flare=0.26, arm_r=(60, 120), arm_l=(-20, -10), head_tilt=4, dx=4),
    pose(lean=10, flare=0.30, arm_r=(130, 150), arm_l=(-24, -10), head_tilt=6, dx=8),
    pose(lean=4, flare=0.20, arm_r=(80, 100), arm_l=(-10, -4), head_tilt=3, dx=4),
]
A('swat', swat)

pounce = [
    pose(lean=8, dy=-10, flare=0.22, arm_l=(-30, 20), arm_r=(34, 24), leg_l=(34, 60), leg_r=(-30, -52)),
    pose(lean=18, dy=2, flare=0.32, arm_l=(-80, 80), arm_r=(84, 86), leg_l=(-6, 20), leg_r=(10, 34)),
    pose(lean=22, dy=6, flare=0.36, arm_l=(-70, 100), arm_r=(74, 104), leg_l=(10, 30), leg_r=(-8, 20)),
    pose(lean=14, dy=2, flare=0.26, arm_l=(-40, 70), arm_r=(44, 74), leg_l=(30, 50), leg_r=(-24, -40)),
    pose(lean=6, dy=0, flare=0.20, arm_l=(-16, -4), arm_r=(20, 26), leg_l=(14, 8), leg_r=(-12, -6)),
]
A('pounce', pounce)

reach = [
    pose(lean=0, dy=-6, flare=0.18, arm_l=(-60, -80), arm_r=(64, 84), leg_l=(8, 4), leg_r=(-6, -2)),
    pose(lean=2, dy=2, flare=0.24, arm_l=(-140, -160), arm_r=(144, 164), leg_l=(-2, 2), leg_r=(4, 8)),
    pose(lean=3, dy=8, flare=0.26, arm_l=(-166, -176), arm_r=(170, 176), leg_l=(-6, -2), leg_r=(8, 2)),
    pose(lean=0, dy=2, flare=0.22, arm_l=(-120, -140), arm_r=(124, 144), leg_l=(4, 2), leg_r=(-2, 0)),
    pose(lean=2, dy=-4, flare=0.18, arm_l=(-30, -10), arm_r=(34, 14), leg_l=(8, 4), leg_r=(-6, -2)),
]
A('reach', reach)

jump = [
    pose(lean=10, dy=-18, flare=0.22, arm_l=(-16, 10), arm_r=(20, 14), leg_l=(44, 86), leg_r=(-40, -80)),
    pose(lean=4, dy=0, flare=0.30, arm_l=(-90, -60), arm_r=(94, 64), leg_l=(-8, 12), leg_r=(10, 26)),
    pose(lean=0, dy=6, flare=0.34, arm_l=(-150, -166), arm_r=(154, 170), leg_l=(-10, 8), leg_r=(12, 24)),
    pose(lean=0, dy=2, flare=0.30, arm_l=(-160, -172), arm_r=(164, 176), leg_l=(8, 20), leg_r=(-6, -14)),
    pose(lean=6, dy=0, flare=0.26, arm_l=(-170, -178), arm_r=(174, 178), leg_l=(26, 50), leg_r=(-20, -40)),
    pose(lean=10, dy=-6, flare=0.24, arm_l=(-120, -100), arm_r=(124, 104), leg_l=(36, 66), leg_r=(-30, -56)),
    pose(lean=6, dy=-12, flare=0.20, arm_l=(-30, -10), arm_r=(34, 14), leg_l=(30, 54), leg_r=(-24, -44)),
]
A('jump', jump)

stalk = [
    pose(lean=14, dy=-10, flare=0.20, arm_l=(-30, 30), arm_r=(34, 34), leg_l=(50, 90), leg_r=(-40, -76)),
    pose(lean=13, dx=-3, dy=-9, flare=0.22, arm_l=(-34, 26), arm_r=(38, 30), leg_l=(46, 84), leg_r=(-44, -80)),
    pose(lean=15, dx=3, dy=-11, flare=0.20, arm_l=(-26, 34), arm_r=(30, 38), leg_l=(54, 94), leg_r=(-36, -72)),
    pose(lean=13, dx=0, dy=-9, flare=0.22, arm_l=(-32, 28), arm_r=(36, 32), leg_l=(48, 86), leg_r=(-42, -78)),
]
A('stalk', stalk)

# ---------------- tailcan / pee（浇水另外两套） ----------------
tailcan = [
    pose(lean=10, dy=-8, flare=0.24, drops=True, arm_r=(130, 160), arm_l=(-20, 10), leg_l=(30, 60), leg_r=(-24, -50)),
    pose(lean=12, dy=-10, flare=0.28, drops=True, arm_r=(150, 168), arm_l=(-22, 12), leg_l=(34, 66), leg_r=(-28, -56)),
    pose(lean=12, dy=-10, flare=0.30, drops=True, arm_r=(158, 172), arm_l=(-24, 14), leg_l=(36, 70), leg_r=(-30, -60)),
    pose(lean=10, dy=-8, flare=0.26, drops=True, arm_r=(145, 165), arm_l=(-22, 12), leg_l=(32, 62), leg_r=(-26, -52)),
    pose(lean=8, dy=-6, flare=0.22, arm_r=(120, 150), arm_l=(-18, 8), leg_l=(28, 56), leg_r=(-22, -46)),
]
A('tailcan', tailcan)

pee = [
    pose(lean=6, dy=-6, flare=0.22, drops=True, arm_r=(70, 60), arm_l=(-14, -6), leg_l=(24, 44), leg_r=(-20, -38)),
    pose(lean=8, dy=-8, flare=0.24, drops=True, arm_r=(80, 70), arm_l=(-16, -8), leg_l=(26, 48), leg_r=(-22, -42)),
    pose(lean=9, dy=-8, flare=0.26, drops=True, arm_r=(85, 78), arm_l=(-16, -8), leg_l=(26, 48), leg_r=(-22, -42)),
    pose(lean=6, dy=-6, flare=0.22, drops=True, arm_r=(72, 62), arm_l=(-14, -6), leg_l=(22, 40), leg_r=(-18, -34)),
]
A('pee', pee)

# ---------------- swing / flung ----------------
swing = [
    pose(rot=0, flare=0.30, arm_l=(-140, -120), arm_r=(150, 130), leg_l=(20, 40), leg_r=(-18, -36), dy=-2),
    pose(rot=0, flare=0.34, arm_l=(-150, -100), arm_r=(160, 110), leg_l=(-10, 10), leg_r=(14, 26), dy=2),
    pose(rot=0, flare=0.32, arm_l=(-120, -150), arm_r=(130, 160), leg_l=(30, 60), leg_r=(-26, -50), dy=-4),
    pose(rot=0, flare=0.36, arm_l=(-160, -110), arm_r=(170, 120), leg_l=(-14, 4), leg_r=(18, 30), dy=4),
]
A('swing', swing)

flung = [
    pose(rot=0, flare=0.36, arm_l=(-150, -120), arm_r=(160, 130), leg_l=(30, 60), leg_r=(-26, -50)),
    pose(rot=0, flare=0.40, arm_l=(-120, -90), arm_r=(130, 100), leg_l=(10, 30), leg_r=(-8, 20)),
    pose(rot=0, flare=0.40, arm_l=(-100, -70), arm_r=(110, 80), leg_l=(-10, 10), leg_r=(12, 26)),
    pose(rot=0, flare=0.36, arm_l=(-140, -110), arm_r=(150, 120), leg_l=(20, 40), leg_r=(-18, -36)),
]
A('flung', flung)

# ---------------- wall（贴墙爬 12 帧） ----------------
wall = []
for i in range(12):
    t = i / 12.0
    ph = math.sin(t * math.pi * 2)
    wall.append(pose(
        lean=12 + 3 * ph, dx=18, flare=0.26,
        arm_l=(-150 - 20 * ph, -160 - 18 * ph),
        arm_r=(150 + 20 * ph, 160 + 18 * ph),
        leg_l=(30 + 30 * math.sin(t * math.pi * 2 + math.pi), 60 + 30 * ph),
        leg_r=(30 + 30 * math.sin(t * math.pi * 2), 60 - 30 * ph),
        head_tilt=3 * ph,
    ))
A('wall', wall, pad=2)

