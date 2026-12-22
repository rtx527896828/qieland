"""旋转木马：台基、转动的部分、四种绒布坐骑、发铜环的架子和铜环"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rides_kit import *


@ride('carousel_base')
def carousel_base():
    lathe([(9.42, 0), (9.5, .06), (9.5, .2), (9.42, .25), (9.1, .25), (9.1, .27), (9.1, .44), (9.03, .5), (8.32, .5), (8.32, .4), (0, .4)], 'trim_cream', 72, 30)
    for r, z in ((9.505, .13), (9.105, .37)):
        with at(0, 0, z):
            torus(r, .028, 'metal_gold', 72, 6)
    # 台面一圈粉色地砖
    lathe([(9.0, .505), (8.42, .505)], 'paver_rose', 72)
    g = math.degrees(1.62 / 8.85)
    rail_ring(8.85, .5, .72, g, 360 - g)
    for s in (-1, 1):       # 入口两边的茄子灯柱
        with at(rz=s * g), at(0, -8.85, .5):
            lathe([(.2, 0), (.22, .05), (.22, .2), (.14, .28), (.11, .5), (.1, 1.2), (.17, 1.28), (.17, 1.36), (.08, 1.42)], 'trim_cream', 14)
            with at(0, 0, 1.4):
                lathe([(0, 0), (.13, .03), (.2, .14), (.17, .3), (.1, .46), (0, .5)], 'bulb_lilac', 14, 80)
                with at(0, 0, .46):
                    calyx(.14, .1, 'metal_gold', stem=.16)
            light(0, 0, 1.7, '#d9a8ff', 5)


NG = 20                                       # 伞盖的瓣数，檐口的画框也是这么多
STRIPES = ('canvas_pink', 'canvas_cream', 'canvas_aubergine', 'canvas_cream', 'canvas_sky')


@ride('carousel_rotor', moving=True)
def carousel_rotor():
    # 甲板：一圈放射的木板，边上包金
    lathe([(0, .5), (8.12, .5), (8.2, .52), (8.2, .6), (8.14, .62), (7.9, .62)], 'paint_aubergine', 80)
    with at(0, 0, .56):
        torus(8.2, .035, 'metal_gold', 80, 6)
    for i in range(60):
        a0, a1 = [tau * (i + k) / 60 for k in (.015, .985)]
        q = [(r * sin(a), -r * cos(a), .619) for r, a in ((2.0, a0), (7.92, a0), (7.92, a1), (2.0, a1))]
        raw(q, [(0, 1, 2, 3)], ('timber_honey', 'timber_raw')[i % 2])
    # 中心柱：十二面，镜子和彩绘板相间，上面像喇叭一样张开
    n = 12
    lathe([(2.35, .62), (2.35, .74), (2.2, .82), (2.05, 1.05), (2.05, 1.1), (1.92, 1.15)], 'trim_cream', 36)
    lathe([(1.86, 1.1), (1.86, 4.3)], 'paint_cream', n, 10)
    with at(0, 0, 4.3):
        lathe([(1.86, 0), (2.05, .06), (2.05, .16), (1.95, .22), (2.0, .5), (2.2, .85), (2.62, 1.2), (3.3, 1.5), (3.4, 1.62)], 'paint_pink', 36, 60)
        torus(2.05, .06, 'metal_gold', 36, 8)
    for i in range(n):
        with at(rz=(i + .5) * 360 / n), at(0, -1.86 * cos(pi / n), 1.2):
            m = i % 2 == 0
            arch = [(.36, 0)] + arc(0, 2.35, .36, 0, 180, 10) + [(-.36, 0)]
            prism(arch, -.03, .02, 'water_still' if m else ('paint_mint', 'paint_lilac', 'paint_sky')[i // 2 % 3])
            tube([(x, -.035, z) for x, z in arch], .035, 'metal_gold', 7, closed=True)
            if m:
                dots([(x * 1.18, -.03, z + .03) for x, z in arc(0, 2.35, .36, 0, 180, 6)], .035)
            else:
                with at(0, -.03, .75), at(s=(1, .28, 1)):
                    mini_eggplant(1.15)
                with at(0, -.04, 2.35):
                    star3(.16, 'metal_gold')
                for z in (.42, .55):
                    tube([(x, -.045, z + .1 * x * x * 8 - .1) for x in [k / 5 * .26 - .26 for k in range(11)]], .014, 'metal_gold', 5)
        with at(rz=i * 360 / n):
            tube([(0, -r, z + 4.3) for r, z in ((1.9, .2), (2.03, .5), (2.24, .85), (2.66, 1.2), (3.32, 1.5))], .035, 'metal_gold', 6)
            with at(0, -1.9, 1.15):
                cyl(.055, 0, 3.15, 'metal_gold', 8)
    # 顶棚里面：奶油布和放射的梁，梁上一串灯泡
    lathe([(3.3, 5.86), (8.45, 6.02)], 'canvas_cream', 60)
    for i in range(NG):
        with at(rz=i * 360 / NG):
            box((-.045, -8.35, 5.86), (.045, -3.35, 5.99), 'timber_white', .015)
            if i % 2 == 0:
                dots([(0, -3.9 - k * .72, 5.84 + k * .012) for k in range(6)], .045)
    # 杆子
    for k, (cnt, R) in enumerate(((10, 6.9), (6, 4.7))):
        for i in range(cnt):
            with at(rz=360 * i / cnt), at(0, -R, 0):
                lathe([(.13, .62), (.13, .66), (.07, .72), (.045, .78)], 'metal_gold', 12)
                swirl(0, .7, 5.75, .042, 'metal_gold', 16, 8, 72)
                lathe([(.045, 5.7), (.09, 5.76), (.14, 5.9), (.14, 5.95)], 'metal_gold', 12)
                with at(rz=90):
                    socket(f'seat{(0, 10)[k] + i}', 0, 0, 1.7)
    # 檐口：波浪下沿的画框板
    A = 360 / NG
    def band(u, v):
        a = radians(A) * (u - .5)
        z0 = 5.62 + .2 * (2 * abs(u - .5)) ** 1.5
        z = z0 + (7.0 - z0) * v
        r = 8.42 + .3 * v + .06 * sin(v * pi)
        return Vector((r * sin(a), -r * cos(a), z))
    for i in range(NG):
        with at(rz=(i + .5) * A):
            surf(band, 6, 4, 'paint_mint' if i % 2 else 'paint_cream', smooth=50)
            surf(lambda u, v: band(u, v) * 1 + Vector((0, .1, 0)), 6, 2, 'paint_cream', flip=True)
            tube([band(k / 8, 0) + Vector((0, .05, 0)) for k in range(9)], .07, 'metal_gold', 7)
            with at(0, -8.62, 6.38, rx=12):
                medal(.62, .42, 0, 'paint_cream' if i % 2 else ('paint_lilac', 'paint_sky')[i // 2 % 2])
                k = i % 4
                if k == 1:
                    with at(0, -.05, -.3), at(s=(1, .35, 1)):
                        mini_eggplant(.62)
                elif k == 3:
                    with at(0, -.05, 0):
                        star3(.27, 'metal_gold')
                elif k == 0:
                    with at(0, -.04, 0), at(s=(1, .3, 1)):
                        for _ in range(5):
                            with at(ry=72 * _), at(0, 0, .15):
                                sphere(.12, 'paint_pink', 9, 6)
                        sphere(.1, 'paint_yellow', 9, 6)
                else:
                    with at(0, -.04, -.26), at(s=(1, .35, 1)):
                        lathe([(0, 0), (.17, .1), (.2, .24), (.16, .36), (0, .42)], 'paint_red', 12, 70)
                        with at(0, 0, .4):
                            calyx(.13, .06, 'paint_green', stem=.1)
        with at(rz=i * A):                      # 瓣与瓣之间的金柱头
            with at(0, -8.62, 6.3, rx=12):
                lathe([(0, -.62), (.07, -.56), (.1, -.46), (.06, -.34), (.05, .3), (.1, .42), (.12, .56), (.08, .66)], 'metal_gold', 9, 60)
                with at(0, -.05, -.02):
                    star3(.12, 'metal_gold', 5)
    with at(0, 0, 7.02):
        torus(8.72, .085, 'metal_gold', 80, 8)
    dots(ring_pts(8.8, 7.1, 80), .06, ['bulb_warm', 'bulb_warm', 'bulb_pink', 'bulb_warm'])
    dots([Vector(p) for i in range(NG) for p in [Matrix.Rotation(radians((i + .5) * A), 3, 'Z') @ (band(k / 4, 0) + Vector((0, -.05, -.06))) for k in (1, 2, 3)]], .05)
    # 伞盖：彩条布，棱上金边，布在棱之间往下兜一点
    prof = [(8.74, 7.04), (7.6, 7.3), (6.2, 7.72), (4.7, 8.25), (3.2, 8.86), (1.9, 9.46), (.95, 9.92)]
    def gore(u, v):
        f = v * (len(prof) - 1)
        k = min(len(prof) - 2, int(f))
        r, z = [prof[k][c] + (prof[k + 1][c] - prof[k][c]) * (f - k) for c in (0, 1)]
        a = radians(A) * u
        sag = .02 * r * sin(u * pi)
        return (r * sin(a), -r * cos(a), z - sag)
    for i in range(NG):
        with at(rz=i * A):
            surf(gore, 4, 6, STRIPES[i % 5], smooth=50)
            tube([(0, -r, z + .015) for r, z in prof], .04, 'metal_gold', 6)
            petal([(-8.7, 7.02), (-8.85, 7.16), (-8.95, 7.34), (-8.9, 7.52)], lambda t: .16 * (1 - t) ** .6 + .02, 'metal_gold', .05)
    with at(0, 0, 9.82):                         # 皇冠一样的顶
        lathe([(1.15, 0), (1.2, .06), (1.08, .14), (.82, .2), (.6, .32), (.3, .5), (.22, .56)], 'metal_gold', 24, 60)
        dots(ring_pts(1.14, .12, 12), .05, 'bulb_pink')
        for _ in around(10, 1.12):
            petal([(0, .06), (-.1, .2), (-.08, .36)], lambda t: .14 * (1 - t) ** .6 + .01, 'metal_gold', .05)
        with at(0, 0, .5):
            mini_eggplant(.7, seg=18)
    for i in range(5):
        with at(rz=i * 72):
            light(0, -5.8, 5.3, '#ffd59a', 8)
    light(0, 0, 8.6, '#ffc2d8', 6, .5)


# ---------- 坐骑 ----------
def saddle(top, r, mat='cord_red', y=.36, w=.3):
    """鞍垫：跟着背弯下去的一块垫子，后面有靠；top = 背脊的高度，r = 背的半径"""
    def cloth(o):
        def f(u, v):
            a = radians(-62 + 124 * u) * (1 - .12 * (2 * v - 1) ** 2)
            yy = y - w * 1.05 + 2.1 * w * v
            return ((r + o) * sin(a), yy, top - r + (r + o) * cos(a))
        return f
    surf(cloth(.035), 10, 6, mat)
    surf(cloth(0), 10, 6, mat, flip=True)
    edge = [cloth(.02)(u / 10, 0) for u in range(11)] + [cloth(.02)(1, v / 6) for v in range(1, 7)] + [cloth(.02)(1 - u / 10, 1) for u in range(1, 11)] + [cloth(.02)(0, 1 - v / 6) for v in range(1, 6)]
    tube(edge, .022, 'metal_gold', 6, closed=True)
    # 靠背：坐的人后面一道软枕
    with at(0, y + .385, top + .0), at(rx=-8), at(s=(1, .27, .95)):
        sphere(.255, mat, 18, 10)
        with at(rx=90):
            torus(.252, .02, 'metal_gold', 22, 6)
    seat('rider', 0, y, top + .035)


def pole_socket(z0, z1):
    for z in (z0, z1):
        with at(0, 0, z):
            torus(.062, .022, 'metal_gold', 14, 6)


def feet(pts, mat, r=.1, h=.2, z=-.42):
    for x, y in pts:
        with at(x, y, z):
            lathe([(0, 0), (r * .8, .01), (r * 1.05, r * .5), (r * .85, r), (r * .6, r * 1.3), (r * .6, h)], mat, 12, 80)


def reins(y, top, r):
    """胸带和握把：一道带子箍着身子，上面一个金色的把手"""
    for a, b, m in ((0, .03, 'cord_brown'), (.028, .012, 'metal_gold')):
        for s in ((-1, 1) if a else (0,)):
            tube([((r + .008) * sin(radians(t)), y + s * a, top - r + (r + .008) * cos(radians(t))) for t in range(-110, 111, 10)], b, m, 6)
    tube(catmull([(-.13, y, top - .03), (-.13, y + .02, top + .1), (0, y + .03, top + .14), (.13, y + .02, top + .1), (.13, y, top - .03)], 4), .022, 'metal_gold', 7)


@ride('mount_croissant', moving=True, ground=False)
def mount_croissant():
    # 一节一节的酥皮，两头细、往下弯
    N = 60
    def c(t):
        return Vector((0, -.74 + 1.48 * t, -.1 - .36 * (2 * t - 1) ** 2 * (1 if t > .5 else .55)))
    def rad(t):
        base = .33 * (1 - abs(2 * t - 1) ** 2.6 * .72)
        seg = (t * 7 + .5) % 1
        return base * (.86 + .16 * sin(pi * min(1, seg * 1.15)) ** .7) + .008
    tube([c(i / N) for i in range(N + 1)], rad, 'plush_croissant', 20, smooth=80)
    for i in range(1, 7):                        # 酥皮的褶
        t = (i - .46) / 7
        with at(*c(t), rx=90):
            torus(rad(t) * .985, .016, 'plush_pit', 22, 5)
    with at(0, -.72, -.09):                      # 头：前面一团圆的
        with at(s=(1, .82, .95)):
            sphere(.27, 'plush_croissant', 20, 12)
        face(.115, .034, .07, -.212, .05)
        for s in (-1, 1):
            with at(s * .175, -.17, -.02), at(s=(1, .4, .8)):
                sphere(.045, 'plush_pink', 10, 6)
            with at(s * .17, .02, .2, ry=s * 28):       # 两个小酥角
                lathe([(.075, -.03), (.08, .04), (.05, .12), (0, .17)], 'plush_croissant', 12, 80)
    feet([(-.2, -.42), (.2, -.42), (-.2, .42), (.2, .42)], 'cord_brown', z=-.53)
    saddle(.225, .335, 'cord_red')
    pole_socket(.235, -.46)
    reins(-.2, .235, .335)


def lying(rings, mat, seg=24):
    """躺着的身子：rings = [(y, 半宽, 半高, 中心高)]，从前到后"""
    vs = [(rx * sin(tau * i / seg), y, zc - rz * cos(tau * i / seg)) for y, rx, rz, zc in rings for i in range(seg)]
    n = len(rings)
    fs = [(a * seg + i, (a + 1) * seg + i, (a + 1) * seg + (i + 1) % seg, a * seg + (i + 1) % seg) for a in range(n - 1) for i in range(seg)]
    vs += [(0, rings[0][0] - rings[0][1] * .25, rings[0][3]), (0, rings[-1][0] + rings[-1][1] * .25, rings[-1][3])]
    fs += [(n * seg, i, (i + 1) % seg) for i in range(seg)] + [(n * seg + 1, (n - 1) * seg + (i + 1) % seg, (n - 1) * seg + i) for i in range(seg)]
    raw(vs, fs, mat, 85)


def smooth_rings(keys, n=22):
    pts = catmull([(k[0], k[1], k[2]) for k in keys], 6)
    zs = catmull([(k[0], k[3], 0) for k in keys], 6)
    out = [(p.x, max(.01, p.y), max(.01, p.z), q.y) for p, q in zip(pts, zs)]
    return out


@ride('mount_eggplant', moving=True, ground=False)
def mount_eggplant():
    lying(smooth_rings([(-.8, .1, .1, -.1), (-.74, .24, .24, -.1), (-.55, .36, .35, -.1), (-.25, .39, .37, -.12), (.15, .345, .34, -.12), (.5, .27, .27, -.07), (.68, .19, .19, .0), (.74, .08, .08, .02)]), 'plush_aubergine', 26)
    with at(0, .8, -.07, rx=-84):
        calyx(.33, .27, 'plush_leaf', stem=.2, stem_r=.05, th=.04)
    for s in (-1, 1):
        with at(s * .15, -.775, .0):
            sphere(.036, 'eye_black', 12, 8)
        with at(s * .235, -.73, -.1), at(s=(1, .45, .8)):
            sphere(.045, 'plush_pink', 10, 6)
    tube([(.09 * t, -.822 + .02 * t * t, -.1 - .045 * (1 - t * t)) for t in [i / 5 - 1 for i in range(11)]], .011, 'plush_pink', 5)
    feet([(-.2, -.4), (.2, -.4), (-.17, .36), (.17, .36)], 'cord_brown', z=-.58)
    saddle(.225, .335, 'cord_cream')
    pole_socket(.24, -.5)
    reins(-.24, .25, .378)


@ride('mount_carrot', moving=True, ground=False)
def mount_carrot():
    lying(smooth_rings([(-.72, .12, .12, -.06), (-.66, .25, .25, -.07), (-.48, .345, .335, -.1), (-.15, .345, .335, -.11), (.2, .32, .32, -.11), (.5, .235, .235, -.12), (.7, .12, .12, -.1), (.8, .04, .04, -.06)]), 'plush_carrot', 24)
    for y, a, b in ((-.3, 20, 80), (-.05, -95, -40), (.12, 50, 110), (.62, -60, 30), (.55, 60, 140)):       # 胡萝卜皮上的短褶
        r = .35 if y < .3 else .19
        tube([(r * sin(radians(a + (b - a) * k / 6)), y, -.11 + r * .985 * cos(radians(a + (b - a) * k / 6))) for k in range(7)], .012, 'plush_pit', 5)
    face(.13, .036, .08, -.735, 0)
    for s in (-1, 1):
        with at(s * .215, -.7, -.06), at(s=(1, .5, .8)):
            sphere(.045, 'plush_pink', 10, 6)
    with at(0, -.52, .2, rx=8):                  # 头上一蓬缨子
        for i in range(9):
            with at(rz=i * 137.5, rx=0):
                k = .5 + .5 * (i % 3) / 2
                petal([(0, 0), (-.03 * k, .1), (-.07 * k, .2), (-.13 * k, .29), (-.21 * k, .345), (-.29 * k, .36), (-.36 * k, .33)], lambda t: .02 + .055 * sin(t * pi) ** .8, ('plush_leaf', 'plush_pea')[i % 2], .035)
    feet([(-.2, -.38), (.2, -.38), (-.17, .34), (.17, .34)], 'cord_green', z=-.56)
    saddle(.222, .335, 'cord_green')
    pole_socket(.232, -.47)
    reins(-.2, .225, .34)


@ride('mount_snail', moving=True, ground=False)
def mount_snail():
    # 软的身子贴在底下，脖子往前抬起来
    path = catmull([(0, .8, -.42), (0, .5, -.38), (0, .1, -.36), (0, -.35, -.36), (0, -.56, -.2), (0, -.62, .06), (0, -.66, .22)], 6)
    tube(path, lambda t: .05 + .18 * sin(min(1, t * 2.4) * pi / 2) - .085 * min(1, max(0, t - .5) / .3), 'plush_yellow', 18, smooth=85)
    with at(0, -.66, .24), at(s=(1, .95, .95)):
        sphere(.225, 'plush_yellow', 20, 12)
        face(.1, .032, .07, -.205, .0)
        for s in (-1, 1):
            with at(s * .165, -.15, -.06), at(s=(1, .5, .8)):
                sphere(.042, 'plush_pink', 10, 6)
            tube(catmull([(s * .08, 0, .17), (s * .12, -.02, .3), (s * .17, -.05, .4)], 4), .022, 'plush_yellow', 8)
            with at(s * .175, -.055, .43):
                sphere(.05, 'plush_pink', 10, 7)
    # 壳：侧面看是一圈圈卷上去的
    for s in (-1, 1):
        with at(0, .2, -.13), at(s=(s, 1, 1)):
            for k, (R, w) in enumerate(((.37, 0), (.255, .15), (.155, .24), (.075, .3))):
                with at(w, k * .012, 0, ry=90):
                    lathe([(R, -.02), (R * 1.0, .06), (R * .9, .13), (R * .66, .17), (R * .5, .16)], ('plush_lilac', 'plush_aubergine', 'plush_pink', 'plush_aubergine')[k], 26, 85)
            with at(.3 + .15, .036, 0):
                sphere(.05, 'plush_pink', 10, 6)
    saddle(.25, .37, 'cord_aubergine')
    pole_socket(.27, -.55)
    reins(-.12, .24, .36)


# ---------- 铜环 ----------
@ride('ring_arm')
def ring_arm():
    lathe([(0, 0), (.34, 0), (.36, .05), (.36, .14), (.26, .2), (.24, .36), (.16, .44)], 'trim_cream', 18)
    lathe([(.11, .42), (.13, .48), (.075, .6), (.06, 1.4), (.055, 2.9), (.09, 2.96), (.09, 3.02), (.04, 3.04)], 'metal_iron', 12)
    for z in (.6, 1.6, 2.5):
        with at(0, 0, z):
            torus(.075, .02, 'metal_gold', 14, 6)
    with at(0, 0, 3.0):
        lathe([(.05, 0), (.08, .06), (.05, .14), (0, .2)], 'metal_gold', 10, 60)
    tube(catmull([(0, 0, 2.62), (0, -.35, 2.78), (0, -.8, 2.74), (0, -1.15, 2.6)], 6), .035, 'metal_iron', 8)
    tube(catmull([(0, 0, 2.1), (0, -.22, 2.2), (0, -.42, 2.46), (0, -.62, 2.75)], 6), .025, 'metal_gold', 7)
    # 臂端一只小茄子叼着环
    with at(0, -1.2, 2.33):
        mini_eggplant(.42, 'paint_aubergine', 'paint_green', 20)
        for s in (-1, 1):
            with at(s * .05, -.092, .16):
                sphere(.018, 'eye_black', 8, 6)
        lathe([(0, -.05), (.03, -.045), (.05, .0), (.06, .03)], 'metal_gold', 10)
    socket('ring', 0, -1.2, 2.12)


@ride('brass_ring', moving=True, ground=False)
def brass_ring():
    with at(ry=90), at(rx=0):
        torus(.135, .025, 'metal_brass', 32, 10)
    with at(0, 0, .15):
        sphere(.035, 'metal_gold', 10, 6)


main()
