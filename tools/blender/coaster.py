"""水晶过山车：车站、领头车和车厢、五种紫水晶簇、晶洞拱门"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rides_kit import *


# ---------- 水晶 ----------
def crystal(r, h, mat, n=6, tip=.24, taper=.86):
    """一根棱柱晶体，底在 0、朝 +Z：六面，尖是斜切的，棱不完全一样长"""
    k = [r * random.uniform(.82, 1.12) for _ in range(n)]
    a = [tau * (i + random.uniform(-.16, .16)) / n for i in range(n)]
    ring = lambda s, z, zz: [(k[i] * s * cos(a[i]), k[i] * s * sin(a[i]), z + zz[i]) for i in range(n)]
    t = h * tip
    sh = [random.uniform(-.5, .35) * t * .6 for _ in range(n)]
    off = (random.uniform(-.3, .3) * r, random.uniform(-.3, .3) * r)
    mid = ring((1 + taper) / 2, h * .5, [0] * n)
    top = ring(taper, h - t, sh)
    e = [((p[0] + off[0]) * .16 + off[0], (p[1] + off[1]) * .16 + off[1], h - t * .06 + q * .1) for p, q in zip(top, sh)]
    vs = ring(.8, 0, [0] * n) + ring(1, h * .12, [0] * n) + mid + top + e + [(off[0], off[1], h)]
    fs = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(4) for i in range(n)]
    fs += [(4 * n + i, 4 * n + (i + 1) % n, 5 * n) for i in range(n)]
    raw(vs, fs, mat, 8)


def rock(rx, ry, h, mat='rock_violet', seg=18, rows=6, seed=0, rough=.3):
    """一块矮石头，底在 -0.1"""
    def f(u, v):
        a, p = tau * u, v * pi / 2
        x, y, z = cos(p) ** .7 * sin(a), -cos(p) ** .7 * cos(a), sin(p)
        q = 1 + rough * noise.noise(Vector((x * 1.7 + seed, y * 1.7, z * 1.7 + seed * .37))) + rough * .4 * noise.noise(Vector((x * 4 + seed, y * 4, z * 4)))
        return (rx * x * q, ry * y * q, max(-.1, h * z * q) if v > 0 else -.1)
    surf(f, seg, rows, mat, wrap=True, smooth=28)


MATS = ('crystal_purple', 'crystal_violet', 'crystal_purple', 'crystal_pink', 'crystal_purple', 'crystal_ice', 'crystal_violet', 'crystal_purple', 'crystal_pink')


def cluster(H, spread, n, thick, small=10, base=None):
    """水晶簇：中间一根主晶，周围一圈圈往外斜、越来越矮"""
    b = base or spread
    for i in range(5):
        a = tau * i / 5 + random.uniform(-.3, .3)
        with at(b * .5 * cos(a), b * .5 * sin(a), 0, rz=random.uniform(0, 360)):
            rock(b * random.uniform(.5, .72), b * random.uniform(.45, .62), H * .035 + b * random.uniform(.16, .3), seed=i * 7.3 + H)
    with at(0, 0, 0):
        rock(b * .75, b * .7, H * .05 + b * .34, seed=H * 1.7)
    with at(0, 0, -.1, rz=20, ry=2.5):
        crystal(thick, H * .998, 'crystal_purple', 6, .2)
    for i in range(n):
        t = (i + 1) / n
        a = i * 2.39996 + random.uniform(-.25, .25)
        r = spread * (.2 + .58 * t ** .8)
        h = H * (.86 - .62 * t ** .75) * random.uniform(.85, 1.12)
        with at(r * cos(a), r * sin(a), -.1, rz=math.degrees(a)), at(ry=6 + 26 * t * random.uniform(.6, 1.2)):
            crystal(thick * (.86 - .42 * t) * random.uniform(.8, 1.15), h, MATS[random.randrange(9)], 6, random.uniform(.18, .32))
    for i in range(small):                          # 石头缝里的小晶芽
        a = i * 2.39996 + 1
        r = b * random.uniform(.72, 1.0)
        with at(r * cos(a), r * sin(a), 0, rz=math.degrees(a)), at(ry=random.uniform(10, 48)):
            crystal(thick * random.uniform(.13, .24), H * random.uniform(.07, .15) + .25, MATS[random.randrange(9)], 5, .34)


@ride('crystal_1')
def crystal_1():
    cluster(3, 1.15, 7, .36, 6)


@ride('crystal_2')
def crystal_2():
    cluster(6, 2.1, 10, .66, 9)
    light(0, -2.4, 1.2, '#b06bff', 6)


@ride('crystal_3')
def crystal_3():
    cluster(10, 3.4, 14, 1.0, 12)
    light(0, -4, 1.8, '#b06bff', 9)
    light(2, 4, 1.8, '#ff8fe0', 8)


@ride('crystal_4', edge=4)
def crystal_4():
    cluster(16, 5.2, 19, 1.5, 16)
    for a in (0, 120, 240):
        with at(rz=a):
            light(0, -6.2, 2.6, ('#b06bff', '#ff8fe0', '#8fa8ff')[a // 120], 11)


@ride('crystal_5', edge=5)
def crystal_5():
    cluster(26, 8, 26, 2.2, 22)
    for a in (0, 90, 180, 270):
        with at(rz=a):
            light(0, -9.4, 3.4, ('#b06bff', '#ff8fe0', '#8fa8ff', '#b06bff')[a // 90], 15)


@ride('crystal_gate')
def crystal_gate():
    """晶洞拱门：净宽 6、净高 7、深 8（沿 y）。石头的里面只到 x = ±3.15、z = 7.15"""
    def arch(u, r, h):                             # u 从右脚走到左脚
        a = pi * u
        return Vector((r * cos(a), 0, h * sin(a) ** .6))
    def inner(u, v):
        y = -4 + 8 * v
        p = arch(u, 3.45, 7.45)
        n = noise.noise(Vector((p.x * .7, y * .7, p.z * .7)))
        flare = .55 * (abs(2 * v - 1) ** 4)
        k = 1 + .045 * n + flare * .16
        x = p.x * k * (1 + .1 * sin(pi * u) ** .5 * (1 - sin(pi * u)))
        return Vector((x, y, max(-.1, p.z * k)))
    def outer(u, v):
        y = -3.95 + 7.9 * v
        p = arch(u, 6.3, 10.2)
        n = noise.noise(Vector((p.x * .28 + 3, y * .3, p.z * .28))) + .4 * noise.noise(Vector((p.x * .8, y * .8, p.z * .8 + 5)))
        k = 1 + .2 * n - .13 * abs(2 * v - 1) ** 3
        return Vector((p.x * k, y * (1 + .1 * n), max(-.1, p.z * k)))
    surf(inner, 26, 10, 'rock_violet', smooth=28)
    surf(outer, 26, 10, 'rock_violet', smooth=28, flip=True)
    for v in (0, 1):
        def cap(u, t):
            q = inner(u, v).lerp(outer(u, v), t)
            return q + Vector((0, (-1 if v == 0 else 1) * .55 * sin(pi * t) * (1 + .5 * noise.noise(q * .9)), 0))
        surf(cap, 26, 4, 'rock_violet', smooth=28, flip=(v == 0))
    # 外面长满晶体：从石头里往外、往上散开；越靠近拱顶越高
    for sy in (-1, 0, 1):
        for i in range(11):
            u = (i + .5 + .2 * sy) / 11
            q = outer(u, .5 + .3 * sy)
            a = math.degrees(math.atan2(q.x, q.z * .75 + 1.5))
            top = 1 - abs(2 * u - 1)
            L = .5 + random.uniform(2.2, 3.6) * (.8 + .75 * top)
            d = Vector((q.x, 0, q.z)).normalized()
            with at(*(q - d * 1.25), ry=a * .85 + random.uniform(-9, 9), rx=-sy * -14 + random.uniform(-7, 7)):
                crystal(random.uniform(.4, .72), L, MATS[random.randrange(9)], 6, random.uniform(.2, .32))
                with at(.55, .35, .1, ry=random.uniform(12, 26), rx=random.uniform(-16, 16)):
                    crystal(random.uniform(.2, .32), L * random.uniform(.45, .65), MATS[random.randrange(9)], 6, .3)
    # 洞口两边立着的大晶柱
    for sy in (-1, 1):
        for sx in (-1, 1):
            for x, y, h, r, tilt in ((4.5, 4.2, 6.6, .75, 7), (5.6, 3.7, 4.6, .6, 15), (3.95, 4.7, 2.6, .36, 4), (5.3, 4.9, 2.1, .34, 20)):
                with at(sx * x, sy * y, -.1, ry=sx * tilt, rx=-sy * 6):
                    crystal(r, h * random.uniform(.92, 1.1), MATS[random.randrange(9)], 6, .26)
    # 洞顶和洞壁里的小晶芽，发亮，不伸进净空
    for i in range(26):
        u, v = random.uniform(.1, .9), random.uniform(.08, .92)
        q = inner(u, v)
        d = Vector((-q.x, 0, 3 - q.z)).normalized()
        with mat4(Matrix.Translation(q - d * .12) @ Vector((0, 0, 1)).rotation_difference(d).to_matrix().to_4x4()):
            crystal(random.uniform(.07, .12), .34, ('crystal_pink', 'crystal_ice')[i % 2], 5, .4)
    for y in (-2.6, 0, 2.6):
        light(0, y, 5.6, '#c884ff', 9)
    light(0, -5.4, 2.2, '#ff8fe0', 8)
    light(0, 5.4, 2.2, '#8fa8ff', 8)


# ---------- 车 ----------
def car(lead):
    """茄子鞋一样的车厢：圆鼻子朝前，后背高，中间开口坐两个人；下面金色底框和轮架"""
    rim = mix((0, 50), (18, 48), (74, 9), (100, 7), (150, 40), (180, 44))
    ht = mix((0, .5), (60, .5), (120, .62), (180, .74))
    dark = 'paint_aubergine'
    tub(.745, 1.24, 1.2, .42, ht, .74, rim, dark if lead else 'paint_lilac', 'cord_cream' if lead else 'cord_aubergine', .06, floor=.46, seg=56, rows=8, p=.72, plan=2.5, low=-74, rimmat='metal_gold' if lead else 'paint_aubergine', rimr=.045)
    # 腰上的金线
    seg = 48
    def waist(o, z):
        out = []
        for i in range(seg):
            a = tau * i / seg
            c, s = cos(a), sin(a)
            q = (abs(c) ** 2.5 + abs(s) ** 2.5) ** (-1 / 2.5)
            out.append(((.745 + o) * q * s, -((1.24 if c > 0 else 1.2) + o) * q * c, z))
        return out
    tube(waist(.012, .7), .026, 'metal_gold', 6, closed=True)
    loft([waist(-.2, .28), waist(-.13, .28), waist(-.11, .31), waist(-.11, .36), waist(-.16, .4)], 'metal_gold', True, 30)
    # 两排座：垫子和靠背
    for y, n in ((-.2, 0), (.62, 1)):
        with at(0, y, 0):
            box((-.42, -.24, .44), (.42, .26, .62), 'cord_red' if lead else 'cord_cream', .05)
            with at(0, .31, .6, rx=-8):
                w = .4 if n else .46
                loft([[(-w, -.05, 0), (w, -.05, 0), (w, .05, 0), (-w, .05, 0)], [(-w, -.05, .3), (w, -.05, .3), (w, .05, .3), (-w, .05, .3)], [(-w * .7, -.045, .43), (w * .7, -.045, .43), (w * .7, .045, .43), (-w * .7, .045, .43)], [(-w * .35, -.03, .47), (w * .35, -.03, .47), (w * .35, .03, .47), (-w * .35, .03, .47)]], 'cord_red' if lead else 'cord_cream', True, 50)
            seat(f'rider{n}', 0, 0, .625)
            # 压杆：横在腿前面
            tube(catmull([(-.5, -.3, .72), (-.46, -.36, .86), (0, -.4, .9), (.46, -.36, .86), (.5, -.3, .72)], 4), .024, 'metal_gold', 8)
    # 轮架
    for y in (-.78, .78):
        box((-.5, y - .1, .16), (.5, y + .1, .3), 'metal_iron', .03)
        for s in (-1, 1):
            box((s * .4, y - .28, .12), (s * .5, y + .28, .24), 'metal_iron', .02)
            for d in (-.2, .2):
                wheel(.13, .09, 'rubber_black', 'metal_gold', s * .55, y + d)
    rod((0, 1.1, .3), (0, 1.3, .3), .05, 'metal_iron', 8)
    # 车尾的萼叶和弯把
    with at(0, 1.21, .8, rx=-80):
        calyx(.42, .2, 'paint_green', 5, stem=0, th=.04)
        lathe([(.075, 0), (.06, .06), (.07, .11), (.05, .125), (0, .125)], 'paint_green', 12, 60)
    if lead:                                        # 领头车：笑脸、金色星冠、两盏灯
        for s in (-1, 1):
            with at(s * .26, -1.19, .86):
                sphere(.062, 'eye_black', 14, 10)
            with at(s * .42, -1.075, .74), at(s=(1, .5, .8)):
                sphere(.06, 'paint_pink', 12, 6)
            with at(s * .5, -1.02, .5, rx=90):
                lathe([(0, -.04), (.08, -.04), (.095, .06), (.08, .09)], 'metal_gold', 14)
                with at(0, 0, .075):
                    sphere(.075, 'bulb_white', 12, 6)
        tube([(.14 * t, -1.225 + .03 * t * t, .82 - .1 * (1 - t * t)) for t in [i / 6 - 1 for i in range(13)]], .02, 'paint_pink', 6)
        with at(0, -.93, 1.12, rx=22):
            star3(.22, 'metal_gold', 8)
            with at(0, 0, -.24):
                lathe([(.06, 0), (.035, .06), (.025, .14)], 'metal_gold', 8)
        light(0, -1.7, .7, '#fff0d0', 6)
    else:                                           # 车厢：鼻子上三颗铆钉、侧面一颗星
        for s in (-1, 1):
            with at(s * .742, -.62, .56, rz=s * 78):
                star3(.1, 'metal_gold', 8)
        for x in (-.2, 0, .2):
            with at(x, -1.225 + abs(x) * .06, .82):
                dot(.03, 'metal_gold')


@ride('coaster_lead', moving=True)
def coaster_lead():
    car(True)


@ride('coaster_car', moving=True)
def coaster_car():
    car(False)


# ---------- 车站 ----------
@ride('coaster_station', edge=4)
def coaster_station():
    L, W, G = 13, 6.4, 1.3                          # 半长、半宽（台阶在外面到 7）、槽的半宽
    box((-L, -G - .2, 0), (L, G + .2, .3), 'rock_violet', 0)
    for s in (-1, 1):
        y0, y1 = sorted((s * (G + .14), s * W))
        box((-L, y0, 0), (L, y1, 1.56), 'stone_grey', .05)
        # 站台铺木板，靠轨道一条黄边
        box((-L, y0, 1.56), (L, y1, 1.68), 'wood_raw', .02)
        a, b = sorted((s * G, s * (G + .34)))
        box((-L, a, 1.5), (L, b, 1.7), 'trim_cream', .02)
        a, b = sorted((s * (G + .36), s * (G + .46)))
        box((-L, a, 1.6), (L, b, 1.695), 'paint_yellow', 0)
        a, b = sorted((s * (W - .02), s * (W + .1)))
        box((-L, a, 1.42), (L, b, 1.7), 'timber_aubergine', .02)
    # 正面的台阶
    for i in range(6):
        box((-2.2, -W - .1 - .3 * (5 - i) + .0, 0), (2.2, -W + .02, 1.68 * (i + 1) / 6 - .005 * i), 'trim_cream', .02)
    def fence(xs, y):
        for a, b in zip(xs, xs[1:]):
            rod((a, y, 2.55), (b, y, 2.55), .045, 'metal_gold', 6)
            rod((a, y, 1.86), (b, y, 1.86), .03, 'metal_gold', 6)
        for i, x in enumerate(xs):
            with at(x, y, 1.68):
                if i % 4 == 0:
                    cyl(.08, 0, .95, 'timber_aubergine', 8)
                    with at(0, 0, .95):
                        crystal(.09, .3, 'crystal_pink', 6, .5)
                else:
                    baluster(.86, 'paint_cream', 'metal_gold', .055)
    fence([-12.8 + i * .53 for i in range(20)], -6.25)
    fence([12.8 - i * .53 for i in range(20)], -6.25)
    fence([-12.8 + i * .533 for i in range(49)], 6.25)
    # 木屋架：每 4.8 米一榀，柱子在站台外侧和轨道边各一排
    bays = [-12, -7.2, -2.4, 2.4, 7.2, 12]
    ridge, eave = 9.6, 5.9
    slope = lambda y: ridge - (ridge - eave) * (abs(y) / 6.6) ** .82
    for bx in bays:
        for s in (-1, 1):
            with at(bx, s * 5.6, 0):
                lathe([(.4, 1.68), (.42, 1.74), (.42, 2.05), (.3, 2.16)], 'stone_grey', 8)
                box((-.17, -.17, 2.1), (.17, .17, slope(5.6) - .1), 'timber_dark', .03)
                box((-.23, -.23, 2.12), (.23, .23, 2.3), 'metal_gold', .02)
                box((-.24, -.24, 5.2), (.24, .24, 5.36), 'metal_gold', .02)
            tube([(bx, s * y, slope(y) - .16) for y in (0, .8, 1.8, 3, 4.4, 5.7, 6.7)], .15, 'timber_dark', 4)
            tube(catmull([(bx, s * 5.45, 3.7), (bx, s * 5.0, 4.9), (bx, s * 3.9, 5.75), (bx, s * 2.6, 6.2)], 5), .11, 'timber_dark', 6)
        box((bx - .13, -5.6, 6.08), (bx + .13, 5.6, 6.38), 'timber_dark', .03)
        box((bx - .11, -.11, 6.38), (bx + .11, .11, ridge - .2), 'timber_dark', .02)
        with at(bx, 0, 6.05):                        # 吊下来的水晶灯
            rod((0, 0, -.5), (0, 0, .05), .025, 'metal_iron', 6)
            with at(0, 0, -.45, rx=180):
                lathe([(.1, -.06), (.24, .0), (.2, .08)], 'metal_gold', 8)
                crystal(.17, .62, 'bulb_lilac', 6, .45)
        if abs(bx) > 1:
            pass
    # 屋面：两坡，弯的，木瓦外面压金线；屋脊长一排水晶
    for s in (-1, 1):
        ys = [0, .8, 1.8, 3, 4.4, 5.7, 6.8]
        up = [(s * y, slope(y) + .16) for y in ys]
        dn = [(s * y, slope(y) - .02) for y in ys]
        f1 = lambda P_: (lambda u, v: (-13 + 26 * u, *[P_[min(5, int(v * 6))][k] + (P_[min(5, int(v * 6)) + 1][k] - P_[min(5, int(v * 6))][k]) * (v * 6 - min(5, int(v * 6))) for k in (0, 1)]))
        surf(f1(up), 8, 6, 'roof_aubergine', smooth=50, flip=s < 0)
        surf(f1(dn), 8, 6, 'wood_raw', smooth=50, flip=s > 0)
        y, z = s * 6.8, slope(6.8)
        for k in range(26):                           # 檐口的波浪木板
            x0 = -13 + k
            pts = [(x0 + .02, z + .2), (x0 + .02, z - .12)] + [(x0 + .5 - .48 * cos(pi * j / 6), z - .12 - .3 * sin(pi * j / 6)) for j in range(1, 6)] + [(x0 + .98, z - .12), (x0 + .98, z + .2)]
            a, b = sorted((y, y + s * .07))
            prism(pts, a, b, 'timber_mint' if k % 2 else 'timber_white')
        rod((-13.05, y + s * .04, z + .22), (13.05, y + s * .04, z + .22), .07, 'metal_gold', 6)
        dots([(-12.5 + k, y + s * .1, z - .5) for k in range(26)], .07, ['bulb_warm', 'bulb_lilac'])
        for ex in (-1, 1):                            # 山墙：封檐板
            for a, b in zip(ys, ys[1:]):
                P0, P1 = (ex * 13.02, s * a, slope(a)), (ex * 13.02, s * b, slope(b))
                tube([P0, P1], .17, 'timber_aubergine', 6)
    for ex in (-1, 1):                               # 两头：山花里的木格和一颗大星
        with at(ex * 12.9, 0, 0, rz=ex * 90):
            with at(0, -.35, 7.75):
                star3(1.05, 'metal_gold', 8)
            for x in (-2.6, -1.7, 1.7, 2.6):
                box((x - .09, -.1, 6.2), (x + .09, .1, slope(x) - .1), 'timber_dark', .02)
    # 正面的招牌
    with at(0, -7.0, 6.35):
        prism([(-3.4, -.05), (3.4, -.05), (3.6, .55), (3.0, 1.15), (1.4, 1.5), (0, 1.95), (-1.4, 1.5), (-3.0, 1.15), (-3.6, .55)], -.12, .12, 'paint_aubergine', .04)
        with at(0, 0, .22):
            text('水晶过山车', 1.0, 'paint_cream', .1, .015, y=-.16)
        dots([(x, -.16, z) for x, z in ((-3.2, .1), (-3.35, .55), (-2.9, 1.02), (-2.1, 1.22), (-1.35, 1.38), (-.7, 1.62), (0, 1.82), (.7, 1.62), (1.35, 1.38), (2.1, 1.22), (2.9, 1.02), (3.35, .55), (3.2, .1))], .07)
        for x in (-2.2, 2.2):
            rod((x, .05, .2), (x, 1.0, .9), .06, 'metal_iron', 6)
    # 屋脊和四角的紫水晶
    for i in range(15):
        x = -12.2 + i * 1.743
        h = 1.0 + .9 * (i % 2) + (1.6 if i in (0, 7, 14) else 0)
        with at(x, 0, ridge - .1, ry=random.uniform(-14, 14), rx=random.uniform(-12, 12)):
            crystal(.24 + h * .07, h, MATS[i % 6], 6, .3)
    for sx in (-1, 1):
        for sy in (-1, 1):
            with at(sx * 12.2, sy * 6.2, 0):
                rock(1.9, 1.3, 1.5, seed=sx * 3 + sy)
                for k, (x, y, h, r, t) in enumerate(((0, .1, 4.9, .5, 4), (.7, -.2, 3.3, .38, 14), (-.8, -.2, 2.8, .36, -13), (.1, -.7, 2.3, .3, 3))):
                    with at(x * 1.1, y * sy * -1, .2, ry=t, rx=sy * -7):
                        crystal(r, h, MATS[(k + sx + 1) % 6], 6, .28)
    for s in (-1, 1):                                # 台阶两边
        with at(s * 3.0, -6.75, 0):
            rock(.8, .5, .9, seed=s * 5)
            with at(0, 0, .1, ry=s * 6):
                crystal(.3, 2.6, 'crystal_purple', 6, .3)
            with at(s * .4, -.1, .1, ry=s * 18):
                crystal(.2, 1.6, 'crystal_pink', 6, .3)
    # 站台中段的操作台
    with at(3.6, -2.7, 1.68):
        cbox(.9, .5, .95, 'timber_aubergine', .03)
        with at(0, -.0, .95, rx=14):
            cbox(1.0, .6, .08, 'metal_brass', .02)
            for i, m in enumerate(('bulb_red', 'bulb_mint', 'bulb_yellow')):
                with at(-.28 + i * .28, 0, .1):
                    dot(.055, m)
    for x in (-9.6, 0, 9.6):
        light(x, -3.2 if x else -9.4, 5 if x else 6.3, '#ffd59a', 10)
        light(x, 3.2, 5, '#d9a8ff', 10)


main()
