"""洋葱公馆：月光底下的老宅、南瓜车、害羞的洋葱幽灵，和里头的五间屋。
屋里的件按游戏坐标摆（x 右、z 前、地面 y = 0，原点在屋子正中）：G(x, z) 把手挪到那儿。墙只有朝里的一面，外面看不见。"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from isles_kit import *

DOOR = (2.9, 3.2)                              # 门洞宽、高：南瓜车要过得去


def G(x, z, yaw=0, y=0, s=1):
    """游戏坐标里的位置；yaw = 正面朝哪（度，0 = +z，90 = +x）"""
    return at(x, -z, y, rz=yaw, s=s)


# ---------- 洋葱 ----------
def onion(r, h, mats, ribs=12, seg=36, sprout=True, layers=True, z=0, puff=.05):
    """洋葱头：底在 z，一瓣深一瓣浅"""
    prof = [(.0, 0), (.42, .015), (.78, .1), (.97, .25), (1.0, .4), (.92, .55), (.72, .69), (.46, .8), (.27, .88), (.17, .95), (.12, 1.0)]
    n = seg
    def f(u, v):
        t = v * (len(prof) - 1)
        i = min(len(prof) - 2, int(t))
        k = t - i
        rr = prof[i][0] + (prof[i + 1][0] - prof[i][0]) * k
        zz = prof[i][1] + (prof[i + 1][1] - prof[i][1]) * k
        a = tau * u
        q = r * rr * (1 - puff * (1 - abs(sin(a * ribs / 2))) ** 2)
        return Vector((q * sin(a), -q * cos(a), z + h * zz))
    per = max(1, seg // ribs)
    surf(f, n, 14, lambda i, j: mats[(i // per) % len(mats)] if layers else mats[0], wrap=True, smooth=80)
    if sprout:
        for i in range(5):
            a = i * 74
            with at(0, 0, z + h * .97, rz=a):
                tube([(0, 0, 0), (0, -r * .05, h * .16), (0, -r * .2, h * (.32 + .03 * i)), (0, -r * .5, h * (.4 + .04 * i))], lambda t: r * .075 * (1 - t) + r * .012, 'paint_green', 6)


def ogee(w, h, n=10):
    """洋葱尖拱的上沿：从右下到左下的一串点"""
    R = [(w / 2, 0), (w / 2 * 1.04, h * .22), (w / 2 * .96, h * .42), (w / 2 * .7, h * .6), (w / 2 * .36, h * .74), (w / 2 * .12, h * .88), (0, h)]
    pts = [(p.x, p.z) for p in catmull([(x, 0, z) for x, z in R], 2)]
    return pts + [(-x, z) for x, z in pts[::-1][1:]]


# ---------- 外面的老宅 ----------
def window(w, h, y=0, frame='trim_white', glow='glass_window', bars=True):
    pts = [(w / 2, 0)] + [(x, z + h * .5) for x, z in ogee(w, h * .5)] + [(-w / 2, 0)]
    prism(pts, y - .02, y + .1, glow)
    tube([(x, y - .05, z) for x, z in pts], .085, frame, 6, closed=True)
    if bars:
        rod((0, y - .05, 0), (0, y - .05, h * .96), .035, frame, 5)
        rod((-w / 2, y - .05, h * .48), (w / 2, y - .05, h * .48), .035, frame, 5)
    box((-w / 2 - .18, y - .26, -.16), (w / 2 + .18, y + .05, -.02), frame, .03)


@ride('manor', edge=4)
def manor():
    """正面 -Y。宽 22 米，最高的洋葱顶 21 米"""
    W, D = 7.2, 5.0
    # 台基和主楼：两层，墙面略往外撇，有点歪
    box((-W - 1.2, -D - 1, -.8), (W + 1.2, D + .8, .5), 'stone_grey', .08)
    def body_at(x0, x1, y0, y1, z0, z1, mat, lean=.25):
        loft([[(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], [(x0 - lean, y0 - lean * .5, z1), (x1 + lean, y0 - lean * .5, z1), (x1 + lean, y1, z1), (x0 - lean, y1, z1)]], mat)
    body_at(-W, W, -D, D, .5, 5.2, 'plaster_aubergine')
    box((-W - .5, -D - .4, 5.1), (W + .5, D + .3, 5.5), 'trim_white', .06)
    body_at(-W + .5, W - .5, -D + .5, D - .3, 5.5, 9.3, 'plaster_lilac')
    box((-W - .1, -D - .15, 9.2), (W + .1, D + .1, 9.65), 'trim_white', .06)
    for x in (-W, -2.6, 2.6, W):                       # 墙角的木筋
        for y, k in ((-D - .06, 1),):
            tube([(x, y, .5), (x * 1.035, y - .14, 5.1)], .17, 'timber_dark', 6)
            tube([(x * .93, y + .45, 5.5), (x * .965, y + .36, 9.2)], .15, 'timber_dark', 6)
    # 坡屋顶
    P4 = lambda w, d, z: [(-w, -d, z), (w, -d, z), (w, d, z), (-w, d, z)]
    loft([P4(W + .5, D + .6, 9.6), P4(W - .8, D - 1.1, 11.4), P4(W - 2.3, .7, 13.6)], 'roof_aubergine')
    tube([(-W + 2.3, 0, 13.65), (W - 2.3, 0, 13.65)], .16, 'metal_gold', 7)
    # 老虎窗：两只圆眼睛
    for s in (-1, 1):
        with at(s * 3.1, -D - .1, 11.2):
            cylr = 1.15
            with at(0, 0, 0, rx=90):
                lathe([(0, -1.9), (cylr, -1.9), (cylr, .1), (cylr * .8, .12)], 'plaster_lilac', 22, 40)
                lathe([(cylr * .84, .1), (0, .1)], 'glass_window', 22)
                torus(cylr * .92, .16, 'trim_white', 24, 7)
            rod((0, -.16, -.9), (0, -.16, .9), .05, 'trim_white', 5)
            rod((-.9, -.16, 0), (.9, -.16, 0), .05, 'trim_white', 5)
            petal([(1.2, 1.15), (-.1, 1.5), (-.55, 1.12), (-.7, .75)], lambda t: 1.5 * (1 - t * .25), 'roof_aubergine', .1, -.32)
    # 三只洋葱顶：左塔高、右塔矮胖、后头一只最高
    for x, y, r, z, h, R, H, m in ((-W - .6, -D + 1.2, 2.5, .3, 9.2, 3.5, 5.4, ('paint_lilac', 'paint_aubergine')), (W + .7, -D + 1.4, 2.6, .3, 6.6, 3.7, 4.9, ('plush_cream', 'paint_yellow')), (1.0, 2.2, 2.3, 9, 5.2, 3.2, 5.6, ('paint_white', 'paint_lilac'))):
        with at(x, y, 0):
            lathe([(r * 1.08, z - .8), (r * 1.08, z + .4), (r, z + .5), (r * .97, z + h - .3), (r * 1.2, z + h), (r * 1.2, z + h + .22), (r * .9, z + h + .3)], 'plaster_aubergine' if x < 0 else 'plaster_lilac', 26, 40)
            torus_z = z + h + .1
            with at(0, 0, torus_z):
                torus(r * 1.2, .13, 'metal_gold', 28, 6)
            onion(R, H, m, 12, 48, True, True, z + h + .15)
            for i, a in enumerate((-32, 0, 32) if x else (0,)):
                for zz in ((z + 1.6, z + h - 2.6) if h > 6 else (z + 1.9,)):
                    with at(rz=a), at(0, -r * .985, zz):
                        window(.85, 1.7)
            for i in range(14):
                with at(rz=360 / 14 * i), at(0, -r * 1.2, z + h - .12):
                    dot(.1, ('bulb_lilac', 'bulb_mint')[i % 2])
    # 正门：张着嘴的洋葱拱，两扇门由设施自己开合
    with at(0, -D - .1, .5):
        pts = [(2.35, 0)] + [(x, z + 2.2) for x, z in ogee(4.7, 3.1)] + [(-2.35, 0)]
        hole = [(DOOR[0] / 2, 0), (DOOR[0] / 2, DOOR[1]), (0, DOOR[1] + .7), (-DOOR[0] / 2, DOOR[1]), (-DOOR[0] / 2, 0)]
        prism([(1.45, 0)] + pts[:len(pts) // 2 + 1] + hole[2:3] + hole[1:2], -.7, .2, 'trim_aubergine', .05)
        prism(([(1.45, 0)] + pts[:len(pts) // 2 + 1] + hole[2:3] + hole[1:2])[::-1] and [(-x, z) for x, z in ([(1.45, 0)] + pts[:len(pts) // 2 + 1] + hole[2:3] + hole[1:2])][::-1], -.7, .2, 'trim_aubergine', .05)
        tube([(x, -.74, z) for x, z in pts], .13, 'metal_gold', 7)
        dots([(x * .9, -.8, z * .95 + .06) for x, z in resample2(pts, .62)], .085, ['bulb_lilac', 'bulb_warm'])
        prism(hole, -.2, -.1, 'paint_black')
        socket('door', 0, -.45, 0)
        with at(0, -1.0, 5.9):
            board('洋葱公馆', 5.0, 1.25, 1.0, 'wood_dark', 'bulb_lilac', 'metal_gold', dz=-.38)
            for s in (-1, 1):
                rod((s * 2.1, .1, .5), (s * 1.6, .9, 1.3), .05, 'metal_iron', 5)
    for x in (-4.9, 4.9):
        with at(x, -D - .1, 1.6):
            window(1.6, 2.7)
        with at(x * .92, -D + .32, 6.2):
            window(1.4, 2.3)
    with at(0, -D + .32, 6.9):
        window(1.8, 1.9)
    for x in (-4.6, 0, 4.6):                              # 背面也有窗
        for z, y in ((1.6, D + .02), (6.2, D - .28)):
            with at(x, y, z, rz=180):
                window(1.4, 2.4)
    # 歪烟囱
    for x, k in ((-4.4, 1), (4.9, -1)):
        loft([[(x - .5 + k * t * .3, 1.4 - .5, 10.4 + 4.4 * t), (x + .5 + k * t * .3, .9, 10.4 + 4.4 * t), (x + .5 + k * t * .3, 1.9, 10.4 + 4.4 * t), (x - .5 + k * t * .3, 1.9, 10.4 + 4.4 * t)] for t in (0, .5, 1)], 'stone_rose')
        with at(x + k * .3, 1.4, 14.8):
            cbox(1.4, 1.4, .3, 'trim_grey', .05)
            for q in (-.3, .3):
                with at(q, 0, .3):
                    lathe([(.2, 0), (.24, .5), (.28, .55), (.16, .55)], 'roof_terracotta', 9)
    # 上车的台子和铁栅栏
    box((-4.4, -10.6, 0), (4.4, -5.9, .16), 'paver_lilac', .04)
    loft([[(-1.6, -8.0, .1), (1.6, -8.0, .1), (1.6, -8.0, .17), (-1.6, -8.0, .17)], [(-1.6, -5.9, .1), (1.6, -5.9, .1), (1.6, -5.9, .52), (-1.6, -5.9, .52)]], 'wood_grey')      # 车开上门槛的坡
    for s in (-1, 1):
        for i in range(9):
            y = -10.4 + i * .5
            tube([(s * 4.2, y, .1), (s * 4.2, y, 1.15)], .028, 'metal_iron', 4)
            with at(s * 4.2, y, 1.22):
                lathe([(.0, -.06), (.055, 0), (0, .12)], 'metal_gold', 5)
        for z in (.35, 1.0):
            rod((s * 4.2, -10.5, z), (s * 4.2, -6.2, z), .03, 'metal_iron', 5)
        with at(s * 4.2, -10.7, 0):
            cyl(.24, 0, 1.5, 'stone_grey', 10)
            with at(0, 0, 1.5):
                jack(.42)
        with at(s * 6.7, -7.6, 0, rz=s * 14):
            dead_tree(5.2 if s < 0 else 4.2, s)
    for i, (x, y) in enumerate(((-7.4, -9.4), (7.8, -9.8), (-9.6, -7.0), (9.9, -7.4))):
        with at(x, y, 0, rz=random.uniform(-14, 14)):
            stone(i, False)
    light(0, -8, 3.4, '#d8b0ff', 10, .55)
    light(-W - .6, -D - 2.4, 5.5, '#c8a0ff', 8, .5)
    light(W + .7, -D - 2.4, 5.0, '#ffd890', 8, .5)


def resample2(pts, step):
    return [(p.x, p.z) for p in resample([(x, 0, z) for x, z in pts], step)]


def jack(r, mat='paint_orange', glow='bulb_warm'):
    """笑脸南瓜灯"""
    lathe([(0, 0), (r * .6, r * .03), (r * .96, r * .4), (r, r * .75), (r * .85, r * 1.2), (r * .4, r * 1.42), (0, r * 1.36)], mat, 20, 80, wob=lambda a, rr, z: rr * (1 - .1 * (1 - abs(sin(a * 5)))))
    tube([(0, 0, r * 1.3), (r * .05, 0, r * 1.6), (r * .3, 0, r * 1.75)], r * .11, 'paint_green', 6)
    for s in (-1, 1):
        with at(s * r * .36, -r * .88, r * .88):
            raw([(-r * .15, 0, -r * .1), (r * .15, 0, -r * .1), (0, 0, r * .2)], [(0, 1, 2)], glow)
    raw([(-r * .45, -r * .93, r * .55), (-r * .2, -r * 1.0, r * .36), (r * .2, -r * 1.0, r * .36), (r * .45, -r * .93, r * .55), (r * .15, -r * 1.02, r * .5), (-r * .15, -r * 1.02, r * .5)], [(0, 1, 5), (1, 2, 4, 5), (2, 3, 4)], glow)


def dead_tree(h, s=1, mat='timber_dark'):
    """枯树：树洞是一张嘴"""
    tube(catmull([(0, 0, -.3), (.1 * s, 0, h * .25), (-.2 * s, .05, h * .5), (.25 * s, 0, h * .75), (.1 * s, 0, h)], 3), lambda t: h * .075 * (1.25 - t) + .03, mat, 8, smooth=70)
    for i, (z, a, L) in enumerate(((.45, 30, .5), (.55, 200, .55), (.7, 110, .42), (.78, 290, .4), (.88, 20, .3), (.93, 160, .28))):
        with at(0, 0, h * z, rz=a):
            tube([(0, 0, 0), (0, -h * L * .4, h * .06), (.1, -h * L * .75, h * .2), (0, -h * L, h * .16)], lambda t: h * .03 * (1 - t) + .015, mat, 5)
            tube([(.03, -h * L * .55, h * .12), (.3, -h * L * .8, h * .28)], lambda t: h * .014 * (1 - t) + .01, mat, 4)


def stone(k, txt=True):
    """墓碑：蔬菜的形状，立得歪歪的"""
    m = 'stone_grey'
    if k % 3 == 0:
        prism([(.5, 0)] + arc(0, .95, .5, 0, 180, 10) + [(-.5, 0)], -.12, .12, m, .03)
    elif k % 3 == 1:                                      # 胡萝卜倒插着
        prism([(.12, 0), (.45, .95), (.4, 1.15), (.2, 1.25), (-.2, 1.25), (-.4, 1.15), (-.45, .95), (-.12, 0)], -.12, .12, m, .03)
        for a in (-30, 0, 30):
            with at(0, 0, 1.2, ry=a):
                petal([(0, 0), (0, .25), (-.03, .5)], lambda t: .1 * sin((t * .85 + .15) * pi), 'trim_grey', .08)
    else:                                                 # 茄子
        prism([(p[0], p[1]) for p in [(.3, 0), (.52, .3), (.5, .6), (.32, .95), (.2, 1.1), (-.2, 1.1), (-.32, .95), (-.5, .6), (-.52, .3), (-.3, 0)]], -.12, .12, m, .03)
        with at(0, 0, 1.1):
            calyx(.26, .12, 'trim_grey', 5, stem=.22, th=.05, fine=3, sides=5)
    box((-.65, -.3, -.2), (.65, .3, .08), 'rock_grey', .04)
    if txt:
        with at(0, 0, .52):
            text(('曾经很圆', '下锅去了', '睡到九点', '别挠我')[k % 4], .2, 'paint_black', .02, .0, y=-.13)


# ---------- 会动的 ----------
@ride('manor_cart', moving=True)
def manor_cart():
    """南瓜车：并排两座，朝 -Y。底下四只小轮"""
    rib = lambda a, ph: 1 - .06 * (1 - abs(sin(a * 5))) ** 1.5 * cos(ph)
    rim = mix((0, 20), (40, 16), (80, 12), (130, 34), (180, 46))
    ht = mix((0, .5), (90, .55), (180, .95))
    tub(1.02, 1.08, 1.05, .5, ht, .62, rim, lambda i, j: 'paint_orange', 'cord_aubergine', .07, floor=.34, seg=40, rows=8, p=.8, plan=2.2, low=-66, rimmat='metal_gold', rimr=.05, wob=rib)
    box((-.82, .1, .34), (.82, .62, .56), 'cord_aubergine', .06)
    with at(0, .6, .5, rx=-9):
        box((-.7, -.07, 0), (.7, .05, .6), 'cord_aubergine', .06)
    seat('rider0', -.4, .3, .58)
    seat('rider1', .4, .3, .58)
    rod((-.75, -.42, .98), (.75, -.42, .98), .04, 'metal_gold', 7)
    for s in (-1, 1):
        for y in (-.62, .62):
            wheel(.24, .12, 'metal_iron', 'metal_gold', s * .74, y)
        tube(catmull([(s * .78, -.62, .62), (s * .98, -.86, .78), (s * .92, -1.12, .62), (s * .76, -1.06, .46), (s * .8, -.94, .54)], 4), lambda t: .045 * (1.2 - t), 'paint_green', 6)
        with at(s * .36, -1.04, .72):
            sphere(.1, 'eye_black', 10, 7)
            with at(s * .02, -.085, .04):
                sphere(.03, 'paint_white', 6, 4)
    tube([(.26 * t, -1.12 + .08 * t * t, .5 - .1 * (1 - t * t)) for t in [i / 5 - 1 for i in range(11)]], .028, 'thread_black', 5)
    tube(catmull([(0, 1.0, .95), (0, 1.12, 1.12), (.08, 1.26, 1.22), (.26, 1.34, 1.2)], 4), lambda t: .075 * (1.2 - .5 * t), 'paint_green', 8)
    rod((0, -.86, .6), (0, -.96, 1.12), .035, 'metal_gold', 6)
    socket('lamp', 0, -.98, 1.22)


@ride('manor_lamp', moving=True, ground=False)
def manor_lamp():
    """手提灯：朝 -Y 照，原点在转轴"""
    with at(rx=90):
        lathe([(0, -.16), (.1, -.14), (.12, .0), (.2, .2), (.23, .24), (.2, .26), (.17, .2)], 'metal_gold', 14, 50)
        lathe([(.18, .2), (0, .22)], 'bulb_warm', 14)
    torus(.13, .02, 'metal_iron', 12, 5)
    rod((0, 0, -.12), (0, 0, .12), .025, 'metal_iron', 5)


def ghost(mat, happy):
    """洋葱幽灵：圆头、冒芽、尾巴是一缕。原点在肚子中间，正面 -Y"""
    prof = [(.0, .62), (.05, .58), (.12, .5), (.27, .38), (.4, .2), (.44, .02), (.4, -.16), (.32, -.32), (.3, -.42)]
    seg = 20
    def f(u, v):
        t = v * (len(prof) - 1)
        i = min(len(prof) - 2, int(t))
        k = t - i
        rr = prof[i][0] + (prof[i + 1][0] - prof[i][0]) * k
        zz = prof[i][1] + (prof[i + 1][1] - prof[i][1]) * k
        a = tau * u
        if v > .8:
            zz -= .1 * (v - .8) / .2 * (.5 + .5 * cos(a * 5)) + .05
        q = rr * (1 - .045 * (1 - abs(sin(a * 5))) ** 2)
        return Vector((q * sin(a), -q * cos(a) + (.12 * (v - .7) / .3 if v > .7 else 0), zz))
    surf(f, seg, 14, mat, wrap=True, smooth=80, flip=True)
    raw([f(i / seg, 1) for i in range(seg)] + [(0, .1, -.3)], [((i + 1) % seg, i, seg) for i in range(seg)], mat, 60)
    for i in range(3):
        with at(0, 0, .56, rz=i * 120 + 20):
            tube([(0, 0, 0), (0, -.03, .12), (0, -.14, .22 + .03 * i)], lambda t: .034 * (1 - t) + .008, 'paint_green', 5)
    for s in (-1, 1):
        if happy:
            tube([(s * .15 + .065 * t, -.4 + .02 * t * t, .15 - .045 * t * t) for t in (-1, -.5, 0, .5, 1)], .018, 'thread_black', 4)
            tube(catmull([(s * .36, -.1, .02), (s * .56, -.16, .16), (s * .62, -.18, .36)], 3), lambda t: .075 * (1 - .5 * t), mat, 7)
        else:
            with at(s * .15, -.395, .13):
                sphere(.058, 'eye_black', 9, 6, (1, .6, 1.3))
            tube(catmull([(s * .36, -.12, -.02), (s * .34, -.36, -.06), (s * .13, -.47, -.05)], 3), lambda t: .075 * (1 - .4 * t), mat, 7)   # 两只小手害羞地捂在嘴前
        with at(s * .26, -.36, .03, rz=s * 34), at(s=(1, .3, .62)):
            sphere(.06, 'paint_pink', 8, 5)
    if happy:
        lathe_y = [(.09 * cos(a), .0, .045 * sin(a)) for a in [pi + pi * i / 8 for i in range(9)]]
        raw([(x, -.435, .06 + z) for x, y, z in lathe_y], [tuple(range(9))], 'paint_red')


@ride('onion_ghost', moving=True, ground=False, ao=0)
def onion_ghost():
    ghost('ghost', False)


@ride('onion_ghost_happy', moving=True, ground=False, ao=0)
def onion_ghost_happy():
    ghost('ghost_happy', True)


@ride('beet_bat', moving=True, ground=False)
def beet_bat():
    """打瞌睡的甜菜蝙蝠：倒挂着，原点在脚。别照它"""
    with at(0, 0, -.42):
        sphere(.24, 'plush_radish', 14, 9, (1, 1, 1.1))
        tube([(0, 0, -.22), (0, 0, -.36), (.03, 0, -.46)], lambda t: .06 * (1 - t) + .008, 'plush_radish', 6)
        for s in (-1, 1):
            petal([(0, .06), (.06, .2), (.04, .38)], lambda t: .07 * sin((t * .8 + .2) * pi), 'paint_green', .03)
            tube([(s * .09 + .05 * t, -.235, -.02 - .03 * (1 - t * t)) for t in (-1, 0, 1)], .013, 'thread_black', 4)
            pts = [(s * .18, .02, .16), (s * .34, -.12, .1), (s * .3, -.2, -.12), (s * .16, -.2, -.34), (s * .2, .0, -.1)]
            raw(pts, [(0, 1, 2, 3, 4), (4, 3, 2, 1, 0)], 'plush_aubergine')
    for s in (-1, 1):
        rod((s * .06, 0, -.2), (s * .06, 0, 0), .016, 'plush_radish', 4)


@ride('manor_door', moving=True)
def manor_door():
    """一扇门：转轴在 x = 0，往 +x 宽 1.45；两面都有花"""
    w, h = DOOR[0] / 2, DOOR[1]
    box((.02, -.05, .03), (w - .02, .05, h), 'wood_aubergine', .02)
    for y in (-.075, .075):
        for z0, z1 in ((.25, 1.15), (1.45, h - .3)):
            for a, b in (((.2, z0), (w - .2, z0)), ((w - .2, z0), (w - .2, z1)), ((w - .2, z1), (.2, z1)), ((.2, z1), (.2, z0))):
                rod((a[0], y, a[1]), (b[0], y, b[1]), .035, 'metal_gold', 5)
        with at(w - .18, y * 1.3, 1.3):
            dot(.07, 'metal_gold')
        with at(w / 2, y * .9, 2.2), at(s=(1, .15, 1)):
            with at(0, 0, -.35):
                onion(.3, .6, ('paint_lilac', 'paint_white'), 6, 12, False)


# ---------- 屋子 ----------
def wall(L, H, paper, dado, y=0, door=None, trim='timber_dark', stripe=None, dh=1.15):
    """一面墙：沿 x，正面 -Y，底边居中。door = 门洞中心 x"""
    segs = [(-L / 2, L / 2)] if door is None else [(-L / 2, door - DOOR[0] / 2), (door + DOOR[0] / 2, L / 2)]
    for a, b in segs:
        if b - a < .05:
            continue
        raw([(a, y, dh), (b, y, dh), (b, y, H), (a, y, H)], [(0, 1, 2, 3)], paper)
        raw([(a, y, 0), (b, y, 0), (b, y, dh), (a, y, dh)], [(0, 1, 2, 3)], dado)
        n = max(1, round((b - a) / 1.3))
        for i in range(n + 1):
            x = a + (b - a) * i / n
            box((x - .05, y - .06, .1), (x + .05, y, dh), trim, 0)
        box((a, y - .1, 0), (b, y, .2), trim, 0)
        box((a, y - .11, dh - .02), (b, y, dh + .1), trim, .02)
        if stripe:
            m = max(1, round((b - a) / .9))
            for i in range(m):
                x = a + (b - a) * (i + .5) / m
                raw([(x - .13, y - .035, dh + .1), (x + .13, y - .035, dh + .1), (x + .13, y - .035, H), (x - .13, y - .035, H)], [(0, 1, 2, 3)], stripe)
    box((-L / 2, y - .22, H - .28), (L / 2, y, H), trim, .04)
    if door is not None:
        w, h = DOOR
        raw([(door - w / 2, y, h), (door + w / 2, y, h), (door + w / 2, y, H), (door - w / 2, y, H)], [(0, 1, 2, 3)], paper)
        for s in (-1, 1):
            box((door + s * w / 2 - .16, y - .16, 0), (door + s * w / 2 + .16, y + .3, h + .1), trim, .03)
        pts = [(door + x, h + .02 + z) for x, z in ogee(w + .5, 1.05)]
        prism(pts, y - .16, y, 'trim_aubergine', .03)
        tube([(x, y - .18, z) for x, z in pts], .05, 'metal_gold', 5)
        with at(door, y - .2, h + .42):
            onion(.17, .36, ('paint_lilac', 'paint_white'), 6, 12, True)


def room(w, d, h, paper, dado, floor, ceil, doors, stripe=None):
    """四面墙 + 地 + 顶。doors = {'n': 偏多少, 's': …, 'e': …, 'w': …}；n = 游戏的 -z"""
    raw([(-w / 2, -d / 2, 0), (w / 2, -d / 2, 0), (w / 2, d / 2, 0), (-w / 2, d / 2, 0)], [(0, 1, 2, 3)], floor)
    raw([(-w / 2, -d / 2, h), (w / 2, -d / 2, h), (w / 2, d / 2, h), (-w / 2, d / 2, h)], [(3, 2, 1, 0)], ceil)
    for k, rz, L, off in (('n', 0, w, d / 2), ('s', 180, w, d / 2), ('e', -90, d, w / 2), ('w', 90, d, w / 2)):
        with at(rz=rz), at(0, off, 0):
            wall(L, h, paper, dado, 0, doors.get(k), stripe=stripe)


def frame_pic(w, h, who, mat):
    """墙上的画像：正面 -Y，中心在原点"""
    box((-w / 2, -.05, -h / 2), (w / 2, 0, h / 2), 'paint_black', 0)
    for a, b in (((-w / 2, -h / 2), (w / 2, -h / 2)), ((w / 2, -h / 2), (w / 2, h / 2)), ((w / 2, h / 2), (-w / 2, h / 2)), ((-w / 2, h / 2), (-w / 2, -h / 2))):
        rod((a[0], -.06, a[1]), (b[0], -.06, b[1]), .075, 'metal_gold', 6)
    with at(0, -.05, -h * .34), at(s=(1, .22, 1)):
        onion(w * .3, h * .6, mat, 8, 16, True)
    for s in (-1, 1):
        with at(s * w * .1, -.05 - w * .066, -h * .1):
            sphere(w * .035, 'eye_black', 6, 5)
    if who:
        tube([(w * .16 * t, -.05 - w * .068, -h * .2 + (.03 if who == 1 else -.03) * abs(t)) for t in (-1, -.5, 0, .5, 1)], .018, 'timber_dark', 4)


def candle(h=.3, r=.04):
    cyl(r, 0, h, 'paint_cream', 7)
    with at(0, 0, h + r * 1.3):
        sphere(r * .8, 'bulb_warm', 6, 5, (1, 1, 1.9))


def candelabra(h=1.5):
    lathe([(.24, 0), (.24, .05), (.05, .12), (.04, h * .9), (.07, h)], 'metal_brass', 9)
    for s in (-1, 0, 1):
        tube([(0, 0, h * .8), (s * .16, 0, h * .78), (s * .24, 0, h)], .02, 'metal_brass', 5)
        with at(s * .24, 0, h + (.08 if s == 0 else 0)):
            candle(.22, .035)


def chandelier(r=1.1, n=8, drop=1.6):
    rod((0, 0, 0), (0, 0, -drop), .03, 'metal_brass', 5)
    with at(0, 0, -drop):
        torus(r, .05, 'metal_brass', 24, 5)
        torus(r * .5, .04, 'metal_brass', 16, 5)
        lathe([(0, -.4), (.12, -.3), (.05, 0), (.09, .3), (0, .4)], 'metal_brass', 9, 60)
        for i in range(n):
            with at(rz=360 / n * i):
                rod((0, 0, .05), (0, -r, 0), .022, 'metal_brass', 4)
                with at(0, -r, .05):
                    candle(.2, .035)
                with at(0, -r, -.16):
                    lathe([(0, -.12), (.05, -.04), (0, .06)], 'crystal_ice', 5)


def cobweb(r):
    """墙角的蛛网"""
    for i in range(4):
        a = radians(30 * i)
        rod((0, 0, 0), (r * cos(a), 0, -r * sin(a)), .008, 'paint_white', 3)
    for k in (.4, .7, .95):
        tube([(r * k * cos(radians(q)) * (.9 if q % 30 else 1), 0, -r * k * sin(radians(q)) * (.9 if q % 30 else 1)) for q in range(0, 91, 15)], .006, 'paint_white', 3)


@ride('manor_hall', edge=2.2, ao=1.4)
def manor_hall():
    """门厅 14 × 16，高 6.5：画像、落地钟、一道哪儿也不通的楼梯"""
    room(14, 16, 6.5, 'paper_plum', 'wood_dark', 'wood_grey', 'wood_dark', {'n': 0, 's': 0}, 'plaster_aubergine')
    for i, (z, s) in enumerate(((-5.2, 1), (-2.2, 1), (1.0, 1), (4.4, -1), (-4.6, -1))):
        with G(-6.98 * s, z, 90 * s, 3.1 + .25 * (i % 2)):
            frame_pic(1.5 + .3 * (i % 2), 1.9, i % 3, (('paint_lilac', 'paint_aubergine'), ('paint_yellow', 'plush_cream'), ('paint_white', 'paint_lilac'))[i % 3])
    # 楼梯：右边贴墙往上
    for i in range(12):
        with G(5.6, 6.2 - i * .72, 0):
            box((-1.3, -.36, 0), (1.3, .36, .34 * (i + 1)), 'wood_dark', 0)
            box((-1.35, -.4, .34 * (i + 1) - .05), (1.35, .38, .34 * (i + 1)), 'timber_dark', 0)
            box((-.7, -.41, .34 * (i + 1)), (.7, .37, .34 * (i + 1) + .02), 'canvas_red', 0)
            with at(-1.2, 0, .34 * (i + 1)):
                baluster(.85, 'timber_dark', 'metal_gold', .05)
    tube([(4.4, -(6.2 - i * .72), .34 * (i + 1) + .9) for i in range(12)], .07, 'timber_honey', 6)
    # 落地钟
    with G(-6.3, 6.4, 90):
        box((-.5, -.3, 0), (.5, .3, .6), 'wood_dark', .03)
        box((-.38, -.24, .6), (.38, .24, 2.1), 'timber_dark', .03)
        box((-.5, -.32, 2.1), (.5, .32, 3.0), 'wood_dark', .04)
        with at(0, -.33, 2.55, rx=90):
            lathe([(.34, 0), (0, .02)], 'paint_cream', 16)
            torus(.34, .04, 'metal_gold', 16, 5)
        for a in (25, 160):
            with at(0, -.36, 2.55, ry=a):
                rod((0, 0, 0), (0, 0, .26), .018, 'paint_black', 4)
        with at(0, -.26, 1.0):
            rod((0, 0, 0), (0, 0, .9), .014, 'metal_gold', 4)
            with at(0, 0, 0):
                sphere(.13, 'metal_gold', 9, 6, (1, .3, 1))
        with at(0, 0, 3.0):
            onion(.45, .75, ('paint_lilac', 'paint_aubergine'), 8, 16, True)
    for x, z in ((-2.7, -7.4), (2.7, -7.4), (-2.7, 7.4), (2.6, 7.4)):
        with G(x, z):
            candelabra(1.6)
    with at(0, 0, 6.5):
        chandelier(1.5, 10, 1.7)
    with G(-6.9, -7.9, 45, 6.1):
        cobweb(1.6)
    with G(-5.6, .5, 90):                                      # 边桌和插着大葱的花瓶
        box((-.9, -.35, .8), (.9, .35, .88), 'timber_dark', .02)
        for s in (-1, 1):
            rod((s * .75, 0, 0), (s * .75, 0, .8), .05, 'timber_dark', 6)
        with at(0, 0, .88):
            lathe([(.12, 0), (.22, .15), (.2, .35), (.1, .5), (.14, .56)], 'paint_teal', 12, 60)
            for i in range(5):
                tube([(0, 0, .4), (.1 * cos(i * 1.3), .1 * sin(i * 1.3), .9), (.35 * cos(i * 1.3), .3 * sin(i * 1.3), 1.3)], .025, 'paint_green', 5)


@ride('manor_library', edge=2.2, ao=1.4)
def manor_library():
    """书房 16 × 18，高 7：顶到天的书架，有几本自己飘着"""
    room(16, 18, 7, 'paper_green', 'wood_dark', 'wood_dark', 'wood_dark', {'n': 0, 's': 0})
    cols = ('cord_red', 'cord_green', 'cord_aubergine', 'cord_brown', 'cord_cream')
    def shelf(n=4, rows=6):
        w = 2.6
        box((-w / 2, -.5, 0), (w / 2, -.02, .3), 'timber_dark', .02)
        for s in (-1, 1):
            box((s * w / 2 - .06, -.5, 0), (s * w / 2 + .06, 0, rows * .82 + .4), 'timber_dark', .02)
        for r in range(rows + 1):
            box((-w / 2, -.48, .3 + r * .82 - .05), (w / 2, 0, .3 + r * .82), 'timber_dark', 0)
            if r == rows:
                break
            x = -w / 2 + .1
            while x < w / 2 - .5:                           # 一摞一摞的书脊
                k = random.uniform(.22, .5)
                hh = random.uniform(.5, .7)
                if random.random() < .88:
                    box((x, -.42, .3 + r * .82), (x + k, -.05, .3 + r * .82 + hh), cols[random.randrange(5)], 0)
                x += k + .02
        with at(0, -.25, rows * .82 + .4):
            prism(ogee(w + .3, .5), -.25, .1, 'wood_dark', .03)
    for z in (-6.9, -4.1, -1.3, 1.5, 4.3, 7.1):
        for s in (-1, 1):
            if (z, s) in ((1.5, 1), (-4.1, -1)):
                continue
            with G(-7.98 * s, z, 90 * s):
                shelf()
    with G(7.9, 1.5, -90, 2.6):                                 # 圆窗，外面有月亮
        with at(0, 0, .8, rx=90):
            lathe([(1.15, -.02), (0, .0)], 'night_wall', 24)
            torus(1.18, .13, 'trim_aubergine', 24, 6)
            with at(.3, .3, .02):
                lathe([(.4, 0), (0, .01)], 'bulb_white', 16)
        rod((0, -.05, -.3), (0, -.05, 1.9), .04, 'trim_aubergine', 5)
        rod((-1.1, -.05, .8), (1.1, -.05, .8), .04, 'trim_aubergine', 5)
    with G(-7.9, -4.1, 90):                                     # 壁炉
        box((-1.3, -.6, 0), (-.75, 0, 1.7), 'stone_grey', .04)
        box((.75, -.6, 0), (1.3, 0, 1.7), 'stone_grey', .04)
        box((-1.5, -.7, 1.7), (1.5, 0, 2.0), 'stone_grey', .05)
        box((-.75, -.1, 0), (.75, 0, 1.7), 'paint_black', 0)
        for i in range(3):
            with at(-.3 + .3 * i, -.3, .12, rz=20 - 20 * i, rx=90):
                cyl(.08, -.3, .3, 'timber_dark', 7)
            with at(-.3 + .3 * i, -.3, .35):
                sphere(.13, ('bulb_red', 'bulb_warm', 'bulb_yellow')[i], 7, 5, (1, .6, 1.8))
        with at(0, -.35, 2.0):
            candle(.35)
        with at(0, -.02, 3.6):
            frame_pic(1.6, 1.9, 1, ('paint_white', 'paint_lilac'))
    with G(4.4, -3.8, -60):                                     # 大书桌、皮椅、地球仪（一颗洋葱）
        box((-1.1, -.6, .85), (1.1, .6, .97), 'wood_dark', .03)
        for s in (-1, 1):
            box((s * .75 - .28, -.5, 0), (s * .75 + .28, .5, .85), 'timber_dark', .02)
        with at(.6, 0, .97):
            candelabra(.6)
        with at(-.5, .1, .97):
            onion(.24, .42, ('paint_teal', 'paint_green'), 8, 16, False)
            torus(.3, .02, 'metal_brass', 16, 4)
        raw([(-.1, -.35, 1.0), (.35, -.3, 1.0), (.32, .1, 1.0), (-.12, .05, 1.0)], [(0, 1, 2, 3)], 'paint_cream')
    with G(-3.9, 4.0, 0):                                       # 梯子上的书堆
        for i in range(9):
            with at(random.uniform(-.06, .06), 0, .13 * i, rz=random.uniform(-25, 25)):
                box((-.3, -.22, 0), (.3, .22, .125), cols[i % 5], .01)
        with at(0, 0, 1.2):
            candle(.25)
    with at(0, 0, 7):
        chandelier(1.2, 8, 2.0)
    with G(7.9, 8.9, -135, 6.6):
        cobweb(1.8)


@ride('ghost_book', moving=True, ground=False)
def ghost_book():
    """自己飘的书，摊开着"""
    for s in (-1, 1):
        with at(0, 0, 0, ry=s * -18):
            box((0 if s > 0 else -.34, -.24, -.02), (.34 if s > 0 else 0, .24, .0), 'cord_red', .005)
            box((0 if s > 0 else -.31, -.21, .0), (.31 if s > 0 else 0, .21, .05), 'paint_cream', .01)


@ride('manor_kitchen', edge=2.2, ao=1.4)
def manor_kitchen():
    """厨房 18 × 18，高 6：大灶、冒绿光的汤锅、挂着的锅勺"""
    room(18, 18, 6, 'plaster_cream', 'stone_grey', 'paver_grey', 'wood_raw', {'n': 0, 'e': 0})
    for x in (-6, -2, 2, 6):                                     # 顶上的大梁
        box((x - .2, -9, 5.5), (x + .2, 9, 6), 'timber_dark', .03)
    with G(-7.6, 2.5, 90):                                       # 砖灶和大烟罩
        box((-3.4, -1.3, 0), (3.4, 1.3, 1.1), 'stone_rose', .05)
        box((-3.6, -1.45, 1.1), (3.6, 1.3, 1.28), 'stone_grey', .04)
        loft([[(-3.5, -1.3, 3.2), (3.5, -1.3, 3.2), (3.5, 1.3, 3.2), (-3.5, 1.3, 3.2)], [(-1.4, 0, 5.4), (1.4, 0, 5.4), (1.4, 1.3, 5.4), (-1.4, 1.3, 5.4)]], 'plaster_coral')
        box((-3.6, -1.4, 3.05), (3.6, 1.3, 3.25), 'timber_dark', .03)
        for i, x in enumerate((-2.2, 0, 2.2)):
            prism([(x + .55, .1)] + arc(x, .45, .55, 0, 180, 8) + [(x - .55, .1)], -1.34, -1.25, 'bulb_red' if i != 1 else 'bulb_warm')
            with at(x, -.1, 1.28):
                r = (.55, .75, .5)[i]
                lathe([(r * .7, 0), (r, r * .3), (r * 1.02, r * .9), (r * .92, r * 1.05), (r * 1.06, r * 1.12), (r * .9, r * 1.12), (r * .88, r * .95)], 'metal_iron' if i != 2 else 'metal_copper', 18, 60)
                lathe([(r * .9, r * .95), (0, r * .97)], 'bulb_mint' if i == 1 else 'paint_orange', 16)
                if i == 1:
                    for q in range(4):
                        with at(.3 * cos(q * 1.9), .3 * sin(q * 1.9), r * .98):
                            sphere(.1 + .03 * q, 'bulb_mint', 7, 5)
                    tube([(.2, 0, r), (.6, -.1, r * 1.9), (.8, -.1, r * 2.3)], .035, 'timber_honey', 5)
    # 长案板：切了一半的菜，刀都插着
    with G(3.6, -3.0, 20):
        box((-1.9, -.8, .95), (1.9, .8, 1.12), 'wood_raw', .04)
        for x in (-1.6, 1.6):
            for y in (-.6, .6):
                box((x - .1, y - .1, 0), (x + .1, y + .1, .95), 'timber_raw', .02)
        with at(-1.0, 0, 1.12):
            onion(.3, .5, ('paint_white', 'paint_lilac'), 8, 16, True)
        for i in range(4):
            with at(-.2 + .16 * i, .2, 1.24, ry=90):
                cyl(.13, 0, .06, 'paint_orange', 10)
        with at(.9, 0, 1.12, rx=12):
            box((-.02, -.05, .28), (.02, .05, .6), 'timber_dark', .01)
            box((-.012, -.09, 0), (.012, .09, .3), 'metal_steel', 0)
        with at(1.4, .3, 1.12):
            candle(.3)
    # 对墙的碗柜
    with G(2.5, 8.9, 180):
        box((-3, -.8, 0), (3, 0, 1.0), 'wood_mint', .03)
        box((-3.1, -.9, 1.0), (3.1, 0, 1.12), 'timber_dark', .02)
        for r in range(3):
            box((-2.9, -.45, 1.8 + r * .8), (2.9, 0, 1.87 + r * .8), 'timber_dark', 0)
            for i in range(9):
                with at(-2.5 + i * .62, -.2, 1.87 + r * .8):
                    if (i + r) % 3 == 0:
                        lathe([(.1, 0), (.18, .1), (.2, .3), (.12, .4), (.15, .44)], ('paint_red', 'paint_yellow', 'paint_teal')[i % 3], 9, 60)
                    elif (i + r) % 3 == 1:
                        with at(0, .08, .24, rx=80):
                            lathe([(0, 0), (.16, .02), (.23, .05), (.16, .035)], 'paint_white', 12)
                    else:
                        lathe([(.12, 0), (.15, .02), (.15, .3), (.1, .34), (0, .36)], 'glass_teal', 8)
    # 梁上挂的锅和一串串蒜头洋葱
    for i, (x, z) in enumerate(((-2, -5.6), (-2, -3.2), (2, 1.8), (2, 3.6), (-2, 5.6), (6, -5.5), (6, 5.2))):
        with G(x, z, 0, 5.5):
            if i % 2:
                for q in range(6):
                    with at(.1 * (-1) ** q, 0, -.35 - .2 * q):
                        onion(.12, .22, ('paint_white', 'paint_lilac') if i % 4 == 1 else ('paint_yellow', 'plush_cream'), 6, 10, False)
                rod((0, 0, 0), (0, 0, -1.4), .015, 'cord_cream', 4)
            else:
                rod((0, 0, 0), (0, 0, -.6), .015, 'metal_iron', 4)
                with at(0, 0, -.95, rx=90):
                    lathe([(0, -.08), (.3, -.08), (.34, .08), (.3, .08), (.27, -.04), (0, -.04)], 'metal_copper', 14, 40)
                rod((0, 0, -.62), (0, 0, -.9), .03, 'metal_iron', 5)
    for x, z, r in ((-7.8, -7.6, .55), (-6.5, -8.0, .45), (7.9, 7.7, .6)):
        with G(x, z):
            lathe([(r * .85, 0), (r, r * .6), (r, r * 1.2), (r * .86, r * 1.8), (0, r * 1.75)], 'timber_raw', 14, 50)
            for q in (.35, 1.45):
                with at(0, 0, r * q):
                    torus(r * .95, .03, 'metal_iron', 14, 4)


@ride('manor_garden', edge=3, ao=1.4)
def manor_garden():
    """月下菜园墓地 28 × 24，高 9：墙和顶是夜空"""
    W, D, H = 28, 24, 9
    raw([(-W / 2, -D / 2, 0), (W / 2, -D / 2, 0), (W / 2, D / 2, 0), (-W / 2, D / 2, 0)], [(0, 1, 2, 3)], 'leaf_dark')
    raw([(-W / 2, -D / 2, H), (W / 2, -D / 2, H), (W / 2, D / 2, H), (-W / 2, D / 2, H)], [(3, 2, 1, 0)], 'night_wall')
    for rz, L, off, dr in ((0, W, D / 2, None), (180, W, D / 2, None), (-90, D, W / 2, 0), (90, D, W / 2, 0)):
        with at(rz=rz), at(0, off, 0):
            w = DOOR[0] / 2
            for a, b, z0 in ([(-L / 2, L / 2, 0)] if dr is None else [(-L / 2, -w, 0), (w, L / 2, 0), (-w, w, DOOR[1])]):
                raw([(a, 0, z0), (b, 0, z0), (b, 0, H), (a, 0, H)], [(0, 1, 2, 3)], 'night_wall')
            if dr is not None:                                  # 石头拱门
                for s in (-1, 1):
                    box((s * (w + .25) - .28, -.5, 0), (s * (w + .25) + .28, -.01, DOOR[1] + .1), 'stone_grey', .05)
                prism([(x, DOOR[1] + z) for x, z in ogee(3.9, 1.5)], -.45, -.01, 'stone_grey', .05)
            # 远处的树影
            x = -L / 2 + 1
            while x < L / 2 - .6:
                r = random.uniform(.9, 1.7)
                if dr is None or abs(x) > w + r + .3:
                    prism([(x + r, 0)] + [(x + r * cos(a) * (.8 + .2 * sin(a * 7)), 1.2 + r * .8 * sin(a)) for a in [pi * i / 7 for i in range(8)]] + [(x - r, 0)], -.12, -.05, 'leaf_hedge')
                x += r * 1.1
            for i in range(26):
                with at(random.uniform(-L / 2 + .5, L / 2 - .5), -.03, random.uniform(3.6, H - .4)):
                    dot(random.uniform(.02, .05), 'bulb_white')
    with G(6, -11.7, 0, 6.3):                                   # 大月亮
        with at(rx=90):
            lathe([(1.7, 0), (1.5, .25), (0, .4)], 'bulb_white', 28, 80)
    for x, z, h, s in ((-10.5, -8, 6.5, 1), (11, 7.5, 7, -1), (-6, 9, 5.5, -1), (3.5, -9, 5, 1)):
        with G(x, z, x * 9):
            dead_tree(h, s)
    for i, (x, z, a) in enumerate(((-9.5, -3.4, 30), (-6.3, -5.4, 10), (-2.6, -6.6, 0), (1.2, -5.9, -12), (7.6, -4.6, -30), (-8.2, 4.8, 150), (-3.4, 6.4, 170), (.8, 5.6, 185), (4.6, 4.7, 200), (9.4, 3.6, 215), (10.4, -1.8, -60))):
        with G(x, z, a, 0), at(ry=random.uniform(-9, 9), rx=random.uniform(-7, 4)):
            stone(i, i in (1, 3, 6, 8))
        with G(x, z + .9 * cos(radians(a)), a), at(s=(1, 1, .32)):
            sphere(.75, 'leaf_hedge', 10, 6)
    for x, z, r in ((-11.8, 1.9, .5), (-4.6, -3.9, .4), (3.2, -3.6, .35), (6.8, 3.0, .45), (12, -2.6, .55), (-1.2, 4.2, .33), (12.4, 3.2, .4)):
        with G(x, z, -40 * x / 10 + (180 if z > 0 else 0)):
            jack(r)
    for i in range(16):                                          # 发光的蘑菇
        a, q = random.uniform(0, tau), random.uniform(7.5, 11)
        with G(q * 1.15 * cos(a), q * .95 * sin(a)):
            h = random.uniform(.25, .6)
            cyl(.05, 0, h, 'paint_cream', 6)
            with at(0, 0, h - .03):
                lathe([(.2, 0), (.17, .08), (.09, .15), (0, .17)], ('bulb_mint', 'bulb_lilac')[i % 2], 9, 80)


@ride('manor_ball', edge=2.6, ao=1.6)
def manor_ball():
    """舞厅 26 × 26，高 9：圆舞池、管风琴、大吊灯。门在 -x 那面和 +z 那面"""
    room(26, 26, 9, 'paper_rose', 'wood_aubergine', 'wood_aubergine', 'plaster_aubergine', {'w': 0, 's': 0}, 'plaster_coral')
    with at(0, 0, .02):
        for i, (a, b, m) in enumerate(((6.4, 5.9, 'metal_gold'), (5.9, 4.0, 'paint_cream'), (4.0, 3.7, 'metal_gold'), (3.7, 1.4, 'paint_lilac'), (1.4, 0, 'paint_cream'))):
            lathe([(a, .004 * i), (b, .004 * i + .001)], m, 40, 60)
        for i in range(12):
            with at(rz=30 * i):
                raw([(0, -5.7, .03), (.55, -4.95, .03), (0, -4.2, .03), (-.55, -4.95, .03)], [(3, 2, 1, 0)][::1], 'paint_aubergine')
    for rz, off in ((0, 13), (180, 13), (90, 13), (-90, 13)):     # 墙上的壁柱和帘子
        with at(rz=rz), at(0, off, 0):
            for x in (-10.4, -5.2, 5.2, 10.4) if rz in (90, 180) else (-10.4, -5.2, 0, 5.2, 10.4):
                lathe_h = 8.7
                with at(x, -.05, 0):
                    lathe([(.42, 0), (.42, .4), (.3, .5), (.26, 7.6), (.42, 7.9), (.45, 8.3), (.3, 8.6)], 'paint_cream', 12, 40)
                    with at(0, -.3, 6.9):
                        sphere(.2, 'metal_gold', 8, 6)
            for x in (-7.8, 7.8):
                window_in(x)
    with G(0, -12.2, 0):                                         # 管风琴：一排大葱当琴管
        box((-3.4, -1.0, 0), (3.4, .6, 1.5), 'wood_dark', .05)
        box((-2.2, -1.5, .95), (2.2, -.95, 1.08), 'timber_dark', .02)
        for i in range(22):
            box((-2.1 + i * .19, -1.48, 1.08), (-1.93 + i * .19, -1.02, 1.13), 'paint_white', 0)
        for i in range(13):
            x = -3 + i * .5
            h = 3.2 + 2.6 * abs(cos(i / 12 * pi)) ** .8
            with at(x, -.1, 1.5):
                lathe([(.05, 0), (.2, .35), (.2, h), (.17, h)], 'metal_brass' if i % 2 else 'paint_white', 9, 40)
                for q in range(3):
                    tube([(0, 0, h - .1), (.1 * (q - 1), -.05, h + .5), (.35 * (q - 1), -.1, h + .8 - .15 * abs(q - 1))], lambda t: .06 * (1 - t) + .015, 'paint_green', 4)
    with at(0, 0, 9):
        chandelier(2.8, 14, 2.4)
        with at(0, 0, .5):
            chandelier(1.6, 9, 2.0)
    for x, z in ((-11.6, 10.8), (11.4, 10.8), (11.4, -11), (-11.6, -11)):
        with G(x, z):
            candelabra(2.1)
    for x, z, a in ((11.6, -3, -90), (11.6, 3, -90)):            # 点心桌
        with G(x, z, a):
            box((-1.5, -.7, .8), (1.5, .7, .92), 'canvas_cream', .03)
            box((-1.45, -.66, 0), (1.45, .66, .8), 'canvas_red', .02)
            for i in range(4):
                with at(-1.1 + .7 * i, 0, .92):
                    lathe([(.22, 0), (.2, .18), (.15, .2), (.14, .36), (.05, .4), (0, .5)], ('paint_pink', 'paint_mint', 'paint_yellow', 'paint_lilac')[i], 10, 50)


def window_in(x):
    """高窗：外面是蓝夜，两边红帘子"""
    with at(x, -.07, 1.8):
        pts = [(1.1, 0)] + [(a, b + 3.2) for a, b in ogee(2.2, 1.6)] + [(-1.1, 0)]
        prism(pts, -.02, .02, 'night_wall')
        tube([(a, -.05, b) for a, b in pts], .09, 'metal_gold', 5, closed=True)
        rod((0, -.05, 0), (0, -.05, 4.7), .04, 'metal_gold', 4)
        for s in (-1, 1):
            surf(lambda u, v: Vector((s * (1.6 - .75 * u * (1 - .75 * sin(v * pi * .62) ** 2)), -.16 - .06 * cos(u * 16), 5.3 - 5.5 * v)), 10, 6, 'canvas_red', smooth=60, flip=s > 0)
        rod((-1.8, -.18, 5.35), (1.8, -.18, 5.35), .06, 'metal_gold', 6)


main()
