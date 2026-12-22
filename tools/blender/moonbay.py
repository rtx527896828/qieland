"""月光湾路边的件：广场中间的弯月亮（小茄子躺在里头打盹）、夜里才亮的月光花、蘑菇灯。"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from isles_kit import *


def star(r, mat='bulb_yellow'):
    n = 10
    P = [((r if i % 2 == 0 else r * .48) * sin(tau * i / n), (r if i % 2 == 0 else r * .48) * cos(tau * i / n)) for i in range(n)]
    raw([(x, 0, z) for x, z in P] + [(0, -r * .38, 0), (0, r * .38, 0)], [(i, (i + 1) % n, n) for i in range(n)] + [((i + 1) % n, i, n + 1) for i in range(n)], mat, 20)


@ride('moon_dial', edge=3)
def moon_dial():
    """弯月亮：高 8 米，朝 -Y。底下一圈星座铺地和坐得下人的矮台"""
    lathe([(3.6, -.4), (3.6, .28), (3.45, .36), (2.5, .36), (2.4, .62), (2.25, .7), (0, .7)], 'stone_grey', 44, 40)
    with at(0, 0, .37):
        torus(3.0, .06, 'metal_gold', 44, 6)
    for i in range(12):
        with at(rz=30 * i), at(0, -3.02, .37), at(rx=-90):
            star(.2, 'metal_gold')
    lathe([(1.25, .7), (1.1, .95), (.62, 1.15), (.5, 1.5), (.66, 1.7), (.7, 1.8), (0, 1.82)], 'metal_gold', 26, 50)
    # 月牙：外圆减内圆，截面鼓鼓的
    c = Vector((0, 0, 4.9))
    n = 34
    rings = []
    for i in range(n + 1):
        t = i / n
        a = radians(-52 - 256 * t)                         # 开口朝右上
        w = max(.02, .95 * sin(pi * t) ** .75)
        d = Vector((cos(a), 0, sin(a)))
        rings.append((c + d * (3.15 - w), d, w))
    def f(u, v):
        x = v * n
        i = min(n - 1, int(x))
        k = x - i
        p, d, w = rings[i][0].lerp(rings[i + 1][0], k), rings[i][1].lerp(rings[i + 1][1], k), rings[i][2] + (rings[i + 1][2] - rings[i][2]) * k
        q = tau * u
        return p + d * (w * cos(q)) + Vector((0, 1, 0)) * (w * .62 * sin(q))
    surf(f, 16, 68, 'moon_glow', wrap=True, smooth=80, flip=True)
    # 月亮的脸：闭着的眼睛、腮红、笑
    for x, z in ((-2.56, 5.32), (-1.86, 5.16)):
        tube([(x + .19 * q, -.575, z + .02 + .1 * q * q - .1) for q in (-1, -.5, 0, .5, 1)], .035, 'thread_black', 5)
    with at(-2.68, -.47, 4.86), at(s=(1, .3, .7)):
        sphere(.2, 'paint_pink', 10, 7)
    tube([(-2.16 + .22 * q, -.6, 4.62 + .1 * q * q) for q in (-1, -.5, 0, .5, 1)], .035, 'thread_black', 5)
    # 躺在弯里打盹的小茄子，盖着毯子
    with at(.15, 0, 3.05, ry=62):
        lathe([(0, -.5), (.36, -.4), (.5, -.08), (.45, .32), (.29, .8), (.18, 1.05), (0, 1.1)], 'cord_aubergine', 22, 70)
        with at(0, 0, 1.0):
            calyx(.3, .2, 'plush_leaf', 5, stem=.32, th=.05, fine=3, sides=6)
        for s in (-1, 1):
            tube([(s * .15 + .07 * q, -.47, .32 - .04 * (1 - q * q)) for q in (-1, 0, 1)], .018, 'thread_black', 4)
    with at(.02, -.02, 2.86, ry=62):
        lathe([(.55, -.36), (.6, -.05), (.52, .2), (.48, .2)], 'canvas_red', 20, 60)
    # 挂在尖上的星星
    tip = c + Vector((cos(radians(52)), 0, sin(radians(52)))) * 3.1
    for x, y0, L, r in ((tip.x - .02, tip.z - .1, 1.5, .34), (tip.x - .75, tip.z + .22, 1.0, .24)):
        rod((x, 0, y0), (x, 0, y0 - L), .018, 'metal_gold', 5)
        with at(x, 0, y0 - L - r * .8):
            star(r)
    light(-.4, -2.6, 4.6, '#ffe2a0', 12)


@ride('moonflower', edge=1.6, ao=1)
def moonflower():
    """月光花：三枝，花心夜里发亮"""
    for a, h, r in ((0, 1.15, .3), (130, .85, .24), (245, .62, .2)):
        with at(rz=a):
            top = Vector((0, -.3 * h, h))
            tube(catmull([(0, 0, -.1), (0, -.02, h * .5), top], 4), .022, 'leaf_lime', 5)
            with at(top.x, top.y, top.z, rx=38):
                for i in range(6):
                    with at(rz=60 * i):
                        petal([(-.02, 0), (-r * .55, r * .42), (-r * 1.05, r * .36)], lambda t: r * .46 * sin((t * .85 + .12) * pi), 'paint_lilac', .02)
                with at(0, 0, r * .16):
                    sphere(r * .3, 'moon_glow', 9, 6)
            petal([(-.04, .02), (-.28, .2), (-.5, .05)], lambda t: .11 * sin((t * .9 + .1) * pi), 'leaf_lime', .02)


@ride('mushlamp', edge=2, ao=1)
def mushlamp():
    """蘑菇灯：两朵，高的一朵两米三，伞盖底下亮"""
    for x, y, h, r, m in ((0, 0, 2.05, .62, 'paint_aubergine'), (.5, -.22, 1.05, .38, 'paint_teal')):
        with at(x, y, 0):
            lathe([(.2 * r / .5, -.2), (.17 * r / .5, .15), (.11 * r / .5, h * .5), (.14 * r / .5, h - .05), (0, h)], 'paint_cream', 12, 70)
            with at(0, 0, h - .1):
                lathe([(r * .92, .02), (r, .08), (r * .9, r * .42), (r * .55, r * .72), (0, r * .84)], m, 20, 80)
                lathe([(0, .1), (r * .5, .05), (r * .92, .02)], 'moon_glow', 20, 70)
                for i in range(6):
                    with at(rz=60 * i + 20), at(0, -r * .84, r * .46):
                        dot(r * .09, 'moon_glow')
    light(0, -.3, 1.7, '#ffdca0', 6)


main()
