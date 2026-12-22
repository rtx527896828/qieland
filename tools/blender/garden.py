"""花园里近看的绿植：绣球、郁金香圃、石花盆、三座修剪出来的绿雕（图生三维做一团叶子会碎，这几件直接建）"""
import os, sys, random
from math import *
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

random.seed(4)


def lump(r, mat, seg=9, rings=6, k=.09):
    """不那么圆的一团"""
    a, b = random.uniform(0, 6), random.uniform(0, 6)
    n = random.choice((5, 6, 7))
    lathe([(r * sin(pi * i / rings) if 0 < i < rings else 0, -r * cos(pi * i / rings)) for i in range(rings + 1)], mat, seg, 80, wob=lambda t, q, z: q * (1 + k * sin(n * t + a) * cos(3 * z / r + b)))


def leaf(l, w, mat):
    """一片往外伸、尖头朝 -Y 的叶子"""
    raw([(0, 0, 0), (-w / 2, -l * .45, .03), (0, -l * .45, -.012), (w / 2, -l * .45, .03), (0, -l, -.05)], [(0, 2, 1), (0, 3, 2), (1, 2, 4), (2, 3, 4)], mat, 80)


def dots(n, up=.0):
    """球面上均匀的 n 个方向，只要高于 up 的"""
    for i in range(n):
        z = 1 - 2 * (i + .5) / n
        if z < up: continue
        q, a = sqrt(1 - z * z), i * 2.39996
        yield q * cos(a), q * sin(a), z


@asset('hydrangea', group='props')
def hydrangea():
    """绣球一丛：直径 1.7、高 1.2"""
    with at(0, 0, .42, s=(1, 1, .82)): lump(.68, 'leaf_dark', 14, 8, .05)
    for x, y, z in dots(64, -.35):
        with at(x * .66, y * .66, .42 + z * .54), at(rz=degrees(atan2(y, x)) + 90, rx=random.uniform(-10, 30)): leaf(.27, .19, random.choice(('leaf_hedge', 'leaf_dark', 'leaf_lime')))
    for i, (x, y, z) in enumerate(dots(34, -.12)):
        with at(x * .7, y * .7, .44 + z * .58): lump(random.uniform(.15, .205), ('bloom_lavender', 'bloom_pink', 'bloom_lavender', 'bloom_white', 'bloom_pink')[i % 5], 9, 6, .1)


@asset('tulips', group='props')
def tulips():
    """圆花圃，直径 2：石头围边，一圈一色的郁金香"""
    lathe([(0, .16), (.86, .14)], 'ground_soil', 18, 80)
    for i, _ in enumerate(around(17, .92)):
        with at(0, 0, .07, s=(1, .8, .85)): lump(random.uniform(.15, .19), 'stone_cream', 7, 5, .06)
    for ring, (r, n, mat) in enumerate(((.0, 1, 'bloom_yellow'), (.24, 7, 'bloom_yellow'), (.48, 13, 'bloom_pink'), (.7, 19, 'bloom_red'))):
        for i in range(n):
            a = tau * i / n + ring * .3
            h = .62 - ring * .07 + random.uniform(-.03, .03)
            with at(r * cos(a), r * sin(a), .13):
                rod((0, 0, 0), (0, 0, h), .014, 'leaf_lime', 5)
                with at(0, 0, h - .02): lathe([(0, 0), (.055, .025), (.075, .08), (.062, .14), (.03, .165), (0, .12)], mat, 6, 60, wob=lambda t, q, z: q * (1 + .16 * cos(3 * t)))
                for k in range(2):
                    with at(rz=degrees(a) + 180 * k + 40, rx=-52): leaf(.34, .085, 'leaf_hedge')


@asset('urn', group='props')
def urn():
    """奶油石花盆，高 1.7，满盆玫瑰，常春藤垂下来"""
    box((-.34, -.34, 0), (.34, .34, .12), 'trim_cream', .025)
    lathe([(0, .12), (.27, .12), (.28, .17), (.13, .27), (.11, .36), (.17, .4), (.17, .44), (.3, .54), (.43, .74), (.47, .93), (.45, .97), (.53, 1.0), (.55, 1.05), (.5, 1.08), (.42, 1.04), (0, 1.02)], 'trim_cream', 24, 45)
    for _ in around(10, .405):
        with at(0, 0, .7, rx=-24): sphere(.06, 'trim_white', 7, 5, (.9, .5, 1.6))
    with at(0, 0, 1.1, s=(1, 1, .7)): lump(.46, 'leaf_dark', 12, 7, .07)
    for x, y, z in dots(40, 0):
        with at(x * .46, y * .46, 1.12 + z * .32), at(rz=degrees(atan2(y, x)) + 90, rx=15): leaf(.17, .13, 'leaf_hedge')
    for i, (x, y, z) in enumerate(dots(46, .02)):
        with at(x * .47, y * .47, 1.14 + z * .38):
            lump(random.uniform(.075, .11), ('bloom_pink', 'bloom_white', 'bloom_pink')[i % 3], 7, 5, .13)
    for i, _ in enumerate(around(7, .5)):
        l = random.uniform(.3, .6)
        pts = catmull([(0, .06, 1.08), (0, -.05, 1.06), (.02, -.07, 1.06 - l * .5), (0, -.03, 1.06 - l)], 4)
        tube(pts, .01, 'leaf_dark', 4)
        for j, p in enumerate(pts[3:]):
            with at(*p[:3]), at(rz=(-1) ** j * 50, rx=40): leaf(.11, .1, 'leaf_hedge')


