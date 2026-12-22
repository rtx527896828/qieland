"""豌豆号星际弹射：星豆天文台（正门进、屋顶出的弹射轨）、豌豆荚火箭，和星空里的光环、星屑、土豆陨石、蔬菜星球。"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from isles_kit import *

R, HI = 7.6, 5.8                                          # 主厅的半径、墙高
# 弹射轨：游戏坐标 (z, y)，正门外平着进去，从圆顶后头的开口冲出去。packages/game/src/rides/comet.ts 里是同一份
RAMP = [(13.2, .95), (9, .95), (5, 1.0), (1.5, 1.9), (-1.6, 4.2), (-4.0, 7.8), (-5.9, 12.0), (-7.2, 16.5)]


def ball(r, a0, a1, z0, mat, inside=None, e0=0, e1=90, n=40, m=10, rib=0):
    """球面的一块：方位 a0..a1（度，0 = 正面 -Y，逆时针），仰角 e0..e1"""
    def f(u, v):
        a, e = radians(a0 + (a1 - a0) * u), radians(e0 + (e1 - e0) * v)
        q = r * (1 + (rib * cos(a * 12) if rib else 0) * cos(e))
        return Vector((q * cos(e) * sin(a), -q * cos(e) * cos(a), z0 + q * sin(e)))
    surf(f, n, m, mat, smooth=60)
    if inside:
        surf(lambda u, v: f(u, v) * 1 if False else Vector((f(u, v).x * .975, f(u, v).y * .975, z0 + (f(u, v).z - z0) * .975)), n, m, inside, smooth=60, flip=True)


def shell(r, a0, a1, z0, z1, mat, inside=None, n=40, r2=None):
    """圆墙的一段"""
    r2 = r2 or r
    f = lambda k: (lambda u, v: Vector((k * (r + (r2 - r) * v) * sin(radians(a0 + (a1 - a0) * u)), -k * (r + (r2 - r) * v) * cos(radians(a0 + (a1 - a0) * u)), z0 + (z1 - z0) * v)))
    surf(f(1), n, 2, mat, smooth=60)
    if inside:
        surf(f(.965), n, 2, inside, smooth=60, flip=True)


def leaf_big(L, w, mat='paint_green'):
    petal([(0, 0), (-L * .35, L * .2), (-L * .75, L * .18), (-L, -.05 * L)], lambda t: w * sin((t * .9 + .1) * pi) ** .8 + .01, mat, w * .4, .05)


def tendril(pts, r=.07):
    tube(catmull([Vector(p) for p in pts], 5), lambda t: r * (1.15 - t), 'paint_green', 6)


def curl(r, turns=1.6, n=16):
    return [(r * (1 - .8 * i / n) * cos(tau * turns * i / n) - r, 0, r * (1 - .8 * i / n) * sin(tau * turns * i / n)) for i in range(n + 1)]


def side_dome(r, h, slit=False):
    """小圆顶：一颗豌豆"""
    lathe([(r * 1.06, -.6), (r * 1.06, .35), (r, .45), (r, h - .2), (r * 1.1, h - .1), (r * 1.1, h + .18), (r * .98, h + .22)], 'plaster_cream', 28, 40)
    with at(0, 0, h + .05):
        torus(r * 1.1, .1, 'metal_gold', 28, 6)
    ball(r, 0, 360, h + .15, 'paint_green', None, 0, 90, 30, 9)
    with at(0, 0, h + .15 + r):
        lathe([(.12, -.05), (.16, .1), (.05, .2), (.05, .9), (.14, 1.0), (0, 1.15)], 'metal_gold', 10, 50)
    for i in range(12):
        with at(rz=30 * i + 15), at(0, -r * 1.1, h + .05):
            dot(.09, ('bulb_mint', 'bulb_warm')[i % 2])


def porthole(r):
    with at(rx=90):
        lathe([(r, .06), (0, .09)], 'glass_window', 18)
        torus(r, r * .17, 'metal_gold', 20, 6)
    rod((0, -.12, -r), (0, -.12, r), .04, 'metal_gold', 5)
    rod((-r, -.12, 0), (r, -.12, 0), .04, 'metal_gold', 5)


@ride('observatory', edge=4)
def observatory():
    """正面 -Y。主厅直径 15 米，顶高 13.5 米，弹射轨伸到 17 米"""
    a = 19.5                                              # 正门的半张角：洞宽 5 米
    lathe([(R + 1.7, -.8), (R + 1.7, .12), (R + 1.55, .2), (0, .2)], 'stone_grey', 48, 40)
    shell(R, a, 360 - a, .2, HI, 'plaster_cream', 'plaster_mint', 52)
    shell(R, -a, a, 5.0, HI, 'plaster_cream', 'plaster_mint', 8)
    lathe([(R * .965, .22), (0, .22)], 'paver_grey', 36)
    lathe([(R * .925, HI + .8), (R * .925, HI - .1), (R * .99, HI - .1)], 'metal_gold', 52, 40)     # 里头墙和圆顶接缝处的一圈
    for i in range(12):                                   # 壁柱、舷窗
        ang = 30 * i + 15
        if min(ang, 360 - ang) < 25:
            continue
        with at(rz=ang), at(0, -R, 0):
            box((-.28, -.2, .2), (.28, .1, HI), 'trim_white', .04)
        with at(rz=ang + 15), at(0, -R * .995, 3.4):
            if min(ang + 15, 345 - ang) > 40:
                porthole(.85)
    lathe([(R, HI - .1), (R + .55, HI + .05), (R + .6, HI + .4), (R + .1, HI + .55), (R - .3, HI + .5)], 'trim_white', 52, 40)
    with at(0, 0, HI + .22):
        torus(R + .6, .14, 'metal_gold', 52, 6)
    for i in range(30):
        with at(rz=12 * i), at(0, -R - .68, HI + .22):
            dot(.11, ('bulb_mint', 'bulb_lilac', 'bulb_warm')[i % 3])
    # 圆顶：一颗大豌豆，后头裂开一道缝
    s = 25
    ball(R - .15, 180 + s, 540 - s, HI + .4, 'paint_green', 'night_wall', 0, 90, 60, 14)
    for k in (180 + s, 180 - s):                          # 缝边上的金框
        tube([Vector(((R - .12) * cos(radians(e)) * sin(radians(k)), -(R - .12) * cos(radians(e)) * cos(radians(k)), HI + .4 + (R - .12) * sin(radians(e)))) for e in range(0, 91, 9)], .16, 'metal_gold', 7)
    for e, q in ((35, 0), (62, 0)):                       # 顶上两道光带
        tube([Vector(((R - .1) * cos(radians(e)) * sin(radians(k)), -(R - .1) * cos(radians(e)) * cos(radians(k)), HI + .4 + (R - .1) * sin(radians(e)))) for k in range(180 + s + 2, 540 - s - 1, 8)], .08, 'neon_mint', 5)
    for k in range(-120, 121, 30):                       # 豆皮上的浅纹
        tube([Vector(((R - .13) * cos(radians(e)) * sin(radians(k)), -(R - .13) * cos(radians(e)) * cos(radians(k)), HI + .4 + (R - .13) * sin(radians(e)))) for e in range(2, 79, 8)], lambda t: .05 * (1.3 - t), 'leaf_lime', 5)
    with at(-1.5, -1.8, HI + .4 + R * .93), at(rx=18, ry=-14):      # 顶上的芽：一片叶子、一根卷须
        for q, L in ((200, 2.4), (320, 2.0), (80, 1.7)):
            with at(rz=q):
                leaf_big(L, .8)
        tendril([(0, 0, 0), (-.1, -.2, 1.2), (.4, -.4, 2.2), (1.2, -.4, 2.6), (1.7, -.3, 2.1), (1.4, -.2, 1.6), (1.0, -.2, 1.9)], .16)
    for i in range(9):                                    # 圆顶里头的星星
        with at(rz=36 * i + 20), at(0, -(R * .95) * cos(radians(40 + i * 4)), HI + .4 + R * .95 * sin(radians(40 + i * 4))):
            dot(.07, 'bulb_white')
    # 正门的拱
    w = R * sin(radians(a))
    y = -R * cos(radians(a))
    arch = [(w + .1, .2)] + [((w + .1) * cos(q), 3.0 + 2.1 * sin(q)) for q in [pi * i / 14 for i in range(15)]] + [(-w - .1, .2)]
    tube([(x, y - .25, z) for x, z in arch], .34, 'paint_green', 10)
    tube([(x * .87, y - .3, z * .93 + .02) for x, z in arch], .09, 'neon_mint', 6)
    for x in (-w - .1, w + .1):
        with at(x, y - .25, .2):
            cyl(.55, 0, .5, 'trim_white', 14)
    fan = [(x, z) for x, z in arch[1:-1]]
    prism([(w + .1, 5.05)] + fan + [(-w - .1, 5.05)], y - .1, y + .1, 'plaster_cream')
    with at(0, y - .62, 6.7):
        board('星豆天文台', 6.2, 1.35, 1.02, 'wood_mint', 'bulb_warm', 'metal_gold', dz=-.4)
    for sx in (-1, 1):
        rod((sx * 2.4, y - .5, 6.1), (sx * 2.4, y + .6, 5.9), .07, 'metal_gold', 6)
    # 缠上去的豆蔓
    for sg, k in ((-1, 1), (1, .8)):
        pts = [Vector(((R + .35) * sin(radians(sg * q)), -(R + .35) * cos(radians(sg * q)), z)) for q, z in ((40, .2), (52, 1.6), (70, 2.4), (92, 3.8), (112, 4.4), (128, 6.4))]
        tendril(pts, .16)
        for i, (q, z) in enumerate(((46, .9), (60, 2.0), (82, 3.2), (104, 4.2), (121, 5.5))):
            with at((R + .45) * sin(radians(sg * q)), -(R + .45) * cos(radians(sg * q)), z, rz=sg * q + (60 if i % 2 else -60)):
                leaf_big(1.3 * k, .5)
        with at((R + .6) * sin(radians(sg * 78)), -(R + .6) * cos(radians(sg * 78)), 3.0, rz=sg * 78):
            tendril([(x, y0 - .2, z) for x, y0, z in curl(.55)], .06)
    # 两边的小豌豆
    for x, y1, r, h in ((-11.0, .6, 3.2, 3.6), (11.0, .6, 3.2, 3.6), (-15.0, 2.0, 2.2, 2.4), (15.0, 2.0, 2.2, 2.4)):
        with at(x, y1, 0):
            side_dome(r, h)
            for q in (-28, 28) if r > 3 else (0,):
                with at(rz=q), at(0, -r * .995, h * .52):
                    porthole(.62 if r > 3 else .5)
    with at(11.0, .6, 3.75 + 3.2), at(rx=-42, rz=0):        # 右边那颗架着望远镜
        cyl(.42, -.6, 2.2, 'paint_teal', 16)
        cyl(.55, 2.1, 2.6, 'metal_gold', 16)
        cyl(.3, -1.1, -.5, 'metal_gold', 12)
        with at(0, 0, 2.61):
            lathe([(.46, 0), (0, .06)], 'glass_teal', 14)
    # 弹射轨：两根亮轨、一道道横撑
    L = resample(catmull([(0, -z, y) for z, y in RAMP], 6), .6)
    for sx in (-.62, .62):
        tube([(sx, p.y, p.z) for p in L], .1, 'metal_steel', 7)
        tube([(sx * 1.24, p.y, p.z + .03) for p in L], .05, 'neon_lilac', 5)
    for i in range(1, len(L) - 1, 2):
        p, t = L[i], (L[i + 1] - L[i - 1]).normalized()
        n = Vector((0, -t.z, t.y))
        q = p - n * .22 if n.z > 0 else p + n * .22
        rod((-.72, q.y, q.z), (.72, q.y, q.z), .07, 'metal_iron', 6)
        if i % 6 == 1:
            g = .2
            if p.y < R * .9:
                for sx in (-.62, .62):
                    rod((sx, q.y, q.z), (sx * 1.5, q.y, g), .09, 'metal_iron', 6)
            else:
                for sx in (-.62, .62):
                    rod((sx, q.y, q.z), (sx * 1.6, R * .93, HI + .4), .09, 'metal_iron', 6)
    # 门前的月台：轨道两边的小站台
    for sx in (-1, 1):
        box((sx * 2.6 - 1.2, -13.4, -.2), (sx * 2.6 + 1.2, -8.8, .55), 'paver_grey', .06)
        box((sx * 1.5 - .12, -13.4, .55), (sx * 1.5 + .12, -8.8, .62), 'neon_mint', 0)
        with at(sx * 3.5, -13.0, .55):
            cyl(.12, 0, 2.2, 'metal_gold', 8)
            with at(0, 0, 2.55):
                sphere(.42, 'bulb_mint', 14, 10)
            torus_r = .5
            with at(0, 0, 2.55, rx=70, ry=sx * 20):
                torus(.62, .05, 'metal_gold', 20, 5)
        with at(sx * 2.6, -8.9, .55), at(rz=sx * -20):
            leaf_big(1.4, .4)
    socket('rail', 0, -13.2, .95)
    light(0, -9.5, 3.4, '#a8ffd0', 9)
    light(0, 1.5, 3.2, '#c8a8ff', 9)
    light(0, -9.5, 8.6, '#ffe0a0', 6)


@ride('pea_rocket', moving=True, ground=False)
def pea_rocket():
    """豌豆荚火箭：朝 -Y，全长 4.4 米。驾驶座在第一颗豆的位置，后头挤着两颗豆"""
    L = 2.2
    prof = lambda t: max(0, sin(pi * t)) ** .62                     # t：0 尾 .. 1 头
    def half(side):
        def f(u, v):
            t = .02 + .96 * v
            q = radians(-90 + (118 if side > 0 else 118) * u)       # 从肚子底往外翻到帮沿
            r = .82 * prof(t)
            flare = 1 + .12 * max(0, u - .7)
            return Vector((side * r * cos(q) * flare, L - 2 * L * t, .1 + r * .95 * sin(q) + .22 * (t - .5) ** 2 * 4))
        surf(f, 9, 26, 'paint_green', smooth=80, flip=side < 0)
        g = lambda u, v: Vector((f(u, v).x * .93, f(u, v).y * .97, f(u, v).z * .93 + .02))
        surf(g, 9, 26, 'paint_mint', smooth=80, flip=side > 0)
        tube([f(1, v / 26) for v in range(27)], .045, 'metal_gold', 7)
    half(1)
    half(-1)
    tube([(0, L - 2 * L * (.02 + .96 * v / 26), .1 - .82 * .95 * prof(.02 + .96 * v / 26) + .22 * ((.02 + .96 * v / 26) - .5) ** 2 * 4 - .01) for v in range(27)], .05, 'metal_gold', 6)
    for y, r in ((.62, .5), (1.32, .38)):                            # 两颗乘客
        with at(0, y, .28):
            sphere(r, 'plush_pea', 18, 13)
            for s in (-1, 1):
                with at(s * r * .34, -r * .9, r * .22):
                    sphere(r * .13, 'eye_black', 8, 6)
                with at(s * r * .58, -r * .78, r * .0), at(s=(1, .4, .7)):
                    sphere(r * .13, 'paint_pink', 7, 5)
            tube([(r * .16 * q, -r * .98, -.02 - r * .08 * (1 - q * q)) for q in (-1, -.5, 0, .5, 1)], .014, 'thread_black', 4)
    box((-.42, -.62, -.1), (.42, .06, .08), 'cord_aubergine', .05)
    with at(0, .1, .05, rx=-10):
        box((-.4, -.05, 0), (.4, .06, .62), 'cord_aubergine', .05)
    seat('rider', 0, -.3, .1)
    rod((-.34, -.92, .5), (.34, -.92, .5), .035, 'metal_gold', 7)
    rod((0, -.95, .5), (0, -1.15, .1), .03, 'metal_gold', 6)
    with at(0, -L + .06, .3):                                        # 头上的须：两根弯弯的卷
        for s in (-1, 1):
            tube(catmull([(s * .04, 0, 0), (s * .14, -.35, .2), (s * .34, -.55, .16), (s * .4, -.42, -.0), (s * .3, -.36, .04)], 4), lambda t: .045 * (1.2 - t), 'paint_green', 6)
    for i, q in enumerate((90, 210, 330)):                           # 叶子尾翼
        with at(0, L - .55, .12, ry=q), at(0, 0, .5):
            raw([(-.03, -.35, 0), (.03, -.35, 0), (.03, .35, 0), (-.03, .35, 0), (-.02, .2, .72), (.02, .2, .72), (.02, .62, .78), (-.02, .62, .78)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], 'paint_red', 40)
    with at(0, L - .1, .3), at(rx=-90):                               # 喷口
        lathe([(.2, -.1), (.26, 0), (.24, .1), (.34, .34), (.38, .36), (.3, .3), (.18, .1), (0, .08)], 'metal_brass', 16, 50)
        lathe([(.24, .2), (0, .17)], 'bulb_warm', 12)
    socket('jet', 0, L + .3, .3)


@ride('star_bit', moving=True, ground=False, ao=0)
def star_bit():
    """星屑：鼓鼓的五角星，正面 -Y"""
    n = 10
    pts = [((.42 if i % 2 == 0 else .2) * sin(tau * i / n), (.42 if i % 2 == 0 else .2) * cos(tau * i / n)) for i in range(n)]
    raw([(x, 0, z) for x, z in pts] + [(0, -.16, 0), (0, .16, 0)], [(i, (i + 1) % n, n) for i in range(n)] + [((i + 1) % n, i, n + 1) for i in range(n)], 'bulb_yellow', 20)


@ride('space_rock', moving=True, ground=False)
def space_rock():
    """土豆陨石"""
    random.seed(5)
    def f(u, v):
        a, e = tau * u, pi * (v - .5)
        r = 1 + .16 * sin(3 * a + 2 * e) * cos(e) + .1 * cos(5 * a - 3 * e) * cos(e)
        return Vector((1.12 * r * cos(e) * sin(a), .86 * r * cos(e) * cos(a), .82 * r * sin(e)))
    surf(f, 18, 11, 'biscuit_dark', wrap=True, smooth=70, flip=True)
    for i in range(9):
        a, e = random.uniform(0, tau), random.uniform(-1.1, 1.1)
        p = Vector((1.12 * cos(e) * sin(a), .86 * cos(e) * cos(a), .82 * sin(e))) * 1.03
        with at(p.x, p.y, p.z):
            sphere(.09, 'timber_dark', 6, 4)
    for s in (-1, 1):
        with at(s * .3, -.88, .16):
            sphere(.1, 'eye_black', 8, 6)
        with at(s * .3, -.93, .34, ry=s * 24):
            box((-.15, -.03, -.03), (.15, .04, .04), 'timber_dark', .01)      # 皱着眉
    tube([(.2 * q, -.95, -.16 - .1 * q * q) for q in (-1, -.5, 0, .5, 1)], .03, 'thread_black', 5)


@ride('tube_ring', moving=True, ground=False, ao=0)
def tube_ring():
    """星路上的光环：半径 5.4，朝 -Y"""
    with at(rx=90):
        torus(5.4, .085, 'neon_lilac', 60, 5)
        torus(5.62, .05, 'metal_steel', 40, 4)
    for i in range(6):
        with at(ry=60 * i), at(0, 0, 5.5):
            cbox(.5, .3, .22, 'metal_gold', .04)
            with at(0, -.16, 0):
                dot(.09, 'bulb_mint')


@ride('star_gate', moving=True, ground=False, ao=0)
def star_gate():
    """终点的星门"""
    with at(rx=90):
        torus(6.4, .42, 'metal_gold', 60, 10)
        torus(5.85, .13, 'neon_mint', 60, 6)
        torus(6.95, .13, 'neon_lilac', 60, 6)
    for i in range(10):
        with at(ry=36 * i), at(0, -.3, 7.2), at(s=2.2):
            raw([((.42 if q % 2 == 0 else .2) * sin(tau * q / 10), 0, (.42 if q % 2 == 0 else .2) * cos(tau * q / 10)) for q in range(10)] + [(0, -.16, 0), (0, .16, 0)], [(q, (q + 1) % 10, 10) for q in range(10)] + [((q + 1) % 10, q, 11) for q in range(10)], 'bulb_yellow', 20)


@ride('warp_pad', moving=True, ground=False, ao=0)
def warp_pad():
    """加速箭头：贴在管壁上（半径 5），正面 -Y 是前进方向，朝 +Z 那面朝圆心"""
    for k in range(3):
        y = 1.5 - k * 1.35
        for s in (-1, 1):
            P = lambda x, yy, z=0: (x, yy, 5 - sqrt(25 - x * x) + .06)
            v = [P(0, y - .8), P(s * .6, y - .3), P(s * 1.2, y + .25), P(s * 1.2, y + .75), P(s * .6, y + .2), P(0, y - .3)]
            raw(v, [(0, 1, 4, 5), (1, 2, 3, 4)] if s > 0 else [(5, 4, 1, 0), (4, 3, 2, 1)], ('neon_blue', 'neon_mint', 'neon_mint')[k])


def crater(r, mat):
    lathe([(r, 0), (r * .9, r * .14), (r * .72, r * .08), (0, -r * .02)], mat, 12, 60)


@ride('planet_onion', moving=True, ground=False)
def planet_onion():
    """洋葱星：半径 1，带一圈环"""
    n = 40
    def f(u, v):
        e, a = pi * (v - .5), tau * u
        q = cos(e) * (1 - .035 * (1 - abs(sin(a * 5))) ** 2)
        return Vector((q * sin(a), -q * cos(a), sin(e) * .92 + (.3 * max(0, v - .86) / .14) ** 2 * 3))
    surf(f, n, 18, lambda i, j: ('paint_lilac', 'paint_aubergine')[(i // 4) % 2], wrap=True, smooth=80)
    for i in range(4):
        with at(0, 0, 1.12, rz=i * 90):
            tube([(0, 0, 0), (0, -.05, .22), (0, -.24, .42)], lambda t: .06 * (1 - t) + .012, 'paint_green', 6)
    with at(rx=18, ry=10):
        lathe([(1.35, 0), (1.62, .012), (1.62, -.012), (1.35, 0)], 'biscuit', 56, 60)
        lathe([(1.68, 0), (1.92, .01), (1.92, -.01), (1.68, 0)], 'paint_pink', 56, 60)


@ride('planet_tomato', moving=True, ground=False)
def planet_tomato():
    """番茄星：半径 1"""
    surf(lambda u, v: Vector((lambda e, a: ((1 - .06 * (1 - abs(sin(a * 2.5)))) * cos(e) * sin(a), -(1 - .06 * (1 - abs(sin(a * 2.5)))) * cos(e) * cos(a), .86 * sin(e)))(pi * (v - .5), tau * u)), 36, 18, 'paint_red', wrap=True, smooth=80)
    with at(0, 0, .8):
        calyx(.5, .12, 'paint_green', 6, stem=.3, th=.07, fine=4, sides=6)
    for a, e, r in ((20, 10, .2), (-35, -20, .13), (60, 35, .12), (100, -5, .2), (-90, 20, .16), (150, 15, .18), (-140, -15, .22)):
        with at(rz=a), at(rx=90 - e):
            with at(0, 0, .94):
                crater(r, 'paint_orange')


@ride('planet_corn', moving=True, ground=False)
def planet_corn():
    """玉米卫星：半径 1，长满玉米粒"""
    for k in range(-4, 5):
        e = k * 20
        r = cos(radians(e))
        n = max(3, round(16 * r))
        for i in range(n):
            with at(rz=360 / n * i + (k % 2) * 180 / n), at(rx=90 - e), at(0, 0, .86):
                sphere(.17, 'paint_yellow', 7, 5, (1, 1, .8))
    sphere(.88, 'paint_orange', 14, 10)
    for s in (0, 120, 240):
        with at(0, 0, -.7, rz=s):
            petal([(-.2, -.2), (-.9, .2), (-1.25, .9)], lambda t: .5 * sin((t * .8 + .2) * pi), 'paint_green', .2, .04)


@ride('planet_cabbage', moving=True, ground=False)
def planet_cabbage():
    """卷心菜星：半径 1"""
    sphere(.86, 'plush_avoflesh', 22, 14)
    for ring, (e, n, w) in enumerate(((-35, 7, .85), (5, 7, .85), (45, 5, .7))):
        for i in range(n):
            with at(rz=360 / n * i + ring * 25), at(rx=-e):
                petal([(-.86, -.45), (-.98, 0), (-.9, .42), (-.98, .62)], lambda t: w * sin((t * .75 + .2) * pi) * .62, ('paint_green', 'plush_leaf', 'plush_pea')[ring], .16, .03)


@ride('star_dome', moving=True, ground=False, ao=0)
def star_dome():
    """星空：半径 1 的球，看里面。跟着镜头走"""
    random.seed(11)
    surf(lambda u, v: Vector((cos(pi * (v - .5)) * sin(tau * u), cos(pi * (v - .5)) * cos(tau * u), sin(pi * (v - .5)))), 32, 16, 'space', wrap=True, smooth=80)
    for i in range(560):
        z = random.uniform(-.98, .98)
        a = random.uniform(0, tau)
        if i % 2:                                          # 一半挤在银河里
            z = .3 * sin(a) + random.gauss(0, .13)
        q = sqrt(max(0, 1 - z * z))
        d = Vector((q * sin(a), q * cos(a), z)) * .985
        t = d.cross(Vector((0, 0, 1))).normalized()
        b = d.cross(t).normalized()
        s = random.choice((.0016, .002, .0026, .0042)) * random.uniform(.8, 1.3)
        raw([d + t * s, d + b * s, d - t * s, d - b * s], [(3, 2, 1, 0), (0, 1, 2, 3)], ('bulb_white', 'bulb_white', 'bulb_lilac', 'bulb_mint')[i % 4])


main()
