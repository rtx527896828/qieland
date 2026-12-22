"""碰碰车：场馆和四种车"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rides_kit import *

X, Y, FL = 13, 9, .25                         # 场地半长、半宽、地面高


@ride('bumper_hall', edge=4)
def bumper_hall():
    box((-14.2, -10.2, 0), (14.2, 10.2, .2), 'trim_cream', .05)
    box((-X - .4, -Y - .4, .2), (X + .4, Y + .4, FL - .012), 'trim_grey', 0)
    for i in range(13):                          # 场地：两色大方格
        for j in range(9):
            x, y = -X + 2 * i, -Y + 2 * j
            raw([(x, y, FL), (x + 2, y, FL), (x + 2, y + 2, FL), (x, y + 2, FL)], [(0, 1, 2, 3)], 'paint_cream' if (i + j) % 2 else 'paint_lilac')
    # 矮墙：下面彩色挡板，上面两道黑胶圈，压一条金边；正面留 3 米的口
    T = .42
    segs = [((-X, -Y), (-1.5, -Y)), ((1.5, -Y), (X, -Y)), ((X, -Y), (X, Y)), ((X, Y), (-X, Y)), ((-X, Y), (-X, -Y))]
    for (ax, ay), (bx, by) in segs:
        a, b = Vector((ax, ay, 0)), Vector((bx, by, 0))
        d = (b - a).normalized()
        o = Vector((d.y, -d.x, 0))               # 朝外
        L = (b - a).length
        ang = math.degrees(math.atan2(d.y, d.x))
        full = abs(ax) == X and abs(ay) == Y, abs(bx) == X and abs(by) == Y
        with at(a.x, a.y, FL, rz=ang):
            x0, x1 = (-T if full[0] else 0), (L + T if full[1] else L)
            box((x0, -T, -.06), (x1, -.13, .5), 'paint_teal', .03)
            box((x0 - .02, -T - .03, .5), (x1 + .02, -.1, .57), 'paint_cream', .02)
            for z in (.16, .38):
                rod((0 if full[0] else 0, -.115, z), (L, -.115, z), .115, 'rubber_black', 10)
            rod((x0, -T * .55, .6), (x1, -T * .55, .6), .04, 'metal_gold', 6)
            n = max(1, round((x1 - x0) / 1.05))
            for i in range(n):                   # 外侧一排圆形的水果徽章
                with at(x0 + (x1 - x0) * (i + .5) / n, -T - .005, .22), at(s=(1, .4, 1)):
                    sphere(.15, ('paint_red', 'paint_yellow', 'paint_pink', 'paint_aubergine')[i % 4], 12, 6)
    # 正面的门槛斜坡和两个门柱
    raw([(-1.5, -10.75, 0), (1.5, -10.75, 0), (1.5, -9.4, FL - .005), (-1.5, -9.4, FL - .005), (-1.5, -9.4, 0), (1.5, -9.4, 0)], [(0, 1, 2, 3), (0, 3, 4), (1, 5, 2)], 'wood_raw')
    raw([(-1.5, -9.42, FL + .002), (1.5, -9.42, FL + .002), (1.5, -9, FL + .002), (-1.5, -9, FL + .002)], [(0, 1, 2, 3)], 'paint_yellow')
    for s in (-1, 1):
        with at(s * 1.76, -9.3, FL):
            cyl(.2, 0, .95, 'paint_aubergine', 16, ch=.03)
            with at(0, 0, .95):
                torus(.2, .03, 'metal_gold', 16, 6)
                sphere(.21, 'bulb_yellow', 14, 8)
    # 花柱：糖果一样的螺旋，柱头是张开的叶子
    cols = [(sx * x, sy * 9.75) for sx in (-1, 1) for x in (4.7, 13.75) for sy in (-1, 1)]
    for k, (x, y) in enumerate(cols):
        with at(x, y, .2):
            lathe([(.42, 0), (.44, .05), (.44, .25), (.32, .34), (.28, .5), (.32, .56), (.32, .64), (.22, .7)], 'trim_cream', 18)
            surf(lambda u, v: ((.17 + .035 * cos(3 * tau * u - v * 16)) * cos(tau * u), (.17 + .035 * cos(3 * tau * u - v * 16)) * sin(tau * u), .68 + 3.6 * v), 18, 40, lambda i, j: 'paint_white', wrap=True, smooth=80)
            for q in range(3):
                tube([(.215 * cos((v * 16 + q * tau + pi) / 3), .215 * sin((v * 16 + q * tau + pi) / 3), .7 + 3.56 * v) for v in [i / 40 for i in range(41)]], .045, ('paint_red', 'paint_pink')[k % 2], 6)
            lathe([(.2, 4.2), (.28, 4.26), (.28, 4.34), (.2, 4.4), (.24, 4.7), (.4, 4.98), (.44, 5.05)], 'metal_gold', 18, 60)
            for _ in around(8, .2):
                petal([(0, 4.4), (-.08, 4.62), (-.2, 4.82), (-.34, 4.86), (-.42, 4.76)], lambda t: .1 * sin(min(1, t * 1.6 + .25) * pi / 2) * (1 - t) ** .5 + .005, 'paint_green', .04)
    # 檐梁一圈和波浪檐口
    BX, BY, Z = 14.1, 10.1, 5.27
    for s in (-1, 1):
        box((-BX, s * BY - .22, Z), (BX, s * BY + .22, Z + .4), 'timber_white', .03)
        box((s * BX - .22, -BY, Z), (s * BX + .22, BY, Z + .4), 'timber_white', .03)
    def fascia(L, n):
        w = L / n
        for i in range(n):
            x0 = -L / 2 + i * w
            low = [(x0 + w / 2 - w / 2 * cos(pi * j / 8), -.12 - .42 * sin(pi * j / 8)) for j in range(9)]
            prism(low + [(x0 + w, .62 + .0), (x0 + w / 2, .74), (x0, .62)], -.07, .0, ('canvas_red', 'canvas_cream', 'canvas_yellow', 'canvas_cream', 'canvas_mint', 'canvas_cream')[i % 6])
            tube([(x, -.075, z) for x, z in low], .03, 'metal_gold', 5)
            with at(x0 + w / 2, -.1, -.34):
                dot(.075, 'bulb_warm')
        rod((-L / 2, -.05, .66), (L / 2, -.05, .66), .06, 'metal_gold', 6)
        dots([(-L / 2 + (i + .5) * w / 2, -.12, .5) for i in range(n * 2)], .06, ['bulb_pink', 'bulb_warm'])
    for rz, d, L, n in ((0, BY, 2 * BX + .7, 24), (180, BY, 2 * BX + .7, 24), (90, BX, 2 * BY + .7, 18), (-90, BX, 2 * BY + .7, 18)):
        with at(rz=rz), at(0, -d - .28, Z):
            fascia(L, n)
    # 棚顶：九道拱梁，纵向檩条，隔一档铺一块彩布
    H = lambda y: Z + .42 + 3.3 * max(0, cos(y / (BY + .2) * pi / 2)) ** .75
    ys = [-BY + 2 * BY * i / 12 for i in range(13)]
    xs = [-BX + 2 * BX * i / 8 for i in range(9)]
    for x in xs:
        tube([(x, y, H(y)) for y in ys], .13, 'timber_honey', 6)
        rod((x, -BY + .5, Z + .3), (x, BY - .5, Z + .3), .07, 'metal_gold', 6)
        for y in (-6, -3, 0, 3, 6):
            rod((x, y, Z + .3), (x, y, H(y)), .05, 'timber_honey', 5)
        dots([(x, y * .92, H(y * .92) - .2) for y in [-BY + 2 * BY * i / 14 for i in range(1, 14)]], .075, ['bulb_warm', 'bulb_pink', 'bulb_mint'])
    for y in ys[::2]:
        rod((-BX, y, H(y)), (BX, y, H(y)), .08, 'timber_honey', 6)
    pal = ('canvas_red', 'canvas_cream', 'canvas_yellow', 'canvas_cream', 'canvas_mint', 'canvas_cream', 'canvas_pink', 'canvas_cream')
    for i in range(8):
        for j in range(6):
            if (i + j) % 2 and j not in (0, 5):
                continue
            def cloth(o):
                def f(u, v):
                    y = ys[2 * j] + (ys[2 * j + 2] - ys[2 * j]) * v
                    return (xs[i] + .1 + (xs[i + 1] - xs[i] - .2) * u, y, H(y) + .1 - .28 * sin(pi * u) * sin(pi * v) + o)
                return f
            surf(cloth(.015), 5, 4, pal[i])
            surf(cloth(-.015), 5, 4, pal[i], flip=True)
    # 正面的招牌：两边各一只大水果，中间字
    with at(0, -BY - .42, Z + .5):
        pts = [(-4.6, 0), (4.6, 0), (4.9, .5), (4.5, 1.15), (3.4, 1.35), (2.4, 1.95), (0, 2.35), (-2.4, 1.95), (-3.4, 1.35), (-4.5, 1.15), (-4.9, .5)]
        prism(pts, -.1, .18, 'paint_aubergine', .05)
        tube([(x, -.1, z) for x, z in pts], .06, 'metal_gold', 7, closed=True)
        dots(resample([(x * .955, -.13, .07 + z * .93) for x, z in pts + pts[:1]], .42)[:-1], .07, ['bulb_warm', 'bulb_pink'])
        with at(0, 0, .42):
            text('碰碰果园', 1.3, 'paint_cream', .12, .02, y=-.17)
        for s in (-1, 1):
            rod((s * 3, .1, .5), (s * 3, 1.6, .9), .06, 'metal_gold', 6)
    for i, (x, y) in enumerate([(-13.9, -9.9), (13.9, -9.9), (13.9, 9.9), (-13.9, 9.9)]):      # 四角顶上的大水果
        with at(x, y, Z + .4):
            lathe([(.4, 0), (.42, .06), (.42, .2), (.2, .3)], 'metal_gold', 16)
            with at(0, 0, .25):
                if i % 2:
                    lathe([(0, 0), (.42, .06), (.62, .3), (.64, .52), (.5, .82), (.2, .96), (0, .95)], 'paint_red', 22, 70, wob=lambda a, r, z: r * (1 - .05 * (1 - abs(sin(a * 2.5)))))
                    with at(0, 0, .93):
                        calyx(.5, .2, 'paint_green', 5, stem=.25)
                else:
                    mini_eggplant(1.9, seg=20)
    for x in (-8.6, 0, 8.6):
        for y in (-4.4, 4.4):
            if (x, y) != (0, -4.4):
                light(x, y, 5.1, '#ffe2b0', 12)
    light(0, -12.6, 6.6, '#ffe2b0', 8)            # 照招牌


def car(body_c, inn, seat_c, trim, hood=.5, wob=None, hb=.2, face_y=0, extra=None, thread='plush_black', cheeks='paint_pink'):
    """碰碰车：长 2、宽 1.4 的胶圈，里面一只圆壳子，坐一个人"""
    rx, ry = .59, .89
    # 胶圈：椭圆一圈，两道棱
    def oval(o, z, n=36):
        return [((rx + o) * sin(tau * i / n), -(ry + o) * cos(tau * i / n), z) for i in range(n)]
    tube(oval(.0, .25), .108, 'rubber_black', 10, closed=True)
    tube(oval(.05, .36), .045, trim, 6, closed=True)
    loft([oval(-.12, .06), oval(-.05, .06), oval(-.03, .1), oval(-.03, .2), oval(-.1, .22)], 'metal_iron', True, 30)
    rim = mix((0, 48), (30, 44), (72, 16), (105, 10), (150, 40), (180, 44))
    ht = mix((0, hood), (70, hood * .95), (180, .72))
    pt = tub(rx - .005, ry - .005, ry - .02, hb, ht, .4, rim, body_c, inn, .05, floor=.3, seg=40, rows=7, p=.8, plan=2.1, low=-60, rimmat=trim, rimr=.038, wob=wob)
    # 座椅
    box((-.36, -.02, .29), (.36, .52, .435), seat_c, .05)
    with at(0, .59, .4, rx=-9):
        loft([[(-w, -.055, z), (w, -.055, z), (w, .055, z), (-w, .055, z)] for w, z in ((.36, 0), (.38, .28), (.3, .46), (.14, .53))], seat_c, True, 50)
    seat('rider', 0, .215, .44)
    # 方向盘
    with at(0, -.3, .72, rx=38):
        cyl(.022, -.3, 0, 'metal_steel', 8)
        torus(.13, .022, 'rubber_black', 18, 7)
        sphere(.04, trim, 8, 6)
        for a in range(3):
            with at(rz=a * 120):
                rod((0, 0, 0), (0, -.13, 0), .012, trim, 5)
    # 车尾的天线杆
    rod((0, .8, .3), (0, .8, 2.52), .018, 'metal_steel', 6)
    with at(0, .8, .55):
        lathe([(.06, -.08), (.06, .1), (.03, .18)], trim, 10)
    with at(0, .8, 2.5):
        lathe([(0, 0), (.05, .02), (.05, .05), (.02, .1), (0, .1)], 'metal_brass', 10)
    raw([(0, .82, 2.42), (0, 1.12, 2.3), (0, .82, 2.18), (.012, .82, 2.42), (.012, 1.12, 2.3), (.012, .82, 2.18)], [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], seat_c)
    # 笑脸和车灯
    def on(a, ph, d=0):
        return pt(radians(a), radians(ph), d)
    for s in (-1, 1):
        q = on(s * 17, 25)
        with at(*q):
            sphere(.052, 'eye_black', 12, 8)
        q = on(s * 27, 10)
        with at(*q, rz=s * 27), at(s=(1, .5, .8)):
            sphere(.055, cheeks, 10, 6)
        q = on(s * 40, 4, .02)
        with at(q.x, q.y, .42, rz=s * 34, rx=90):
            lathe([(0, -.03), (.075, -.03), (.09, .05), (.075, .07)], trim, 12)
            with at(0, 0, .06):
                sphere(.066, 'bulb_white', 10, 6)
    tube([on(t * 8, 15 - 6 * (1 - t * t), -.008) for t in [i / 5 - 1 for i in range(11)]], .013, thread, 5)
    if extra:
        extra(on)


@ride('bumper_eggplant', moving=True)
def bumper_eggplant():
    def ex(on):
        with at(0, -.62, .845, rx=16):
            calyx(.3, .12, 'paint_green', 5, stem=.2, stem_r=.04, th=.03)
    car('paint_aubergine', 'paint_cream', 'cord_cream', 'metal_gold', .46, extra=ex, thread='paint_pink')


@ride('bumper_tomato', moving=True)
def bumper_tomato():
    def ex(on):
        with at(0, -.6, .9, rx=14):
            calyx(.33, .1, 'paint_green', 6, stem=.13, stem_r=.035, th=.03)
    car('paint_red', 'paint_cream', 'cord_green', 'metal_gold', .53, wob=lambda a, ph: 1 - .04 * (1 - abs(sin(a * 4 + pi / 2 * 0))) ** 1.5 * cos(ph), extra=ex)


@ride('bumper_corn', moving=True)
def bumper_corn():
    def ex(on):
        for j, ph in enumerate((36, 24, 12, 0)):       # 玉米粒：车身后半圈一排排
            for i in range(9):
                for s in (-1, 1):
                    a = 60 + i * 13.3
                    if ph > 8 and 48 < a < 130 or (ph > 30 and a < 140):
                        continue
                    q = on(s * a, ph)
                    with at(*q, rz=s * a), at(s=(1, .55, .9)):
                        dot(.06, 'paint_yellow')
        for s in (-1, 1):                              # 两片苞叶从前面包过来
            with at(s * .5, -.5, .3, rz=s * 72, rx=-14):
                petal([(-.02, 0), (-.12, .16), (-.14, .34), (-.1, .5), (.0, .64), (.02, .7)], lambda t: .3 * sin(min(1, t * 1.7 + .3) * pi / 2) * (1 - t) ** .6 + .005, 'paint_green', .035)
        with at(0, -.6, .86):                          # 玉米须
            for i in range(7):
                tube([(sin(i * 2.4) * .16 * t, -.05 * t + cos(i * 2.4) * .1 * t, .24 * t - .16 * t * t) for t in (0, .35, .7, 1)], .018, 'paint_orange', 5)
    car('paint_yellow', 'paint_cream', 'cord_green', 'paint_green', .5, extra=ex, cheeks='paint_orange')


@ride('bumper_pea', moving=True)
def bumper_pea():
    def ex(on):
        for i, (y, r) in enumerate(((-.7, .115), (-.53, .15))):      # 豆荚开口里露出来的豆子
            with at(0, y, .845 - .03 * i):
                sphere(r, 'plush_pea', 14, 8)
        for s in (-1, 1):
            tube(catmull([(s * .02, -.8, .74), (s * .13, -.72, .82), (s * .19, -.55, .885), (s * .2, -.4, .86)], 5), .035, 'paint_yellow', 7)
        tube([(.02 + .1 * sin(t * 9) * (1 - t * .4), .84 + .12 * t, .72 + .3 * t + .07 * cos(t * 9)) for t in [i / 16 for i in range(17)]], lambda t: .025 - .014 * t, 'paint_green', 6)
    car('paint_green', 'paint_cream', 'cord_cream', 'paint_yellow', .5, extra=ex)


main()
