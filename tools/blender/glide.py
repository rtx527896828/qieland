"""蒲公英滑翔：发射塔（一棵巨大的蒲公英）、叶子滑翔翼、天上的圈、海上的靶子、地上的小蒲公英"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from isles_kit import *


def fib(n):
    """球面上均匀的 n 个方向"""
    for i in range(n):
        z = 1 - 2 * (i + .5) / n
        a = i * 2.399963
        r = sqrt(1 - z * z)
        yield Vector((r * cos(a), r * sin(a), z))


def seed(d, r0, r1, spread, hairs, mat='plush_white', heart='bulb_white', hr=.09, w=.05, stem='paint_cream'):
    """一粒种子：从 r0 伸到 r1 的细杆，头上一把往外张的绒毛"""
    t = d.orthogonal().normalized()
    b = d.cross(t)
    rod(d * r0, d * r1, hr * .28, stem, 3)
    p = d * r1
    vs, fs = [], []
    for i in range(hairs):
        a = tau * i / hairs + r1
        o = t * cos(a) + b * sin(a)
        s = d.cross(o)
        tip = p + o * spread + d * spread * (.55 if i % 2 else .3)
        k = len(vs)
        vs += [p - s * w * .4, p + s * w * .4, tip + s * w * .5, tip - s * w * .5]
        fs += [(k, k + 1, k + 2, k + 3), (k + 3, k + 2, k + 1, k)]
    raw(vs, fs, mat, 80)
    if heart:
        with at(*p):
            sphere(hr, heart, 6, 4)


def stalk(pts, r0, r1, mat='paint_green', sides=14):
    tube(pts, lambda t: r0 + (r1 - r0) * t, mat, sides, smooth=80)


def tooth_leaf(L, w, mat, lift=.5, droop=.6, th=.05):
    """蒲公英的锯齿叶：从原点往 -Y"""
    n = 16
    pts = [(-L * t, L * (lift * t - (lift + droop) * t * t * .8)) for t in [i / n for i in range(n + 1)]]
    petal(pts, lambda t: w * (.35 + .65 * sin(min(1, t * 1.15) * pi) ** .8) * (1 - .55 * ((t * 5) % 1)) * (1 - t ** 6), mat, th, .25)


def flower(r, h):
    """开着的黄花头，底在原点"""
    lathe([(r * .15, 0), (r * .5, h * .2), (r * .55, h * .5), (0, h * .6)], 'paint_green', 10, 70)
    for k, (n, l, up) in enumerate(((16, 1.0, .25), (14, .8, .55), (10, .52, .85))):
        for _ in around(n, 0, k * 9):
            petal([(-r * .2, h * .45), (-r * l * .6, h * (.45 + up * .4)), (-r * l, h * (.45 + up * .42 - .06))], lambda t: r * .13 * (1 - t * .3), ('paint_yellow', 'plush_yellow', 'paint_orange')[k], r * .03)
    with at(0, 0, h * .75):
        sphere(r * .28, 'paint_orange', 10, 6, (1, 1, .6))


@ride('dandelion_tower', edge=4)
def dandelion_tower():
    """高 33 米。塔身中空一根茎，18 米高处一圈木台，正面 -Y 伸出一条起飞的跳板"""
    TOP = 18.0
    bend = lambda z: (.9 * sin(z / 34 * pi), .5 * sin(z / 24 * pi) - .3)
    c = lambda z: Vector((bend(z)[0] * min(1, z / 6), bend(z)[1] * min(1, z / 6), z))
    pts = [c(27.0 * i / 26) for i in range(27)]
    stalk([Vector((0, 0, -1))] + pts, 1.45, .8, 'plush_leaf', 18)
    for q in range(9):                                   # 茎上的纵纹
        a = tau * q / 9
        tube([p + Vector((cos(a), sin(a), 0)) * (1.45 - .65 * i / 26) for i, p in enumerate(pts)], .08, 'plush_pea', 4)
    # 根部：一圈锯齿大叶，和一扇小门
    for i in range(11):
        a = 360 * i / 11 + 16
        if abs((a + 180) % 360 - 180) < 24:
            continue
        with at(rz=a), at(0, -1.2, .15):
            tooth_leaf(random.uniform(6.2, 8.4), 1.5, ('paint_green', 'plush_leaf', 'leaf_lime')[i % 3], .55, .62, .09)
    with at(0, -1.5, 0):
        prism([(1.15, 0)] + arc(0, 1.7, 1.15, 0, 180, 12) + [(-1.15, 0)], -.25, .9, 'timber_dark', .05)
        prism([(.88, .02)] + arc(0, 1.7, .88, 0, 180, 12) + [(-.88, .02)], -.32, -.2, 'timber_honey', .03)
        arch_trim(1.76, 2.58, .24, -.36, -.1, 'trim_cream', 12)
        with at(.55, -.36, 1.2):
            dot(.1, 'metal_gold')
        with at(0, -.34, 1.85, rx=90):
            lathe([(0, .02), (.3, .02)][::-1], 'glass_window', 12)
            torus(.32, .06, 'metal_gold', 12, 5)
    with at(0, -2.1, 3.7):
        board('蒲公英滑翔', 5.4, 1.25, .9, 'timber_honey', 'paint_aubergine', dz=-.34)
        for s in (-1, 1):
            with at(s * 2.9, -.05, -.1):
                lantern(.22)
    # 绕着茎上去的楼梯
    n = 74
    for i in range(n):
        z = .5 + (TOP - .6) * i / n
        q = c(z)
        with at(q.x, q.y, z, rz=40 + i * 17.5):
            box((-.36, -2.55, -.06), (.36, -1.1 + .5 * z / TOP, .06), 'timber_raw' if i % 2 else 'timber_honey', 0)
            if i % 2 == 0:
                rod((0, -2.48, 0), (0, -2.48, .95), .035, 'timber_dark', 5)
    tube([c(.5 + (TOP - .6) * i / n) + Vector((2.48 * sin(radians(40 + i * 17.5)), -2.48 * cos(radians(40 + i * 17.5)), .95)) for i in range(n)], .05, 'cord_cream', 5)
    # 上面的木台：花托一样往外翻的叶子托着
    o = c(TOP)
    with at(o.x, o.y, TOP):
        lathe([(1.0, -1.6), (1.6, -1.1), (3.9, -.3), (4.1, -.12)], 'paint_green', 28, 60)
        for _ in around(12):
            petal([(-3.4, -.35), (-4.3, -.1), (-4.9, -.5), (-5.2, -1.3)], lambda t: .95 * (1 - t) ** .6 + .02, 'plush_leaf', .08)
        lathe([(.7, -.12), (4.2, -.12), (4.2, .1), (.7, .1)], 'wood_raw', 32, 40)
        rail_ring(4.0, .1, 1.0, 22, 338, .62, 'timber_dark', 'timber_honey', 'paint_cream')
        # 跳板
        box((-1.25, -7.4, -.1), (1.25, -3.9, .1), 'wood_raw', .03)
        for s in (-1, 1):
            rod((s * 1.1, -7.2, -.1), (s * .8, -1.6, -1.5), .1, 'timber_dark', 7)
            for y in (-7.3, -5.7):
                rod((s * 1.2, y, 0), (s * 1.2, y, 1.0), .06, 'timber_dark', 6)
            tube([(s * 1.2, -7.3, .95), (s * 1.2, -5.7, .9), (s * 1.45, -4.0, 1.0)], .04, 'cord_cream', 5)
            with at(s * 1.2, -7.3, 1.1):
                dot(.14, 'bulb_mint')
        for i in range(3):
            raw([(-.7, -5.2 - i * .7, .115), (0, -5.75 - i * .7, .115), (.7, -5.2 - i * .7, .115), (.7, -5.0 - i * .7, .115), (0, -5.5 - i * .7, .115), (-.7, -5.0 - i * .7, .115)], [(0, 1, 4, 5), (1, 2, 3, 4)], 'paint_yellow')
        socket('launch', 0, -6.2, .1)
        # 台上的风向袋
        with at(2.9, 1.4, .1):
            rod((0, 0, 0), (0, 0, 3.6), .06, 'timber_white', 6)
            for i in range(4):
                with at(0, 0, 3.4):
                    tube([(-i * .5, 0, -.07 * i * i), (-(i + 1) * .5, 0, -.07 * (i + 1) ** 2)], .3 - .05 * i, 'canvas_orange' if i % 2 else 'canvas_cream', 9)
    light(o.x, o.y - 4, TOP + 2.6, '#ffe6c0', 11)
    # 绒球
    e = c(27.0) + Vector((0, 0, 2.6))
    light(e.x, e.y, e.z + 1, '#fff0d8', 15, 1.6)
    with at(*e):
        sphere(1.5, 'plush_brown', 18, 10)
        lathe([(.75, -2.8), (1.5, -1.6), (1.65, -.9), (1.2, -.7)], 'plush_leaf', 16, 60)
        for i, d in enumerate(fib(330)):
            if d.x > .62 and d.z > -.2 and i % 3:         # 顺风的一边已经吹走了一些
                continue
            seed(d, 1.4, random.uniform(5.2, 6.0), 1.35, 9, 'plush_white', 'bulb_white' if i % 3 == 0 else None, .13, .17)
    # 飘在半空的几粒
    for x, y, z, k in ((8.3, -1, 28, 1.3), (9.8, 1.8, 31.5, 1.1), (12.2, -.6, 30, 1)):
        with at(e.x + x - .9, e.y + y, z, ry=24, s=k):
            seed(Vector((.2, 0, 1)).normalized(), -1.5, .3, 1.0, 9, 'plush_white', 'bulb_white', .1, .085)
            with at(-.3, 0, -1.6):
                sphere(.14, 'plush_brown', 8, 6, (1, 1, 2))
    # 旁边一矮一高两朵黄花
    for x, y, h, r in ((-3.4, 2.6, 8.2, 1.7), (3.6, 2.9, 5.4, 1.35)):
        s = [Vector((x, y, -.5)), Vector((x * 1.05, y * 1.1, h * .5)), Vector((x * 1.25, y * 1.2, h))]
        stalk(catmull(s, 5), .24, .17, 'paint_green', 9)
        with at(*s[-1], rx=-14, ry=x * 4):
            flower(r, r * .9)


@ride('glider', moving=True, ground=False)
def glider():
    """一片大叶子做的滑翔翼：原点在骑手坐的地方（屁股），翼在头顶 2 米。翼展 7 米"""
    def wing(s, o):
        def f(u, v):
            x = 3.5 * u
            lead = -1.25 + 1.5 * u ** 1.4
            chord = 2.5 * (1 - u ** 2.2) ** .6 + .12
            y = lead + chord * v
            z = 2.32 + .5 * u - .25 * u * u + .2 * sin(pi * v) * (1 - .6 * u) + .05 * sin(v * pi * 5) * u
            return Vector((s * x, y, z + o))
        return f
    for s in (-1, 1):
        surf(wing(s, .02), 9, 8, lambda i, j: 'paint_green' if (i // 2) % 2 else 'leaf_lime', smooth=70, flip=s < 0)
        surf(wing(s, -.02), 9, 8, 'plush_pea', smooth=70, flip=s > 0)
        f = wing(s, .0)
        tube([f(i / 9, 0) for i in range(10)], lambda t: .06 - .03 * t, 'timber_honey', 6)          # 前缘
        for k in (.33, .66):
            tube([f(k, j / 5) + Vector((0, 0, .03)) for j in range(6)], .028, 'paint_yellow', 5)     # 叶脉
        tube([f(.02 + .5 * i / 5, .95 - .8 * i / 5) + Vector((0, 0, .04)) for i in range(6)], .035, 'paint_yellow', 5)
        rod((s * .1, -.35, 2.36), (s * .52, -.42, .62), .035, 'timber_honey', 6)                      # 三角架
        rod((s * .03, .1, 2.4), (s * .3, .05, .03), .018, 'cord_cream', 4)                            # 秋千绳
        with at(*f(1, .5)):
            dot(.09, 'bulb_mint' if s > 0 else 'bulb_red')
    tube([(0, -1.3, 2.33), (0, -.2, 2.5), (0, 1.35, 2.36)], .06, 'timber_honey', 7)
    rod((-.55, -.42, .62), (.55, -.42, .62), .04, 'timber_honey', 7)
    for s in (-1, 1):
        rod((s * .5, -.42, .62), (s * .28, -.42, .62), .055, 'cord_red', 7)
    box((-.36, -.2, -.07), (.36, .28, -.01), 'timber_honey', .02)
    # 尾巴：一朵小绒球和飘带
    with at(0, 1.5, 2.4):
        rod((0, -.2, 0), (0, .5, .1), .03, 'paint_green', 5)
        for d in fib(18):
            with at(0, .6, .12):
                seed(d, .05, .3, .13, 5, 'plush_white', None, .05, .03)
    seat('rider', 0, .02, 0)


@ride('sky_ring', moving=True, ground=False)
def sky_ring():
    """花环：立着的，圆心在原点，正面 -Y"""
    with at(rx=90):
        for q in (0, 1):
            tube([((3.9 + .14 * cos(a * 9 + q * pi)) * cos(a), (3.9 + .14 * cos(a * 9 + q * pi)) * sin(a), .14 * sin(a * 9 + q * pi)) for a in [tau * i / 54 for i in range(54)]], .1, ('metal_gold', 'paint_green')[q], 5, closed=True)
        for i in range(8):
            with at(rz=45 * i), at(0, -3.9, 0, rx=0):
                sphere(.34, 'bulb_yellow', 9, 6, (1, 1, .8))


@ride('target_raft', moving=True, ground=False, edge=4)
def target_raft():
    """靶子浮台：直径 17 米，台面高 .55（水面是 0）"""
    R = 8.5
    for i in range(12):
        with at(rz=30 * i), at(0, -R + .9, -.22, ry=90):
            lathe([(.42, -.9), (.55, -.45), (.58, 0), (.55, .45), (.42, .9), (0, .9), (0, -.9), (.42, -.9)], 'timber_red' if i % 2 else 'timber_white', 11, 60)
    lathe([(0, .3), (R, .3), (R + .05, .42), (R, .55), (R - .3, .55)], 'wood_raw', 40, 30)
    for k, (a, b, m) in enumerate(((R - .3, 6.4, 'canvas_red'), (6.4, 4.3, 'canvas_cream'), (4.3, 2.3, 'canvas_red'), (2.3, .0, 'canvas_yellow'))):
        lathe([(a, .55 + .002 * k), (b, .555 + .002 * k)], m, 40, 60)
    with at(0, 0, .56):
        lathe([(1.0, 0), (.9, .03), (0, .03)], 'paint_aubergine', 20)
    for i in range(8):
        with at(rz=45 * i + 22.5), at(0, -R + .35, .5):
            rod((0, 0, 0), (0, 0, 2.4), .05, 'timber_white', 6)
            with at(0, 0, 2.5):
                dot(.16, ('bulb_red', 'bulb_warm')[i % 2])
            raw([(.05, 0, 2.3), (.95, 0, 2.02), (.05, 0, 1.74), (.05, .01, 2.3), (.95, .01, 2.02), (.05, .01, 1.74)], [(0, 2, 1), (3, 4, 5)], ('canvas_orange', 'canvas_mint', 'canvas_pink', 'canvas_yellow')[i % 4])
    rope = ring_pts(R - .35, 0, 65)
    tube([(x, y, 1.6 - .5 * abs(sin(i / 64 * pi * 8 + pi / 2 * 0)) ** .7 + .5) for i, (x, y, z) in enumerate(rope)][:-1], .03, 'cord_cream', 4, closed=True)


@ride('puff_a')
def puff_a():
    """小蒲公英：绒球"""
    stalk(catmull([(0, 0, -.2), (.06, 0, .6), (0, .02, 1.25)], 3), .035, .025, 'paint_green', 5)
    with at(0, 0, 1.36):
        sphere(.09, 'plush_brown', 7, 5)
        for d in fib(34):
            seed(d, .08, .27, .14, 7, 'plush_white', None, .03, .034)
    for i in range(5):
        with at(rz=72 * i + 10):
            tooth_leaf(.75, .15, 'paint_green', .5, .5, .015)


@ride('puff_b')
def puff_b():
    """小蒲公英：两朵黄花"""
    for x, h, r in ((0, .85, .3), (.42, .55, .22)):
        stalk([(x * .3, 0, -.2), (x * .8, 0, h * .5), (x, 0, h)], .035, .028, 'paint_green', 5)
        with at(x, 0, h, ry=x * 30):
            lathe([(.02, 0), (r * .38, .05), (r * .3, r * .5), (0, r * .55)], 'paint_green', 8, 70)
            for k, (n, l, up) in enumerate(((13, 1.0, .34), (10, .74, .62))):
                for _ in around(n, 0, k * 14):
                    petal([(-r * .12, r * .3), (-r * l * .65, r * (.3 + up * .5)), (-r * l, r * (.26 + up * .5))], lambda t: r * .19 * (1 - t * .35), ('paint_yellow', 'plush_yellow')[k], r * .05)
            with at(0, 0, r * .55):
                sphere(r * .34, 'paint_orange', 8, 5, (1, 1, .7))
    for i in range(5):
        with at(rz=72 * i + 30):
            tooth_leaf(.8, .16, 'paint_green', .5, .5, .015)


main()