def bed(r, mat):
    """绿雕脚下的圆花坛"""
    lathe([(0, .235), (r - .1, .225)], 'leaf_dark', 20, 80)
    lathe([(0, .2), (r - .1, .2), (r - .1, .26), (r, .26), (r + .03, .2), (r + .03, 0)][::-1], 'trim_cream', 28, 40)
    for i in range(int(r * 62)):
        a, q = i * 2.39996, (r - .22) * sqrt(random.uniform(.2, 1))
        with at(q * cos(a), q * sin(a), .25): lump(random.uniform(.08, .12), mat if i % 4 else 'leaf_lime', 6, 4, .1)


def clip(balls, n=0):
    """修剪过的黄杨：揉成一体，表面再鼓起一层小叶团"""
    blob(balls, 'leaf_hedge', .085)
    for b in balls:
        x, y, z, r = b[:4]
        sq = b[4] if len(b) > 4 else (1, 1, 1)
        for u, v, w in dots(max(10, int(r * r * 150)), -.9):
            p = (x + u * r * sq[0] * .93, y + v * r * sq[1] * .93, z + w * r * sq[2] * .93)
            if any(sum(((p[k] - c[k]) / (c[3] * (c[4][k] if len(c) > 4 else 1))) ** 2 for k in range(3)) < .7 for c in balls if c is not b): continue
            with at(*p): lump(random.uniform(.05, .085), random.choice(('leaf_hedge', 'leaf_hedge', 'leaf_dark', 'leaf_lime')), 5, 3, .1)


@asset('topiary_snail', group='props')
def topiary_snail():
    """蜗牛绿雕，高 2.3，脸朝 +X"""
    bed(1.35, 'bloom_pink')
    clip([(-.75, 0, .42, .24), (-.3, 0, .42, .3), (.2, 0, .42, .3), (.62, 0, .5, .3), (.86, 0, .82, .27), (.92, 0, 1.12, .29)])
    # 壳：一圈圈往里卷
    pts = [((.88 - .105 * t) * cos(-.9 + t * 1.05) * .78 - .22, 0, 1.36 + (.88 - .105 * t) * sin(-.9 + t * 1.05) * .78) for t in [i * .28 for i in range(28)]]
    tube(pts, lambda t: .3 * (1 - .62 * t), 'leaf_hedge', 9)
    with at(-.22, 0, 1.36, s=(1, .45, 1)): lump(.6, 'leaf_dark', 12, 8, .05)
    for i, p in enumerate(pts):
        for s in (-1, 1):
            for q in range(2):
                with at(p[0] + random.uniform(-.1, .1), s * random.uniform(.12, .24) * (1 - .5 * i / 28), p[2] + random.uniform(-.1, .1)): lump(.075, random.choice(('leaf_hedge', 'leaf_lime')), 5, 3, .1)
    for s in (-1, 1):
        tube([(.98, s * .1, 1.34), (1.06, s * .16, 1.62), (1.08, s * .2, 1.74)], .03, 'leaf_dark', 6)
        with at(1.09, s * .2, 1.8): lump(.09, 'bloom_pink', 8, 6, .05)


@asset('topiary_swan', group='props')
def topiary_swan():
    """天鹅绿雕，高 2.4，脸朝 +X"""
    bed(1.35, 'bloom_lavender')
    clip([(-.2, 0, .82, .62, (1.25, .85, .8)), (-.95, 0, 1.12, .24, (1.3, .8, .9)), (.55, 0, .95, .34), (.78, 0, 1.28, .22), (.8, 0, 1.58, .19), (.72, 0, 1.86, .18), (.76, 0, 2.08, .19), (.92, 0, 2.12, .19)])
    for s in (-1, 1):
        for k in range(3):
            with at(-.32 - k * .16, s * (.5 - k * .04), 1.02 + k * .16, ry=-22 - k * 8, s=(1, .32, .5)): lump(.52 - k * .06, 'leaf_lime' if k == 1 else 'leaf_hedge', 9, 6, .08)
    with at(1.1, 0, 2.1, ry=100): lathe([(0, 0), (.075, 0), (.06, .12), (0, .26)], 'paint_orange', 8, 60)


@asset('topiary_teapot', group='props')
def topiary_teapot():
    """茶壶绿雕，高 2.4，壶嘴朝 +X"""
    bed(1.35, 'bloom_white')
    clip([(0, 0, .98, .76, (1.05, 1.05, .9))])
    lathe([(0, 1.5), (.5, 1.52), (.52, 1.6), (.42, 1.7), (0, 1.78)], 'leaf_lime', 16, 60)
    with at(0, 0, 1.92): lump(.16, 'bloom_pink', 9, 7, .06)
    tube(catmull([(.62, 0, .82), (.98, 0, .92), (1.14, 0, 1.22), (1.34, 0, 1.5)], 5), lambda t: .19 - .09 * t, 'leaf_hedge', 9)
    tube(catmull([(-.66, 0, 1.36), (-1.05, 0, 1.42), (-1.26, 0, 1.12), (-1.08, 0, .78), (-.68, 0, .66)], 5), .1, 'leaf_hedge', 8)
    for i, _ in enumerate(around(16, .8)):
        with at(0, 0, .98): lump(.085, 'bloom_pink' if i % 2 else 'bloom_white', 7, 5, .06)


main()
