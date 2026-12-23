"""糖霜赛道：饼干卡丁车、甜甜圈轮子、起点拱门、看台、奶油城堡，和赛道边的糖果"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from isles_kit import *

SPRINKLE = ('paint_yellow', 'paint_white', 'paint_red')


def drip(R, r, z, mat, n=9, low=.3, seg=54, seed=0, top=None, sq=(1, 1)):
    """糖霜：盖在圆台上一圈，边上往下淌几道。R = 半径，r = 厚，low = 最长淌多少"""
    rnd = random.Random(seed)
    L = [low * rnd.uniform(.25, 1) for _ in range(n)]
    def f(u, v):
        a = tau * u
        k = u * n
        i = int(k) % n
        w = sin(pi * (k % 1)) ** 1.6
        d = L[i] * w + .05
        if v < .5:
            q = v * 2
            return Vector(((R + r) * sin(a) * sq[0] * (q ** .5), -(R + r) * cos(a) * sq[1] * (q ** .5), z + r * (1.2 - .5 * q ** 3)))
        q = (v - .5) * 2
        rr = R + r * (1 - .35 * q) if q < .98 else R - .01
        return Vector((rr * sin(a) * sq[0], -rr * cos(a) * sq[1], z + r * .7 - (d + r * .7) * q))
    surf(f, seg, 8, mat, wrap=True, smooth=70, flip=True)


def cream(r, h, mat='paint_white', turns=3, seg=24):
    """挤出来的奶油花：一圈圈往上收的螺旋"""
    n = seg * turns // 2
    pts = []
    for i in range(n + 1):
        t = i / n
        R = r * .62 * (1 - t) ** .85
        pts.append((R * cos(t * turns * tau), R * sin(t * turns * tau), h * (.12 + .8 * t)))
    tube(pts, lambda t: r * .42 * (1 - t) ** .7 + .01, mat, 7, smooth=80)
    lathe([(r * .7, 0), (r * .8, h * .1), (r * .4, h * .4), (0, h * .8)], mat, 14, 80)


def cherry(r, stem=True):
    sphere(r, 'paint_red', 14, 9)
    if stem:
        tube([(0, 0, r * .85), (r * .1, 0, r * 1.7), (r * .5, 0, r * 2.4)], r * .09, 'paint_green', 5)


def sprinkles(pts, L=.09, r=.022, seed=1):
    """撒彩针：pts = [(位置, 法线)]"""
    rnd = random.Random(seed)
    for i, (p, n) in enumerate(pts):
        n = Vector(n).normalized()
        t = n.orthogonal().normalized()
        t = (Matrix.Rotation(rnd.uniform(0, pi), 3, n) @ t)
        p = Vector(p) + n * r * .4
        tube([p - t * L / 2, p + t * L / 2], r, SPRINKLE[i % 3], 4, smooth=80)


def cane(h, r, hook=.6, a='paint_red', b='paint_white', seg=40, sides=9, turns=6, base=True):
    """拐杖糖：红白螺旋，顶上弯回来（朝 -Y）"""
    pts = [(0, 0, h * i / 10) for i in range(10)] + [(0, -hook + hook * cos(radians(q)), h * .9 + h * .1 + hook * sin(radians(q))) for q in range(0, 200, 18)]
    pts = resample(pts, (h + hook * 3.4) / seg)
    n = len(pts)
    vs, up = [], Vector((1, 0, 0))
    for i, p in enumerate(pts):
        t = (pts[min(n - 1, i + 1)] - pts[max(0, i - 1)]).normalized()
        side = t.cross(up)
        k = r * (1 if 0 < i < n - 1 else .75)
        vs += [p + (up * cos(tau * j / sides + i * turns * tau / n) + side * sin(tau * j / sides + i * turns * tau / n)) * k for j in range(sides)]
    fs, ms = [], []
    for i in range(n - 1):
        for j in range(sides):
            fs.append((i * sides + j, i * sides + (j + 1) % sides, (i + 1) * sides + (j + 1) % sides, (i + 1) * sides + j))
            ms.append(a if j % 3 == 0 else b)
    fs += [tuple(range(sides))[::-1], tuple(range((n - 1) * sides, n * sides))]
    raw(vs, fs, ms + [b, b], 80)
    if base:
        lathe([(r * 2.3, -.1), (r * 2.3, .08), (r * 1.6, .2), (r * 1.1, .26)], 'biscuit', 14, 40)


def pole(r0, r1, h, a, b, seg=16, sides=9, turns=2.0, z=-.2, bend=0):
    """螺旋条纹的糖棍，条纹跟着棱转，边是利落的"""
    vs = [(cos(tau * j / sides + turns * tau * i / seg) * (r0 + (r1 - r0) * i / seg) + bend * sin(2.4 * i / seg), sin(tau * j / sides + turns * tau * i / seg) * (r0 + (r1 - r0) * i / seg), z + (h - z) * i / seg) for i in range(seg + 1) for j in range(sides)]
    fs = [(i * sides + j, i * sides + (j + 1) % sides, (i + 1) * sides + (j + 1) % sides, (i + 1) * sides + j) for i in range(seg) for j in range(sides)]
    raw(vs, fs, [a if j % 3 == 0 else b for i in range(seg) for j in range(sides)], 80)


def puffs(balls, mat, seg=13, rings=8):
    """一团团叠着的棉花糖"""
    for i, (x, y, z, r) in enumerate(balls):
        with at(x, y, z, rz=i * 50, rx=i * 17):
            sphere(r, mat, seg, rings, (1, 1, .92))


def waffle(w, h, t, mat='biscuit', ribs='biscuit_dark', step=.22):
    """华夫饼板：立着，正面 -Y，底居中在原点，格子凸出来"""
    box((-w / 2, 0, 0), (w / 2, t, h), mat, .03)
    for y in (-.012, t + .012):
        for i in range(1, int(w / step)):
            x = -w / 2 + i * w / int(w / step)
            box((x - .018, y - .014, .04), (x + .018, y + .014, h - .04), ribs, 0)
        for i in range(1, int(h / step)):
            z = i * h / int(h / step)
            box((-w / 2 + .04, y - .014, z - .018), (w / 2 - .04, y + .014, z + .018), ribs, 0)


# ---------- 车 ----------
def kart(icing, inn, seat_c, trim, nose):
    """长 2.3、宽 1.3；轮子另外一件，挂在 w0…w3"""
    # 饼干底盘
    k = 40
    oval = lambda o, z: [((.6 + o) * abs(sin(tau * i / k)) ** .75 * (1 if sin(tau * i / k) >= 0 else -1), -(1.12 + o) * abs(cos(tau * i / k)) ** .75 * (1 if cos(tau * i / k) >= 0 else -1), z) for i in range(k)]
    loft([oval(-.07, .17), oval(0, .21), oval(.02, .27), oval(-.02, .33), oval(-.08, .35)], 'biscuit', True, 50)
    for i in range(14):
        a = tau * i / 14 + .2
        with at(.6 * sin(a), -1.11 * cos(a), .29 + .03 * (i % 2)), at(s=(1, 1, .7)):
            sphere(.05, 'paint_brown', 7, 5)
    # 糖霜车身
    rim = mix((0, 50), (35, 44), (75, 14), (105, 8), (150, 34), (180, 40))
    ht = mix((0, .46), (70, .42), (180, .66))
    def wob(a, ph):
        return 1 + .035 * sin(a * 7) * max(0, cos(ph * 1.6))
    tub(.53, .86, .8, .14, ht, .42, rim, icing, inn, .05, floor=.32, seg=36, rows=6, p=.8, plan=2.2, low=-50, rimmat='paint_white', rimr=.05, wob=wob)
    # 座椅：棉花糖坐垫，华夫饼靠背
    box((-.33, -.02, .3), (.33, .48, .43), seat_c, .06)
    with at(0, .5, .38, rx=-10):
        waffle(.66, .62, .07)
        tube([(-.33, .035, .1), (-.35, .035, .5), (-.2, .035, .72), (.2, .035, .72), (.35, .035, .5), (.33, .035, .1)], .055, 'paint_white', 7, smooth=80)
    seat('rider', 0, .2, .44)
    # 方向盘：一只椒盐卷饼色的圈
    with at(0, -.32, .74, rx=40):
        cyl(.022, -.3, 0, 'metal_steel', 7)
        torus(.14, .028, 'biscuit_dark', 16, 6)
        with at(s=(1, 1, .6)):
            sphere(.055, 'paint_red', 9, 6)
        for a in (0, 120, 240):
            with at(rz=a):
                rod((0, 0, 0), (0, -.14, 0), .015, 'biscuit_dark', 5)
    # 前后轴和挡泥的糖霜
    for y in (-.74, .74):
        rod((-.72, y, .36), (.72, y, .36), .045, 'metal_steel', 7)
    socket('w0', -.74, -.74, .36), socket('w1', .74, -.74, .36), socket('w2', -.76, .74, .36), socket('w3', .76, .74, .36)
    # 车尾两只蛋筒排气管
    for s in (-1, 1):
        with at(s * .27, .86, .5, rx=-82):
            lathe([(0, -.05), (.05, -.02), (.13, .42), (.15, .43), (.15, .5), (.11, .5), (.08, .36), (0, .3)], 'biscuit', 12, 40)
            with at(0, 0, .46):
                torus(.15, .022, 'biscuit_dark', 12, 5)
        socket(f'pipe{(s + 1) // 2}', s * .27, 1.36, .56)
    # 车灯、笑脸
    for s in (-1, 1):
        with at(s * .3, -.83, .5, rz=s * 20, rx=90):
            lathe([(0, -.05), (.1, -.03), (.115, .05), (.09, .07)], trim, 12)
            with at(0, 0, .05):
                sphere(.085, 'bulb_white', 10, 6)
    tube([(.12 * t, -.94 + .02 * t * t, .4 - .05 * (1 - t * t)) for t in [i / 4 - 1 for i in range(9)]], .014, 'thread_black', 5)
    nose()
    # 撒在车头的彩针
    pts = []
    for i in range(16):
        a, q = random.uniform(-1.1, 1.1), random.uniform(.35, .95)
        pts.append(((.44 * sin(a) * q * 1.05, -.5 - .3 * q * cos(a), .83 - .16 * q * q)))
    sprinkles([(p, (p[0], p[1] + .4, .5)) for p in pts], .07, .017)


@ride('kart_a', moving=True)
def kart_a():
    """草莓奶油"""
    def nose():
        with at(0, -.52, .8):
            cream(.24, .3, 'paint_white', 3, 20)
            with at(0, 0, .3):
                cherry(.085)
    kart('paint_pink', 'paint_cream', 'cord_red', 'metal_gold', nose)


@ride('kart_b', moving=True)
def kart_b():
    """薄荷巧克力"""
    def nose():
        for s in (-1, 1):
            with at(s * .15, -.56, .74, ry=s * 24, rx=-18):
                box((-.07, -.02, 0), (.07, .02, .42), 'paint_brown', .012)
        with at(0, -.58, .8):
            sphere(.15, 'paint_white', 14, 8)
    kart('paint_mint', 'paint_cream', 'cord_brown', 'paint_brown', nose)


@ride('kart_c', moving=True)
def kart_c():
    """柠檬棒棒糖"""
    def nose():
        with at(0, -.56, .72, rx=12):
            rod((0, 0, 0), (0, 0, .3), .02, 'paint_white', 6)
            with at(0, 0, .44, rx=90):
                lathe([(0, -.045), (.15, -.045), (.17, 0), (.15, .045), (0, .045)], 'paint_sky', 18, 50)
                for z in (-.05, .05):
                    tube([(.15 * t * cos(t * 13), .15 * t * sin(t * 13), z) for t in [i / 20 for i in range(21)]], .014, 'paint_white', 4)
    kart('paint_yellow', 'paint_cream', 'cord_aubergine', 'paint_sky', nose)


@ride('kart_wheel', moving=True, ground=False)
def kart_wheel():
    """甜甜圈轮子，轴沿 x，原点在圆心，外侧朝 +x"""
    with at(ry=90):
        torus(.225, .135, 'biscuit', 22, 9)
        for s in (-1, 1):
            def f(u, v):
                a, b = tau * u, (v * 1.25 - .12) * pi
                r = .225 + .147 * cos(b) * (1 + .05 * sin(a * 5))
                return Vector((r * sin(a), -r * cos(a), s * (.147 * sin(b) + .004)))
            surf(f, 22, 5, 'paint_pink' if s > 0 else 'paint_cream', wrap=True, smooth=80, flip=s < 0)
        pts = [((.225 + .05 * (-1) ** i) * sin(tau * i / 13), -(.225 + .05 * (-1) ** i) * cos(tau * i / 13), .142) for i in range(13)]
        sprinkles([(p, (0, 0, 1)) for p in pts], .075, .017)
        lathe([(0, -.13), (.09, -.12), (.1, 0), (.09, .12), (0, .15)], 'metal_steel', 10)


# ---------- 赛道边的大件 ----------
@ride('kart_gate', edge=4)
def kart_gate():
    """起点拱门：跨在赛道上（x 方向），净宽 9.6 米；两面都有字"""
    for s in (-1, 1):
        with at(s * 5.9, 0, 0):
            lathe([(1.35, -.3), (1.35, .3), (1.2, .5), (1.0, .55)], 'paint_white', 24)
            # 倒着的大蛋筒当柱子
            lathe([(.55, .5), (.62, .6), (1.08, 5.1)], 'biscuit', 24, 30)
            for d in (-1, 1):
                for i in range(9):
                    tube([((.565 + .5 * t) * sin(d * t * 2.6 + tau * i / 9), -(.565 + .5 * t) * cos(d * t * 2.6 + tau * i / 9), .6 + 4.45 * t) for t in [k / 9 for k in range(10)]], .035, 'biscuit_dark', 4)
            lathe([(1.0, 5.0), (1.2, 5.05), (1.2, 5.35), (1.05, 5.4)], 'biscuit', 24)
            drip(1.12, .14, 5.36, 'paint_pink' if s < 0 else 'paint_mint', 8, .85, 48, 3 + s)
            with at(0, 0, 5.85):
                sphere(1.12, 'plush_pink' if s < 0 else 'paint_mint', 24, 14, (1, 1, .95))
                sprinkles([(Vector((sin(b) * cos(a), sin(b) * sin(a), cos(b))) * 1.1, (sin(b) * cos(a), sin(b) * sin(a), cos(b))) for a, b in [(i * 2.4, .35 + .06 * i) for i in range(18)]], .26, .05)
                with at(0, 0, 1.02):
                    cream(.55, .8, 'paint_white', 3, 22)
                    with at(0, 0, .86):
                        cherry(.24)
            for i in range(10):
                with at(rz=36 * i), at(0, -1.36, .36):
                    dot(.1, ('bulb_pink', 'bulb_warm', 'bulb_mint')[i % 3])
    # 中间的横梁：一整块长饼干，上沿奶油花边，下沿棋盘格
    top = [(x, 6.5 - .75 * (x / 5.0) ** 2) for x in [5.0 - i * .5 for i in range(21)]]
    low = [(x, 4.75 - .55 * (x / 5.0) ** 2 * .6) for x in [-5.0 + i * .5 for i in range(21)]]
    prism(low + top, -.28, .28, 'biscuit', .07)
    for y in (-.3, .3):
        tube([(x, y, z + .02) for x, z in top], .13, 'paint_white', 7)
        for i in range(20):
            for j in range(2):
                a, b = low[i], low[i + 1]
                z0, z1 = a[1] + .06 + .22 * j, b[1] + .06 + .22 * j
                q = y * 1.06
                raw([(a[0], q, z0), (b[0], q, z1), (b[0], q, z1 + .22), (a[0], q, z0 + .22)], [(0, 1, 2, 3) if y < 0 else (3, 2, 1, 0)], 'paint_brown' if (i + j) % 2 else 'paint_white')
        with at(rz=0 if y < 0 else 180), at(0, 0, 5.33):
            text('糖霜赛道', 1.0, 'paint_red', .16, .025, y=-.34)
            for s in (-1, 1):
                with at(s * 3.5, -.36, .33, rx=90):
                    lathe([(0, 0), (.4, .0), (.42, .06), (.34, .12), (0, .12)], 'paint_yellow', 18)
                    with at(0, 0, .13), at(rx=-90):
                        star3(.26, 'paint_white', 5, .45, .25)
        dots([(x, y * 1.32, z - .24) for x, z in top], .085, ['bulb_warm', 'bulb_pink', 'bulb_mint'])
    # 三只棒棒糖信号灯，吊在横梁下
    for i in range(3):
        with at((i - 1) * .95, 0, 4.72):
            rod((0, 0, 0), (0, 0, -.35), .03, 'metal_steel', 5)
            with at(0, 0, -.62, rx=90):
                lathe([(0, -.13), (.24, -.13), (.3, -.05), (.3, .05), (.24, .13), (0, .13)], 'paint_brown', 18)
                for z in (-.13, .13):
                    with at(0, 0, z), at(s=(1, 1, .35)):
                        sphere(.2, ('bulb_red', 'bulb_yellow', 'bulb_mint')[i], 14, 7)
    light(0, -2.2, 4.6, '#ffd6c0', 12)
    light(0, 2.2, 4.6, '#ffd6c0', 12)


@ride('kart_stand', edge=4)
def kart_stand():
    """看台：四级饼干台阶，条纹棚。正面 -Y 朝赛道，宽 11 米"""
    W = 5.5
    for i in range(4):
        y = -1.8 + i * 1.05
        box((-W, y, 0), (W, y + 1.1 if i < 3 else 2.5, .42 * (i + 1)), 'biscuit', .05)
        box((-W + .12, y + .32, .42 * (i + 1)), (W - .12, y + .8, .42 * (i + 1) + .1), ('paint_pink', 'paint_mint', 'paint_yellow', 'paint_sky')[i], .04)
        drip_edge(W, y - .005, .42 * (i + 1), 'paint_white' if i % 2 else 'paint_pink', i)
    for s in (-1, 1):
        for y in (-1.9, 2.3):
            with at(s * (W + .15), y, 0):
                h = 4.6 if y < 0 else 5.4
                pole(.15, .15, h, 'paint_red', 'paint_white', 20, 9, 2.4, 0)
                with at(0, 0, h):
                    sphere(.24, 'paint_red' if y < 0 else 'paint_yellow', 12, 8)
    n = 11
    for i in range(n):
        x0, x1 = -W - .3 + (2 * W + .6) * i / n, -W - .3 + (2 * W + .6) * (i + 1) / n
        def cloth(o):
            return lambda u, v: Vector((x0 + (x1 - x0) * u, -2.6 + 5.2 * v, 4.42 + .98 * v - .1 * sin(pi * u) - .22 * sin(pi * v) + o))
        m = 'canvas_pink' if i % 2 else 'canvas_cream'
        surf(cloth(.015), 2, 5, m)
        surf(cloth(-.015), 2, 5, m, flip=True)
        prism([((x0 + x1) / 2 + (x1 - x0) / 2 * cos(a), 4.42 - .02 + .42 * sin(a)) for a in [pi + pi * k / 7 for k in range(8)]], -2.62, -2.58, m)
    dots([(-W + 2 * W * i / 15, -2.68, 4.4) for i in range(16)], .075, ['bulb_warm', 'bulb_pink', 'bulb_mint'])
    for i in range(3):
        for s in (-1, 1):
            seat(f'fan{i}{(s + 1) // 2}', s * (1.3 + 1.35 * i) + .2 * i, -1.8 + 1.05 * (i % 3) + .52, .42 * (i % 3 + 1) + .12)
    light(0, 0, 4.1, '#ffd6c0', 10)


def drip_edge(W, y, z, mat, seed):
    """台阶前沿淌下来的一排糖霜"""
    rnd = random.Random(seed + 7)
    x, pts = -W, []
    while x < W - .1:
        w = min(W - x, rnd.uniform(.28, .5))
        d = rnd.uniform(.1, .27)
        pts += [(x + w * k / 5, z - .05 - d * sin(pi * k / 5) ** 1.3) for k in range(5)]
        x += w
    prism(pts + [(W, z - .05), (W, z + .02), (-W, z + .02)], y - .045, y, mat)


@ride('sugar_castle', edge=4)
def sugar_castle():
    """赛道中间的奶油大蛋糕：三层，顶上一只倒扣的蛋筒。高 17 米，从园子里老远看得见"""
    tiers = [(5.6, 0, 3.4, 'paint_pink', 'paint_white', 15, 1.3), (4.0, 3.4, 3.0, 'paint_cream', 'paint_brown', 12, 1.15), (2.6, 6.4, 2.6, 'paint_mint', 'paint_white', 9, .95)]
    for i, (R, z, h, m, ic, n, low) in enumerate(tiers):
        lathe([(R * .98, z - (.6 if i == 0 else 0)), (R, z + .1), (R, z + h - .1), (R * .97, z + h)], m, 48, 40)
        for k in range(2):                                  # 夹心
            lathe([(R + .005, z + h * (.34 + .3 * k) - .1), (R + .06, z + h * (.34 + .3 * k)), (R + .005, z + h * (.34 + .3 * k) + .1)], 'paint_white' if i != 1 else 'paint_pink', 48, 60)
        drip(R, .16, z + h, ic, n, low, 96, 11 + i)
        for _ in around(n):                                 # 一圈奶油花托着草莓
            with at(0, -R + .42, z + h + .14):
                cream(.42, .5, 'paint_white', 2, 14)
                if _ % 2 == 0:
                    with at(0, 0, .48):
                        lathe([(0, .42), (.09, .3), (.19, .1), (.17, -.02), (0, -.06)][::-1], 'paint_red', 9, 70)
        for _ in around(n, 0, 180 / n):                     # 底边一圈糖豆灯
            with at(0, -R - .16, z + .22):
                sphere(.24, ('bulb_pink', 'bulb_warm', 'bulb_mint', 'bulb_lilac')[_ % 4], 9, 6)
    # 门和窗：姜饼色
    for i, a in enumerate((0, 90, 180, 270)):
        with at(rz=a), at(0, -5.62, 0):
            prism([(1.0, 0)] + arc(0, 1.5, 1.0, 0, 180, 10) + [(-1.0, 0)], -.12, .2, 'biscuit_dark', .03)
            arch_trim(2.0, 2.5, .22, -.2, .1, 'paint_white', 10)
            with at(.55, -.2, 1.1):
                dot(.1, 'metal_gold')
    for a in range(45, 360, 90):
        with at(rz=a):
            for R, z in ((5.62, 1.5), (4.02, 4.6)):
                with at(0, -R, z, rx=90):
                    lathe([(0, .02), (.42, .02)][::-1], 'glass_window', 16)
                    torus(.46, .1, 'paint_white', 16, 6)
                    for q in (0, 90):
                        with at(rz=q):
                            rod((-.42, 0, .05), (.42, 0, .05), .04, 'paint_white', 5)
    # 顶：冰淇淋球 + 倒扣的蛋筒帽
    with at(0, 0, 9.0):
        sphere(2.25, 'plush_pink', 32, 18, (1, 1, .86))
        drip(1.75, .22, 1.35, 'paint_brown', 9, 1.25, 60, 5)
        with at(1.0, -.5, 1.5, ry=14, rx=6):
            lathe([(1.45, 0), (1.5, .1), (1.42, .25), (.12, 4.4), (0, 4.45)], 'biscuit', 24, 40)
            for d in (-1, 1):
                for i in range(9):
                    tube([((1.44 * (1 - t) + .12 * t) * sin(d * t * 2.8 + tau * i / 9), -(1.44 * (1 - t) + .12 * t) * cos(d * t * 2.8 + tau * i / 9), .25 + 4.1 * t) for t in [k / 8 for k in range(9)]], .045, 'biscuit_dark', 4)
        for s in (-1, 1):                                   # 笑脸
            with at(s * .62 - .15, -2.02, .3):
                sphere(.2, 'eye_black', 12, 8)
                with at(.06, -.17, .07):
                    sphere(.06, 'paint_white', 6, 4)
            with at(s * 1.05 - .15, -1.86, -.05), at(s=(1, .4, .7)):
                sphere(.2, 'paint_red', 10, 6)
        tube([(-.15 + .32 * t, -2.2 + .06 * t * t, .06 - .2 * (1 - t * t)) for t in [i / 5 - 1 for i in range(11)]], .05, 'thread_black', 6)
    for s, a in ((-1, 25), (1, -20)):                       # 插着的两根威化卷
        with at(s * 1.9, .7, 8.7, ry=s * 16):
            cyl(.26, 0, 3.0, 'biscuit', 12)
            surf(lambda u, v: Vector((.275 * cos(tau * (u * .4 + v * 3)), .275 * sin(tau * (u * .4 + v * 3)), .1 + 2.8 * v)), 3, 24, 'biscuit_dark', smooth=80)
    light(0, -7.4, 3.2, '#ffc4d0', 13)
    light(0, 7.4, 3.2, '#ffc4d0', 13)


@ride('candy_cane')
def candy_cane():
    cane(2.9, .15, .55)


@ride('floss_tree', edge=0)
def floss_tree():
    """棉花糖树：条纹糖棍，上面几团棉花糖"""
    pole(.2, .13, 3.0, 'paint_pink', 'paint_white', 16, 9, 2.2, -.2, .12)
    puffs([(.1, 0, 3.75, 1.15), (-.85, .25, 3.25, .8), (.95, -.25, 3.3, .82), (.05, -.85, 3.15, .74), (.2, .85, 3.3, .76), (-.45, -.35, 4.35, .72), (.6, .3, 4.45, .74), (.12, -.05, 5.0, .62), (.3, 0, 5.5, .34)], 'plush_pink')


@ride('floss_tree_b', edge=0)
def floss_tree_b():
    pole(.17, .11, 2.7, 'paint_sky', 'paint_white', 14, 9, 2.0, -.2, -.1)
    puffs([(-.1, 0, 3.3, .98), (-.75, .15, 2.95, .66), (.62, -.2, 3.0, .7), (-.15, -.7, 2.95, .6), (0, .7, 3.05, .64), (.25, .1, 4.0, .66), (-.35, -.15, 4.15, .6), (-.05, 0, 4.7, .42)], 'plush_sky')


@ride('gumdrop')
def gumdrop():
    """一堆软糖"""
    for i, (x, y, r, m) in enumerate(((0, 0, .62, 'paint_red'), (.85, .25, .45, 'paint_yellow'), (-.7, .35, .5, 'paint_mint'), (.25, -.72, .36, 'paint_orange'), (-.62, -.5, .3, 'paint_sky'))):
        with at(x, y, -.05):
            lathe([(r * .92, 0), (r, r * .12), (r * .93, r * .55), (r * .66, r * 1.05), (r * .3, r * 1.24), (0, r * 1.28)], m, 14, 80)


@ride('wafer_wall')
def wafer_wall():
    """弯道外侧的威化墙，3.2 米一段"""
    for i in range(3):
        with at((i - 1) * 1.06, 0, 0):
            box((-.51, -.2, -.1), (.51, .2, .28), 'biscuit', .03)
            box((-.5, -.19, .28), (.5, .19, .4), ('paint_pink', 'paint_brown', 'paint_mint')[i], .02)
            box((-.51, -.2, .4), (.51, .2, .68), 'biscuit', .03)
            box((-.5, -.19, .68), (.5, .19, .8), ('paint_pink', 'paint_brown', 'paint_mint')[i], .02)
            box((-.51, -.2, .8), (.51, .2, .98), 'biscuit', .04)


def arrows(q):
    """弯道箭头牌：正面 -Y，箭头指 +x（q = -1 指 -x）"""
    for s in (-1, 1):
        with at(s * 1.1, 0, 0):
            pole(.07, .07, 2.2, 'paint_red', 'paint_white', 12, 6, 2)
        with at(s * 1.1, 0, 2.25):
            sphere(.13, 'bulb_warm', 9, 6)
    with at(0, 0, 1.0):
        box((-1.45, -.1, 0), (1.45, .06, .98), 'paint_brown', .05)
        box((-1.52, -.06, -.06), (1.52, .03, 1.04), 'paint_white', .05)
        for i in range(3):
            x = -.95 + i * .82
            for y0, y1 in ((-.135, -.1),):
                pts = [(x, .14), (x + .22, .14), (x + .58, .49), (x + .22, .84), (x, .84), (x + .34, .49)]
                prism(pts if q > 0 else [(-a, b) for a, b in pts][::-1], y0, y1, ('paint_yellow', 'paint_orange', 'paint_pink')[i])



@ride('kart_sign')
def kart_sign():
    arrows(1)


@ride('kart_sign_l')
def kart_sign_l():
    arrows(-1)


main()
