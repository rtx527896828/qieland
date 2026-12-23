"""新区几个脚本共用的零件：石头、大叶子、挂灯、木牌、竹节杆、蔬菜脸"""
from rides_kit import *


def rock(rx, ry, h, mat='rock_warm', seg=14, rows=5, seed=0, rough=.32, sm=28):
    """一块石头，底在 -0.1"""
    def f(u, v):
        a, p = tau * u, v * pi / 2
        x, y, z = cos(p) ** .7 * sin(a), -cos(p) ** .7 * cos(a), sin(p)
        q = 1 + rough * noise.noise(Vector((x * 1.7 + seed, y * 1.7, z * 1.7 + seed * .37))) + rough * .4 * noise.noise(Vector((x * 4 + seed, y * 4, z * 4)))
        return (rx * x * q, ry * y * q, max(-.1, h * z * q) if v > 0 else -.1)
    surf(f, seg, rows, mat, wrap=True, smooth=sm)


def leaf(L, w, mat='leaf_lime', droop=.5, lift=.5, fine=6, th=.02, cup=.25):
    """一片大叶子：从原点往 -Y 伸出去 L，先抬后垂"""
    pts = [(-L * t, L * (lift * t - (lift + droop) * t * t)) for t in [i / fine for i in range(fine + 1)]]
    petal(pts, lambda t: w * (sin(min(1, t * 1.12 + .06) * pi) ** .75) * (1 - .25 * t), mat, th, cup)


def bamboo(h, r=.12, mat='timber_honey', seg=9, gap=.75):
    """竹节杆，底在 0"""
    n = max(1, round(h / gap))
    pr = []
    for i in range(n):
        z0, z1 = h * i / n, h * (i + 1) / n
        pr += [(r * 1.18, z0), (r * 1.18, z0 + .05), (r * .94, z0 + .1), (r * .96, z1 - .02)]
    lathe([(0, 0)] + pr + [(0, h)], mat, seg, 40)


def lantern(r=.2, mat='bulb_warm', frame='timber_dark', drop=.35):
    """挂灯，原点在挂绳顶"""
    rod((0, 0, 0), (0, 0, -drop), .015, 'cord_cream', 5)
    with at(0, 0, -drop - r):
        lathe([(r * .55, -r), (r * .95, -r * .45), (r, 0), (r * .95, r * .45), (r * .55, r)], mat, 10, 70)
        for z in (-r, r):
            lathe([(0, z - .03), (r * .66, z - .03), (r * .66, z + .03), (0, z + .03)], frame, 10)
        for _ in around(5):
            tube([(0, -r * .58, -r), (0, -r * 1.02, -r * .4), (0, -r * 1.05, r * .1), (0, -r * .58, r)], .016, frame, 4)


def board(s, w, h, size, wood='timber_honey', ink='paint_red', edge='timber_dark', dz=None, depth=.1):
    """木招牌，正面 -Y，中心在原点"""
    j = [random.uniform(-.05, .05) for _ in range(6)]
    prism([(-w / 2 - .06, -h / 2 + j[0]), (0, -h / 2 + j[1]), (w / 2 + .04, -h / 2 + j[2]), (w / 2 + .12, j[3]), (w / 2, h / 2 + j[4]), (-w / 2, h / 2 + j[5]), (-w / 2 - .1, 0)], 0, .14, wood, .03)
    for z in (-h / 2 + .1, h / 2 - .1):
        rod((-w / 2 - .12, -.02, z), (w / 2 + .12, -.02, z), .05, edge, 6)
    with at(0, 0, -size * .4 if dz is None else dz):
        text(s, size, ink, depth, .014, y=-.05)


def chili(L=1.0, r=.2, mat='paint_red', stem='paint_green', bend=.35, seg=10):
    """一根辣椒：柄在原点，往 -Z 垂下去 L，尖往 -Y 弯"""
    n = 8
    pts = [(0, -bend * L * t ** 2.2, -L * t) for t in [i / n for i in range(n + 1)]]
    tube(pts, lambda t: max(.006, r * (min(1, .55 + t * 3) if t < .15 else (1 - ((t - .15) / .85) ** 1.7) ** .8)), mat, seg, smooth=80)
    with at(0, 0, -.02 * L):
        calyx(r * 1.05, r * .55, stem, 5, stem=L * .22, th=r * .16, fine=3, sides=5)


def veg_face(gap, y, z, eye=.09, grin=.16):
    with at(0, y, z):
        for s in (-1, 1):
            with at(s * gap, 0, 0):
                sphere(eye, 'eye_black', 10, 6)
                with at(eye * .3, -eye * .8, eye * .35):
                    sphere(eye * .28, 'paint_white', 6, 4)
        tube([(grin * t, -.01 + .02 * t * t, -gap * .75 - grin * .55 * (1 - t * t)) for t in [i / 4 - 1 for i in range(9)]], eye * .28, 'thread_black', 5)
