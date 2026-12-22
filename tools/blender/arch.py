"""其余建筑：火车站、风车、谷仓、音乐亭、栈桥、小木桥。洋葱顶、花窗、线脚从 castle.py 借"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from castle import GOLD, ROOF, STONE, TILE, TRIM, WALL, band, corbels, dots, emblem, flat, knob, lantern, mould, onion, pane, pinnacle, pointed, rail, ring2, star2, strip, volute, win

ASSETS.clear()          # 城堡那几件归 castle.py 出
IRON, WHITE, HONEY, DARK = 'metal_iron', 'timber_white', 'timber_honey', 'timber_dark'


def beam(a, b, w, h, mat, ch=.02):
    """从 a 到 b 的方木，宽 w（水平）、高 h"""
    a, b = Vector(a), Vector(b)
    t = (b - a).normalized()
    s = t.cross(Vector((0, 0, 1)))
    s = s.normalized() if s.length > 1e-3 else Vector((1, 0, 0))
    u = s.cross(t)
    M = Matrix((s, t, u)).transposed().to_4x4()
    M.translation = (a + b) / 2
    with mat4(M):
        l = (b - a).length
        box((-w / 2, -l / 2, -h / 2), (w / 2, l / 2, h / 2), mat, ch)


def valance(L, h, y, z, mat, w=.26, step=None):
    """木檐板：一片片尖头小板，沿 x 摆 L 米，挂在 z 下面，板面在 y"""
    n = round(L / w)
    w = L / n
    for i in range(n):
        x = -L / 2 + (i + .5) * w
        d = h * (1 if i % 2 else .8)
        prism([(x - w * .47, z), (x - w * .47, z - d * .55), (x - w * .25, z - d * .78), (x, z - d), (x + w * .25, z - d * .78), (x + w * .47, z - d * .55), (x + w * .47, z)], y, y + .035, mat)
    box((-L / 2, y - .03, z - .07), (L / 2, y + .08, z + .08), mat, .015)


def iron_post(h, r=.075, arms=(0, 180), mat=IRON, reach=.75):
    """铸铁花柱：金箍、卷草撑"""
    cbox(.42, .42, .3, STONE, .03)
    lathe([(.17, .3), (.19, .36), (.11, .5), (.1, .85), (.14, .92), (.14, .98), (r, 1.08), (r * .85, h - .62), (r * 1.5, h - .55), (r * 1.6, h - .46), (r, h - .4), (r * 1.2, h - .15), (r * 2, h - .05), (r * 2, h)], mat, 12)
    with at(0, 0, h - .5):
        torus(r * 1.45, .02, GOLD, 12, 6)
    for a in arms:
        with at(rz=a):
            tube(catmull([(0, 0, h - .75), (reach * .3, 0, h - .68), (reach * .78, 0, h - .32), (reach, 0, h - .02)], 5), .028, mat, 5)
            q = [(reach * .42 + .15 * (1 - t * .75) * cos(5.6 * t * 1.6 + 2), 0, h - .25 + .15 * (1 - t * .75) * sin(5.6 * t * 1.6 + 2)) for t in [k / 10 for k in range(11)]]
            tube(q, .018, mat, 4)
            with at(q[-1][0], 0, q[-1][2]):
                sphere(.035, GOLD, 6, 5)


# ---------- 火车站 ----------
def bench():
    for x in (-.8, .8):
        with at(x, 0, 0):
            tube([(0, -.22, 0), (0, -.2, .42), (0, .2, .42), (0, .22, 0)], .03, IRON, 6)
            tube([(0, .18, .4), (0, .28, .95)], .03, IRON, 6)
    for i in range(4):
        box((-.95, -.24 + i * .115, .43), (.95, -.14 + i * .115, .475), HONEY, 0)
    for i in range(3):
        with at(0, .2 + i * .03, .56 + i * .13, rx=-12):
            box((-.95, 0, 0), (.95, .035, .1), HONEY, 0)


@asset('railway_station', group='arch', ao=1.4)
def railway_station():
    H = .55
    box((-12, -3, 0), (12, 3, .42), STONE, .04)
    box((-12.08, -3.1, .4), (12.08, 3.05, H - .02), TRIM, .04)
    box((-11.8, -2.55, H - .1), (11.8, 2.9, H), 'paver_rose', 0)
    box((-11.8, -2.72, H - .06), (11.8, -2.58, H + .004), 'paint_yellow', 0)
    for s in (-1, 1):
        for i in range(2):
            box((s * 12, -1.4, 0), (s * (12.4 + .35 * i), 1.4, .37 - .19 * i), STONE, .03)
    # 小站房
    with at(0, 0, H):
        x1, y0, y1, h = 4.4, .75, 2.9, 3.45
        box((-x1, y0, 0), (x1, y1, h), 'plaster_butter', .03)
        box((-x1 - .08, y0 - .08, 0), (x1 + .08, y1 + .08, .75), STONE, .04)
        for x in (-x1, -1.75, 1.75, x1):
            for y in (y0, y1):
                box((x - .16, y - .12, .7), (x + .16, y + .12, h), TRIM, .03)
        with at(0, y0, 0):
            band(pointed(1.5, 2.6, 6), pointed(1.9, 2.95, 6, 1.35), -.18, .05, TRIM)
            box((-.76, -.05, 0), (.76, .02, 2.0), 'timber_mint', .02)
            pane(pointed(1.42, 2.55, 6, foot=1.1), -.07, 'glass_window')
            for z in (.55, 1.08):
                box((-.74, -.09, z), (.74, 0, z + .09), 'timber_mint', 0)
            box((-.05, -.11, 0), (.05, 0, 2.5), 'timber_mint', 0)
            for x in (-3.05, 3.05):
                with at(x, 0, 1.0):
                    win(1.35, 1.75, 2, t=.2, out=.2, depth=.1, n=5)
        with at(0, y1, 0, rz=180):
            for x in (-3.05, 0, 3.05):
                with at(x, 0, 1.0):
                    win(1.35, 1.75, 2, t=.2, out=.2, depth=.1, n=5)
        for s in (-1, 1):
            with at(s * x1, (y0 + y1) / 2, 0, rz=90 * s), at(0, 0, 1.0):
                win(1.1, 1.75, 1, t=.2, out=.2, depth=.1, n=5)
        # 棚顶：双坡，屋脊沿站台走
        ze, zr, ya, yb, L = 3.55, 5.0, -2.75, 3.25, 11.9
        ym = .25
        k = [(ya, ze), (ya * .55 + ym * .45, ze + .46), (ym, zr), (yb * .55 + ym * .45, ze + .46), (yb, ze)]
        with at(rz=90):
            up = [(y, z + .12) for y, z in k]
            prism([(y, z) for y, z in k] + up[::-1], -L, L, TILE)
            for s in (-1, 1):
                with at(0, s * L, 0):
                    strip([(y, z + .06) for y, z in k][::-1], .16, -.1, .1, WHITE)
                    prism([(ya + .35, ze + .05), (yb - .35, ze + .05), (ym, zr - .02)], -.05, .05, 'paint_mint')
                    with at(0, -.07 if s < 0 else .07, 0, rz=0 if s < 0 else 180), at(ym if s < 0 else -ym, 0, ze + .55):
                        ring2(0, 0, .26, .36, -.05, .03, TRIM, 14, True)
        tube([(-L, ym, zr + .14), (L, ym, zr + .14)], .09, TRIM, 6)
        for s in (-1, 1):
            with at(s * L, ym, zr + .12):
                knob(.16)
        for y in (ya + .02, yb - .06):
            with at(0, y, 0, rz=0):
                valance(2 * L, .42, 0, ze + .02, WHITE, .3)
        for x in (-11, -7.4, -4.9, 4.9, 7.4, 11):
            for y in (-1.95, 2.55):
                if y > 0 and abs(x) < 5:
                    continue
                with at(x, y, 0):
                    iron_post(ze - .12, arms=(0, 180) if abs(x) < 11 else (0 if x < 0 else 180,))
        for x in (-1.75, 1.75):
            with at(x, -1.95, 0):
                iron_post(ze - .12)
        for y in (-1.95, 2.55):
            box((-L + .1, y - .07, ze - .14), (L - .1, y + .07, ze + .04), WHITE, .02)
        for x in (-11, -7.4, -4.9, -1.75, 1.75, 4.9, 7.4, 11):
            beam((x, ya + .2, ze + .02), (x, yb - .2, ze + .02), .1, .14, WHITE)
        # 屋顶正中的钟楼：尖山花、四面钟、小洋葱
        with at(0, -.55, 3.6):
            cbox(2.5, 2.5, 2.9, 'plaster_butter', .03)
            for sx in (-1, 1):
                for sy in (-1, 1):
                    box((sx * 1.08, sy * 1.08, 0), (sx * 1.34, sy * 1.34, 2.9), TRIM, .03)
            for rz in range(0, 360, 90):
                with at(rz=rz), at(0, -1.25, 0):
                    with at(0, -.02, 2.0):
                        ring2(0, 0, .72, .9, -.14, .02, GOLD, 24, True)
                        pane([(.74 * cos(tau * i / 24), .74 * sin(tau * i / 24)) for i in range(24)], -.05, 'paint_white')
                        for i in range(12):
                            with at(ry=30 * i):
                                box((-.025, -.075, .54), (.025, -.05, .68), DARK, 0)
                        for a, l, w in ((60, .36, .05), (-60, .54, .035)):
                            with at(ry=a):
                                box((-w, -.1, -.08), (w, -.075, l), IRON, 0)
                    corbels(flat(), 2.5, 5, 2.62, .5, .2, k=4)
            cbox(2.95, 2.95, .14, TRIM, .03, 3.1)
            cbox(3.2, 3.2, .16, TRIM, .04, 3.22)
            lathe([(1.12, 3.36), (1.12, 3.5), (1.0, 3.56)], TRIM, 24)
            with at(0, 0, 3.52):
                onion(1.0, 1.42, 1.9, 8, sub=4)
            with at(0, 0, 5.4):
                pinnacle(.27, 1.25)
        light(0, -4.4, 5.6, '#ffe2b0', 8)
        # 站名牌
        for x in (-9.2, 9.2):
            with at(x, -1.95, 2.35):
                for s in (-1, 1):
                    rod((s * .8, 0, .7), (s * .8, 0, 1.1), .018, IRON, 5)
                for rz in (0, 180):
                    with at(rz=rz):
                        box((-1.15, -.06, 0), (1.15, 0, .7), 'paint_aubergine', .02)
                        with at(0, 0, .17):
                            text('环园小站', .44, 'paint_cream', .04, .006, -.08)
                box((-1.22, -.035, -.07), (1.22, .035, .77), GOLD, .02)
        with at(0, .55, 2.98):
            box((-1.5, -.1, 0), (1.5, .1, .5), 'paint_aubergine', .03)
            box((-1.56, -.06, -.06), (1.56, .1, .56), GOLD, .02)
            with at(0, 0, .1):
                text('候车室', .36, 'paint_cream', .04, .006, -.12)
        for x in (-6.2, 6.2):
            with at(x, 1.6, 0):
                bench()
        for x in (-9.2, -3.3, 3.3, 9.2):
            with at(x, .2 if abs(x) > 5 else -.9, ze - .05):
                lantern(.3, .45)
                light(0, -2.9 if abs(x) > 5 else 0, -.7, '#ffd08a', 9)
        # 一摞行李
        with at(8.6, 1.7, 0):
            for (x, y, z, w, d, h2, rz, m) in ((0, 0, 0, 1.0, .6, .42, 6, 'paint_brown'), (.1, 0, .43, .8, .5, .34, -10, 'paint_teal'), (-.75, .1, 0, .5, .4, .62, 15, 'paint_red')):
                with at(x, y, z, rz=rz):
                    cbox(w, d, h2, m, .04)
                    for s in (-1, 1):
                        box((s * w * .3 - .03, -d / 2 - .012, .0), (s * w * .3 + .03, d / 2 + .012, h2 + .012), 'timber_dark', 0)


# ---------- 风车 ----------
@asset('windmill', group='arch', ao=1.6)
def windmill():
    lathe([(4.0, 0), (4.0, .5), (3.86, .6), (3.55, 3.05)], 'stone_rose', 32)
    lathe([(3.5, 2.85), (3.75, 3.0), (3.75, 3.2), (3.4, 3.25)], TRIM, 32)
    # 环廊
    with at(0, 0, 3.28):
        lathe([(3.3, 0), (4.72, 0), (4.75, .04), (4.75, .14), (3.0, .16)], 'wood_raw', 32)
        for i in around(16, 4.6):
            box((-.05, -.05, .1), (.05, .05, .92), WHITE, .01)
        for z, r in ((.5, .035), (.92, .05)):
            with at(0, 0, z):
                torus(4.6, r, WHITE, 32, 6)
        for _ in around(16):
            beam((0, -3.55, -1.0), (0, -4.55, -.02), .1, .12, DARK, 0)
    # 八角塔身
    R = lambda z: 3.15 + (2.25 - 3.15) * (z - 3.4) / 8.6
    k = 1 / cos(pi / 8)
    with at(rz=22.5):
        lathe([(R(z) * k, z) for z in (3.4, 6.3, 9.2, 12)], 'plaster_cream', 8, 20)
        for z in (6.3, 9.2):
            lathe([(R(z) * k, z - .12), (R(z) * k + .07, z - .1), (R(z) * k + .07, z + .1), (R(z) * k, z + .12)], 'timber_raw', 8, 20)
        for _ in around(8):
            tube([(0, -R(z) * k + .02, z) for z in (3.4, 12)], .13, 'timber_raw', 6)
        lathe([(R(12) * k, 11.75), (2.6 * k, 11.95), (2.6 * k, 12.25), (2.2, 12.3)], 'timber_raw', 8, 20)
    # 门、窗
    with at(0, -4.0, .05):
        band(pointed(1.5, 2.55, 6), pointed(2.0, 2.9, 6, 1.4), -.25, .7, TRIM)
        prism(pointed(1.5, 2.55, 6)[1:-1] + [(-.75, 0), (.75, 0)], -.06, .3, 'wood_mint')
        for z in (.5, 1.6):
            box((-.7, -.13, z), (.6, -.05, z + .1), IRON, .01)
        with at(.5, -.14, 1.1):
            sphere(.07, GOLD, 8, 6)
        box((-1.1, -.9, -.05), (1.1, .1, .12), STONE, .03)
    for a, z, w in ((0, 6.7, 1.1), (90, 6.7, 1.0), (-90, 6.7, 1.0), (45, 9.6, .8), (-45, 9.6, .8), (135, .9, 1), (-135, .9, 1)):
        with at(rz=a), at(0, -(R(z + .8) if z > 3 else 3.72), z):
            win(w, w * 1.75, 1, t=.2, out=.2, depth=.5, n=5)
    with at(0, -3.1, 3.4):          # 上环廊的门
        band(pointed(1.0, 1.95, 5), pointed(1.35, 2.2, 5, .95), -.16, .5, TRIM)
        prism(pointed(1.0, 1.95, 5)[1:-1] + [(-.5, 0), (.5, 0)], -.04, .1, 'wood_mint')
    # 转帽：像倒扣的茄子头，前面探出风轴
    pr = [(2.72, 12.3), (2.8, 12.5), (2.72, 13.0), (2.4, 13.8), (1.75, 14.5), (.95, 14.95), (.45, 15.2), (.3, 15.35)]
    with at(0, .1, 0, s=(1, 1.08, 1)):
        lathe(pr, 'roof_aubergine', 32, 60)
        lathe([(2.6, 12.2), (2.86, 12.22), (2.9, 12.4), (2.76, 12.52)], TRIM, 32)
        for _ in around(8):
            tube([(0, -r - .01, z) for r, z in pr[1:]], .05, GOLD, 5)
    with at(0, .1, 15.3):
        lathe([(.34, 0), (.38, .08), (.16, .18), (.24, .3), (.2, .42), (.05, .5), (.04, .7), (0, .7)], GOLD, 12)
    with at(0, 0, 13.25):
        with at(0, -2.55, 0, rx=90):
            lathe([(.95, -1.0), (.95, .35), (.82, .5), (.3, .52)], TRIM, 20)
            cyl(.28, .4, 1.1, IRON, 14)
            with at(0, 0, .7):
                torus(.3, .05, GOLD, 16, 6)
        socket('axle', 0, -3.65, 0)
    # 尾杆
    for s in (-1, 1):
        beam((s * .9, 2.6, 13), (0, 4.6, 5.2), .14, .16, WHITE)
    beam((0, 2.7, 12.9), (0, 4.75, 4.2), .18, .2, WHITE)
    light(0, -4.6, 2.9, '#ffd08a', 8)
    with at(0, -4.45, 3.2):
        lantern(.05, .4)


@asset('windmill_sails', group='arch', moving=True, ao=.6)
def windmill_sails():
    with at(rx=90):
        cyl(.55, -.22, .2, 'timber_raw', 16, ch=.05)
        cyl(.3, .15, .42, GOLD, 16, ch=.05)
    with at(0, -.46, 0):
        star3(.34, GOLD, 8, .5, .3)
    for i in range(4):
        with at(ry=90 * i + 45):
            loft([[(-.17, -.13, 0), (.17, -.13, 0), (.17, .13, 0), (-.17, .13, 0)], [(-.08, -.07, 8.5), (.08, -.07, 8.5), (.08, .07, 8.5), (-.08, .07, 8.5)]], WHITE, smooth=20)
            # 帆架：一边宽一边窄，有一点扭
            tw = lambda z: .34 * (1 - (z - 1.6) / 6.8) + .06
            for x in (1.6, .85, -.5):
                beam((x, -.09 + tw(1.6) * x / 1.6, 1.6), (x, -.09 + tw(8.3) * x / 1.6, 8.3), .06, .06, WHITE, 0)
            for j in range(10):
                z = 1.6 + 6.7 * j / 9
                beam((-.55, -.09 - tw(z) * .34, z), (1.65, -.09 + tw(z) * 1.03, z), .05, .07, WHITE, 0)
            n = 9
            for j in range(3):
                m = 'canvas_cream' if j % 2 == 0 else 'canvas_aubergine'
                a, b = 1.7 + 2.2 * j, 1.7 + 2.2 * (j + 1) - .06
                g = lambda x, z, d: (x, -.03 + tw(z) * x / 1.6 + d, z)
                vs = [g(x, z, d) for d in (0, .03) for x, z in ((.06, a), (1.58, a), (1.58, b), (.06, b))]
                raw(vs, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], m)
            dots([(0, -.15, z) for z in [1.2 + .7 * j for j in range(11)]], .06)


# ---------- 谷仓 ----------
def hay(w, d, h):
    cbox(w, d, h, HONEY, .07)
    for x in (-w * .28, w * .28):
        box((x - .02, -d / 2 - .012, -.0), (x + .02, d / 2 + .012, h + .012), 'timber_dark', 0)


@asset('barn', group='arch', ao=1.5)
def barn():
    RED = 'timber_red'
    W, D = 6.6, 4.8
    pf = [(-W, 3.45), (-4.5, 6.28), (0, 8.18), (4.5, 6.28), (W, 3.45)]

    def ztop(x):
        for (a, b), (c, d) in zip(pf, pf[1:]):
            if a <= x <= c:
                return b + (d - b) * (x - a) / (c - a)
        return 3.45
    box((-W - .15, -D - .15, 0), (W + .15, D + .15, .35), STONE, .05)
    box((-W + .1, -D - .1, .3), (W - .1, D - .1, .38), 'wood_grey', 0)
    n = 34
    w = 2 * W / n
    dw, dh, lw, l0, l1 = 2.2, 3.9, .95, 5.2, 6.9          # 门半宽、门高、阁楼口
    for y, front in ((-D, True), (D - .12, False)):
        for i in range(n):
            a, b = -W + i * w + .008, -W + (i + 1) * w - .008
            m = (a + b) / 2
            spans = [(.3, None)]
            if front and abs(m) < lw:
                spans = [(dh, l0), (l1, None)]
            elif front and abs(m) < dw:
                spans = [(dh, None)]
            for z0, z1 in spans:
                o = .015 * (i % 2)
                top = [(b, z1), (a, z1)] if z1 else [(b, ztop(b)), (a, ztop(a))]
                prism([(a, z0), (b, z0)] + top, y + o, y + .12 + o, RED)
    m = 24
    for s in (-1, 1):
        for i in range(m):
            a = -D + 2 * D * i / m
            o = .015 * (i % 2)
            box((s * (W - .12 + o), a + .008, .3), (s * (W + o), a + 2 * D / m - .008, 3.5), RED, 0)
        for y in (-2.4, 2.4):
            with at(s * (W + .02), y, 1.3, rz=90 * s):
                box((-.75, -.04, 0), (.75, .02, 1.5), 'glass_window', 0)
                for q in ((-.85, -.1, .85, 0), (-.85, 1.42, .85, 1.55), (-.85, 0, -.7, 1.5), (.7, 0, .85, 1.5), (-.04, 0, .04, 1.5), (-.7, .7, .7, .78)):
                    box((q[0], -.12, q[1]), (q[2], .02, q[3]), WHITE, .01)
                box((-.8, -.45, -.4), (.8, -.03, -.08), 'timber_raw', .02)          # 花箱
                for k in range(5):
                    with at(-.6 + .3 * k, -.24, -.02):
                        sphere(.2, ('bloom_yellow', 'bloom_white', 'leaf_lime')[k % 3], 8, 6)
    # 白色边框、角柱、门框和斜撑
    for y in (-D - .06, D + .06):
        for s in (-1, 1):
            box((s * (W - .22), y - .06, .3), (s * (W + .08), y + .06, 3.45), WHITE, .015)
        f = -.1 if y < 0 else .1
        for (a, b), (c, d) in zip(pf, pf[1:]):
            beam((a, y, b - .12), (c, y, d - .12), .14, .26, WHITE, .015)
        box((-W + .35, y - .06, 3.95 if y < 0 else 3.6), (W - .35, y + .06, 4.17 if y < 0 else 3.82), WHITE, .015)
    Y = -D - .06
    for s in (-1, 1):
        box((s * dw, Y - .08, .3), (s * (dw + .25), Y + .08, dh), WHITE, .015)
        for z0, z1 in ((.55, 3.9),):
            beam((s * 2.65, Y, z0 + .1), (s * (W - .3), Y, z1 - .2), .1, .16, WHITE, .01)
            beam((s * 2.65, Y + .01, z1 - .2), (s * (W - .3), Y + .01, z0 + .1), .08, .16, WHITE, .01)
        box((s * lw, Y - .07, l0 - .1), (s * (lw + .18), Y + .07, l1 + .1), WHITE, .015)
        # 两扇敞开的门
        with at(s * dw, Y - .1, .35, rz=s * 118):
            sg = -s
            for i in range(6):
                box((sg * (.02 + i * .36), -.04, .05), (sg * (.35 + i * .36), .04, dh - .5), RED, .01)
            for z in (.15, 1.75, dh - .65):
                box((sg * 0, -.09, z), (sg * 2.17, .09, z + .17), WHITE, .01)
            for x in (0, 2.0):
                box((sg * x, -.085, .1), (sg * (x + .17), .085, dh - .46), WHITE, .01)
            beam((sg * .15, -.06, .3), (sg * 2.02, -.06, 1.76), .05, .14, WHITE, 0)
            beam((sg * .15, .06, .3), (sg * 2.02, .06, 1.76), .05, .14, WHITE, 0)
            beam((sg * .15, -.06, 1.9), (sg * 2.02, -.06, dh - .65), .05, .14, WHITE, 0)
            beam((sg * .15, .06, 1.9), (sg * 2.02, .06, dh - .65), .05, .14, WHITE, 0)
    for z in (l0 - .12, l1):
        box((-lw - .18, Y - .07, z), (lw + .18, Y + .07, z + .16), WHITE, .015)
    with at(0, Y - .06, 7.62):
        emblem(.36)
    # 屋顶：两折，出檐
    o = .5
    q = [(-W - .55, 3.05), (-4.72, 6.6), (0, 8.55), (4.72, 6.6), (W + .55, 3.05)]
    prism(q + [(x * .985, z - .16) for x, z in q[::-1]], -D - o, D + o, ROOF)
    for y in (-D - o - .04, D + o - .04):
        strip([(x, z + .03) for x, z in q[::-1]], -.26, y - .03, y + .11, WHITE)
    tube([(0, -D - o - .05, 8.6), (0, D + o + .05, 8.6)], .11, WHITE, 6)
    # 梁架和阁楼
    for y in (-1.6, 1.6):
        box((-W + .3, y - .1, 3.6), (W - .3, y + .1, 3.85), 'timber_raw', .02)
        for s in (-1, 1):
            box((s * 3.1 - .1, y - .1, .35), (s * 3.1 + .1, y + .1, 3.6), 'timber_raw', .02)
            beam((s * 3.1, y, 2.7), (s * 2.3, y, 3.6), .12, .12, 'timber_raw', 0)
    box((-W + .75, -D + .12, 3.85), (W - .75, D - .1, 3.95), 'wood_raw', 0)
    beam((0, -D - 1.5, 7.35), (0, -D + 1, 7.35), .16, .18, 'timber_raw')
    with at(0, -D - 1.3, 7.26):
        rod((0, 0, 0), (0, 0, -1.3), .02, 'cord_cream', 5)
        with at(0, 0, -1.45, rx=90):
            torus(.12, .025, IRON, 12, 6, 270)
    # 干草
    with at(0, 0, .38):
        for x, y, z, rz in ((-4.9, -2.6, 0, 4), (-4.9, -1.4, 0, -3), (-4.8, -2.0, .8, 8), (-3.6, -3.4, 0, 80), (4.9, -2.9, 0, 0), (4.9, -1.7, 0, 5), (4.9, -.5, 0, -4), (4.9, -2.3, .8, 2), (4.9, -1.1, .8, -6), (4.8, -1.7, 1.6, 10), (3.2, 3.4, 0, 0), (1.5, 3.5, 0, 3), (2.3, 3.5, .8, -4), (-3.8, 3.3, 0, 6)):
            with at(x, y, z, rz=rz):
                hay(1.6, 1.0, .78)
        with at(-1.6, 2.6, 0):
            blob([(0, 0, .3, 1.0), (.7, .2, .2, .7), (-.7, .1, .2, .8), (0, .2, .9, .7)], 'canvas_yellow', .22)
            for i in range(150):          # 乱草
                t, q = random.uniform(0, tau), random.uniform(.25, 1)
                p = Vector((1.35 * q * cos(t), 1.05 * q * sin(t), 1.45 * (1 - q ** 1.7) + .08))
                d = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-.15, .5))) * .3
                tube([p - d, p + d], .016, HONEY, 3)
        with at(1.7, -3.2, 0):          # 一筐茄子
            lathe([(0, 0), (.4, 0), (.52, .5), (.56, .52), (.5, .56), (.46, .4), (0, .4)], 'timber_honey', 14)
            for i in range(6):
                with at(.26 * cos(i), .26 * sin(i), .5, rz=60 * i, rx=60):
                    lathe([(0, -.2), (.1, -.16), (.13, -.03), (.06, .16), (0, .2)], 'paint_aubergine', 8, 80)
    for x, y, z in ((-.5, -D + .35, 3.95), (.45, -D + .4, 3.95), (0, -D + .5, 4.75)):
        with at(x, y + .2, z, rz=x * 10):
            hay(1.0, .9, .75)
    with at(0, 0, 5.1 - .1):
        hay(1.7, 1.2, .8)
    with at(0, -2.2, 3.6):
        lantern(.35, .55)
        light(0, 0, -1, '#ffc070', 10, 1.2)
    light(0, -D - 1, 4.6, '#ffc070', 9)
    # 屋脊小亭和茄子风向标
    with at(0, .6, 8.15):
        cbox(1.5, 1.5, 1.25, WHITE, .03)
        for rz in range(0, 360, 90):
            with at(rz=rz), at(0, -.76, .45):
                for k in range(4):
                    with at(0, 0, .15 * k, rx=30):
                        box((-.5, -.02, 0), (.5, .02, .15), RED, 0)
        cbox(1.8, 1.8, .12, WHITE, .03, 1.2)
    with at(0, .6, 9.45):
        loft([[(-.95, -.95, 0), (.95, -.95, 0), (.95, .95, 0), (-.95, .95, 0)], [(-.5, -.5, .35), (.5, -.5, .35), (.5, .5, .35), (-.5, .5, .35)], [(-.05, -.05, .95), (.05, -.05, .95), (.05, .05, .95), (-.05, .05, .95)]], ROOF)
        rod((0, 0, .9), (0, 0, 1.75), .03, IRON, 6)
        rod((-.5, 0, 1.3), (.5, 0, 1.3), .02, IRON, 5)
        with at(0, 0, 1.75, ry=70):
            emblem(.34)


# ---------- 音乐亭 ----------
@asset('bandstand', group='arch', ao=1.3)
def bandstand():
    k = 1 / cos(pi / 8)
    A = 4.15          # 八角形的边心距
    with at(rz=22.5):
        lathe([(4.3 * k, 0), (4.3 * k, .25), (4.15 * k, .32), (4.15 * k, .66), (4.3 * k, .72), (4.35 * k, .8), (4.35 * k, .88), (4.2 * k, .92)], STONE, 8, 20)
        lathe([(4.21 * k, .9), (0, .9)], 'wood_raw', 8)
        for i in around(8, A * k - .3):          # 柱子
            with at(0, 0, .9):
                cbox(.5, .5, .95, TRIM, .03)
                cbox(.6, .6, .1, TRIM, .02, .93)
                lathe([(.17, 1.03), (.2, 1.1), (.13, 1.2), (.12, 2.0), (.16, 2.06), (.16, 2.12), (.12, 2.2), (.1, 3.25), (.16, 3.33), (.13, 3.42), (.2, 3.66), (.24, 3.72)], 'paint_white', 14)
                for z in (1.15, 3.36):
                    with at(0, 0, z):
                        torus(.17, .025, GOLD, 14, 6)
    s8 = 2 * A * math.tan(pi / 8)
    for i in range(8):
        with at(rz=45 * i), at(0, -A + .28, 0):
            L = s8 - .55
            # 裙板花格
            with at(0, -.28, 0):
                for x in (-1, 0, 1):
                    ring2(x * .95, .49, .1, .15, -.06, .02, TRIM, 10, True)
            if i:
                rail([(-L / 2, 0), (L / 2, 0)], .12, .1, 1.78, 'paint_white')
                rail([(-L / 2, 0), (L / 2, 0)], .1, .08, 1.02, 'paint_white')
                for j in range(9):
                    x = -L / 2 + L * (j + .5) / 9
                    with at(x, 0, 1.08):
                        lathe([(.03, 0), (.025, .1), (.06, .26), (.05, .4), (.02, .55), (.035, .7)], 'paint_mint', 6, 70)
            # 拱形挂落
            q = [(p[0], p[1]) for p in arc(0, 3.62, L / 2, 0, 180, 12, .62)]
            band(q, [(q[0][0], 4.62)] + [(x, 4.62) for x, z in q[1:-1]] + [(q[-1][0], 4.62)], -.05, .05, 'paint_white')
            strip([(x, z) for x, z in q], -.09, -.09, .09, 'paint_mint')
            for x in (-.8, 0, .8):
                ring2(x, 4.4, .07, .11, -.09, -.04, GOLD, 10, True)
            dots([(x, -.62, 4.72) for x in [-s8 * .52 + s8 * 1.04 * (j + .5) / 7 for j in range(7)]], .065)
    with at(rz=22.5):
        lathe([(3.7 * k, 4.6), (4.35 * k, 4.6), (4.4 * k, 4.66), (4.4 * k, 4.82), (4.62 * k, 4.95), (4.62 * k, 5.06), (4.2 * k, 5.12)], TRIM, 8, 20)
        # 屋面：先平后陡的钟形，八片颜色相间
        pr = [(4.55, 5.06), (4.2, 5.22), (3.4, 5.5), (2.55, 5.92), (1.75, 6.5), (1.1, 7.02), (.6, 7.3)]
        for i in range(8):
            m = 'roof_teal' if i % 2 else 'roof_pink'
            with at(rz=45 * i):
                vs = [(sx * r * math.tan(pi / 8), -r, z) for r, z in pr for sx in (-1, 1)]
                with at(rz=22.5):
                    raw(vs, [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(len(pr) - 1)], m, 60)
        for _ in around(8):
            tube([(0, -r * k - .01, z + .02) for r, z in pr], .055, GOLD, 6)
            with at(0, -4.62 * k, 5.06):
                knob(.13)
        # 顶棚里面
        lathe([(4.2 * k, 4.62), (2.2, 5.3), (0, 5.75)][::-1], 'wood_white', 8, 20)
    with at(0, 0, 7.18):
        lathe([(.62, 0), (.66, .06), (.4, .14), (.18, .22), (.3, .34), (.26, .44), (.08, .52), (.05, .6), (0, .82)], GOLD, 14)
    with at(0, 0, 5.6):
        lantern(.6, .8)
        light(0, 0, -1.3, '#ffd9a0', 11, 1.3)
    # 台阶
    for i in range(4):
        box((-1.25, -A - .25 - .32 * (4 - i), 0), (1.25, -A, .9 - .2 * (4 - i) + .02 if i else .12), STONE, .03)
    for s in (-1, 1):
        box((s * 1.25, -A - 1.6, 0), (s * 1.55, -A, .55), TRIM, .04)
        with at(s * 1.4, -A - 1.42, .55):
            knob(.17)


# ---------- 栈桥 ----------
@asset('pier', group='arch', ao=1.2, ground=False)
def pier():
    n = 40
    for i in range(n):          # 桥面板一块块横铺
        x = -5 + 10 * (i + .5) / n
        d = random.uniform(-.012, 0)
        m = random.choice(('timber_raw', 'timber_raw', 'timber_grey'))
        box((x - .117, -5 + random.uniform(0, .05), -.1 + d), (x + .117, 5 - random.uniform(0, .05), d), m, .012)
    for y in (-4.7, -2.4, 0, 2.4, 4.7):
        box((-5, y - .12, -.42), (5, y + .12, -.115), 'timber_raw', .02)
    for s in (-1, 1):
        box((-5, s * 5.0, -.34), (5, s * 5.14, .02), 'timber_dark', .02)
    for x in (-2.5, 2.5):
        for y in (-4.3, 0, 4.3):
            with at(x, y, 0):
                lathe([(.27, -6), (.25, -3), (.235, -.42), (.235, -.4), (0, -.4)], 'timber_dark', 12)
                for z in (-.85, -2.2):
                    with at(0, 0, z):
                        lathe([(.245, -.06), (.275, -.05), (.275, .05), (.245, .06)], IRON, 12)
        for s in (-1, 1):
            box((x + s * .27, -4.95, -.8), (x + s * .13, 4.95, -.42), 'timber_raw', .02)
        for y0, y1 in ((-4.3, 0), (0, 4.3)):
            beam((x - .22, y0, -.95), (x - .22, y1, -4.2), .09, .2, 'timber_raw', 0)
            beam((x + .22, y1, -.95), (x + .22, y0, -4.2), .09, .2, 'timber_raw', 0)
    for y in (-4.3, 4.3):
        beam((-2.5, y, -2.6), (-5, y, -.5), .14, .16, 'timber_raw', 0)
        beam((2.5, y, -2.6), (5, y, -.5), .14, .16, 'timber_raw', 0)
        beam((-2.5, y, -2.6), (0, y, -.5), .14, .16, 'timber_raw', 0)
        beam((2.5, y, -2.6), (0, y, -.5), .14, .16, 'timber_raw', 0)


@asset('pier_rail', group='arch', ao=.6)
def pier_rail():
    for x in (-1.25, 1.25):
        with at(x, 0, 0):
            cbox(.17, .17, 1.08, WHITE, .02)
            cbox(.25, .25, .06, 'paint_teal', .015, 1.08)
            with at(0, 0, 1.14):
                lathe([(.05, 0), (.1, .04), (.12, .12), (.1, .22), (.06, .31)], 'bulb_warm', 10, 80)
                lathe([(.1, .24), (.06, .33), (.02, .37), (.015, .44), (0, .44)], GOLD, 5, 40)
    box((-2.5, -.07, .98), (2.5, .07, 1.05), HONEY, .015)
    for z in (.14, .84):
        box((-2.5, -.03, z), (2.5, .03, z + .07), WHITE, .01)
    for c in (-2.5, 0, 2.5):          # 叉格，两头的半格和下一节对上
        a, b = max(-2.5, c - 1.17), min(2.5, c + 1.17)
        f = lambda x: .19 + (x - (c - 1.17)) / 2.34 * .66
        beam((a, -.02, f(a)), (b, -.02, f(b)), .03, .06, WHITE, 0)
        beam((a, .02, 1.04 - f(a)), (b, .02, 1.04 - f(b)), .03, .06, WHITE, 0)
        if c == 0:
            with at(0, -.05, .52):
                star3(.1, GOLD, 5, .45, .3)


@asset('pier_gate', group='arch', ao=1.0)
def pier_gate():
    for s in (-1, 1):
        with at(s * 4.75, 0, 0):          # 两座木格塔
            cbox(1.4, 1.4, .5, STONE, .05)
            for sx in (-1, 1):
                for sy in (-1, 1):
                    beam((sx * .52, sy * .52, .45), (sx * .36, sy * .36, 6.3), .16, .16, WHITE)
            for j in range(4):
                z0, z1 = .6 + 1.42 * j, .6 + 1.42 * (j + 1)
                e = lambda z: .52 - .16 * (z - .45) / 5.85
                for rz in range(0, 360, 90):
                    with at(rz=rz):
                        beam((-e(z0), -e(z0), z0 + .06), (e(z1), -e(z1), z1), .05, .1, 'timber_mint', 0)
                        beam((e(z0), -e(z0) + .03, z0 + .06), (-e(z1), -e(z1) + .03, z1), .05, .1, 'timber_mint', 0)
                        beam((-e(z1) - .05, -e(z1), z1 + .02), (e(z1) + .05, -e(z1), z1 + .02), .1, .12, WHITE, 0)
            cbox(1.15, 1.15, .16, TRIM, .03, 6.28)
            cbox(1.4, 1.4, .14, 'paint_teal', .03, 6.44)
            with at(0, 0, 6.58):
                lathe([(.5, 0), (.5, .12), (.44, .16)], GOLD, 16)
                with at(0, 0, .14):
                    onion(.42, .72, 1.05, 8, 'roof_teal', sub=4, stars=False)
                with at(0, 0, 1.18):
                    pinnacle(.16, .8)
            for j in range(4):          # 塔角上一串灯泡
                sx, sy = (-1, 1)[j % 2], (-1, 1)[j // 2]
                dots([(sx * (.56 - .16 * t), sy * (.56 - .16 * t) + sy * .06, .8 + 5.4 * t) for t in [q / 11 for q in range(12)]], .055)
            with at(0, -.62, 2.0):          # 救生圈
                with at(rx=90):
                    for q in range(8):
                        with at(rz=45 * q):
                            torus(.36, .1, 'paint_red' if q % 2 else 'paint_white', 5, 8, 45)
            light(0, -1.4, 4.2, '#ffd08a', 8)
    # 灯泡拱
    arch = lambda k: [(p[0], p[1]) for p in arc(0, 5.35, 4.35 + k, 17, 163, 28, 1.75 + k)]
    a, b = arch(0), arch(1.35)
    for y in (-.3, .22):
        band(a, arch(.14), y, y + .08, WHITE, back=True)
        band(arch(1.21), b, y, y + .08, WHITE, back=True)
    band(arch(.14), arch(1.21), -.1, .1, 'paint_teal', inner=False, outer=False)
    with at(rz=180):
        band(arch(.14), arch(1.21), -.1, .1, 'paint_teal', inner=False, outer=False)
    for i in range(0, 29):
        beam((a[i][0], 0, a[i][1]), (a[i][0] * 1.012, 0, a[i][1] + .1), .5, .06, WHITE, 0) if i % 2 == 0 else None
    for k in (.07, 1.28):
        for y in (-.33, .33):
            dots([(x, y, z) for x, z in [(p.x, p.y) for p in resample([(x, z, 0) for x, z in arch(k)], .36)]], .06)
    # 字顺着拱摆，一个字一块圆牌
    for i, c in enumerate('海风码头'):
        t = radians(90 - (i - 1.5) * 21)
        x, z = 5.05 * cos(t), 5.35 + 2.45 * sin(t)
        for rz in (0, 180):
            with at(rz=rz), at(x, -.36, z, ry=(i - 1.5) * 9):
                with at(rx=90):
                    cyl(.76, -.12, .06, 'paint_cream', 28, ch=.03)
                    with at(0, 0, .06):
                        torus(.76, .06, GOLD, 28, 6)
                with at(0, 0, -.42):
                    text(c, 1.12, 'paint_red', .1, .015, -.12)
    with at(0, 0, 8.5):          # 顶上一颗星（总高 9）
        star2(.5)
        rod((0, 0, -.3), (0, 0, -.95), .07, GOLD, 6)
    for s in (-1, 1):          # 拱脚的浪花卷
        with at(s=(s, 1, 1)), at(3.98, 0, 5.1):
            volute(.42, 1.3, -.2, .2, .16, 'paint_white', 20, a0=20)


# ---------- 小木拱桥 ----------
@asset('bridge_small', group='arch', ao=1.2, ground=False)
def bridge_small():
    zt = lambda y: 1.1 * (1 - (y / 8) ** 2)
    ys = [-8 + 16 * i / 20 for i in range(21)]
    n = 52
    for i in range(n):          # 桥面板
        y0, y1 = -8 + 16 * i / n, -8 + 16 * (i + 1) / n
        a = math.degrees(math.atan2(zt(y1) - zt(y0), y1 - y0))
        with at(0, (y0 + y1) / 2, (zt(y0) + zt(y1)) / 2, rx=a):
            e = random.uniform(-.04, .04)
            box((-1.98 + e, -.143, -.1), (1.98 + e, .143, 0), random.choice(('timber_raw', 'timber_honey', 'timber_raw')), .014)
    low = lambda y: -2.15 + 2.3 * (1 - (y / 6.9) ** 2)
    for s in (-1, 1):
        # 一整根弯的边梁
        loft([[(s * 2.0 - .14, y, zt(y) - .46), (s * 2.0 + .14, y, zt(y) - .46), (s * 2.0 + .14, y, zt(y) + .1), (s * 2.0 - .14, y, zt(y) + .1)] for y in ys][::-1], 'timber_raw', smooth=40)
        # 下面一根圆木拱，中间用斜撑顶住边梁
        yl = [-6.9 + 13.8 * i / 16 for i in range(17)]
        tube([(s * 1.95, y, low(y)) for y in yl], .19, 'timber_dark', 9)
        for y, y2 in ((-4.6, -5.9), (-4.6, -3.4), (-2.3, -3.2), (-2.3, -1.2), (2.3, 1.2), (2.3, 3.2), (4.6, 3.4), (4.6, 5.9)):
            beam((s * 1.96, y, low(y)), (s * 1.96, y2, zt(y2) - .4), .13, .15, 'timber_raw', .015)
        for y in (-4.6, -2.3, 2.3, 4.6):
            with at(s * 1.95, y, low(y), rx=90 + math.degrees(math.atan(-4.6 * y / 47.6))):
                lathe([(.2, -.09), (.235, -.08), (.235, .08), (.2, .09)], IRON, 10)
        # 栏杆：车出来的小柱、弯扶手、端头的粗柱
        tube([(s * 2.0, y, zt(y) + 1.05) for y in ys], .085, 'timber_honey', 8)
        tube([(s * 2.0, y, zt(y) + .3) for y in ys], .05, 'timber_honey', 6)
        for i in range(1, 32):
            y = -7.8 + 15.6 * i / 32
            if i % 8 == 0:
                with at(s * 2.0, y, zt(y)):
                    cbox(.2, .2, 1.1, 'timber_raw', .02, -.05)
                    cbox(.27, .27, .08, 'timber_raw', .02, 1.05)
                    with at(0, 0, 1.13):
                        knob(.085, GOLD)
                continue
            with at(s * 2.0, y, zt(y) + .08):
                lathe([(.05, 0), (.06, .08), (.035, .16), (.055, .26), (.075, .45), (.055, .62), (.03, .78), (.05, .94)], 'timber_raw', 7, 70)
        for y in (-7.8, 7.8):
            with at(s * 2.0, y, 0):
                lathe([(.17, -.3), (.17, .9), (.21, .95), (.21, 1.05), (.12, 1.12), (.12, 1.2)], 'timber_raw', 12)
                with at(0, 0, 1.18):
                    lathe([(.08, 0), (.16, .06), (.19, .18), (.15, .34), (.08, .46), (0, .5)], 'bulb_warm', 12, 80)
                    lathe([(.15, .34), (.1, .46), (.04, .52), (.03, .62), (0, .62)], GOLD, 5, 40)
                light(0, 0, 1.5, '#ffd08a', 6)
    for y in (-6.6, -4.4, -2.2, 0, 2.2, 4.4, 6.6):
        box((-2.0, y - .1, zt(y) - .36), (2.0, y + .1, zt(y) - .12), 'timber_dark', .02)
        if abs(y) in (2.2, 4.4):
            rod((-1.95, y, low(y)), (1.95, y, low(y)), .11, 'timber_dark', 8)
    # 石头桥台，脚边堆几块圆石
    for s in (-1, 1):
        with at(rz=0 if s < 0 else 180):
            loft([[(-2.6, -8.0, -4), (2.6, -8.0, -4), (2.6, -6.3, -4), (-2.6, -6.3, -4)], [(-2.35, -8.0, -.62), (2.35, -8.0, -.62), (2.35, -6.75, -.62), (-2.35, -6.75, -.62)]], 'stone_grey', smooth=20)
            box((-2.45, -8.0, -.64), (2.45, -6.65, -.46), 'trim_grey', .04)
            box((-1.8, -8.0, -.5), (1.8, -7.0, -.1), 'stone_grey', 0)
            for x, y, z, r in ((-2.7, -6.3, -3.5, .95), (-1.1, -5.7, -3.6, .9), (.6, -5.8, -3.55, .95), (2.3, -5.9, -3.6, .9), (3.1, -7.2, -3.3, 1.0), (-3.1, -7.4, -3.3, 1.0), (-2.75, -6.7, -2.5, .62), (-1.6, -6.2, -2.8, .6), (-.2, -6.15, -2.75, .62), (1.4, -6.2, -2.8, .6), (2.75, -6.6, -2.45, .66), (-2.85, -7.6, -2.2, .6), (2.85, -7.6, -2.1, .6)):
                with at(x, y, z, rz=x * 70, s=(1.15, .95, .72)):
                    lathe([(r * sin(pi * i / 7), -r * cos(pi * i / 7)) for i in range(8)], 'rock_grey', 10, 60, wob=lambda a, q, zz: q * (1 + .1 * sin(a * 2 + x * 3 + zz * 2)))


main()
