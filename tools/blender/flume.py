"""椒火山漂流：辣椒船、码头棚、火山口的石冠、水里漂的东西、热带植物"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from isles_kit import *


@ride('flume_boat', moving=True, ground=False)
def flume_boat():
    """掏空的大辣椒：尖在前面翘起来，柄在后头。原点在水面上"""
    rim = mix((0, 34), (30, 26), (80, 8), (110, 10), (150, 30), (180, 36))
    ht = mix((0, .72), (50, .52), (120, .5), (180, .72))
    tub(.82, 1.62, 1.35, .5, ht, .22, rim, 'paint_red', 'timber_honey', .07, floor=-.08, seg=36, rows=7, p=.8, plan=2.3, low=-72, rimmat='metal_gold', rimr=.045)
    # 尖：从船头接出去，往上一勾
    tube(catmull([(0, -1.2, .16), (0, -1.6, .26), (0, -2.02, .5), (0, -2.32, .9), (0, -2.38, 1.3)], 5), lambda t: .46 * (1 - t) ** .7 * (.86 + .14 * min(1, t * 4)) + .02, 'paint_red', 14, smooth=80)
    with at(0, 1.18, .34, rx=-74):
        calyx(.62, .36, 'paint_green', 6, stem=.95, stem_r=.1, th=.07, fine=5, sides=7)
    # 腰上的金线、船帮上的小脸
    for s in (-1, 1):
        with at(s * .5, -1.24, .46, rz=s * 32):
            sphere(.085, 'eye_black', 10, 7)
            with at(s * .02, -.07, .035):
                sphere(.026, 'paint_white', 6, 4)
    tube([(.26 * t, -1.66 + .1 * t * t, .2 - .1 * (1 - t * t)) for t in [i / 5 - 1 for i in range(11)]], .024, 'thread_black', 5)
    # 两排座
    for i, y in enumerate((-.42, .62)):
        w = .66
        box((-w, y - .2, -.05), (w, y + .24, .2), 'timber_dark', .03)
        box((-w, y - .22, .2), (w, y + .24, .29), 'cord_green', .04)
        with at(0, y + .29, .2, rx=-10):
            box((-w + .06, -.035, 0), (w - .06, .035, .62), 'timber_honey', .03)
            box((-w + .12, -.07, .12), (w - .12, -.03, .54), 'cord_green', .02)
        seat(f'rider{i}', 0, y, .3)
    tube(catmull([(-.72, -.92, .42), (-.4, -1.0, .66), (.4, -1.0, .66), (.72, -.92, .42)], 5), .035, 'metal_gold', 7)


def thatch(w0, d0, w1, d1, z0, z1, rows=5, k=1.0):
    """叶子一层层铺的四坡顶"""
    P4 = lambda w, d, z: [(-w, -d, z), (w, -d, z), (w, d, z), (-w, d, z)]
    loft([P4(w0 - .25, d0 - .25, z0 + .12), P4(w1, d1, z1)], 'leaf_dark')
    for r in range(rows):
        t = (r + .5) / rows
        w, d, z = w0 + (w1 - w0) * t, d0 + (d1 - d0) * t, z0 + (z1 - z0) * t + .12
        for ax, half, off, rz in ((0, w, d, 0), (0, w, d, 180), (1, d, w, 90), (1, d, w, -90)):
            n = max(2, round(half * 2 / (.86 * k)))
            for i in range(n):
                q = -half + half * 2 * (i + .5 + .25 * (r % 2)) / n
                if abs(q) > half:
                    continue
                run = (d0 - d1) if ax == 0 else (w0 - w1)
                with at(rz=rz), at(q, -off + .32, z + .1, rx=0):
                    with at(rz=random.uniform(-9, 9), rx=math.degrees(math.atan2(z1 - z0, run)) * .8):
                        leaf(1.95 * k, .56 * k, ('leaf_lime', 'leaf_hedge', 'leaf_lime', 'leaf_dark')[random.randrange(4)], .12, .1, 4, .02, .18)


@ride('flume_station')
def flume_station():
    """码头：水槽沿 x 从中间穿过（|y| < 2.6 是空的），正面 -Y 是上船的木台"""
    L = 8.0
    for s, y0, y1 in ((-1, -6.0, -2.62), (1, 2.62, 4.4)):
        box((-L, y0, .5), (L, y1, .72), 'wood_raw', .03)
        for x in [-L + .3 + (2 * L - .6) * i / 6 for i in range(7)]:
            for y in (y0 + .25, y1 - .25):
                cyl_at(x, y, 0, .17, .52, 'timber_dark')
        rod((-L, s * 2.66, .66), (L, s * 2.66, .66), .09, 'timber_dark', 8)
    for i in range(3):                                    # 台阶
        box((-2.2, -7.5 + i * .5, 0), (2.2, -6.0, .22 * (i + 1)), ('timber_honey', 'timber_raw', 'timber_honey')[i], .02)
    # 竹柱和横梁
    for x in (-6.6, -2.4, 2.4, 6.6):
        for y in (-5.5, 3.9):
            with at(x, y, .7):
                bamboo(4.1, .17)
            with at(x, y, .7):
                torus(.2, .05, 'cord_cream', 10, 5)
                with at(0, 0, 3.9):
                    torus(.2, .06, 'cord_cream', 10, 5)
        with at(x, 0, 4.72, rx=90):
            rod((0, 0, -4.6), (0, 0, 6.2), .13, 'timber_dark', 7)
    for y in (-5.5, 3.9):
        rod((-7.6, y, 4.55), (7.6, y, 4.55), .13, 'timber_honey', 7)
    with at(0, -.8, 0):
        thatch(8.9, 6.6, 5.2, 2.6, 4.7, 7.0, 4)
        thatch(5.2, 3.3, 3.2, .3, 7.35, 9.1, 3, .9)
        box((-4.7, -2.3, 6.8), (4.7, 2.3, 7.5), 'timber_dark', .05)
        for s in (-1, 1):                                # 屋脊两头翘起的大辣椒
            with at(s * 3.2, 0, 9.35, ry=s * 118):
                chili(1.9, .32, bend=-.2 * s)
    # 正面的大招牌，两边挂灯笼
    with at(0, -7.2, 5.75):
        board('椒火山漂流', 7.4, 1.6, 1.16, 'timber_honey', 'paint_red', dz=-.44)
        for s in (-1, 1):
            rod((s * 3.2, .1, .7), (s * 3.0, 1.6, 1.3), .05, 'timber_dark', 6)
            with at(s * 4.25, -.05, .55, ry=s * 16):
                chili(1.35, .27)
    for x in (-5.2, -1.8, 1.8, 5.2):
        with at(x, -6.2, 4.5):
            lantern(.24, 'bulb_warm')
    # 蔬菜图腾柱：上船口两边
    for s in (-1, 1):
        with at(s * 3.7, -6.5, 0, rz=-s * 8):
            lathe([(.62, 0), (.68, .1), (.6, .5), (.66, .62)], 'timber_dark', 12, 40)
            with at(0, 0, .62):
                lathe([(.5, 0), (.62, .3), (.62, .7), (.5, 1.0)], 'paint_red' if s < 0 else 'paint_orange', 14, 70)
                veg_face(.22, -.59, .62, .1, .2)
            with at(0, 0, 1.62):
                lathe([(.46, 0), (.56, .25), (.55, .75), (.42, 1.02)], 'paint_yellow' if s < 0 else 'paint_mint', 14, 70)
                veg_face(.2, -.54, .6, .09, .17)
            with at(0, 0, 2.62):
                lathe([(.4, 0), (.52, .3), (.44, .8), (.2, 1.12), (0, 1.16)], 'paint_aubergine', 14, 70)
                veg_face(.18, -.49, .5, .085, .15)
                with at(0, 0, 1.1):
                    calyx(.4, .3, 'paint_green', 5, stem=.4, fine=4, sides=6)
            for q in (-1, 1):                            # 两只叶子耳朵
                with at(q * .5, 0, 2.5, rz=q * 90):
                    leaf(.95, .24, 'leaf_lime', .1, .6, 4)
    # 台上的木桶：装满辣椒；船桨、救生圈
    for x, y in ((6.3, -5.0), (7.2, -4.5), (-6.9, 3.6)):
        with at(x, y, .72):
            lathe([(.34, 0), (.42, .3), (.44, .5), (.42, .7), (.36, .95), (.31, .95), (.31, .85), (0, .85)], 'timber_raw', 12, 60)
            for z in (.18, .76):
                with at(0, 0, z):
                    torus(.41, .025, 'metal_iron', 14, 4)
            for i in range(6):
                with at(.17 * cos(i * 1.05), .17 * sin(i * 1.05), .98, rz=i * 60, ry=70 + 12 * (i % 3)):
                    chili(.42, .075, ('paint_red', 'paint_orange', 'paint_green')[i % 3], seg=6)
    for i in range(3):
        rod((-6.2 + i * .28, -5.7, .7), (-6.0 + i * .28, -5.5, 2.7), .035, 'timber_honey', 6)
        with at(-6.0 + i * .28, -5.5, 2.75, rx=-6):
            sphere(.15, 'paint_mint', 8, 6, (1, .25, 1.9))
    # 台边的绳栏
    for x0, x1 in ((-7.8, -2.5), (2.5, 7.8)):
        n = 4
        ps = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
        for x in ps:
            with at(x, -5.85, .7):
                lathe([(.08, 0), (.08, .8), (.11, .86), (0, .98)], 'timber_dark', 7, 50)
        for a, b in zip(ps, ps[1:]):
            tube([(a + (b - a) * t, -5.85, 1.42 - .16 * sin(pi * t)) for t in [i / 5 for i in range(6)]], .03, 'cord_cream', 5)
    light(-3.6, -6.3, 3.9, '#ffb060', 9)
    light(3.6, -6.3, 3.9, '#ffb060', 9)
    light(0, 1, 4.2, '#ffc27a', 9, .8)


def cyl_at(x, y, z0, r, z1, mat, seg=9):
    with at(x, y, 0):
        cyl(r, z0, z1, mat, seg)


@ride('volcano_crown', edge=5)
def volcano_crown():
    """火山口的一圈尖石和岩浆池，原点在坑底的中心；东西两头（±x）留口给水槽过"""
    R = 10
    lathe([(0, .5), (4.4, .5), (6.8, .42)], 'lava', 24)
    for i in range(9):                                    # 岩浆上漂着的黑壳
        a, r = i * 2.4, 1.4 + (i % 4) * 1.25
        with at(r * cos(a), r * sin(a), .52, rz=i * 40):
            slab([(.75 * cos(tau * j / 6) * (1 + .3 * sin(j * 5 + i)), .55 * sin(tau * j / 6)) for j in range(6)], -.05, .1, 'rock_violet', .04)
    n = 22
    for i in range(n):
        a = tau * (i + .5) / n
        if abs(sin(a)) < .3:                              # 水槽的口
            continue
        h = 3.2 + 2.6 * abs(sin(i * 1.9)) + (1.6 if i % 5 == 0 else 0)
        rr = R + .6 * sin(i * 2.7)
        with at(rr * cos(a), rr * sin(a), -.6, rz=math.degrees(a)):
            with at(ry=-9 - 8 * abs(sin(i * 1.3))):
                m = 6
                k = [random.uniform(.75, 1.2) for _ in range(m)]
                ring = lambda s, z, o=0: [((1.5 * k[j] * s) * cos(tau * j / m) + o, 1.9 * k[j] * s * sin(tau * j / m), z + .3 * sin(j * 2.2 + i) * (z > 0)) for j in range(m)]
                loft([ring(1.15, 0), ring(1, h * .4), ring(.62, h * .78, -.2), ring(.12, h, -.35)], 'rock_violet', smooth=8)
            with at(-2.1, 0, .4):
                rock(1.5, 1.7, 1.6, 'rock_violet', 9, 4, seed=i * 3.1)
    for i in range(14):                                   # 石缝里透出来的火
        a = tau * (i + .2) / 14
        if abs(sin(a)) < .34:
            continue
        with at(8.1 * cos(a), 8.1 * sin(a), .9, rz=math.degrees(a)):
            sphere(.55, 'lava', 7, 5, (.5, 1.2, .8))
    light(0, 0, 4, '#ff7a30', 22, 1.6)


@ride('chili_float', moving=True, ground=False)
def chili_float():
    """漂着的小辣椒：套在金圈里。原点在水面"""
    with at(0, 0, .12):
        torus(.3, .085, 'paint_yellow', 14, 6)
    with at(0, .06, .98, rx=8):
        chili(.92, .17, bend=.28, seg=8)


@ride('log_float', moving=True, ground=False)
def log_float():
    """横着漂的木桩，撞上会打转"""
    with at(-.62, 0, .06, ry=90):
        lathe([(0, 0), (.2, .02), (.25, .1), (.23, .6), (.26, 1.12), (.2, 1.22), (0, 1.24)], 'timber_dark', 10, 50)
    for s in (-1, 1):
        with at(s * .62, 0, .06, ry=s * 90):
            lathe([(.17, .005), (.1, .012), (0, .012)][::1], 'timber_honey', 10)
    for x, a in ((-.25, 20), (.3, -28)):
        with at(x, 0, .22, ry=a):
            lathe([(.07, 0), (.05, .28), (0, .3)], 'timber_dark', 6, 50)
    with at(.1, -.05, .3):
        leaf(.36, .1, 'leaf_lime', .1, .8, 3)


# ---------- 植物：整座椒火岛重复用 ----------
@ride('chili_tree', edge=0)
def chili_tree():
    """辣椒树，高约 4.6：弯茎、大叶子、挂着红黄的辣椒"""
    tube(catmull([(0, 0, -.2), (.12, 0, 1.2), (-.1, .05, 2.4), (.05, 0, 3.4)], 4), lambda t: .2 - .09 * t, 'timber_raw', 7)
    for i in range(13):
        a = i * 137.5
        z = 1.9 + 1.7 * i / 13
        with at(.02, 0, z, rz=a):
            leaf(1.75 - .06 * i, .42, ('leaf_lime', 'leaf_hedge', 'leaf_dark')[i % 3], .42, .42 + .03 * i, 5, .02, .2)
    for i in range(9):
        a = i * 137.5 + 60
        r = .55 + .16 * (i % 4)
        with at(rz=a), at(0, -r, 3.1 - .17 * i):
            chili(.72, .13, ('paint_red', 'paint_red', 'paint_orange', 'paint_yellow')[i % 4], seg=6)


@ride('fern_big', edge=0)
def fern_big():
    """一丛大蕨叶，高约 1.6"""
    for i in range(11):
        a = i * 137.5
        with at(rz=a), at(0, -.06, 0):
            k = 1 - .028 * i
            leaf(2.0 * k, .26, ('leaf_lime', 'leaf_hedge', 'leaf_dark')[i % 3], max(-.4, .06 - .05 * i), .75 + .12 * i, 6, .015, .3)
    for i in range(3):
        with at(rz=i * 120 + 20), at(0, -.24, 0, rx=9):
            rod((0, 0, 0), (0, 0, 1.0), .025, 'paint_green', 5)
            with at(0, 0, 1.05):
                lathe([(.02, -.05), (.11, .05), (.09, .28), (0, .42)], ('bloom_red', 'bloom_orange', 'bloom_pink')[i], 8, 70)


@ride('banana_palm', edge=0)
def banana_palm():
    """芭蕉，高约 6"""
    tube(catmull([(0, 0, -.2), (.1, 0, 1.6), (.35, 0, 3.4), (.5, 0, 4.3)], 4), lambda t: .27 - .12 * t, 'paint_green', 9)
    for z in (.6, 1.4, 2.2, 3.0):
        with at(.1 + .06 * z, 0, z):
            lathe([(.24 - .025 * z, 0), (.27 - .025 * z, .05), (.22 - .025 * z, .12)], 'timber_honey', 9, 50)
    for i in range(10):
        with at(.5, 0, 4.25, rz=i * 137.5):
            leaf(2.9 - .1 * i, .46, ('leaf_lime', 'leaf_hedge')[i % 2], .62 - .03 * i, .7 + .07 * i, 7, .02, .28)
    with at(.72, -.12, 3.8):
        for j in range(3):
            for i in range(7):
                with at(0, 0, -.24 * j, rz=i * 51 + j * 20), at(0, -.13, 0, rx=-38):
                    tube([(0, 0, 0), (0, -.16, .1), (0, -.22, .3)], lambda t: .05 * (1 - .5 * abs(2 * t - 1)), 'paint_yellow', 5)


main()
