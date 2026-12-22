"""海盗船：支架（带登船台）和船"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rides_kit import *

AX = 11


@ride('ship_frame')
def ship_frame():
    # 底座：木码头一样的平台，前后两块，中间一道水沟（船底最低 2.5）
    box((-8.2, -5.2, 0), (8.2, 5.2, .35), 'stone_grey', .06)
    for s in (-1, 1):
        y0, y1 = sorted((s * 2.05, s * 5.0))
        box((-8, y0, .35), (8, y1, .62), 'wood_raw', .03)
        for x in [-8 + 16 * i / 10 for i in range(11)]:      # 边上的木桩，缠着绳
            with at(x, s * 5.08, 0):
                lathe([(.17, 0), (.17, .85), (.12, .92), (0, .93)], 'timber_dark', 10, 40)
                with at(0, 0, .68):
                    torus(.18, .035, 'cord_cream', 12, 5)
    box((-7.9, -2.05, .35), (7.9, 2.05, .42), 'water_still', 0)
    for s in (-1, 1):                                          # 两排木板浪花
        for k in range(16):
            x = -7.6 + k * 1.01
            c = .42 + .2 * (k % 2)
            pts = [(x - .5, .4)] + [(x + .5, .4)] + [(x + .5 * cos(a), .4 + (c + .25) * sin(a) ** .8) for a in [pi * i / 8 for i in range(1, 8)]]
            y0, y1 = sorted((s * 2.0, s * 1.9))
            prism(pts, y0, y1, ('paint_teal', 'paint_sky')[k % 2], .02)
    # A 字支架：粗木腿，金箍，顶上抱着轴
    for s in (-1, 1):
        for sx in (-1, 1):
            a, b = Vector((sx * 6.6, s * 3.7, .5)), Vector((sx * .25, s * 2.75, AX + .1))
            tube([a.lerp(b, t) for t in (0, .5, 1)], lambda t: .36 - .1 * t, 'timber_dark', 10)
            with at(a.x, a.y, .35):
                lathe([(.7, 0), (.74, .06), (.74, .4), (.55, .5), (.48, .85), (0, .85)], 'stone_grey', 8, 25)
            d = (b - a).normalized()
            for t in (.12, .4, .68, .94):
                M = Matrix.Translation(a.lerp(b, t)) @ Vector((0, 0, 1)).rotation_difference(d).to_matrix().to_4x4()
                with mat4(M):
                    lathe([(.36 - .1 * t + .01, -.1), (.36 - .1 * t + .05, -.07), (.36 - .1 * t + .05, .07), (.36 - .1 * t + .01, .1)], 'metal_brass', 12, 40)
            dots([a.lerp(b, t) + Vector((0, s * (.42 - .1 * t), 0)) for t in [i / 15 for i in range(2, 15)]], .085, ['bulb_warm', 'bulb_red'])
        z = 4.9
        f = (z - .5) / (AX - .4)
        x, y = 6.6 + (.25 - 6.6) * f, s * (3.7 + (2.75 - 3.7) * f)
        rod((-x, y, z), (x, y, z), .2, 'timber_dark', 10)
        for sx in (-1, 1):
            rod((sx * x * .5, y, z), (sx * 1.9, s * 3.0, 8.3), .13, 'timber_dark', 8)
        with at(0, y + s * .28, z, rz=0 if s < 0 else 180):      # 舵轮
            with at(rx=90):
                torus(.8, .08, 'timber_raw', 28, 8)
                cyl(.2, -.1, .14, 'metal_gold', 14)
            for k in range(8):
                with at(ry=k * 45):
                    lathe([(.045, .15), (.045, .85), (.075, .95), (.075, 1.08), (.03, 1.18), (0, 1.19)], 'timber_raw', 8, 60)
        with at(0, s * 2.95, AX, rx=90):
            cyl(.75, -.32, .32, 'paint_aubergine', 28, ch=.05)
            torus(.75, .07, 'metal_gold', 28, 7)
        with at(0, s * 3.32, AX, rz=0 if s < 0 else 180):
            star3(.72, 'metal_gold', 8, .45, .25)
    rod((0, -3.1, AX), (0, 3.1, AX), .24, 'metal_brass', 14)
    # 登船台和楼梯（正面）
    box((-2.6, -4.9, 2.35), (2.6, -2.0, 2.55), 'wood_raw', .03)
    for x in (-2.4, 2.4):
        for y in (-4.7, -2.25):
            with at(x, y, 0):
                cyl(.14, .6, 2.4, 'timber_dark', 8)
                if y < -3:
                    cyl(.09, 2.5, 3.5, 'timber_dark', 8)
                    with at(0, 0, 3.5):
                        dot(.12, 'bulb_warm')
    for i in range(9):
        box((-1.3, -7.5 + i * .3, .28 * i), (1.3, -7.2 + i * .3, .28 * (i + 1)), 'timber_honey', .015)
        if i < 8:
            box((-1.2, -7.2 + i * .3, 0), (1.2, -6.92 + i * .3, .28 * (i + 1) - .02), 'timber_dark', 0)
    for s in (-1, 1):
        rod((s * 1.36, -7.35, 1.1), (s * 1.36, -4.75, 3.42), .05, 'cord_cream', 8)
        for i in range(0, 9, 2):
            rod((s * 1.36, -7.35 + i * .3, .28 * i), (s * 1.36, -7.35 + i * .3, 1.12 + .268 * i), .045, 'timber_dark', 6)
        rod((s * 1.36, -4.75, 3.35), (s * 2.4, -4.7, 3.35), .05, 'cord_cream', 6)
        rod((s * 2.4, -4.7, 3.35), (s * 2.4, -2.25, 3.35), .05, 'cord_cream', 6)
        rod((s * 2.4, -2.25, 2.5), (s * 2.4, -2.25, 3.4), .07, 'timber_dark', 6)
    # 台边的招牌、木桶、箱子
    with at(-4.9, -5.25, .6):
        for x in (-1.45, 1.45):
            rod((x, 0, 0), (x, 0, 2.7), .1, 'timber_dark', 8)
        prism([(-1.7, 1.35), (1.62, 1.3), (1.75, 1.9), (1.6, 2.5), (-1.62, 2.55), (-1.75, 1.95)], -.2, -.08, 'timber_honey', .03)
        with at(0, 0, 1.55):
            text('海盗船', .82, 'paint_red', .08, .012, y=-.23)
    for x, y, h in ((5.0, -4.3, 1.0), (5.8, -4.5, .95), (5.5, -3.7, 1.0), (-6.6, 4.2, 1.0)):
        with at(x, y, .62):
            lathe([(.3, 0), (.38, h * .3), (.4, h * .5), (.38, h * .7), (.3, h), (.27, h), (.27, h - .05), (0, h - .05)], 'timber_raw', 14, 60)
            for t in (.18, .82):
                with at(0, 0, h * t):
                    torus(.35, .025, 'metal_iron', 16, 5)
    light(-4.6, -6, 3, '#ffd59a', 9)
    light(2.4, -5.2, 3.6, '#ffd59a', 9)
    light(5, -4.4, 3, '#ffb27a', 8)
    light(0, 4.6, 3, '#ffd59a', 9)


XE = 6.1                                          # 船壳半长（船头像和船尾伸出去到 6.5）


def hw(x):                                        # 半宽、龙骨、船舷的高度
    return 1.5 * max(0, 1 - abs(x / XE) ** 2.7) ** .55


def zk(x):
    return -8.5 + 2.75 * abs(x / XE) ** 3.1


def zg(x):
    return -7.05 + 2.1 * abs(x / XE) ** 2.1


@ride('ship_hull', moving=True, ground=False)
def ship_hull():
    def sec(x, v, o=0):                           # v 从左舷（-1）到右舷（1）
        a = abs(v)
        s = 1 if v > 0 else -1
        w = max(.05, hw(x)) - o
        return Vector((x, s * w * sin(a * pi / 2) ** .62 * (1 + .06 * a), zg(x) + (zk(x) + o - zg(x)) * (1 - a ** 2.6) if a < 1 else zg(x)))
    NX = 30
    X = lambda u: XE * sin((2 * u - 1) * pi / 2) * .999
    cols = ('paint_cream', 'timber_aubergine', 'timber_dark', 'timber_raw', 'timber_dark', 'timber_dark')
    m = lambda i, j: ('wood_aubergine', 'paint_cream', 'wood_dark', 'wood_dark', 'wood_dark', 'wood_dark', 'wood_dark', 'wood_dark', 'wood_dark', 'wood_dark', 'paint_cream', 'wood_aubergine')[j]
    vs = [-1, -.86, -.78, -.6, -.42, -.2, 0, .2, .42, .6, .78, .86, 1]
    surf(lambda u, v: sec(X(u), vs[round(v * 12)]), NX, 12, m, smooth=55, flip=True)
    # 里面
    def fl(x):
        return max(-7.75, zk(x) + .35)
    def ins(u, v):
        x = X(u) * .985
        w = max(.02, hw(x) - .09)
        k = [(-1, 1), (-.97, .5), (-.88, 0), (.88, 0), (.97, .5), (1, 1)][round(v * 5)]
        return Vector((x, w * k[0], fl(x) + (zg(x) - fl(x)) * k[1]))
    surf(ins, NX, 5, lambda i, j: 'wood_raw' if j == 2 else 'timber_honey', smooth=40)
    # 船舷的扶手、腰线、一圈铆钉灯
    for s in (-1, 1):
        rail = [Vector((X(i / 40), s * (max(.03, hw(X(i / 40))) * 1.03 - .03), zg(X(i / 40)) + .03)) for i in range(41)]
        tube(rail, .085, 'metal_gold', 8)
        for q, r in ((.86, .05), (.78, .05)):
            tube([sec(X(i / 40), s * q) + Vector((0, s * .015, 0)) for i in range(1, 40)], r, 'metal_gold', 6)
        for i in range(9):
            x = -4.4 + 1.1 * i
            with at(*(sec(x, s * .7) + Vector((0, s * .02, 0))), rx=90 * -s):       # 炮口一样的小圆窗，里面是灯
                torus(.17, .045, 'metal_brass', 14, 6)
                with at(s=(1, 1, .35)):
                    sphere(.15, 'bulb_yellow', 12, 6)
    tube([(X(i / 40) * 1.005, 0, zk(X(i / 40)) - .04) for i in range(41)], .11, 'timber_dark', 8)
    # 座位：四排，前后各两排，都朝着船中间
    for i, x in enumerate((-3.1, -1.35, 1.35, 3.1)):
        d = 1 if x < 0 else -1                     # 面朝的方向
        zf = -7.7 + .12 * (abs(x) > 2)
        with at(x, 0, zf, rz=90 * d):              # -Y → 朝船中间
            w = hw(x + d * -.4) - .16
            box((-w, -.27, 0), (w, .3, .42), 'timber_dark', .03)
            box((-w, -.29, .42), (w, .3, .54), 'cord_red', .05)
            with at(0, .4, .3, rx=-7):
                box((-w, -.05, 0), (w, .05, .95), 'timber_honey', .03)
                box((-w + .06, -.09, .22), (w - .06, -.04, .85), 'cord_red', .03)
                rod((-w, 0, .97), (w, 0, .97), .06, 'metal_gold', 8)
            tube(catmull([(-w, -.42, .55), (-w + .06, -.5, .86), (0, -.52, .92), (w - .06, -.5, .86), (w, -.42, .55)], 4), .035, 'metal_gold', 8)
            for k, y in enumerate((-.44, .44)):
                seat(f'rider{i * 2 + k}', y, 0, .55)
    # 吊臂：四根木杆从船舷收到轴上，中间横撑；轴套
    for s in (-1, 1):
        for sx in (-1, 1):
            a, b = Vector((sx * 4.35, s * 1.3, zg(4.35) - .1)), Vector((sx * .3, s * 1.75, 0))
            tube([a, a.lerp(b, .5), b], .15, 'timber_dark', 9)
            d = (b - a).normalized()
            for t in (.06, .5, .93):
                with mat4(Matrix.Translation(a.lerp(b, t)) @ Vector((0, 0, 1)).rotation_difference(d).to_matrix().to_4x4()):
                    lathe([(.155, -.12), (.2, -.09), (.2, .09), (.155, .12)], 'metal_gold', 12, 40)
            dots([a.lerp(b, t) + Vector((0, s * .18, 0)) for t in [k / 13 for k in range(1, 13)]], .065)
        with at(0, s * 1.75, 0, rx=90):
            cyl(.62, -.24, .24, 'paint_aubergine', 24, ch=.05)
            torus(.62, .06, 'metal_gold', 24, 7)
        f = .55
        p = Vector((4.35 + (.3 - 4.35) * f, s * (1.3 + .45 * f), (zg(4.35) - .1) * (1 - f)))
        rod((-p.x, p.y, p.z), (p.x, p.y, p.z), .1, 'timber_dark', 8)
    rod((0, -2.0, 0), (0, 2.0, 0), .3, 'metal_brass', 16)
    # 桅杆和条纹帆：在四根吊臂中间
    lathe([(.17, -7.7), (.2, -7.6), (.15, -7.4), (.12, -.3)], 'timber_dark', 12, 60)
    with at(0, 0, -5.55):
        lathe([(.13, -.1), (.5, .1), (.56, .16), (.56, .5), (.5, .5), (.48, .18), (.13, .16)], 'timber_honey', 16, 40)   # 瞭望篮
        torus(.55, .035, 'metal_gold', 18, 6)
    for sx in (-1, 1):
        def sail(o):
            def f(u, v):                           # 三角帆，顶在桅杆高处，底边往外
                z = -4.55 + 3.4 * v
                x = sx * (.2 + 2.0 * (1 - v) * u * (1 - .12 * sin(u * pi)))
                return (x, .28 * sin(u * pi) * (1 - v) + o, z + .35 * u * (1 - v))
            return f
        for o, fl_ in ((-.012, sx < 0), (.012, sx > 0)):
            surf(sail(o), 6, 8, lambda i, j: ('canvas_red', 'canvas_cream')[j % 2], smooth=70, flip=fl_)
        rod((sx * .12, 0, -4.6), (sx * 2.3, 0, -4.2), .05, 'timber_raw', 7)
    # 船头：茄子像，戴一顶船长帽；船尾：小舵楼和灯
    with at(5.75, 0, -5.55, ry=24):
        lathe([(0, -.85), (.3, -.8), (.5, -.55), (.54, -.25), (.42, .2), (.29, .55), (.18, .72), (0, .76)], 'paint_aubergine', 24, 80)
        with at(0, 0, .02, rz=90):
            for s in (-1, 1):
                with at(s * .17, -.475, .02):
                    sphere(.065, 'eye_black', 12, 8)
            tube([(.12 * t, -.53 + .04 * t * t, -.17 - .07 * (1 - t * t)) for t in [i / 5 - 1 for i in range(11)]], .02, 'paint_pink', 6)
            with at(0, 0, .7):
                calyx(.33, .22, 'paint_green', 5, stem=0)
            with at(0, 0, .74):                     # 三角海盗帽
                lathe([(.28, 0), (.3, .06), (.24, .26), (.1, .34), (0, .35)], 'paint_black', 16, 60)
                for k in range(3):
                    with at(rz=k * 120 + 60):
                        prism([(-.42, 0), (.42, 0), (.3, .24), (0, .32), (-.3, .24)], -.31, -.27, 'paint_black', .01)
                        tube([(-.42, -.32, 0), (-.3, -.32, .24), (0, -.32, .32), (.3, -.32, .24), (.42, -.32, 0)], .02, 'metal_gold', 5)
                with at(0, -.335, .13):
                    star3(.09, 'metal_gold', 8)
    for s in (-1, 1):                               # 托着茄子像的金色卷花
        tube(catmull([(4.6, s * .9, -6.1), (5.3, s * .75, -5.95), (5.75, s * .5, -6.2), (6.1, s * .25, -5.95), (6.25, s * .1, -5.6)], 5), lambda t: .1 - .05 * t, 'metal_gold', 8)
    with at(-5.35, 0, -5.75):
        box((-.55, -.55, -.5), (.35, .55, .55), 'wood_aubergine', .04)
        box((-.68, -.68, .55), (.48, .68, .68), 'metal_gold', .03)
        for s in (-1, 1):
            with at(-.1, s * .56, -.12, rz=0 if s < 0 else 180):
                prism([(.2, 0)] + arc(0, .3, .2, 0, 180, 8) + [(-.2, 0)], -.02, .02, 'glass_window')
                with at(0, -.02, 0):
                    arch_trim(.4, .5, .07, -.03, .02, 'metal_gold')
        with at(-.1, 0, .68):
            lathe([(.1, 0), (.06, .1), (.17, .16), (.19, .4), (.08, .52), (0, .6)][:2], 'metal_brass', 10)
            lathe([(.12, .1), (.17, .16), (.18, .38), (.1, .46)], 'bulb_warm', 10, 60)
            lathe([(.2, .44), (.1, .54), (.03, .66), (0, .7)], 'metal_brass', 10)
    light(-5.4, 0, -4.4, '#ffd59a', 6)
    light(0, 0, -5.0, '#ffd59a', 7)


main()
