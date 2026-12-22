"""三个游戏摊：套圈、打萝卜、抓娃娃机，和它们会动的小件。部件借 shops.py 的。"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shops import *

ASSETS.clear()   # 只登记这个脚本自己的


def tent(w, d, z, h, A, B, n=(9, 7), val=.3, over=0):
    """四坡条纹布顶：檐口 w × d 在 z，尖高 h，四边垂扇贝边"""
    hw, hd = w / 2 + over, d / 2 + over
    for side, (L, D, k) in enumerate(((hw, hd, n[0]), (hd, hw, n[1]), (hw, hd, n[0]), (hd, hw, n[1]))):
        with at(rz=90 * side):
            for i in range(k):
                m = A if i % 2 == 0 else B
                a, b = -L + 2 * L * i / k, -L + 2 * L * (i + 1) / k
                rows = [(1, 0), (.72, .2), (.42, .52), (.03, 1)]   # 布面往下兜一点
                vs = [(x * q, -D * q, z + h * t) for q, t in rows for x in (a, b)]
                fs = [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(3)]
                raw(vs + [(p[0], p[1], p[2] - .03) for p in vs], fs + [tuple(8 + v for v in f)[::-1] for f in fs], m, 60)
                fl = [(a + (b - a) * (.5 - .5 * cos(pi * q / 6)), z - val * (.55 + .45 * sin(pi * q / 6))) for q in range(7)]
                prism(fl + [(b, z + .01), (a, z + .01)], -D - .012, -D + .012, m)
            rod((-L, -D, z), (L, -D, z), .03, 'metal_gold', 6)
            tube([(L * q, -D * q, z + h * t + .02) for q, t in rows], .03, 'metal_gold', 5)


def bottle(m, k=1):
    with at(s=k):
        lathe([(0, 0), (.075, 0), (.085, .02), (.085, .2), (.07, .27), (.03, .33), (.027, .44), (.036, .45), (.036, .48), (0, .48)], m, 14, 50)
        lathe([(.0865, .07), (.0865, .17)], 'paint_cream', 14)


@asset('booth_ring', group='street')
def booth_ring():
    """套圈摊：宽 6 深 4，正面柜台高 1，后面三级台阶九只瓶子，两边挂满奖品"""
    for x in (-2.85, 2.85):
        for y in (-1.85, 1.85):
            cbox_at(x, y, 0, .34, .34, .3, 'trim_grey')
            cane_at(x, y, .3, 2.95)
            with at(x, y, 3.25): sphere(.13, 'metal_gold', 12, 8)
    # 柜台
    box((-2.9, -1.95, .08), (2.9, -1.35, .92), 'timber_red', .03)
    box((-3.0, -2.08, .92), (3.0, -1.25, 1.0), 'timber_honey', .03)
    box((-2.95, -2.0, 0), (2.95, -1.3, .1), 'trim_grey', .02)
    for i in range(7):
        x = -2.43 + i * .81
        box((x - .34, -1.985, .2), (x + .34, -1.93, .82), 'paint_cream' if i % 2 else 'paint_yellow', .03)
        with at(x, -2.0, .51):
            if i % 2: ring_flat(.2, .045, ('paint_teal', 'paint_red', 'paint_aubergine')[i // 2 % 3])
            else: star3(.22, 'paint_red', 5, .45, .12)
    # 柜台上放着的一摞圈
    for x, k in ((-2.3, 5), (2.2, 4)):
        for j in range(k):
            with at(x + .02 * (j % 2), -1.66, 1.03 + j * .055): torus(.2, .028, ('paint_red', 'paint_yellow', 'paint_teal')[j % 3], 18, 6)
    # 侧帘和背板
    for s in (-1, 1):
        with at(2.9 * s, .3, 0, rz=90 * s):
            box((-1.5, -.02, .1), (1.5, .04, 1.3), 'wood_white', .015)
            box((-1.55, -.05, 1.28), (1.55, .07, 1.38), 'timber_red', .02)
    box((-2.85, 1.8, .1), (2.85, 1.9, 3.1), 'wood_mint', .015)
    for i in range(8):
        a = -2.8 + .8 * i
        with at(0, 1.78, 2.95):
            tube([(a - .02 + .8 * q / 6 - .0, 0, -.22 * sin(pi * q / 6)) for q in range(7) if a + .8 * q / 6 < 2.86], .012, 'timber_dark', 4)
    # 三级台阶
    for i, (y0, z1) in enumerate(((.15, .75), (.7, 1.15), (1.25, 1.55))):
        box((-2.2, y0, .0), (2.2, y0 + .57, z1), 'timber_aubergine' if i % 2 else 'timber_mint', .02)
        box((-2.26, y0 - .05, z1), (2.26, y0 + .55, z1 + .06), 'timber_white', .02)
        bulbs([(-2.1 + .35 * k, y0 - .06, z1 - .1) for k in range(13)], .03, 'bulb_warm')
        for j in range(3):
            with at(-1.4 + 1.4 * j, y0 + .25, z1 + .06):
                bottle(('paint_teal', 'paint_red', 'paint_yellow', 'paint_lilac', 'paint_green', 'paint_orange', 'paint_pink', 'paint_blue', 'paint_aubergine')[i * 3 + j], 1.15)
                socket(f'bottle{i * 3 + j}')
    # 奖品
    with lod(.7):
        for s in (-1, 1):
            for i in range(3):
                with at(2.55 * s, .15 + .55 * i, 1.4 - .0, rz=70 * s): plush(i + (s > 0) * 2, 1.5)
            with at(2.55 * s, .6, 1.34): cbox(.4, 2.2, .06, 'timber_honey')
        for i in range(5):
            with at(-1.8 + .9 * i, 1.62, 2.3): plush(i * 2, 1.3)
        box((-2.2, 1.45, 2.22), (2.2, 1.85, 2.3), 'timber_honey')
    tent(6, 4, 3.15, 1.25, 'canvas_red', 'canvas_cream', (13, 9), .34, .2)
    with at(0, 0, 4.36): spire(.13, .85, 'metal_gold')
    # 招牌：牌匾两头各套一只大圈
    with at(0, -2.32, 0):
        fascia('套圈', 0, 3.05, 2.5, .78, 'paint_teal', 'paint_cream', .6, gap=.45)
        for s in (-1, 1):
            with at(1.55 * s, -.12, 3.44): ring_flat(.34, .07, 'paint_yellow' if s < 0 else 'paint_red', 20)
    bulbs([(-3.1 + 6.2 * i / 20, -2.24, 3.2) for i in range(21) if abs(-3.1 + 6.2 * i / 20) > 1.95], .045, 'bulb_warm')
    for x in (-1.5, 1.5):
        with at(x, .1, 3.0): lathe([(0, -.1), (.08, -.06), (.09, .02), (.03, .1)], 'bulb_warm', 10)
        light(x, .1, 2.75, '#ffd08a', 5)
    light(0, -3.3, 3.5, '#ffd08a', 5)
    with at(0, -3.2, 0, rz=180): socket('throw')


def cbox_at(x, y, z, w, d, h, m):
    with at(x, y, z): cbox(w, d, h, m, .03)


def cane_at(x, y, z, h):
    with at(x, y, z): cane(h, .085, 'paint_red', 'paint_white', 0)


def ring_flat(R, r, m, seg=16):
    with at(rx=90): torus(R, r, m, seg, 6)


HOLES = [(-.88 + .88 * i, -.6 + .6 * j) for j in range(3) for i in range(3)]


@asset('booth_whack', group='street')
def booth_whack():
    """打萝卜机：斜台面九个洞（hole0..8 从左前往右后数），背板上一只大萝卜"""
    tilt, yc, zc = 15, -.1, 1.02
    # 柜身
    prof = [(-1.1, .12), (.95, .12), (.95, 1.26), (-1.1, .72)]
    for s in (-1, 1):
        with at(s * 1.5, 0, 0, rz=90):
            prism([(y, z) for y, z in [(-1.12, .1), (1.0, .1), (1.0, 1.44), (-1.2, .86)]], -.08, .08, 'paint_aubergine', .03)
    box((-1.44, -1.06, .12), (1.44, -.98, .74), 'timber_mint', .02)
    box((-1.44, .84, .12), (1.44, .92, 1.2), 'timber_mint', .02)
    box((-1.5, -1.12, 0), (1.5, 1.0, .12), 'trim_grey', .03)
    for i in range(3):
        x = -.94 + .94 * i
        box((x - .4, -1.1, .22), (x + .4, -1.04, .64), 'paint_cream', .03)
        with at(x, -1.12, .43): star3(.16, 'paint_yellow', 5, .45, .2)
    with at(0, yc, zc, rx=tilt):
        with at(rx=-90):
            holes = [opening(.54, 0, 'circle', x, y, 9) for x, y in HOLES]
            wall(rect(-1.43, -.98, 1.43, 1.05), holes, 0, .09, 'paint_green', step=.6)
        for i, (x, y) in enumerate(HOLES):
            with at(x, y, 0):
                kit.lathe([(.27, 0), (.27, -.5), (0, -.5)], 'paint_black', 18, 40)
                torus(.29, .035, 'paint_yellow', 20, 6)
                with at(rx=-tilt): socket(f'hole{i}')
        box((-1.5, -1.12, -.1), (1.5, -.97, .09), 'paint_yellow', .04)
    # 背板：圆拱，条纹光芒，大萝卜脸
    top = [(1.5, 1.2), (1.5, 2.3)] + [(1.5 * cos(pi * i / 16), 2.3 + 1.05 * sin(pi * i / 16)) for i in range(1, 16)] + [(-1.5, 2.3), (-1.5, 1.2)]
    prism(top, .8, .98, 'paint_teal', .03)
    strip(top, .1, .72, 1.04, 'paint_yellow')
    bulbs([(p[0] * .955, .77, p[1] - .06) for p in [tuple(q)[:2] for q in resample([(a, b, 0) for a, b in top], .28)] if p[1] > 1.4], .042, 'bulb_yellow')
    for i in range(7):
        a = radians(18 + 24 * i)
        c, s_ = cos(a), sin(a)
        prism([(0, 2.32), (1.3 * cos(a - .11), 2.32 + .92 * sin(a - .11)), (1.3 * cos(a + .11), 2.32 + .92 * sin(a + .11))], .775, .81, 'paint_mint')
    with at(0, .76, 2.42, s=(1.5, .7, 1.5)): radish(20)
    fascia('打萝卜', 0, 1.52, 2.4, .62, 'paint_red', 'paint_cream', .5, y=.8, gap=.35)
    # 两只锤子插在两侧
    for s in (-1, 1):
        with at(s * 1.68, -.35, .62, rx=0): mallet()
        with at(s * 1.62, -.35, 1.02): cbox(.2, .16, .08, 'metal_gold')
    light(0, -.5, 2.6, '#ffe08a', 5)


def radish(seg=16):
    """调皮的萝卜：粉脸白尖、挑着眉吐舌头，头上一撮叶子；原点在脖子底"""
    lathe([(0, 0), (.12, 0), (.17, .04), (.2, .1)], 'plush_white', seg, 80)
    lathe([(.2, .1), (.215, .14), (.22, .24), (.19, .34), (.11, .41), (0, .43)], 'plush_radish', seg, 80)
    for i in range(5):
        with at(0, 0, .4, rz=72 * i + 20, rx=28):
            body([(0, .02, .015), (.08, .05, .016), (.17, .07, .016), (.25, .05, .014), (.29, .012, .008)], 'plush_leaf', 7)
    for s in (-1, 1):
        with at(s * .075, -.2, .25):
            sphere(.045, 'paint_white', 10, 7, (1, .6, 1.15))
            with at(s * -.008, -.022, -.004): sphere(.024, 'eye_black', 8, 6)
        with at(s * .08, -.212, .315, ry=-s * 20): box((-.045, -.012, -.01), (.045, .012, .01), 'plush_leaf', .004)
        with at(s * .14, -.165, .175, rz=s * 38): sphere(.03, 'paint_pink', 8, 5, (1, .35, .8))
    tube([(.075 * sin(a), -.222 + .01 * abs(a), .17 - .035 * cos(a)) for a in [(-1.2 + 2.4 * i / 8) for i in range(9)]], .009, 'eye_black', 5)
    with at(.02, -.225, .118): sphere(.032, 'paint_red', 8, 6, (1, .4, 1.1))


def mallet():
    """软锤：握把朝上，锤头横在前后方向"""
    lathe([(0, 0), (.035, 0), (.04, .02), (.03, .05), (.028, .3), (.022, .34), (.022, .66)], 'timber_honey', 10, 40)
    for z in (.08, .14, .2, .26):
        with at(0, 0, z): torus(.03, .008, 'paint_red', 10, 4)
    with at(0, 0, .74):
        with at(rx=90):
            lathe([(0, -.23), (.12, -.23), (.145, -.2), (.145, -.14), (.115, -.12), (.115, .12), (.145, .14), (.145, .2), (.12, .23), (0, .23)], 'paint_red', 18, 40)
            for z in (-.17, .17):
                with at(0, 0, z): torus(.146, .012, 'paint_yellow', 18, 5)
        with at(0, 0, .12): star3(.05, 'metal_gold', 5, .45, .4)


@asset('whack_radish', group='street', moving=True, ao=.3)
def whack_radish():
    radish()


@asset('whack_mallet', group='street', moving=True, ao=.3)
def whack_mallet():
    mallet()


@asset('booth_claw', group='street')
def booth_claw():
    """抓娃娃机：内空 2.4 × 2.4 × 1.8，底在 z = 1.0；四面敞着只有框；左前角是出口"""
    H = 1.4
    box((-H, -H, .1), (H, H, .92), 'paint_pink', .06)
    box((-H - .05, -H - .05, 0), (H + .05, H + .05, .12), 'metal_iron', .03)
    box((-1.2, -1.2, .93), (1.2, 1.2, 1.0), 'canvas_mint', 0)
    for a in range(4):
        with at(rz=90 * a):
            box((-H, -H, .9), (H, -1.2, 1.02), 'paint_cream', .03)
            box((-H, -H, 2.8), (H, -1.2, 3.0), 'paint_cream', .03)
            box((-H, -H, .95), (-1.2, -1.2, 2.9), 'paint_cream', .04)
            box((-1.23, -1.36, 1.0), (-1.17, -1.3, 2.82), 'metal_gold', .01)
            box((1.17, -1.36, 1.0), (1.23, -1.3, 2.82), 'metal_gold', .01)
            bulbs([(-H - .015, -H - .015, 1.12 + .2 * i) for i in range(9)], .042, 'bulb_pink')
            box((-1.1, -1.43, .2), (1.1, -1.38, .82), 'paint_cream', .03) if a else None
            if a:
                with at(0, -1.45, .51): star3(.24, 'paint_yellow', 5, .45, .15)
    # 顶板里面和行车的两条轨
    box((-1.2, -1.2, 2.84), (1.2, 1.2, 2.95), 'paint_lilac', 0)
    for s in (-1, 1):
        box((s * 1.12 - .04, -1.2, 2.66), (s * 1.12 + .04, 1.2, 2.76), 'metal_steel', .01)
    # 正面：出货口、投币口、操纵台
    box((-1.15, -1.46, .2), (-.35, -1.38, .82), 'metal_gold', .04)
    box((-1.07, -1.475, .28), (-.43, -1.4, .74), 'paint_black', .02)
    with at(-.75, -1.47, .7, rx=-18): box((-.3, -.02, -.3), (.3, .0, .0), 'paint_aubergine', .01)
    with at(.45, -1.4, .62, rx=-12):
        box((-.62, -.42, -.12), (.62, .06, .1), 'paint_teal', .05)
        with at(-.3, -.2, .1):
            lathe([(.1, 0), (.1, .02), (.04, .05)], 'metal_iron', 14)
            rod((0, 0, .03), (.02, 0, .22), .018, 'metal_steel', 8)
            with at(.02, 0, .25): sphere(.06, 'paint_red', 14, 9)
        for x, m in ((.1, 'bulb_yellow'), (.36, 'bulb_mint')):
            with at(x, -.2, .1):
                cyl(.095, 0, .025, 'metal_gold', 16)
                cyl(.07, .02, .06, m, 16)
    box((.3, -1.44, .22), (.6, -1.39, .42), 'metal_steel', .015)
    box((.43, -1.45, .27), (.47, -1.43, .37), 'paint_black', 0)
    # 出口井：左前角矮围栏
    for lo, hi in (((-1.2, -.62, 1.0), (-.58, -.57, 1.32)), ((-.63, -1.2, 1.0), (-.58, -.6, 1.32))):
        box(lo, hi, 'paint_yellow', .012)
    box((-1.19, -1.19, 1.0), (-.63, -.62, 1.012), 'paint_black', 0)
    # 灯牌：弧顶，两只猫耳一样的萼叶
    box((-H - .06, -H - .06, 3.0), (H + .06, H + .06, 3.1), 'metal_gold', .03)
    for a in (0, 180):
        with at(rz=a):
            top = [(1.35, 3.08), (1.35, 3.55)] + [(1.35 * cos(pi * i / 14), 3.55 + .5 * sin(pi * i / 14)) for i in range(1, 14)] + [(-1.35, 3.55), (-1.35, 3.08)]
            prism(top, -1.4, -1.22, 'paint_aubergine', .03)
            strip(top, .07, -1.46, -1.18, 'metal_gold')
            bulbs([(p.x * .94, -1.43, p.y - .05) for p in resample([(x, z, 0) for x, z in top], .24) if p.y > 3.2], .038, 'bulb_yellow')
            with at(0, -1.42, 3.28): sign('抓娃娃', .52, 'bulb_white', .22)
    box((-1.3, -1.22, 3.08), (1.3, 1.22, 3.45), 'paint_pink', .05)
    with at(0, 0, 3.44): eggplant(1.5)
    socket('floor', 0, 0, 1.0)
    socket('rail', 0, 0, 2.66)
    socket('chute', -.75, -1.6, .35)
    light(0, 0, 2.6, '#ffe6ff', 4)
    light(0, -1.9, 3.5, '#ffd08a', 5)


@asset('claw_head', group='street', moving=True, ao=.3)
def claw_head():
    """爪头：原点在吊绳接点，爪子的铰链挂点 prong0..2"""
    lathe([(0, -.05), (.03, -.05), (.03, 0), (.014, .015), (0, .015)], 'metal_steel', 10)
    lathe([(0, -.3), (.07, -.3), (.1, -.27), (.13, -.2), (.13, -.13), (.09, -.07), (.03, -.04)], 'paint_aubergine', 18, 50)
    lathe([(.128, -.2), (.137, -.19), (.137, -.15), (.128, -.14)], 'metal_gold', 18)
    for i in range(3):
        with at(rz=120 * i):
            box((-.03, -.15, -.3), (.03, -.08, -.22), 'metal_gold', .008)
            rod((-.04, -.13, -.27), (.04, -.13, -.27), .014, 'metal_steel', 6)
            with at(0, -.13, -.27): socket(f'prong{i}')


@asset('claw_prong', group='street', moving=True, ao=.2)
def claw_prong():
    """一只爪：原点在铰链，先往外（−Y）鼓再往里勾"""
    c = catmull([(0, 0, 0), (0, -.09, -.08), (0, -.13, -.2), (0, -.08, -.32), (0, .06, -.4)], 5)
    n = len(c)
    loft([[(x - w, y, z), (x + w, y, z), (x + w, y + .02, z + .008), (x - w, y + .02, z + .008)] for (x, y, z), w in ((p, .024 + .012 * sin(pi * i / (n - 1))) for i, p in enumerate(c))][::-1], 'metal_steel')
    with at(0, 0, 0): rod((-.035, 0, 0), (.035, 0, 0), .022, 'metal_gold', 8)
    with at(0, .06, -.4): sphere(.028, 'paint_red', 8, 6)


if __name__ == '__main__':
    main()
