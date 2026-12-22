"""摩天轮：支架和登车台、转轮、两种吊舱"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rides_kit import *

R, HUB, YR = 23, 27, 1.45                     # 轮半径、轴心高、两片轮圈离中间多远


@ride('ferris_frame', edge=4)
def ferris_frame():
    # 登车台：长圆的石台，前面台阶，中间一段木地板正好在吊舱底下
    def oval(w, d, n=10):
        r = d
        return [(w - r + r * sin(a), -r * cos(a)) for a in [pi * i / n for i in range(n + 1)]] + [(-(w - r) - r * sin(a), r * cos(a)) for a in [pi * i / n for i in range(n + 1)]]
    slab(oval(14.2, 6.4), 0, .3, 'trim_cream', .05)
    slab(oval(13.8, 6.0), .3, .62, 'stone_cream', .05)
    slab(oval(13.5, 5.7), .62, .78, 'trim_cream', .05)
    slab(oval(13.2, 5.4), .78, .8, 'paver_lilac', 0)
    slab([(-5, -3.4), (5, -3.4), (5, 3.4), (-5, 3.4)], .78, .92, 'wood_raw', .03)
    for x in (-5.05, 5.05):
        box((x - .08, -3.45, .8), (x + .08, 3.45, .96), 'timber_aubergine', .02)
    for i in range(3):                           # 正面三级台阶
        box((-2.6, -6.4 - .38 * (3 - i), 0), (2.6, -5.6, .2 * (i + 1)), 'trim_cream', .03)
    # 栏杆
    pts = [Vector((x, y, .8)) for x, y in oval(13.05, 5.25, 14)]
    pts = resample(pts + [pts[0]], .62)[:-1]
    keep = lambda p: not (p.y < 0 and abs(p.x) < 2.7)
    for i, p in enumerate(pts):
        if not keep(p):
            continue
        with at(*p):
            if i % 4 == 0:
                lathe([(.1, 0), (.1, .1), (.06, .15), (.06, .8), (.1, .84), (.1, .92), (0, .95)], 'paint_aubergine', 8)
                with at(0, 0, .95):
                    dot(.09, 'bulb_warm')
            else:
                baluster(.8, 'paint_cream', 'metal_gold', .055)
        q = pts[(i + 1) % len(pts)]
        if keep(q):
            rod(p + Vector((0, 0, .84)), q + Vector((0, 0, .84)), .045, 'metal_gold', 6)
            rod(p + Vector((0, 0, .1)), q + Vector((0, 0, .1)), .03, 'metal_gold', 5)
    # 两副 A 字支架：方的格构腿，从石墩斜着撑到轴
    for sy in (-1, 1):
        for sx in (-1, 1):
            a, b = Vector((sx * 9.6, sy * 4.4, 1.5)), Vector((sx * .75, sy * 3.05, HUB))
            with at(a.x, a.y, 0):
                lathe([(1.05, .78), (1.1, .84), (1.1, 1.1), (.9, 1.2), (.82, 1.7), (.95, 1.8), (.95, 1.95), (.6, 2.05), (0, 2.05)], 'trim_cream', 8, 25)
                with at(0, 0, 1.45):
                    torus(.86, .05, 'metal_gold', 24, 6)
            t = (b - a).normalized()
            u = t.cross(Vector((0, 1, 0))).normalized()
            w = t.cross(u)
            L = (b - a).length
            def leg(s, k1, k2):
                h = .52 - .24 * s
                return a + t * L * s + u * h * k1 + w * h * k2
            for k1 in (-1, 1):
                for k2 in (-1, 1):
                    tube([leg(i / 6, k1, k2) for i in range(7)], .17, 'paint_lilac', 7)
            n = 14
            for i in range(n):
                s0, s1 = i / n, (i + 1) / n
                for k1, k2, m1, m2 in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1)):
                    p, q = ((k1, k2), (m1, m2)) if i % 2 else ((m1, m2), (k1, k2))
                    rod(leg(s0, *p), leg(s1, *q), 0.075, 'paint_white', 5)
                    if i % 2 == 0:
                        rod(leg(s0, k1, k2), leg(s0, m1, m2), 0.09, 'paint_lilac', 5)
            dots([leg(s, 0, -sy * sy * 0) + Vector((0, sy * (.76 - .24 * s), 0)) for s in [k / 26 for k in range(1, 26)]], .13)
        # 横撑：下弦带尖拱，上面一道窄的
        for z, r in ((9.2, .18), (17.8, .14)):
            f = (z - 1.5) / (HUB - 1.5)
            x, y = 9.6 + (.75 - 9.6) * f, sy * (4.4 + (3.05 - 4.4) * f)
            for dz in (-.35, .35):
                rod((-x, y, z + dz), (x, y, z + dz), r, 'paint_lilac', 6)
            m = max(4, round(x * 2 / 1.1))
            for i in range(m):
                x0, x1 = -x + 2 * x * i / m, -x + 2 * x * (i + 1) / m
                rod((x0, y, z + (.35 if i % 2 else -.35)), (x1, y, z + (-.35 if i % 2 else .35)), .05, 'paint_white', 5)
            with at(0, y + sy * .2, z, rz=0 if sy < 0 else 180):
                star3(.85 if z < 12 else .6, 'metal_gold', 8)
    # 轴
    with at(0, 0, HUB, rx=90):
        lathe([(0, -3.75), (.42, -3.72), (.5, -3.6), (.5, -1.75), (.36, -1.7), (.36, 1.7), (.5, 1.75), (.5, 3.6), (.42, 3.72), (0, 3.75)], 'metal_brass', 20, 40)
        for s in (-1, 1):
            with at(0, 0, s * 3.05):
                cyl(.95, -.42, .42, 'paint_aubergine', 24, ch=.05)
                torus(.95, .06, 'metal_gold', 24, 6)
    # 售票小亭
    with at(8.6, -4.0, .8, s=.95):
        lathe([(.95, 0), (1.0, .06), (1.0, .2), (.9, .26)], 'trim_cream', 8)
        lathe([(.86, .26), (.86, 1.1)], 'paint_mint', 8, 10)
        lathe([(.95, 1.1), (.98, 1.14), (.95, 1.2), (.5, 1.2)], 'trim_cream', 8)
        lathe([(.78, 1.2), (.78, 2.1)], 'glass_window', 8, 10)
        for _ in around(8, .84, 22.5 * 0):
            cyl(.05, 1.15, 2.2, 'metal_gold', 6)
        lathe([(.6, 2.1), (1.12, 2.1), (1.15, 2.18), (1.1, 2.26)], 'metal_gold', 8)
        dome(1.05, 1.2, 'paint_aubergine', 'metal_gold', 8, 24, .1, 2.24, 'metal_gold')
    light(0, -4.6, 3.4, '#ffd59a', 10)
    light(-7, -3.5, 3.2, '#d9a8ff', 9)
    light(7, -3.5, 3.2, '#d9a8ff', 9)
    light(0, 3.8, 3.2, '#ffd59a', 9)


def wp(a, r, y=0):
    """轮面上的点：a = 度，0 = 正下方，从正面看逆时针"""
    return Vector((r * sin(radians(a)), y, -r * cos(radians(a))))


@ride('ferris_wheel', moving=True, ground=False, edge=4)
def ferris_wheel():
    N = 16
    st = 360 / N
    for s in (-1, 1):
        y = s * YR
        for r, w, m in ((R, .27, 'paint_lilac'), (20.7, .2, 'paint_aubergine'), (14.2, .11, 'paint_cream'), (8.2, .15, 'paint_lilac')):
            with at(0, y, 0, rx=90):
                torus(r, w, m, 96 if r > 10 else 48, 7)
        for i in range(N * 3):                    # 双层轮圈之间的斜撑
            a = i * st / 3
            rod(wp(a, 20.7, y), wp(a + st / 6, R, y), .09, 'paint_white', 5)
            rod(wp(a + st / 6, R, y), wp(a + st / 3, 20.7, y), .09, 'paint_white', 5)
        for i in range(N):                        # 辐条：两根细的收到轮心，中间一串灯泡
            a = (i + .5) * st
            for d in (-1.3, 1.3):
                rod(wp(a + d * 9, 1.5, y * 1.12), wp(a + d * .9, 20.7, y), .105, 'paint_cream', 6)
            dots([wp(a, 3.6 + k * 1.9, y + s * .16) for k in range(9)], .14, ['bulb_warm', 'bulb_pink'])
            with at(*wp(a, 20.7, y + s * .3), ry=-a, rz=0 if s < 0 else 180):
                star3(.62, 'metal_gold', 8)
        dots([wp(i * 360 / 128, R, y + s * .3) for i in range(128)], .15, ['bulb_warm', 'bulb_warm', 'bulb_lilac', 'bulb_warm'])
        dots([wp(i * 360 / 40, 8.2, y + s * .19) for i in range(40)], .12, 'bulb_pink')
        with at(0, 0, 0, rz=0 if s < 0 else 180), at(0, -YR, 0):      # 轮心：茄紫圆盘、金圈、一颗大星
            with at(rx=90):
                lathe([(2.55, -.12), (2.6, 0), (2.5, .2), (1.6, .34), (0, .38)], 'paint_aubergine', 40, 50)
                torus(2.6, .13, 'metal_gold', 40, 8)
                torus(1.55, .07, 'metal_gold', 32, 6)
            for k in range(8):                    # 花瓣一样的金片托着星
                with at(ry=k * 45 + 22.5):
                    petal([(-.3, 1.7), (-.34, 2.4), (-.25, 3.1), (-.12, 3.7)], lambda t: .06 + .42 * sin(min(1, t * 1.5) * pi / 1.6) * (1 - t) ** .6, 'metal_brass', .08)
            with at(0, -.42, 0):
                star3(2.45, 'metal_gold', 8, .46, .2)
            dots([(2.02 * sin(tau * k / 24), -.32, 2.02 * cos(tau * k / 24)) for k in range(24)], .1)
    for i in range(N):
        a = i * st
        with at(*wp(a, R)):                       # 吊舱的轴
            rod((0, -YR, 0), (0, YR, 0), .07, 'metal_brass', 8)
            for s in (-1, 1):
                with at(0, s * YR, 0, rx=90):
                    cyl(.3, -.17, .17, 'metal_gold', 12, ch=.03)
            socket(f'cabin{i}', 0, 0, 0)
        for r in (20.7, R):                       # 两片轮圈之间的横杆：躲开吊舱，放在两个吊舱中间
            rod(wp(a + st / 2, r, -YR), wp(a + st / 2, r, YR), .08, 'paint_lilac', 6)
        rod(wp(a + st / 2, 20.7, -YR), wp(a + st / 2, R, YR), .05, 'paint_white', 5)
        rod(wp(a + st / 2, 8.2, -YR), wp(a + st / 2, 8.2, YR), .06, 'paint_cream', 5)
    light(0, -3.2, 0, '#ffd59a', 12)
    for k in range(4):
        q = wp(k * 90 + 45, 17, -2)
        light(q.x, q.y, q.z, '#ffc2d8', 12)


def cabin(shell, inner, seatm, rib, rimmat):
    """吊舱的公共部分：下半个圆舱、两排座、四根弯柱；屋顶各做各的"""
    RX = 1.16
    tub(RX, RX, RX, .98, 1.2, -1.96, 3, shell, inner, .055, floor=-2.66, seg=40, rows=8, rimmat=rimmat, rimr=.045, wob=rib)
    for s in (-1, 1):                             # 两排相对的座：弯的软垫，背后有靠
        with at(rz=s * 90):
            def pad(r0, r1, z0, z1, m, sm=70):
                n = 10
                loops = []
                for i in range(n + 1):
                    a = radians(-52 + 104 * i / n)
                    pr = [(r0 + .03, z0), (r1, z0), (r1, z1 - .04), (r1 - .04, z1), (r0 + .05, z1), (r0, z1 - .05)]
                    loops.append([(r * sin(a), r * cos(a), z) for r, z in pr])
                loft(loops, m, True, sm)
            pad(.36, 1.0, -2.36, -2.24, seatm)
            pad(.42, .66, -2.67, -2.36, 'paint_cream', 30)
            pad(.93, 1.06, -2.2, -1.86, seatm)
            seat('rider0' if s < 0 else 'rider1', 0, .57, -2.235)
    with at(0, 0, -2.66):                         # 中间一根小桌一样的扶手柱
        lathe([(.12, 0), (.12, .04), (.045, .09), (.035, .5), (.05, .56)], 'metal_gold', 12)
        with at(0, 0, .6):
            torus(.13, .025, 'metal_gold', 16, 7)
    for i in range(4):
        with at(rz=45 + i * 90):
            tube(catmull([(0, -1.13, -1.95), (0, -1.17, -1.6), (0, -1.15, -1.25), (0, -1.02, -.98)], 5), .04, 'metal_gold', 8)
            tube(catmull([(-.36, -.99, -.985), (-.15, -1.1, -1.1), (0, -1.15, -1.34)], 4), .022, 'metal_gold', 6)
            tube(catmull([(.36, -.99, -.985), (.15, -1.1, -1.1), (0, -1.15, -1.34)], 4), .022, 'metal_gold', 6)
    with at(0, 0, -1.95):
        dots(ring_pts(1.155 if rib else 1.17, -.1, 16, 11), .035)
    with at(rx=90):                                # 吊环
        torus(.13, .045, 'metal_brass', 16, 8)
    light(0, 0, -1.2, '#ffd59a', 3.2, .7)


@ride('ferris_cabin_a', moving=True, ground=False)
def ferris_cabin_a():
    """茄子舱：圆肚子，萼叶当屋檐，弯把连到吊点"""
    cabin('paint_aubergine', 'paint_cream', 'cord_cream', None, 'metal_gold')
    lathe([(.0, -.5), (.6, -.6), (1.0, -.88), (1.02, -.95)][::-1], 'paint_aubergine', 32, 70)
    lathe([(0, -.62), (.55, -.7), (.94, -.93), (1.02, -.95)], 'canvas_cream', 32, 70)
    with at(0, 0, -.955):
        torus(1.02, .05, 'metal_gold', 32, 7)
    with at(0, 0, -.44):
        calyx(1.12, .5, 'paint_green', 6, stem=0, th=.06, curl=.3)
        tube(catmull([(0, 0, -.02), (0, 0, .12), (0, 0, .24), (0, 0, .34)], 4), lambda t: .13 - .06 * t, 'paint_green', 10)
    with at(0, -1.12, -2.3), at(s=(1, .5, 1)):    # 正面一颗小金星
        star3(.15, 'metal_gold', 8)
    with at(0, 1.12, -2.3), at(s=(1, .5, 1)):
        star3(.15, 'metal_gold', 8)


@ride('ferris_cabin_b', moving=True, ground=False)
def ferris_cabin_b():
    """南瓜舱：一瓣一瓣的肚子和顶，绿藤把"""
    rib = lambda a, ph=0: 1 - .055 * (1 - abs(sin(a * 5))) ** 1.5
    cabin('paint_orange', 'paint_cream', 'cord_green', rib, 'metal_gold')
    def cap(o):
        prof = [(1.06, -.97), (1.02, -.84), (.88, -.68), (.62, -.55), (.32, -.5), (.12, -.52)]
        return [(max(.02, r - o), z - o) for r, z in prof]
    lathe(cap(0), 'paint_orange', 40, 70, wob=lambda a, r, z: r * rib(a))
    lathe(cap(.05)[::-1], 'canvas_cream', 40, 70)
    lathe([(.99, -1.0), (1.05, -.965)], 'canvas_cream', 40)
    with at(0, 0, -.97):
        torus(1.04, .05, 'metal_gold', 40, 7)
    with at(0, 0, -.5):
        calyx(.42, .1, 'paint_green', 5, stem=0, th=.05)
        tube(catmull([(0, 0, -.03), (0, 0, .15), (0, 0, .28), (0, 0, .4)], 4), lambda t: .15 - .09 * t ** .6, 'paint_green', 8)
        for s in (-1, 1):                          # 卷须
            tube([(s * (.1 + .3 * t + .08 * sin(t * 16)), -.12 + .08 * cos(t * 16), .1 + .1 * sin(t * 3)) for t in [k / 22 for k in range(23)]], lambda t: .022 - .012 * t, 'paint_green', 5)


main()
