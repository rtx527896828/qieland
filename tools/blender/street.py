"""街上的小件：灯柱、长椅、推车、阳伞桌、立钟、指路牌、花箱、垃圾桶、栏杆、矮柱、气球。部件借 shops.py 的。"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shops import *

ASSETS.clear()   # 只登记这个脚本自己的


@asset('lamp', group='street')
def lamp():
    """故事书式的双头灯柱，高 4.2 米：石座、铸铁柱、金箍、两盏垂下来的茄子灯"""
    lathe([(0, 0), (.34, 0), (.36, .05), (.36, .16), (.27, .24), (.25, .5), (.3, .56), (.3, .62), (.16, .7)], 'stone_cream', 20)
    lathe([(.13, .68), (.15, .74), (.09, .86), (.075, 1.5), (.065, 3.3), (.1, 3.38), (.1, 3.5), (.05, 3.58), (.045, 3.95), (0, 3.95)], 'metal_iron', 14)
    for z in (.86, 2.1, 3.44):
        with at(0, 0, z):
            torus(.085, .022, 'metal_gold', 18, 8)
    with at(0, 0, 3.93):
        lathe([(.03, 0), (.075, .06), (.09, .12), (.05, .2), (.02, .28), (0, .34)], 'metal_gold', 12, 60)
    for s in (-1, 1):
        with at(s=(s, 1, 1)):
            tube(catmull([(0, 0, 3.05), (.22, 0, 3.12), (.5, 0, 3.42), (.74, 0, 3.52), (.9, 0, 3.38), (.86, 0, 3.24)], 6), .026, 'metal_iron', 8)
            with at(.86, 0, 3.22):
                lathe([(0, -.44), (.09, -.42), (.15, -.33), (.155, -.22), (.12, -.08), (.07, 0)], 'bulb_warm', 16, 80)
                lathe([(.075, -.03), (.13, -.07), (.09, 0), (.03, .05), (.02, .1), (0, .1)], 'metal_gold', 12)
                for _ in around(5):
                    loft([[(-.03, -.07, .0), (.03, -.07, .0), (.03, -.05, .012), (-.03, -.05, .012)], [(-.004, -.165, -.13), (.004, -.165, -.13), (.004, -.155, -.12), (-.004, -.155, -.12)]], 'metal_gold')
                light(0, 0, -.2, '#ffcf8a', 9)


@asset('bench', group='street')
def bench():
    """长椅，宽 1.7 米：铸铁花架（前后腿、卷边扶手连成一笔），木条座面和靠背，靠背顶上一条弧形压条"""
    for x in (-.7, 0, .7):
        with at(x, 0, 0):
            back = catmull([(0, .3, .02), (0, .2, .2), (0, .17, .4), (0, .22, .62), (0, .31, .9)], 4)
            tube(back, .024, 'metal_iron', 7)
            rod((0, -.24, .405), (0, .18, .405), .022, 'metal_iron', 7)
            for y in (-.27, .31): box((-.035, y - .06, 0), (.035, y + .05, .03), 'metal_iron', .008)
            if x:
                tube(catmull([(0, -.28, .02), (0, -.21, .2), (0, -.24, .4), (0, -.3, .54), (0, -.27, .63), (0, -.1, .655), (0, .2, .63)], 4), .023, 'metal_iron', 7)
                tube([(0, -.27 + .055 * (1 - a / 9) * cos(a), .57 + .055 * (1 - a / 9) * sin(a)) for a in [i * .7 for i in range(9)]], .012, 'metal_iron', 5)
                tube(catmull([(0, -.2, .22), (0, -.05, .33), (0, .1, .33), (0, .19, .22)], 4), .014, 'metal_iron', 5)
                with at(0, .315, .925): sphere(.034, 'metal_gold', 8, 6)
            else:
                rod((0, -.24, .4), (0, -.27, .02), .022, 'metal_iron', 7)
    for i in range(5):
        box((-.85, -.27 + i * .088, .425), (.85, -.195 + i * .088, .46), 'timber_aubergine', .01)
    for i in range(3):
        t = .58 + i * .105
        with at(0, .178 + i * .036, t, rx=-19):
            box((-.85, -.012, 0), (.85, .018, .08), 'timber_aubergine', .01)
    pts = [(x, .885 + .1 * (1 - (x / .85) ** 2)) for x in [-.85 + 1.7 * i / 10 for i in range(11)]]
    with at(0, .262, .88, rx=-19), at(0, 0, -.88):
        prism([(-.85, .87), (.85, .87)] + pts[::-1], -.02, .02, 'timber_aubergine', .008)
        with at(0, -.022, .925): sphere(.034, 'metal_gold', 8, 5, (1.6, .4, 1))


def wheel(r, m='paint_red', spokes=8):
    """立着的车轮，轴沿 x"""
    with at(ry=90):
        torus(r, r * .09, 'metal_iron', 20, 5)
        torus(r * .9, r * .06, m, 20, 4)
        cyl(r * .17, -.05, .05, 'metal_gold', 10)
        for i in range(spokes):
            a = tau * i / spokes
            rod((0, 0, 0), (r * .88 * cos(a), r * .88 * sin(a), 0), r * .035, m, 5)


def parasol(r, h, A, B, n=12, val=.14, sag=.12):
    """伞面：n 瓣两色，中间微兜，外沿垂扇贝边；底沿在 z = 0"""
    rows = [(1, 0), (.7, h * (.3 - sag)), (.38, h * (.66 - sag)), (.05, h)]
    for i in range(n):
        m = A if i % 2 == 0 else B
        a, b = tau * i / n, tau * (i + 1) / n
        c = (a + b) / 2
        vs = []
        for q, z in rows:
            for w, k in ((a, 1), (c, .97), (b, 1)):
                vs.append((r * q * k * sin(w), -r * q * k * cos(w), z))
        fs = [(3 * j + e, 3 * j + e + 1, 3 * j + e + 4, 3 * j + e + 3) for j in range(3) for e in range(2)]
        raw(vs + [(x, y, z - .02) for x, y, z in vs], fs + [tuple(12 + v for v in f)[::-1] for f in fs], m, 60)
        p, q_ = Vector(vs[0]), Vector(vs[2])
        mid = Vector(vs[1])
        up = [p, p.lerp(mid, .5), mid, mid.lerp(q_, .5), q_]
        dn = [v - Vector((0, 0, val * k)) for v, k in zip(up, (.45, .85, 1, .85, .45))]
        raw(up + dn, [(5 + j, 6 + j, 1 + j, j) for j in range(4)], m, 60)
        raw(up + dn, [(j, 1 + j, 6 + j, 5 + j) for j in range(4)], m, 60)
    with at(0, 0, h - .02): lathe([(.05 * r, 0), (.035, .04), (.05, .1), (.02, .16), (0, .22)], 'metal_gold', 8, 60)


def cart(body_, panel, wheelm):
    """推车底盘：车厢 x ±.8、y ±.42，z .42…1.0；两只大轮、一只小脚、推把"""
    box((-.8, -.42, .42), (.8, .42, 1.0), body_, .04)
    box((-.88, -.5, .98), (.88, .5, 1.05), 'timber_honey', .02)
    for y in (-.425, .425):
        for x in (-.4, .4):
            box((x - .33, y - .02, .5), (x + .33, y + .02, .92), panel, .02)
    for s in (-1, 1):
        box((s * .8 - .015, -.32, .5), (s * .8 + .015, .32, .92), panel, .02)
    with at(-.32, 0, .437):
        for s in (-1, 1):
            with at(0, s * .52, 0, rz=90): wheel(.4, wheelm)
        rod((0, -.52, 0), (0, .52, 0), .03, 'metal_iron', 6)
    rod((.62, 0, .45), (.62, 0, .06), .035, 'metal_iron', 6)
    with at(.62, 0, .088, rz=90): wheel(.08, wheelm, 0)
    for s in (-1, 1):
        rod((.75, s * .3, .85), (1.12, s * .3, 1.02), .022, 'metal_brass', 6)
    rod((1.12, -.34, 1.02), (1.12, .34, 1.02), .03, wheelm, 8)


@asset('cart_popcorn', group='street')
def cart_popcorn():
    """爆米花车：红车厢，四根金柱撑着条纹弧顶，敞开的柜里堆成小山的爆米花和一口铜锅"""
    cart('paint_red', 'paint_cream', 'paint_yellow')
    for x in (-.74, .5):
        for y in (-.4, .4): rod((x, y, 1.04), (x, y, 2.0), .024, 'metal_gold', 6)
    # 爆米花堆
    with at(-.12, 0, 1.05, s=(1, .62, .6)):
        puff(.56, 'plush_yellow', 12, 6, .1)
    for i in range(17):
        a, q = random.random() * tau, sqrt(random.random())
        with at(-.12 + .56 * q * cos(a), .34 * q * sin(a), 1.05 + .3 * sqrt(max(0, 1 - q * q)) + .02):
            sphere(random.uniform(.06, .085), 'plush_yellow' if i % 4 == 0 else 'plush_white', 5, 4)
    with at(.18, 0, 1.62):
        lathe([(0, 0), (.12, .01), (.17, .08), (.17, .2), (.18, .22), (.05, .27), (0, .28)], 'metal_copper', 12, 50)
        rod((0, 0, .26), (0, 0, .4), .015, 'metal_iron', 5)
    # 弧顶
    n = 8
    for i in range(n):
        y0, y1 = -.52 + 1.04 * i / n, -.52 + 1.04 * (i + 1) / n
        z = lambda y: 2.02 + .3 * cos(y / .52 * pi / 2)
        m = 'canvas_red' if i % 2 == 0 else 'canvas_cream'
        raw([(-.86, y0, z(y0)), (.62, y0, z(y0)), (.62, y1, z(y1)), (-.86, y1, z(y1))], [(0, 1, 2, 3)], m, 60)
    for x, s in ((-.86, -1), (.62, 1)):
        prism_x([(-.52, 1.98)] + [(.52, 1.98)] + [(.52 * sin(pi / 2 - pi * k / 10), 2.02 + .3 * sin(pi * k / 10)) for k in range(11)], x - .02, x + .02, 'paint_red')
    box((-.88, -.54, 1.96), (.64, -.5, 2.06), 'metal_gold', .01)
    box((-.88, .5, 1.96), (.64, .54, 2.06), 'metal_gold', .01)
    raw([(-.86, -.5, 2.0), (.62, -.5, 2.0), (.62, .5, 2.0), (-.86, .5, 2.0)], [(3, 2, 1, 0)], 'paint_cream')
    bulbs([(-.8 + .27 * i, -.56, 2.0) for i in range(6)], .032, 'bulb_warm')
    # 一排纸筒
    for i in range(3):
        with at(.66, -.26 + .26 * i, 1.05):
            lathe([(.055, 0), (.085, .17), (0, .17)], 'paint_red' if i % 2 else 'paint_white', 8)
            with at(0, 0, .19): puff(.08, 'paint_cream', 6, 4, .3)
    with at(.4, -.45, .71): eggplant_flat(.32)
    light(-.1, -.2, 1.85, '#ffd08a', 4)


def prism_x(poly, x0, x1, m):
    """(y, z) 轮廓沿 x 拉"""
    mould(poly, x0, x1, m)


def eggplant_flat(h):
    with at(0, 0, -h / 2, s=(1, .35, 1)): eggplant(h, seg=10)


@asset('cart_icecream', group='street')
def cart_icecream():
    """冰淇淋车：薄荷绿车厢，冰桶盖一排，一把粉白大伞，车头一只大蛋筒"""
    cart('paint_mint', 'paint_cream', 'paint_pink')
    for i in range(3):
        with at(-.5 + .4 * i, .1, 1.05):
            cyl(.16, 0, .05, 'metal_steel', 12)
            with at(0, 0, .03): sphere(.13, ('paint_pink', 'paint_cream', 'paint_brown')[i], 10, 6, (1, 1, .7))
    rod((.1, .32, 1.0), (.1, .32, 2.45), .028, 'timber_white', 7)
    with at(.1, .32, 2.02): parasol(1.05, .5, 'canvas_pink', 'canvas_cream', 10, .13)
    # 大蛋筒招牌
    with at(-.7, -.2, 1.05):
        lathe([(0, 0), (.03, 0), (.17, .42), (.19, .43), (.19, .48), (0, .48)], 'timber_honey', 12, 40)
        for z, r, m in ((.56, .18, 'paint_pink'), (.76, .15, 'paint_cream'), (.93, .11, 'paint_mint')):
            with at(0, 0, z): sphere(r, m, 12, 7)
        with at(.02, 0, 1.06): sphere(.05, 'paint_red', 8, 5)
    # 蛋筒架
    for i in range(3):
        with at(.68, -.28 + .2 * i, 1.05):
            lathe([(.012, 0), (.055, .2), (0, .2)], 'timber_honey', 7)
            with at(0, 0, .23): sphere(.06, ('paint_pink', 'paint_white', 'paint_lilac')[i], 7, 5)
    for x, m in ((.4, 'paint_pink'),):
        with at(x, -.45, .71):
            lathe([(0, -.16), (.075, .02), (0, .02)], 'timber_honey', 8, 40)
            with at(0, 0, .06): sphere(.085, m, 8, 5)


def balloon_body(m, seg=14):
    """茄子形气球：结在原点，往上 .62 高；上头是萼叶"""
    lathe([(0, -.03), (.03, -.03), (.012, 0), (.03, .02), (.13, .09), (.19, .2), (.2, .3), (.165, .43), (.12, .52), (.07, .57), (0, .58)], m, seg, 80)


def egg_balloon(m='paint_aubergine', seg=16):
    balloon_body(m, seg)
    lathe([(.155, .465), (.128, .52), (.075, .578), (.028, .595), (.025, .68), (0, .69)], 'paint_green', 15, 60, wob=lambda a, r, z: r * (1 + .16 * cos(5 * a)) if z < .5 else r)


@asset('cart_balloon', group='street')
def cart_balloon():
    """气球车：天蓝车厢，一大捧气球（茄子、圆的、星星），一只气瓶"""
    cart('paint_sky', 'paint_yellow', 'paint_red')
    C = ['paint_aubergine', 'paint_red', 'paint_yellow', 'paint_pink', 'paint_teal', 'paint_lilac', 'paint_orange', 'paint_aubergine', 'paint_mint', 'paint_aubergine']
    P0 = Vector((-.3, 0, 1.08))
    lathe_at(-.3, 0, 1.05, [(0, 0), (.09, 0), (.1, .04), (.04, .1), (.03, .16), (0, .16)], 'metal_gold', 8)
    S = [(-.3, 0, 2.75), (.12, -.1, 2.5), (-.72, -.08, 2.48), (-.28, -.42, 2.35), (-.32, .4, 2.4), (.3, .22, 2.1), (-.86, .2, 2.05), (-.02, -.42, 1.98), (-.62, -.38, 1.95), (.05, .32, 2.75)]
    for i, (m, p) in enumerate(zip(C, S)):
        p = Vector(p)
        d = (p - P0).normalized()
        q = Vector((0, 0, 1)).rotation_difference(d)
        tube([P0 + Vector((0, 0, .1)), (P0 + p) / 2 + d * 0, p], .006, 'paint_white', 3)
        with mat4(Matrix.Translation(p) @ q.to_matrix().to_4x4()):
            if m == 'paint_aubergine': egg_balloon(m, 9)
            elif i % 4 == 2:
                with at(0, 0, .26): star3(.28, m, 5, .55, .42)
            else:
                lathe([(0, -.02), (.025, -.02), (.02, .02), (.13, .12), (.19, .26), (.17, .4), (.09, .49), (0, .51)], m, 10, 80)
    with at(.45, 0, 1.05):
        lathe([(.14, 0), (.14, .5), (.11, .6), (.04, .65), (.04, .74), (0, .74)], 'metal_steel', 12, 50)
        lathe([(.142, .22), (.142, .32)], 'paint_red', 12)
        with at(0, 0, .7): torus(.06, .012, 'paint_red', 10, 4)


@asset('parasol_table', group='street')
def parasol_table():
    """阳伞桌：伞直径 3，圆桌 .74 高，三把铁艺小椅"""
    lathe([(0, 0), (.34, 0), (.34, .05), (.12, .1), (.05, .16), (.045, .7), (.12, .72), (0, .72)], 'metal_iron', 12, 40)
    lathe([(.1, .7), (.5, .7), (.52, .72), (.52, .75), (.5, .765), (0, .765)], 'paint_cream', 24, 40)
    with at(0, 0, .735): torus(.52, .018, 'metal_gold', 24, 5)
    rod((0, 0, .7), (0, 0, 2.75), .026, 'timber_white', 8)
    with at(0, 0, 2.28): parasol(1.5, .55, 'canvas_aubergine', 'canvas_cream', 12, .17)
    with lod(.6):
        with at(.2, -.22, .765): teapot('paint_mint', k=.75)
        for x, y in ((-.24, -.18), (.05, .3)):
            with at(x, y, .765): cup('paint_pink', .9)
    for i in range(3):
        with at(rz=120 * i + 30), at(0, -.92, 0, rz=180):
            chair()


def chair():
    lathe([(0, .43), (.2, .43), (.22, .45), (.2, .475), (0, .48)], 'timber_mint', 14, 40)
    for x, y in ((-.15, -.13), (.15, -.13), (-.15, .14), (.15, .14)):
        rod((x, y, .43), (x * 1.2, y * 1.25, 0), .015, 'metal_iron', 5)
    tube(catmull([(-.17, .15, .43), (-.18, .2, .7), (-.1, .23, .88), (0, .235, .92), (.1, .23, .88), (.18, .2, .7), (.17, .15, .43)], 3), .015, 'metal_iron', 5)
    with at(0, .215, .7, rx=-10):
        for q in (-1, 1): tube([(q * (.06 + .045 * cos(a)), 0, .07 + .06 * sin(a)) for a in [tau * i / 9 for i in range(9)]], .009, 'metal_iron', 4, True)
        rod((0, 0, -.25), (0, .01, .2), .009, 'metal_iron', 4)


@asset('clock', group='street')
def clock():
    """街心立钟，高 5.5：八角石座、铸铁柱、四面钟盘的钟箱、洋葱小顶"""
    lathe([(0, 0), (.62, 0), (.62, .14), (.52, .18), (.5, .72), (.56, .78), (.56, .88), (.3, .94)], 'trim_cream', 8, 20)
    lathe([(.24, .92), (.27, .98), (.16, 1.12), (.11, 1.3), (.085, 2.4), (.08, 3.0), (.12, 3.06), (.2, 3.3), (.26, 3.36)], 'metal_iron', 12)
    for z, r in ((1.14, .165), (2.05, .1), (3.04, .12)):
        with at(0, 0, z): torus(r, .025, 'metal_gold', 14, 5)
    for a in range(4):
        with at(rz=90 * a + 45): tube(catmull([(0, -.09, 2.5), (0, -.32, 2.75), (0, -.42, 3.05), (0, -.34, 3.28), (0, -.24, 3.2)], 3), .02, 'metal_iron', 5)
    box((-.42, -.42, 3.35), (.42, .42, 4.25), 'paint_aubergine', .04)
    box((-.48, -.48, 3.3), (.48, .48, 3.4), 'metal_gold', .03)
    box((-.5, -.5, 4.22), (.5, .5, 4.34), 'metal_gold', .03)
    for a in range(4):
        with at(rz=90 * a), at(0, -.42, 3.82): face(.34)
    dome(.44, .72, 'roof_sage', 'metal_gold', 4, 12, .16, 4.33)
    with at(0, 0, 5.03): lathe([(.07, 0), (.08, .04), (.03, .09), (.05, .16), (.015, .24), (0, .3)], 'metal_gold', 8, 60)
    with at(0, 0, 5.36): star3(.14, 'metal_gold', 8)
    light(0, -.9, 3.9, '#ffe0a8', 5)


def face(r):
    """钟盘：夜里亮的盘面"""
    with at(rx=90):
        lathe([(r, 0), (r, .02), (0, .02)], 'bulb_white', 20)
        with at(0, 0, .015): torus(r, .028, 'metal_gold', 18, 4)
    for i in range(12):
        with at(ry=30 * i): box((-.012, -.034, r * .74), (.012, -.018, r * .9), 'paint_aubergine', 0)
    for a, l, w in ((-55, .5, .02), (60, .76, .014)):
        with at(ry=a): prism([(-w, -.04), (w, -.04), (w * .7, l * r * .8), (0, l * r), (-w * .7, l * r * .8)], -.05 - w * .5, -.036 - w * .5, 'paint_aubergine')


@asset('signpost', group='street')
def signpost():
    """指路牌，高 3.4：歪一点的木杆，六块箭头木牌各指各的，顶上一颗茄子"""
    for i in range(7):
        a = tau * i / 7
        with at(.24 * cos(a), .24 * sin(a), .14): puff(random.uniform(.12, .17), 'trim_grey', 6, 4, .15, (1, 1, .8))
    tube([(0, 0, 0), (.02, 0, 1), (-.02, .01, 2.1), (0, 0, 3.02)], lambda t: .085 - .02 * t, 'timber_dark', 8)
    M = ['timber_honey', 'timber_mint', 'timber_red', 'timber_white', 'timber_aubergine', 'timber_honey']
    for i, (a, L) in enumerate(((12, 1.0), (195, .9), (75, .85), (-38, 1.05), (160, .95), (-100, .8))):
        z = 2.72 - i * .27
        with at(0, 0, z, rz=a, ry=(3, -4, 2, 5, -3, 4)[i]):
            p = [(-.2, -.1), (L - .16, -.105), (L, 0), (L - .16, .105), (-.2, .1), (-.14, 0)]
            prism(p, -.115, -.075, M[i], .01)
            for x in (-.03, .04):
                with at(x, -.12, .0): sphere(.014, 'metal_iron', 5, 4)
    with at(0, 0, 2.98): eggplant(.44, seg=12)
    with at(.17, -.12, .1): puff(.12, 'leaf_lime', 6, 4)
    for x, y, m in ((.24, -.16, 'bloom_pink'), (-.2, -.2, 'bloom_yellow'), (-.27, .08, 'bloom_lavender')):
        with at(x, y, .17): puff(.075, m, 6, 4)


def lavender(x, y, z, h, m='bloom_lavender', tilt=0):
    """一穗薰衣草：细长的花穗，略歪"""
    with at(x, y, z, rx=random.uniform(-16, 16) + tilt, ry=random.uniform(-16, 16), rz=random.uniform(0, 20)):
        kit.lathe([(.012, h * .1), (.04, h * .38), (.036, h * .78), (0, h)], m, 5, 80)


@asset('planter', group='street')
def planter():
    """圆石花箱，直径 1.8：外圈薰衣草，中间一簇花"""
    lathe([(0, 0), (.72, 0), (.74, .06), (.66, .12), (.8, .4), (.88, .46), (.9, .5), (.9, .56), (.86, .6), (.76, .6), (.74, .5), (0, .5)], 'trim_cream', 28, 40)
    for i in range(10):
        with at(rz=36 * i), at(0, -.765, .3, rx=-20): sphere(.07, 'metal_gold' if i % 2 else 'trim_white', 7, 4, (1, .4, 1.2))
    for i in range(9):
        a = tau * i / 9
        with at(.52 * cos(a), .52 * sin(a), .58): puff(.24, 'leaf_hedge', 7, 4)
    with at(0, 0, .72): puff(.42, 'leaf_hedge', 9, 5)
    for i in range(44):
        a, q = i * 2.4, random.uniform(.46, .76)
        lavender(q * cos(a), q * sin(a), .6, random.uniform(.38, .52))
    for i in range(20):
        a, q = i * 2.4, .44 * sqrt((i + .5) / 20)
        with at(q * cos(a), q * sin(a), 1.1 - q * .45): puff(random.uniform(.08, .125), ('bloom_pink', 'bloom_yellow', 'bloom_white')[i % 3], 6, 4)


@asset('planter_long', group='street')
def planter_long():
    """长石花箱，4 × 1：满满的薰衣草，前沿垂着粉白小花"""
    box((-1.96, -.46, 0), (1.96, .46, .4), 'trim_cream', .03)
    for y in (-1, 1): box((-2.0, y * .43 - .07, .38), (2.0, y * .43 + .07, .5), 'trim_cream', .03)
    for x in (-1, 1): box((x * 1.93 - .07, -.38, .38), (x * 1.93 + .07, .38, .5), 'trim_cream', .03)
    for i in range(4):
        x = -1.44 + .96 * i
        for y in (-1, 1): box((x - .4, y * .465 - .015, .1), (x + .4, y * .465 + .015, .31), 'trim_white', .015)
    box((-1.88, -.38, .3), (1.88, .38, .42), 'ground_soil', 0)
    for i in range(12):
        with at(-1.7 + 3.4 * i / 11, random.uniform(-.1, .1), .5): puff(random.uniform(.28, .34), 'leaf_hedge' if i % 3 else 'leaf_lime', 7, 4, .15, (1, 1.1, .8))
    for i in range(96):
        k = i // 24
        lavender(-1.84 + 3.68 * (i % 24 + random.uniform(0, 1)) / 24, -.3 + .2 * k + random.uniform(-.06, .06), .6, random.uniform(.4, .6), tilt=(16, 6, -6, -16)[k])
    for i in range(30):
        with at(-1.8 + 3.6 * i / 29 + random.uniform(-.05, .05), -.41 + random.uniform(-.06, .05), .54 + random.uniform(-.08, .06)):
            puff(random.uniform(.05, .085), random.choice(('bloom_pink', 'bloom_white', 'leaf_lime', 'bloom_pink')), 5, 3)


@asset('bin', group='street')
def bin_():
    """茄子垃圾桶，高 1.1：肚子前面一个投放口，绿萼叶当盖"""
    lathe([(0, 0), (.2, 0), (.24, .04), (.25, .09)], 'metal_iron', 20)
    lathe([(.24, .07), (.31, .16), (.345, .3), (.33, .46), (.285, .62), (.235, .76), (.19, .86), (.1, .92), (0, .93)], 'paint_aubergine', 24, 80)
    lathe([(.29, .64), (.265, .76), (.205, .87), (.1, .94), (.045, .97), (.045, 1.04), (0, 1.05)], 'paint_green', 20, 60, wob=lambda a, r, z: r * (1 + .12 * cos(5 * a)) if z < .7 else r)
    tube([(0, 0, .97), (.01, 0, 1.03), (.05, 0, 1.08), (.12, 0, 1.09)], lambda t: .045 - .005 * t, 'paint_green', 8)
    # 投放口
    with at(0, -.34, .46, rx=12):
        ring(opening(.32, .2, 'seg', 0, -.08), opening(.25, .13, 'seg', 0, -.045), -.035, .08, 'metal_gold')
        raw([(x, -.012, z) for x, z in opening(.27, .15, 'seg', 0, -.055)], [tuple(range(15))], 'eye_black')
    for s in (-1, 1):
        with at(s * .11, -.312, .3): sphere(.026, 'eye_black', 8, 5)
    tube([(.075 * sin(a), -.348, .27 - .04 * cos(a)) for a in [-1.1 + 2.2 * i / 7 for i in range(8)]], .008, 'eye_black', 4)


@asset('railing', group='street')
def railing():
    """铸铁栏杆一节，长 3 高 .95，两头对接：立柱在 x = −1.5（右头接下一节的柱子）"""
    def post(x):
        with at(x, 0, 0):
            lathe([(0, 0), (.075, 0), (.08, .05), (.045, .1), (.035, .2), (.035, .8), (.05, .83), (.05, .86), (0, .87)], 'metal_iron', 10, 40)
            with at(0, 0, .84): eggplant(.17, 'metal_gold', 'metal_gold', 8)
    post(-1.5)
    for z, r in ((.14, .018), (.62, .014), (.78, .026)):
        rod((-1.5, 0, z), (1.5, 0, z), r, 'metal_iron', 6)
    for i in range(1, 12):
        x = -1.5 + .25 * i
        rod((x, 0, .14), (x, 0, .62), .012, 'metal_iron', 5)
        if i % 2:
            with at(x, 0, .38): sphere(.03, 'metal_gold', 6, 4, (1, 1, 1.5))
    for i in range(12):
        x = -1.375 + .25 * i
        with at(x, 0, .7, rx=90): torus(.062, .01, 'metal_iron', 10, 4)
    for i in range(6):
        x = -1.25 + .5 * i
        for s in (-1, 1):
            tube([(x + s * (.1 - .055 * cos(a * .5)) , 0, .38 + .16 * sin(a - pi / 2)) for a in [pi * k / 6 for k in range(7)]], .009, 'metal_iron', 4)


@asset('bollard', group='street')
def bollard():
    """矮柱，高 .8：铸铁柱身，茄子头"""
    lathe([(0, 0), (.13, 0), (.14, .05), (.1, .1), (.085, .16), (.075, .44), (.1, .47), (.1, .5), (.06, .52), (0, .52)], 'metal_iron', 14, 40)
    with at(0, 0, .485): torus(.1, .018, 'metal_gold', 14, 5)
    with at(0, 0, .5): eggplant(.31, seg=14)


@asset('balloon', group='street', moving=True, ao=.3)
def balloon():
    """茄子气球：原点在绳子末端，绳长 1.6"""
    tube(catmull([(0, 0, 0), (.02, .01, .5), (-.02, -.01, 1.1), (0, 0, 1.6)], 5), .006, 'paint_white', 4)
    with at(0, 0, 1.62): egg_balloon(seg=20)


if __name__ == '__main__':
    main()
