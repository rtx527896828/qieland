"""转转茶杯：底座、大转盘（中间一把大茶壶）、三种茶杯"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rides_kit import *


@ride('teacups_base')
def teacups_base():
    # 外圈步道和一级台阶；中间凹下去给转盘
    lathe([(11.92, 0), (12, .05), (12, .15), (11.93, .2), (11.62, .2), (11.62, .34), (11.56, .4), (10.62, .4), (10.62, .1), (0, .1)], 'trim_cream', 80, 30)
    lathe([(11.4, .405), (10.72, .405)], 'paver_rose', 80)
    for r, z in ((12.0, .1), (11.62, .3), (10.64, .4)):
        with at(0, 0, z):
            torus(r, .03, 'metal_gold', 80, 6)
    g = math.degrees(1.8 / 11.45)
    rail_ring(11.45, .4, .72, g, 360 - g, step=.62, post='paint_pink', fill='paint_white')
    for s in (-1, 1):                              # 入口两边：叠起来的茶杯灯
        with at(rz=s * g), at(0, -11.45, .4):
            lathe([(.24, 0), (.26, .05), (.26, .16), (.18, .24), (.15, .8), (.2, .86), (.2, .92)], 'trim_cream', 16)
            for k, m in enumerate(('paint_mint', 'paint_pink', 'paint_sky')):
                with at(0, 0, .92 + k * .42, rz=k * 80):
                    lathe([(0, .02), (.12, .02), (.3, .05), (.31, .07), (.16, .05), (.13, .08), (.22, .16), (.27, .3), (.285, .41), (.26, .41), (.2, .2), (0, .16)], ('paint_white', m, 'paint_white')[k % 2], 20, 60)
                    with at(0, 0, .4):
                        torus(.272, .016, 'metal_gold', 20, 5)
                    tube(catmull([(0, -.25, .33), (0, -.38, .33), (0, -.38, .18), (0, -.2, .14)], 4), .022, 'metal_gold', 6)
            with at(0, 0, 2.3):
                sphere(.19, 'bulb_warm', 14, 8)
                for _ in around(5):
                    petal([(-.03, .2), (-.12, .19), (-.2, .1)], lambda t: .07 * (1 - t) ** .7 + .005, 'metal_gold', .02)
            light(0, 0, 2.4, '#ffd59a', 7)


@ride('teacups_table', moving=True)
def teacups_table():
    # 转盘像一块印花盘子：奶油底、粉色和薄荷色的瓣、金边
    lathe([(0, .16), (10.4, .16), (10.5, .2), (10.5, .36), (10.44, .4), (10.0, .4)], 'paint_aubergine', 96, 30)
    with at(0, 0, .37):
        torus(10.5, .035, 'metal_gold', 96, 6)
    P6 = lambda a: 8.9 + .55 * abs(cos(3 * a)) ** .7
    def ring(r0, r1, mat, z=.4, seg=144):
        surf(lambda u, v: ((r0(tau * u) + (r1(tau * u) - r0(tau * u)) * v) * sin(tau * u), -(r0(tau * u) + (r1(tau * u) - r0(tau * u)) * v) * cos(tau * u), z), seg, 2, mat, wrap=True, flip=True)
    C = lambda k: (lambda a: k)
    ring(P6, C(10.02), 'paint_pink')
    ring(C(4.4), P6, 'paint_cream')
    ring(C(4.1), C(4.4), 'metal_gold')
    ring(C(1.5), C(4.1), 'paint_mint')
    tube([(P6(a) * sin(a), -P6(a) * cos(a), .4) for a in [tau * i / 144 for i in range(144)]], .035, 'metal_gold', 5, closed=True)
    for i in range(6):
        with at(rz=i * 60), at(0, -7, .4):
            ringp = lambda r: [(r * sin(tau * k / 48), -r * cos(tau * k / 48), .004) for k in range(48)]
            raw(ringp(1.78) + ringp(1.7), [(k, (k + 1) % 48, 48 + (k + 1) % 48, 48 + k) for k in range(48)], 'metal_gold')
            socket(f'cup{i}', 0, 0, 0)
        with at(rz=i * 60 + 30), at(0, -9.55, .4):    # 盘边上一朵朵小花
            for k in range(5):
                with at(rz=k * 72), at(0, -.17, 0), at(s=(1, 1.25, .16)):
                    sphere(.13, 'paint_white', 10, 4)
            with at(s=(1, 1, .3)):
                sphere(.11, 'paint_yellow', 10, 4)
        with at(rz=i * 60 + 30), at(0, -5.4, .4), at(s=(1, 1, .08)):
            for s in (-1, 1):
                with at(rz=s * 52), at(0, -.42, 0), at(s=(.42, 1, 1)):
                    sphere(.42, 'paint_green', 12, 6)
            sphere(.3, 'paint_pink', 14, 6)
            with at(0, 0, .04):
                sphere(.17, 'paint_red', 12, 6)
    # 大茶壶：壶身是一只圆茄子，萼叶做壶盖
    lathe([(1.75, .4), (1.8, .46), (1.8, .62), (1.6, .72), (1.2, .8), (1.15, .95)], 'trim_cream', 40, 40)
    with at(0, 0, .55):
        torus(1.8, .05, 'metal_gold', 40, 6)
    with at(0, 0, .9):
        body_ = [(1.1, 0), (1.55, .3), (1.86, .75), (1.95, 1.2), (1.85, 1.68), (1.56, 2.1), (1.2, 2.38), (.98, 2.5)]
        lathe(body_, 'paint_aubergine', 48, 80)
        for z, r in ((.05, 1.17), (2.46, 1.05)):
            with at(0, 0, z):
                torus(r, .07, 'metal_gold', 40, 8)
        dots(ring_pts(1.98, 1.2, 28), .06, ['bulb_warm', 'bulb_pink'])
        for i in range(6):                         # 壶身上的白花
            with at(rz=i * 60 + 30), at(0, -1.93, .72, rx=12), at(s=(1, .3, 1)):
                for k in range(5):
                    with at(ry=k * 72), at(0, 0, .17):
                        sphere(.13, 'paint_white', 10, 6)
                sphere(.11, 'paint_yellow', 10, 6)
        lathe([(1.0, 2.5), (1.02, 2.56), (.9, 2.74), (.55, 2.95), (0, 3.05)], 'paint_lilac', 40, 70)
        with at(0, 0, 3.03):
            calyx(.98, .42, 'paint_green', 6, stem=0, th=.07, curl=.35)
            tube(catmull([(0, 0, 0), (0, 0, .4), (.06, 0, .75), (.3, 0, 1.03)], 5), lambda t: .19 - .07 * sin(t * pi * .8), 'paint_green', 12)
        # 壶嘴、壶把
        tube(catmull([(-1.6, 0, .75), (-2.3, 0, 1.0), (-2.5, 0, 1.6), (-2.95, 0, 2.2)], 7), lambda t: .42 - .24 * t ** .7, 'paint_aubergine', 16, smooth=80)
        with at(-2.97, 0, 2.22, ry=-38):
            torus(.18, .05, 'metal_gold', 16, 7)
        tube(catmull([(1.45, 0, 2.1), (2.25, 0, 2.3), (2.65, 0, 1.6), (2.4, 0, .95), (1.7, 0, .7)], 7), .15, 'metal_gold', 12, smooth=80)
    light(0, -2.6, 3.4, '#ffd59a', 9)
    light(2.3, 1.4, 3.4, '#ffc2d8', 9)
    light(-2.3, 1.4, 3.4, '#ffc2d8', 9)


def cup(col, inner, seatm, motif, prof=None, wob=None):
    """茶杯带碟：碟外径 3.2、杯口高 1.3；里面一圈座、中间方向盘"""
    lathe([(0, .04), (.9, .04), (.95, .06), (1.5, .16), (1.6, .22), (1.59, .25), (1.45, .22), (.98, .12), (.9, .12), (0, .12)], 'paint_white', 48, 50)
    with at(0, 0, .238):
        torus(1.585, .025, 'metal_gold', 48, 6)
    lathe([(1.44, .225), (1.2, .178)], col, 48)
    prof = prof or [(.78, .1), (.84, .14), (.8, .2), (.98, .32), (1.13, .55), (1.22, .85), (1.28, 1.12), (1.33, 1.28)]
    seg = 36
    lathe(prof[:3], 'metal_gold', seg)
    lathe(prof[2:], col, seg, 70, wob=wob)
    top = prof[-1][0]
    def inn(a, r, z):
        return wob(a, r, z) if wob else r
    lathe([(0, .52), (1.0, .52), (prof[-4][0] - .07, prof[-4][1]), (prof[-3][0] - .06, prof[-3][1]), (prof[-2][0] - .055, prof[-2][1]), (top - .05, 1.28)][::-1], inner, seg, 60, wob=inn)
    path = [(inn(a, top - .025, 1.28) * sin(a), -inn(a, top - .025, 1.28) * cos(a), 1.285) for a in [tau * i / seg for i in range(seg)]]
    tube(path, .04, 'metal_gold', 7, closed=True)
    # 一圈软座，后门的位置留出来放把手
    lathe([(1.12, .83), (.56, .83), (.5, .8), (.48, .74), (.5, .7), (.54, .68), (.54, .5)], seatm, 32, 60)
    lathe([(1.26, 1.19), (1.2, 1.2), (1.14, 1.15), (1.09, .82)], seatm, 32, 60)
    # 方向盘
    lathe([(.17, .51), (.17, .55), (.07, .62), (.05, 1.22), (.08, 1.26), (0, 1.27)], 'metal_gold', 14)
    with at(0, 0, 1.27):
        torus(.27, .032, 'paint_aubergine', 24, 8)
        for _ in range(3):
            with at(rz=_ * 120):
                rod((0, 0, 0), (0, -.27, 0), .018, 'metal_gold', 6)
        sphere(.055, 'metal_gold', 10, 6)
    # 杯把
    with at(rz=45):
        w = inn(pi / 4, 1.0, .8)
        tube(catmull([(0, -1.2 * w, 1.08), (0, -1.42, 1.14), (0, -1.545, .95), (0, -1.5, .66), (0, -1.33, .5), (0, -1.06 * w, .46)], 5), .05, 'metal_gold', 9, smooth=80)
    for i in range(12):
        a = (i + .5) * 30
        if 30 < a < 60:
            continue
        with at(rz=a):
            motif(i, inn(radians(a), 1, .8))
    for i in range(4):
        with at(rz=i * 90 + 180):                   # 座位面朝中间
            seat(f'rider{i}', 0, .76, .84)


@ride('teacup_a', moving=True)
def teacup_a():
    """粉杯：一圈小茄子"""
    def m(i, k):
        with at(0, -1.222 * k, .68, rx=9), at(s=(1, .35, 1)):
            if i % 2:
                mini_eggplant(.44, seg=8)
            else:
                with at(0, 0, .2):
                    for q in range(5):
                        with at(ry=q * 72), at(0, 0, .085):
                            dot(.065, 'paint_white')
                    dot(.055, 'paint_yellow')
    cup('paint_pink', 'paint_white', 'cord_cream', m)


@ride('teacup_b', moving=True)
def teacup_b():
    """薄荷杯：花瓣形的杯口，白色小花"""
    def m(i, k):
        with at(0, -1.235 * k, .88, rx=9), at(s=(1, .3, 1)):
            for q in range(5):
                with at(ry=q * 72), at(0, 0, .085):
                    dot(.065, "paint_white")
            sphere(.055, 'paint_yellow', 8, 5)
    cup('paint_mint', 'paint_white', 'cord_red', m, wob=lambda a, r, z: r * (1 + (.045 * abs(cos(a * 4)) - .025) * max(0, min(1, (z - .3) / .8))))


@ride('teacup_c', moving=True)
def teacup_c():
    """天蓝杯：星星和金色的拱边"""
    def m(i, k):
        if i % 2 == 0:
            with at(0, -1.235 * k, .8, rx=9):
                star3(.13, 'metal_gold', 8)
        else:
            with at(0, -1.235 * k, .8, rx=9):
                with at(s=(1, .4, 1)):
                    sphere(.06, 'paint_white', 8, 5)
    cup('paint_sky', 'paint_cream', 'cord_aubergine', m)
    for k in range(12):
        with at(rz=k * 30):
            tube([((x), -(1.02 + .22 * ((z - .36) / .5)) - .012, z) for x, z in arc(0, .36, .27, 0, 180, 8)], .016, 'metal_gold', 5)


main()
