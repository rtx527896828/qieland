"""魔豆跳楼塔：巨藤（连站房）和套在藤上的豆荚座圈
座圈要走的地方（离轴 2.8 到 5.3 米、z 从 0.6 到 48.3）什么都不放。"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rides_kit import *


def big_leaf(L, W, mat='paint_green', rise=.5, droop=.6, th=.12, vein='plush_pea'):
    """大叶子：从原点往 -Y 长出去，先抬后垂；中间一道叶脉"""
    pts = [(-L * t, L * (rise * sin(t * pi * .62) - droop * max(0, t - .45) ** 1.6)) for t in [i / 12 for i in range(13)]]
    petal(pts, lambda t: W * (sin(min(1, t * 1.55 + .06) * pi / 2) if t < .6 else 1) * (1 - max(0, t - .3) / .7) ** .62 * (1 + .05 * cos(t * 40)), mat, th, cup=.22)
    tube([(0, y, z + th * .62) for y, z in pts[:-1]], lambda t: th * (.75 - .6 * t), vein, 6)
    for i in range(2, 9):
        y, z = pts[i]
        t = i / 12
        w = W * (sin(min(1, t * 1.55 + .06) * pi / 2) if t < .6 else 1) * (1 - max(0, t - .3) / .7) ** .62
        y2, z2 = pts[min(12, i + 1)]
        for s in (-1, 1):
            tube([(0, y, z + th * .55), (s * w * .4, (y + y2) / 2, (z + z2) / 2 + th * .5 + w * .09), (s * w * .8, y2, z2 + th * .5 + w * .18)], th * .16, vein, 4)


def tendril(L, turns=2.5, r=.45, w=.06, mat='paint_green'):
    """卷须：先伸出去，末端打几个圈"""
    pts = [(0, -L * t, .25 * L * sin(t * 2)) for t in (0, .2, .4, .6)]
    y0, z0 = pts[-1][1], pts[-1][2]
    n = 30
    for i in range(1, n + 1):
        t = i / n
        a = tau * turns * t
        q = r * (1 - .75 * t)
        pts.append((.3 * t * r, y0 - r * .9 + (r - q) * .3 - q * cos(a + pi) * 1 + 0 - 0, z0 + q * sin(a) + .0))
    tube(pts, lambda t: w * (1.2 - .85 * t), mat, 7)


@ride('beanstalk', edge=4)
def beanstalk():
    TW = 5.2                                       # 整根拧几圈
    # 三股主茎
    def strand(k, t):
        z = -.1 + 55.6 * t
        R = 1.05 + .28 * max(0, 1 - z / 3) - .25 * max(0, (z - 48) / 8)
        a = tau * (k / 3 + TW * t)
        return Vector((R * cos(a), R * sin(a), z))
    n = 150
    for k in range(3):
        tube([strand(k, i / n * .945) for i in range(n + 1)], lambda t: 1.08 + .22 * max(0, 1 - t * 18) - .5 * max(0, t - .85) / .15 + .035 * sin(t * 190 + k * 2), 'paint_green', 16, smooth=80)
        # 沟里嵌一根细的浅绿藤，反着缠一根更细的
        off = (k + .5) / 3
        tube([Vector((1.86 * cos(tau * (off + TW * t)), 1.86 * sin(tau * (off + TW * t)), 55 * t)) for t in [i / 150 for i in range(138)]], .2, 'plush_pea', 8)
    tube([(2.3 * cos(-tau * 7 * t + 1), 2.3 * sin(-tau * 7 * t + 1), .3 + 47 * t) for t in [i / 260 for i in range(261)]], .1, 'cord_green', 6)
    # 贴着茎的小叶子和小豆荚：最外不过 2.72
    for i in range(54):
        z = 2 + i * .84
        a = i * 137.5
        with at(rz=a), at(0, -2.12, z), at(rz=0):
            k = random.uniform(.8, 1.1)
            petal([(0, 0), (-.2, .22 * k), (-.36, .55 * k), (-.44, .95 * k), (-.4, 1.35 * k), (-.28, 1.6 * k)], lambda t: .46 * k * sin(min(1, t * 1.7 + .1) * pi / 2) * (1 - t) ** .55 + .005, ('leaf_lime', 'paint_green', 'plush_leaf')[i % 3], .06, cup=.0)
        if i % 4 == 1:
            with at(rz=a + 70), at(0, -2.36, z), at(rx=6):
                body([(-.75, .03, .03), (-.6, .1, .1), (-.3, .16, .15), (0, .17, .16), (.3, .16, .15), (.6, .1, .1), (.75, .03, .03)], 'plush_pea', 10)
                for q in (-.36, 0, .36):
                    with at(0, -.07, q):
                        sphere(.14, 'plush_leaf', 10, 6)
    # 茎上几圈灯泡，夜里顺着藤往上转
    dots([(2.42 * cos(-tau * 7 * t + 1), 2.42 * sin(-tau * 7 * t + 1), .36 + 47 * t) for t in [i / 170 for i in range(9, 169)]], .1, ['bulb_warm', 'bulb_mint', 'bulb_warm', 'bulb_lilac'])
    # 根：贴着地，低于座圈的最低位置
    lathe([(5.25, 0), (5.25, .2), (5.1, .26), (0, .26)], 'ground_soil', 40)
    for i in range(9):
        with at(rz=i * 40 + random.uniform(-8, 8)):
            b = random.uniform(-.5, .5)
            tube(catmull([(0, -1.6, .5), (b * .3, -2.5, .3), (b, -3.5, .26), (b * 1.7, -4.4, .2), (b * 1.5, -5.0, .1)], 5), lambda t: .3 * (1 - t) ** .6 + .05, 'paint_green', 8)
    # 站台：一圈石台，三级宽台阶朝前
    lathe([(5.4, 0), (8.6, 0), (8.6, .16), (8.5, .2), (8.35, .2), (8.35, .44), (8.28, .5), (5.45, .5), (5.4, .45), (5.4, 0)], 'trim_cream', 64, 30)
    lathe([(8.1, .506), (5.7, .506)], 'paver_cream', 64)
    with at(0, 0, .5):
        torus(5.42, .05, 'metal_gold', 64, 6)
    g1, g2 = 17, 38                                 # 正前的入口、后面站房占的角度
    rail_ring(8.15, .5, .75, g1, 180 - g2, step=.62, post='paint_green', fill='paint_cream')
    rail_ring(8.15, .5, .75, 180 + g2, 360 - g1, step=.62, post='paint_green', fill='paint_cream')
    # 正面的豆荚拱门
    with at(0, -8.0, .5):
        for s in (-1, 1):
            with at(s * 2.35, 0, 0):
                lathe([(.42, 0), (.44, .05), (.44, .4), (.36, .5), (.34, 2.2), (.44, 2.3), (.44, 2.5), (.34, 2.56)], 'stone_cream', 8, 25)
                with at(0, 0, 2.55):
                    mini_eggplant(.95, 'bulb_lilac', 'metal_gold', 14)
        for k, r in ((0, .15), (1, .11)):
            tube([(x + .13 * sin(i * 1.1 + k * pi), .13 * cos(i * 1.1 + k * pi), z) for i, (x, z) in enumerate(arc(0, 2.3, 2.35, 0, 180, 26, 1.9))], r, ('paint_green', 'plush_pea')[k], 8)
        for i in range(7):
            a = 20 + i * 23.3
            with at(2.35 * cos(radians(a)), -.12, 2.3 + 1.95 * sin(radians(a)), ry=90 - a, rz=0):
                petal([(0, 0), (-.18, .2), (-.24, .45), (-.16, .7)], lambda t: .24 * sin(min(1, t * 1.8 + .1) * pi / 2) * (1 - t) ** .6 + .005, 'plush_leaf', .04)
        with at(0, -.3, 3.55):
            prism([(-1.7, 0), (1.7, 0), (1.85, .45), (1.5, .85), (0, 1.1), (-1.5, .85), (-1.85, .45)], -.08, .1, 'timber_dark', .03)
            with at(0, 0, .16):
                text('魔豆跳楼塔', .62, 'paint_yellow', .08, .012, y=-.12)
            dots([(x, -.12, z) for x, z in ((-1.7, .45), (-1.4, .78), (-.75, .92), (0, 1.02), (.75, .92), (1.4, .78), (1.7, .45))], .055, 'bulb_mint')
    # 站房：背后一座小石屋，圆拱门朝着藤，鳞片坡顶
    with at(0, 8.2, .3):
        W, D, HH = 7.4, 4.2, 3.5
        with at(0, -D / 2, 0):
            arch_wall(W, HH, 1.7, 2.6, 0, .4, 'stone_cream', pointed=.25)
            arch_trim(1.7, 2.6, .24, -.1, .1, 'trim_cream', pointed=.25)
            box((-.85, .3, 0), (.85, .38, 2.7), 'wood_mint', 0)
            for s in (-1, 1):
                with at(s * 2.35, 0, 1.05):
                    prism([(.5, 0)] + arc(0, .9, .5, 0, 180, 10) + [(-.5, 0)], -.03, .1, 'glass_window')
                    with at(0, 0, -.0):
                        arch_trim(1.0, 1.4, .16, -.1, .05, 'trim_cream')
                    box((-.75, -.3, -.2), (.75, 0, -.02), 'trim_cream', .03)
                    box((-.65, -.3, -.02), (.65, -.06, .14), 'bloom_pink' if s < 0 else 'bloom_lavender', .05)
                    box((-.03, -.05, 0), (.03, -.02, 1.4), 'trim_white', 0)
        box((-W / 2, D / 2 - .4, 0), (W / 2, D / 2, HH), 'stone_cream', .03)
        for s in (-1, 1):
            a, b = sorted((s * W / 2, s * (W / 2 - .4)))
            box((a, -D / 2 + .01, 0), (b, D / 2 - .01, HH), 'stone_cream', .03)
            for y in (-D / 2 + .1, D / 2 - .1):
                box((s * W / 2 - .3, y - .3, 0), (s * W / 2 + .3, y + .3, HH), 'trim_cream', .04)
        box((-W / 2 - .3, -D / 2 - .3, HH), (W / 2 + .3, D / 2 + .3, HH + .28), 'trim_cream', .05)
        hx, hy, zt = W / 2 + .55, D / 2 + .55, HH + .28
        def roofp(u, v):                            # 四坡顶，往里弯
            q = 1 - v
            k = q ** 1.35
            pts = [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy), (-hx, -hy)]
            i = min(3, int(u * 4))
            f = u * 4 - i
            x = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f
            y = pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f
            return (x * k + (1 - k) * max(-1.6, min(1.6, x)), y * k, zt + 2.3 * v)
        surf(roofp, 24, 7, 'roof_sage', smooth=40)
        raw([(-hx, -hy, zt), (hx, -hy, zt), (hx, hy, zt), (-hx, hy, zt)], [(3, 2, 1, 0)], 'wood_raw')
        tube([(x, y, zt + .02) for x, y in ((-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy))], .09, 'metal_gold', 6, closed=True)
        rod((-1.65, 0, zt + 2.32), (1.65, 0, zt + 2.32), .1, 'metal_gold', 8)
        for s in (-1, 1):
            with at(s * 1.65, 0, zt + 2.3):
                spire(.16, 1.2, 'metal_gold')
    # 地面一圈大叶子：在站台外面，像撑开的伞
    for i, a in enumerate((52, 84, 118, 242, 276, 308)):
        with at(rz=a), at(0, -8.9, 0):
            k = 1 + .18 * (i % 2)
            tube(catmull([(0, .3, 0), (0, .2, 1.2), (0, -.1, 2.1 * k)], 5), lambda t: .16 - .06 * t, 'paint_green', 8)
            with at(0, -.05, 2.05 * k):
                big_leaf(3.0 * k, 1.5 * k, ('paint_green', 'plush_leaf')[i % 2], .3, .9, .09)
    # ---- 顶上：叶子、云台、一朵大茄花 ----
    for i in range(7):
        with at(rz=i * 360 / 7 + 12), at(0, -1.2, 49.0 + .5 * (i % 2)):
            big_leaf(6.6 + 1.2 * (i % 2), 1.9, ('paint_green', 'plush_leaf')[i % 2], .3, .85, .16)
    for i in range(5):
        with at(rz=i * 72 + 40), at(0, -1.2, 51.6):
            big_leaf(4.4, 1.35, ('plush_leaf', 'paint_green')[i % 2], .5, .8, .12)
    for i in range(5):
        with at(rz=i * 72 + 8), at(0, -1.6, 50.4):
            tendril(4.2, 2.3, .8, .11)
    balls = []
    for i in range(11):
        a = tau * i / 11
        r = 4.3 + .5 * (i % 2)
        balls += [(r * cos(a), r * sin(a), 49.95 + .3 * (i % 3), 1.15 + .4 * (i % 2)), (r * .72 * cos(a + .25), r * .72 * sin(a + .25), 50.2, 1.1), ((r + .75) * cos(a + .3), (r + .75) * sin(a + .3), 49.9, .72), (r * cos(a + .2), r * sin(a + .2), 51.0, .8)]
    blob(balls, 'plush_white', .42)
    with at(0, 0, 53.4, rx=30):                     # 花略微朝前低头，地上看得见花心
        lathe([(.9, -1.6), (1.3, -.6), (1.45, .1), (1.1, .5), (0, .55)], 'paint_green', 20, 70)
        for i in range(5):
            with at(rz=i * 72 + 36):
                petal([(-.5, -.1), (-1.6, .1), (-2.6, -.1), (-3.5, -.7)], lambda t: .62 * (1 - t) ** .7 + .01, 'plush_leaf', .12)
            with at(rz=i * 72):
                petal([(-.4, .3), (-1.4, .75), (-2.6, .95), (-3.7, .75), (-4.5, .2), (-4.9, -.4)], lambda t: 2.5 * sin(min(1, t * 1.5 + .16) * pi / 2) * (1 - max(0, t - .35) / .65) ** .62, 'paint_lilac', .18, cup=.16)
                petal([(-.4, .5), (-1.4, .93), (-2.6, 1.12), (-3.6, .92)], lambda t: .3 * (1 - t) ** .8 + .01, 'paint_aubergine', .1)
        for i in range(6):
            with at(rz=i * 60), at(0, -.5, .5, rx=12):
                lathe([(.36, 0), (.44, .5), (.36, 1.4), (.2, 1.95), (0, 2.0)], 'paint_yellow', 10, 70)
        lathe([(.2, .5), (.2, 2.1), (.26, 2.25), (0, 2.4)], 'plush_pea', 10, 70)
        light(0, 0, 3.2, '#ffd36a', 12)
    light(0, -3.4, 48.4, '#c9a0ff', 13)
    light(0, -10, 3.6, '#fff0c0', 8)
    light(-6.8, 1, 3.0, '#ffd59a', 8)
    light(6.8, 1, 3.0, '#ffd59a', 8)
    light(0, 5.8, 3.2, '#ffd59a', 6)


@ride('pod_ring', moving=True)
def pod_ring():
    # 环形大梁：内半径 3.1，拧着藤的样子，上下两道金箍
    lathe([(3.12, .05), (3.5, 0), (3.58, .06), (3.58, .42), (3.5, .48), (3.12, .43), (3.1, .38), (3.1, .1), (3.12, .05)], 'paint_green', 64, 40)
    for r, z in ((3.59, .1), (3.59, .38), (3.12, .06), (3.12, .42)):
        with at(0, 0, z):
            torus(r, .035, 'metal_gold', 64, 6)
    tube([((3.34 + .05 * cos(t * tau * 24)) * cos(tau * t), (3.34 + .05 * cos(t * tau * 24)) * sin(tau * t), .5 + .07 * sin(t * tau * 24)) for t in [i / 192 for i in range(192)]], .075, 'plush_pea', 6, closed=True)
    dots(ring_pts(3.62, .24, 48, 3.75), .05, ['bulb_mint', 'bulb_warm'])
    for i in range(8):
        with at(rz=i * 45), at(0, -4.3, 0):
            rod((0, .85, .24), (0, .3, .22), .13, 'metal_gold', 10)
            # 裂开的豆荚：后背高高立起来，前沿低，下面一个尖
            rim = mix((0, 4), (40, 2), (90, 12), (135, 50), (180, 62))
            tub(.5, .66, .66, .52, mix((0, .5), (90, .7), (180, 1.45)), .62, rim, 'paint_green', 'canvas_cream', .05, floor=.3, seg=32, rows=8, p=.85, rimmat='plush_pea', rimr=.045)
            with at(0, .62, .95):                   # 荚尖和卷须
                tube([(.0 + .16 * sin(t * 11) * t, -.12 + .1 * t + .1 * cos(t * 11) * t, .62 + .55 * t) for t in [k / 16 for k in range(17)]], lambda t: .05 - .036 * t, 'paint_green', 6)
            sphere_pts = ((-.0, .5, 1.12, .17), )
            for x, y, z, r in sphere_pts:            # 头枕是一粒豆子
                with at(x, y, z), at(s=(1.25, .5, 1)):
                    sphere(r, 'plush_pea', 14, 8)
            with at(0, .02, .3):                     # 坐垫
                lathe([(.36, 0), (.38, .1), (.33, .22), (0, .24)], 'cord_cream', 18, 60)
            seat(f'rider{i}', 0, .03, .545)
            for s in (-1, 1):                        # 扶手压杆
                tube(catmull([(s * .47, .12, .72), (s * .45, -.2, .86), (s * .3, -.41, .92), (0, -.45, .93)], 4), .03, 'metal_gold', 8)
            with at(0, -.655, .5), at(s=(1, .4, 1)):
                star3(.13, 'metal_gold', 8)


main()
