"""环线小火车：茄子锅炉的车头、敞篷车厢"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rides_kit import *

GX = .45                                          # 半轨距


def spoked(r, x, y, w=.1, mat='paint_red'):
    """火车轮：带轮缘的钢圈和辐条，轴沿 x"""
    with at(x, y, r, ry=90 if x > 0 else -90):     # +Z 朝外
        lathe([(r * .82, -w / 2), (r * 1.07, -w / 2), (r * 1.07, -w * .3), (r, -w * .2), (r, w / 2), (r * .82, w / 2), (r * .82, -w / 2)], 'metal_steel', 24 if r > .3 else 18, 40)
        lathe([(r * .7, -w * .3), (r * .83, -w * .35), (r * .83, w * .4), (r * .7, w * .35), (r * .7, -w * .3)], mat, 24 if r > .3 else 18, 40)
        n = 10 if r > .3 else 6
        if r < .25:
            lathe([(0, -w * .1), (r * .72, -w * .1), (r * .72, w * .1), (0, w * .1)], mat, 14)
            n = 0
        for i in range(n):
            with at(rz=i * 360 / n):
                rod((0, -r * .1, 0), (0, -r * .75, 0), r * .055, mat, 6)
        lathe([(0, -w * .6), (r * .2, -w * .5), (r * .2, w * .6), (r * .1, w * .85), (0, w * .85)], 'metal_brass', 12, 50)


@ride('train_loco', moving=True)
def train_loco():
    # 底架和缓冲梁
    box((-.42, -2.02, .42), (.42, 2.15, .62), 'metal_iron', .03)
    box((-.74, -2.1, .46), (.74, -1.96, .7), 'paint_red', .03)
    box((-.7, 2.12, .46), (.7, 2.24, .7), 'paint_red', .03)
    for s in (-1, 1):
        with at(s * .5, -2.1, .58, rx=90):
            lathe([(0, 0), (.05, 0), (.05, .08), (.1, .1), (.1, .13), (0, .14)][1:], 'metal_brass', 12)
            sphere(.045, 'metal_brass', 8, 5)
        box((s * .62 - .22, -1.9, .66), (s * .62 + .16, .6, .72), 'timber_honey', .015)          # 走台板
        rod((s * .8, -1.9, .69), (s * .8, .6, .69), .03, 'metal_gold', 6)
        # 大轮小轮、连杆、汽缸
        for y in (-.72, .22):
            spoked(.36, s * (GX + .05), y)
        spoked(.22, s * (GX + .05), -1.5)
        spoked(.26, s * (GX + .05), 1.35)
        rod((s * .66, -.72, .26), (s * .66, .22, .26), .035, 'metal_steel', 8)
        rod((s * .66, -1.35, .38), (s * .66, -.25, .28), .028, 'metal_steel', 8)
        with at(s * .66, -1.42, .4, rx=90):
            lathe([(0, -.22), (.1, -.2), (.13, -.18), (.13, .18), (.1, .2), (0, .22)], 'metal_brass', 14)
    # 排障器：一排往前斜的木条
    for i in range(9):
        x = -.62 + i * .155
        rod((x, -2.05, .5), (x * .55, -2.3 + .22 * (abs(x) / .62) ** 1.5, .09), .032, 'paint_cream', 6)
    tube([(x * .55, -2.3 + .22 * (abs(x) / .62) ** 1.5, .1) for x in [-.66 + i * .132 for i in range(11)]], .035, 'metal_gold', 6)
    # 锅炉：一只躺着的大茄子，圆头朝前有笑脸，细的那头接驾驶室
    Z = 1.22
    keys = [(-2.02, .2, .2, Z - .02), (-1.95, .4, .4, Z - .02), (-1.7, .57, .57, Z), (-1.3, .62, .61, Z), (-.7, .585, .58, Z), (-.1, .53, .53, Z), (.4, .49, .49, Z), (.72, .47, .47, Z)]
    p1 = catmull([(k[0], k[1], 0) for k in keys], 4)
    rings = [(q.x, q.y, q.y, Z) for q in p1]
    seg = 28
    vs = [(rx * sin(tau * i / seg), y, zc - rz * cos(tau * i / seg)) for y, rx, rz, zc in rings for i in range(seg)] + [(0, -2.06, Z)]
    n = len(rings)
    raw(vs, [(a * seg + i, (a + 1) * seg + i, (a + 1) * seg + (i + 1) % seg, a * seg + (i + 1) % seg) for a in range(n - 1) for i in range(seg)] + [(n * seg, i, (i + 1) % seg) for i in range(seg)], 'paint_aubergine', 85)
    for y, r in ((-1.42, .627), (-.55, .582), (.1, .525)):       # 金箍
        with at(0, y, Z, rx=90):
            lathe([(r - .02, -.045), (r + .02, -.035), (r + .02, .035), (r - .02, .045)], 'metal_gold', 28, 40)
    with at(0, .72, Z, rx=-90):                                   # 萼叶从驾驶室前面往前抱住锅炉
        for _ in around(7, 0, 180 / 7):
            petal([(-.2, .03), (-.46, .03), (-.525, -.1), (-.545, -.32), (-.565, -.55), (-.6, -.72), (-.68, -.84)], lambda t: .24 * (.6 + .4 * sin(min(1, t * 2.4) * pi / 2)) * (1 - max(0, t - .35) / .65) ** .85, 'paint_green', .045)
    for s in (-1, 1):
        with at(s * .23, -1.955, Z + .12):
            sphere(.075, 'eye_black', 14, 10)
        with at(s * .37, -1.89, Z - .07), at(s=(1, .5, .8)):
            sphere(.075, 'paint_pink', 12, 6)
    tube([(.15 * t, -2.055 + .02 * t * t, Z - .04 - .1 * (1 - t * t)) for t in [i / 6 - 1 for i in range(13)]], .02, 'paint_pink', 6)
    # 烟囱、汽包、铃铛、车灯
    with at(0, -1.38, Z + .56):
        lathe([(.2, -.04), (.19, .03), (.12, .1), (.115, .5), (.13, .58), (.24, .84), (.27, .88), (.27, .95), (.23, .97), (.19, .93), (.1, .6), (0, .55)], 'metal_copper', 22, 50)
        for z, r in ((.1, .13), (.57, .14)):
            with at(0, 0, z):
                torus(r, .025, 'metal_gold', 18, 6)
        socket('chimney', 0, 0, .97)
    with at(0, -.35, Z + .5):
        lathe([(.24, -.02), (.23, .05), (.19, .1), (.19, .28), (.15, .4), (.06, .47), (0, .48)], 'metal_brass', 20, 70)
        with at(0, 0, .46):
            lathe([(.04, 0), (.06, .04), (.03, .1), (0, .11)], 'metal_gold', 10)
    with at(0, -.88, Z + .58):
        for s in (-1, 1):
            tube(catmull([(s * .16, 0, -.02), (s * .16, 0, .2), (s * .08, 0, .32), (0, 0, .35)], 4), .02, 'metal_iron', 6)
        lathe([(.13, .06), (.12, .09), (.08, .16), (.07, .25), (.03, .31), (0, .32)], 'metal_gold', 14, 70)
        lathe([(0, .08), (.12, .07)], 'metal_brass', 14)
    with at(0, -1.86, Z + .58, rx=90):
        lathe([(0, -.1), (.1, -.1), (.14, -.04), (.15, .1), (.12, .13)], 'metal_brass', 16, 50)
        with at(0, 0, .1), at(s=(1, 1, .5)):
            sphere(.12, 'bulb_white', 14, 8)
    rod((0, -1.8, Z + .3), (0, -1.8, Z + .5), .05, 'metal_brass', 8)
    # 驾驶室：下半截木板，上面敞开，弯顶棚
    y0, y1 = .74, 2.12
    box((-.7, y0 + .02, .62), (.7, y1, .7), 'timber_raw', .02)
    for s in (-1, 1):
        a, b = sorted((s * .66, s * .72))
        for poly, m, o in (([(y0, .68), (y1, .68), (y1, 1.42), (y1 - .2, 1.5), (y1 - .5, 1.36), (y0 + .5, 1.36), (y0 + .2, 1.5), (y0, 1.55)], 'paint_mint', 0), ([(y0 + .2, .8), (y1 - .2, .8), (y1 - .2, 1.24), (y0 + .2, 1.24)], 'paint_cream', .014)):
            with at(s * (.69 + o), 0, 0, rz=90):
                prism(poly, -.03, .03, m, .008)
        rod((s * .7, y0 + .03, 1.4), (s * .7, y0 + .03, 2.36), .045, 'metal_gold', 8)
        rod((s * .7, y1 - .05, 1.35), (s * .7, y1 - .05, 2.36), .045, 'metal_gold', 8)
        tube([(s * .7, y, z) for y, z in ((y1, 1.44), (y1 - .2, 1.52), (y1 - .5, 1.385), (y0 + .5, 1.385), (y0 + .2, 1.52), (y0, 1.57))], .03, 'metal_gold', 6)
        with at(s * .72, (y0 + y1) / 2, .8, rz=s * 90), at(s=(1, .4, 1)):
            mini_eggplant(.44)
    with at(0, y0, 0):                              # 前墙留出圆窗的位置，炉门和仪表
        prism([(-.7, .68), (.7, .68), (.7, 1.6), (.5, 1.76), (-.5, 1.76), (-.7, 1.6)], 0, .06, 'paint_mint', .01)
        for x, z in ((-.2, 1.42), (.14, 1.5)):
            with at(x, .06, z, rx=-90):
                lathe([(0, .03), (.08, .03)][::-1], 'paint_white', 14)
                torus(.085, .018, 'metal_brass', 14, 6)
        rod((.42, .06, 1.2), (.42, .26, 1.45), .018, 'metal_steel', 6)
        with at(.42, .27, 1.46):
            dot(.035, 'paint_red')
    box((-.7, y1 - .06, .68), (.7, y1, 1.3), 'paint_mint', .02)
    box((-.42, 1.32, .7), (.42, 1.86, .98), 'cord_red', .04)
    with at(0, 1.92, .95, rx=-6):
        box((-.4, -.05, 0), (.4, .05, .5), 'cord_red', .04)
    seat('rider0', 0, 1.52, .985)
    def top(o):
        return lambda u, v: ((-.86 + 1.72 * u), y0 - .22 + (y1 - y0 + .4) * v, 2.36 + .26 * sin(pi * u) ** .8 + o)
    surf(top(.05), 14, 3, 'paint_aubergine', smooth=60)
    surf(top(0), 14, 3, 'paint_cream', smooth=60, flip=True)
    for v in (0, 1):
        tube([Vector(top(.025)(i / 14, v)) for i in range(15)], .04, 'metal_gold', 7)
    for u in (0, 1):
        tube([Vector(top(.025)(u, v)) for v in (0, 1)], .04, 'metal_gold', 7)
    with at(0, (y0 + y1) / 2, 2.64):
        lathe([(.12, 0), (.08, .06), (.04, .12), (0, .14)], 'metal_gold', 12, 60)
    light(0, -2.3, 1.75, '#fff0d0', 8)
    light(0, 1.2, 2.2, '#ffd59a', 4)


@ride('train_coach', moving=True)
def train_coach():
    # 底架、转向架
    box((-.4, -1.98, .4), (.4, 1.98, .54), 'metal_iron', .03)
    for y in (-1.2, 1.2):
        box((-.38, y - .42, .28), (.38, y + .42, .42), 'metal_iron', .02)
        for s in (-1, 1):
            for d in (-.3, .3):
                spoked(.22, s * (GX + .05), y + d, .09, 'paint_yellow')
    for s in (-1, 1):
        rod((0, s * 1.95, .47), (0, s * 2.1, .47), .05, 'metal_iron', 8)
    # 车身：圆角的长船形，舷边四个浪，低处上下车
    rim = lambda a: 18 + 7 * cos(a * 2) + 9 * abs(cos(a)) ** 6
    tub(.75, 2.04, 2.04, .24, 1.35, .74, rim, lambda i, j: 'paint_aubergine' if j in (0, 1, 2, 3, 7) else 'paint_cream', 'timber_honey', .05, floor=.58, seg=64, rows=8, p=.42, plan=7, low=-62, rimmat='metal_gold', rimr=.036)
    def band(o, z, n=64):
        out = []
        for i in range(n):
            c, s_ = cos(tau * i / n), sin(tau * i / n)
            q = (abs(c) ** 7 + abs(s_) ** 7) ** (-1 / 7)
            out.append(((.75 + o) * q * s_, -(2.04 + o) * q * c, z))
        return out
    tube(band(.008, .76), .026, 'metal_gold', 6, closed=True)
    for s in (-1, 1):                                # 侧面：小茄子和圆灯相间
        for i, y in enumerate((-1.4, -.93, -.47, 0, .47, .93, 1.4)):
            with at(s * .745, y, .82, rz=s * 90), at(s=(1, .4, 1)):
                if i % 2:
                    with at(0, 0, .1):
                        dot(.05, 'bulb_warm')
                else:
                    mini_eggplant(.3, seg=10)
    # 四排座
    for i in range(4):
        y = -1.42 + i * .9
        with at(0, y, 0):
            box((-.63, -.2, .58), (.63, .3, .8), 'timber_honey', .02)
            box((-.64, -.22, .8), (.64, .3, .9), ('cord_red', 'cord_green')[i % 2], .04)
            with at(0, .37, .84, rx=-6):
                prism([(-.62, 0), (.62, 0), (.62, .4), (.4, .5), (0, .56), (-.4, .5), (-.62, .4)], -.02, .04, 'timber_honey', .01)
                box((-.54, -.065, .08), (.54, -.01, .4), ('cord_red', 'cord_green')[i % 2], .025)
                tube([(-.62, .01, .4), (-.4, .01, .5), (0, .01, .56), (.4, .01, .5), (.62, .01, .4)], .03, 'metal_gold', 7)
            seat(f'rider{i}', 0, .0, .905)
    # 前后各一盏小灯
    for s in (-1, 1):
        for x in (-.5, .5):
            with at(x, s * 1.98, 1.24):
                lathe([(.035, -.12), (.03, .0), (.06, .03)], 'metal_brass', 10)
                with at(0, 0, .08):
                    sphere(.07, 'bulb_warm', 10, 6)


main()
