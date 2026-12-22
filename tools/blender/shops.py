"""主街八间店面，每间宽 14（x −7…7）、深 10（y 0…10），正面朝 −Y。
前半是部件：墙（带洞）、窗、橱窗、门、线脚、雨篷、屋面、老虎窗、招牌、货架和货；后半是八间店。
两边要和邻居无缝挨着：x 超出 ±7 的东西只许有街面上的小件，屋面和线脚都收在 ±7 以内。"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from mathutils.geometry import delaunay_2d_cdt
import kit

TH = .35   # 墙厚
FL = .3    # 店内地面高（门口两级台阶）
G = 4.1    # 一层墙顶


# ---------- 粗细：货架上的小货离得远，段数按 LOD 打折 ----------
LOD = [1]


@contextmanager
def lod(k):
    LOD.append(k)
    yield
    LOD.pop()


def _n(n, lo):
    return max(min(n, lo), round(n * LOD[-1]))


def lathe(prof, mat, seg=24, smooth=35, sweep=360, wob=None):
    kit.lathe(prof, mat, seg if wob else _n(seg, 6), smooth, sweep, wob)


def cyl(r, z0, z1, mat, seg=20, r2=None, ch=.01, caps=True):
    kit.cyl(r, z0, z1, mat, _n(seg, 6), r2, ch, caps) if LOD[-1] > .6 else kit.lathe([(r, z0), (r2 or r, z1), (0, z1)], mat, _n(seg, 6))


def sphere(r, mat, seg=20, rings=12, sq=(1, 1, 1)):
    kit.sphere(r, mat, _n(seg, 5), _n(rings, 4 if rings > 4 else 3), sq)


def torus(R, r, mat, seg=32, sides=10, sweep=360):
    kit.torus(R, r, mat, _n(seg, 8), _n(sides, 4), sweep)


def tube(pts, r, mat, sides=8, closed=False, caps=True, smooth=60):
    kit.tube(pts, r, mat, _n(sides, 4), closed, caps, smooth)


def box(lo, hi, mat, ch=.02):
    kit.box(lo, hi, mat, ch if LOD[-1] > .6 else 0)


def cbox(w, d, h, mat, ch=.02, z=0):
    box((-w / 2, -d / 2, z), (w / 2, d / 2, z + h), mat, ch)


def sign(s, size, mat, gap=.16, depth=.05):
    """店名：一个字一个字排开（gap = 字距 / 字高），看不见的背面去掉"""
    st = size * (1 + gap)
    for i, c in enumerate(s):
        b, n0 = len(F), len(F)
        with at((i - (len(s) - 1) / 2) * st, 0, 0):
            text(c, size, mat, depth, .009 if len(s) < 5 and s != '糖果铺' else 0)
            back = (kit._m[-1].to_3x3() @ Vector((0, 1, 0))).normalized()
        for k in range(len(F) - 1, b - 1, -1):
            f = F[k]
            nn = sum(((V[f[j]] - V[f[0]]).cross(V[f[j + 1]] - V[f[0]]) for j in range(1, len(f) - 1)), Vector())
            if nn.length < 1e-12 or nn.normalized().dot(back) > .3:
                del F[k], FM[k], FS[k]


# ---------- 平面图形 ----------
def opening(w, h, kind='flat', x=0, z=0, n=12):
    """门窗洞的轮廓（逆时针，从左下角起）。kind：flat 平、seg 微拱、round 半圆、point 尖拱、circle 圆窗（h 不用，z 是圆心）"""
    r = w / 2
    if kind == 'circle':
        return [(x + r * sin(tau * i / (n * 2)), z - r * cos(tau * i / (n * 2))) for i in range(n * 2)]
    if kind == 'flat':
        top = [(r, h), (-r, h)]
    elif kind == 'seg':
        k = w * .16
        top = [(r * cos(pi * i / n), h - k + k * sin(pi * i / n) ** .8) for i in range(n + 1)]
    elif kind == 'round':
        top = [(r * cos(pi * i / n), h - r + r * sin(pi * i / n)) for i in range(n + 1)]
    else:
        q = r * .62
        top = [(r * cos(pi * i / n), h - r - q + r * sin(pi * i / n) + q * (1 - abs(cos(pi * i / n))) ** 1.3) for i in range(n + 1)]
    return [(x - r, z), (x + r, z)] + [(x + a, z + b) for a, b in top]


def inside(p, poly):
    c = False
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        if (y0 > p[1]) != (y1 > p[1]) and p[0] < (x1 - x0) * (p[1] - y0) / (y1 - y0) + x0:
            c = not c
    return c


def seg_dist(p, poly):
    d = 9e9
    for a, b in zip(poly, poly[1:] + poly[:1]):
        a, b, q = Vector(a), Vector(b), Vector(p)
        t = max(0, min(1, (q - a).dot(b - a) / max(1e-9, (b - a).length_squared)))
        d = min(d, (a + (b - a) * t - q).length)
    return d


def wall(outer, holes, y0, y1, mat, back=False, step=1.5):
    """带任意洞的厚墙：outer、holes 都是逆时针的 (x, z)。洞壁自带，背面默认不要"""
    loops = [outer] + list(holes)
    pts, edges = [], []
    for l in loops:
        b = len(pts)
        pts += [Vector(p) for p in l]
        edges += [(b + i, b + (i + 1) % len(l)) for i in range(len(l))]
    xs, zs = [p[0] for p in outer], [p[1] for p in outer]
    nx, nz = max(1, round((max(xs) - min(xs)) / step)), max(1, round((max(zs) - min(zs)) / step))
    for i in range(1, nx):
        for j in range(1, nz):
            p = (min(xs) + (max(xs) - min(xs)) * i / nx, min(zs) + (max(zs) - min(zs)) * j / nz)
            if inside(p, outer) and not any(inside(p, h) for h in holes) and min(seg_dist(p, l) for l in loops) > step * .3:
                pts.append(Vector(p))
    for h in holes:
        c = Vector((sum(p[0] for p in h) / len(h), sum(p[1] for p in h) / len(h)))
        w2, h2 = max(abs(p[0] - c.x) for p in h), max(abs(p[1] - c.y) for p in h)
        for i in range(-2, 3):
            for j in range(-2, 3):
                if max(abs(i), abs(j)) == 2:
                    p = (c.x + (w2 + .42) * i / 2, c.y + (h2 + .42) * j / 2)
                    if inside(p, outer) and not any(inside(p, q) for q in holes) and min(seg_dist(p, l) for l in loops) > .2:
                        pts.append(Vector(p))
    v, _, f, *_ = delaunay_2d_cdt(pts, edges, [], 0, 1e-5)
    keep = []
    for t in f:
        c = [sum(v[i][k] for i in t) / len(t) for k in (0, 1)]
        if inside(c, outer) and not any(inside(c, h) for h in holes):
            keep.append(tuple(t))
    raw([(p.x, y0, p.y) for p in v], keep, mat, 25)
    if back:
        raw([(p.x, y1, p.y) for p in v], [t[::-1] for t in keep], mat, 25)
    for k, l in enumerate(loops):
        n = len(l)
        q = [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
        raw([(x, y0, z) for x, z in l] + [(x, y1, z) for x, z in l], q if k == 0 else [a[::-1] for a in q], mat, 25)


def ring(o, n, y0, y1, mat, bottom=True):
    """两圈点数相同的轮廓之间的框：o 外圈、n 内圈（逆时针）"""
    k = len(o)
    vs = [(x, y, z) for l, y in ((o, y0), (o, y1), (n, y0), (n, y1)) for x, z in l]
    fs = []
    for i in range(0 if bottom else 1, k):
        j = (i + 1) % k
        fs += [(i, j, 2 * k + j, 2 * k + i), (i, k + i, k + j, j), (2 * k + i, 2 * k + j, 3 * k + j, 3 * k + i)]
    raw(vs, fs, mat, 25)


def grow(w, h, kind, x, z, t, bottom):
    if kind == 'circle':
        return opening(w + 2 * t, 0, kind, x, z)
    return opening(w + 2 * t, h + t + (t if bottom else 0), kind, x, z - (t if bottom else 0))


def strip(pts, t, y0, y1, mat, smooth=40):
    """沿 (x, z) 折线的一条厚边：往前进方向的左手边长出 t。从右往左走 = 往上长（压顶），t 取负 = 往下长"""
    n, L = len(pts), []
    for i, p in enumerate(pts):
        a, b = Vector(pts[max(0, i - 1)]), Vector(pts[min(n - 1, i + 1)])
        p = Vector(p)
        d0 = (p - a).normalized() if i else (b - p).normalized()
        d1 = (b - p).normalized() if i < n - 1 else d0
        m = Vector((d0.y + d1.y, -d0.x - d1.x)) * .5
        m = m / max(.35, m.length_squared) if m.length > 1e-6 else m
        q = p + m * t
        L.append([(p.x, y0, p.y), (p.x, y1, p.y), (q.x, y1, q.y), (q.x, y0, q.y)])
    # 面的朝向由体积定
    v = sum(((Vector(a[1]) - Vector(a[0])).cross(Vector(a[2]) - Vector(a[0]))).dot(Vector(b[0]) - Vector(a[0])) for a, b in zip(L, L[1:]))
    loft(L if v > 0 else [l[::-1] for l in L], mat, smooth=smooth)


def mould(prof, x0, x1, mat, smooth=30):
    """线脚：(y, z) 截面沿 x 拉"""
    a = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(prof, prof[1:] + prof[:1]))
    if a < 0:
        prof = prof[::-1]
    k = max(1, round((x1 - x0) / 2.5))
    loft([[(x0 + (x1 - x0) * i / k, y, z) for y, z in prof] for i in range(k + 1)], mat, smooth=smooth)


def cornice(x0, x1, z, mat='trim_cream', out=.4, h=.5, dent=0, y=0):
    """檐口线脚：z 是顶高；dent = 齿饰的间距（0 = 不要）"""
    e = y + .05
    mould([(e, z), (y - out, z), (y - out, z - h * .16), (y - out * .84, z - h * .24), (y - out * .74, z - h * .42), (y - out * .42, z - h * .56), (y - out * .4, z - h * .72), (y - out * .16, z - h * .8), (y - out * .16, z - h), (e, z - h)], x0, x1, mat)
    if dent:
        n = int((x1 - x0) / dent)
        for i in range(n):
            x = x0 + (i + .5) * (x1 - x0) / n
            box((x - dent * .25, y - out * .66, z - h * .98), (x + dent * .25, y - out * .1, z - h * .58), mat, 0)


def band(x0, x1, z, h, mat='trim_cream', out=.08, y=0):
    mould([(y + .05, z), (y - out, z), (y - out - .02, z + .03), (y - out - .02, z + h - .03), (y - out, z + h), (y + .05, z + h)], x0, x1, mat)


def pilaster(x, z0, z1, w=.5, out=.14, mat='trim_cream', y=0):
    box((x - w / 2, y - out, z0), (x + w / 2, y + .05, z1), mat, .025)
    for z, h, k in ((z0, .35, .06), (z1 - .3, .12, .05), (z1 - .16, .16, .1)):
        box((x - w / 2 - k, y - out - k, z), (x + w / 2 + k, y + .05, z + h), mat, .03)
    box((x - w * .28, y - out - .025, z0 + .6), (x + w * .28, y - out + .02, z1 - .55), mat, .02)


# ---------- 门窗 ----------
class Front:
    """一面墙：先摆窗和门（记下洞），最后 done() 把墙做出来"""
    def __init__(self, y=0):
        self.y, self.holes = y, []

    def trim(self, x, z, w, h, kind, mat, t=.16, bottom=False, key=False):
        y = self.y
        o, n = grow(w, h, kind, x, z, t, bottom), opening(w, h, kind, x, z)
        ring(o, n, y - .07, y + .04, mat, bottom or kind == 'circle')
        o2 = grow(w, h, kind, x, z, t * .42, bottom)
        ring(o2, n, y - .11, y + .04, mat, bottom or kind == 'circle')
        if key:
            top = z + (w / 2 if kind == 'circle' else h)
            prism([(x - .09, top - .06), (x + .09, top - .06), (x + .14, top + t + .1), (x - .14, top + t + .1)], y - .16, y + .02, mat, .015)

    def glaze(self, x, z, w, h, kind, frame, cols, rows, y, t=.07, pane='glass_window'):
        """窗扇：框、格条、玻璃（pane = None 时敞着，看得见里面）"""
        o = opening(w, h, kind, x, z)
        n = opening(w - 2 * t, 0, kind, x, z) if kind == 'circle' else opening(w - 2 * t, h - 2 * t, kind, x, z + t)
        ring(o, n, y, y + .09, frame)
        def span(px):
            zs = []
            for (x0, z0), (x1, z1) in zip(n, n[1:] + n[:1]):
                if (x0 - px) * (x1 - px) <= 0 and abs(x1 - x0) > 1e-6:
                    zs.append(z0 + (z1 - z0) * (px - x0) / (x1 - x0))
            return min(zs), max(zs)
        for i in range(1, cols):
            px = x - w / 2 + w * i / cols
            a, b = span(px + 1e-4)
            box((px - .022, y + .02, a - .01), (px + .022, y + .08, b + .01), frame, .006)
        zs = rows if isinstance(rows, (list, tuple)) else [i / rows for i in range(1, rows)]
        for k in zs:
            pz = (z - w / 2 + w * k) if kind == 'circle' else z + h * k
            xs = []
            for (x0, z0), (x1, z1) in zip(n, n[1:] + n[:1]):
                if (z0 - pz) * (z1 - pz) <= 0 and abs(z1 - z0) > 1e-6:
                    xs.append(x0 + (x1 - x0) * (pz - z0) / (z1 - z0))
            box((min(xs) - .01, y + .025, pz - .022), (max(xs) + .01, y + .075, pz + .022), frame, .006)
        if pane:
            raw([(px, y + .06, pz) for px, pz in n], [tuple(range(len(n)))], pane)

    def win(self, x, z, w, h, kind='flat', trim='trim_cream', frame='timber_white', cols=2, rows=3, t=.15, key=False, sill=True, shut=None, flowers=None):
        y = self.y
        self.holes.append(opening(w, h, kind, x, z))
        self.trim(x, z, w, h, kind, trim, t, key=key)
        self.glaze(x, z, w, h, kind, frame, cols, rows, y + .15)
        if sill and kind != 'circle':
            box((x - w / 2 - t - .08, y - .2, z - .13), (x + w / 2 + t + .08, y + .17, z), trim, .025)
            for s in (-1, 1):
                box((x + s * (w / 2 - .02) - .06, y - .13, z - .3), (x + s * (w / 2 - .02) + .06, y + .02, z - .12), trim, .03)
        if shut:
            sw = w * .5
            hh = h if kind == 'flat' else h - w * .3
            for s in (-1, 1):
                cx = x + s * (w / 2 + t + sw / 2 + .02)
                box((cx - sw / 2, y - .07, z), (cx + sw / 2, y - .01, z + hh), shut, .012)
                for a, b in ((.1, .46), (.54, .92)):
                    box((cx - sw * .34, y - .095, z + hh * a), (cx + sw * .34, y - .06, z + hh * b), shut, .02)
        if flowers:
            flowerbox(x, y - .2, z - .02, w + .1, flowers)

    def show(self, x, z, w, h, kind='flat', frame='timber_aubergine', trim=None, cols=3, top=.76, panel=True, t=.09):
        """橱窗：敞着的大窗，上面一排小气窗，窗下有木裙板"""
        y = self.y
        self.holes.append(opening(w, h, kind, x, z))
        if trim:
            self.trim(x, z, w, h, kind, trim, .18, key=kind != 'flat')
        self.glaze(x, z, w, h, kind, frame, cols, [top] if top else [], y + .1, t, None)
        box((x - w / 2 - .12, y - .16, z - .12), (x + w / 2 + .12, y + .2, z), frame, .025)
        if panel:
            box((x - w / 2 - .06, y - .06, .32), (x + w / 2 + .06, y + .05, z - .1), frame, .02)
            for i in range(cols):
                a = x - w / 2 + w * i / cols
                box((a + .09, y - .1, .44), (a + w / cols - .09, y - .03, z - .22), frame, .03)
        # 窗台里的展台
        box((x - w / 2, y + .2, z - .1), (x + w / 2, y + .95, z + .02), 'timber_honey', .015)

    def door(self, x, w=1.7, h=3.0, kind='round', frame='timber_aubergine', trim='trim_cream', leaves=2, step='trim_grey', open_=False):
        y, z = self.y, FL
        self.holes.append(opening(w, h, kind, x, z))
        self.trim(x, z, w, h, kind, trim, .2, key=True)
        spring = h - (w / 2 if kind == 'round' else w * .16 if kind == 'seg' else w * .81 if kind == 'point' else .4)
        self.glaze(x, z, w, h, kind, frame, 1, [], y + .16, .08, None)
        box((x - w / 2, y + .14, z + spring - .06), (x + w / 2, y + .3, z + spring + .06), frame, .015)
        n = [p for p in opening(w - .16, h - .16, kind, x, z + .08)]
        raw([(a, y + .24, max(b, z + spring)) for a, b in n], [tuple(range(len(n)))], 'glass_window')
        lw = (w - .16) / leaves
        for i in range(leaves):
            a = x - w / 2 + .08 + lw * i
            b, c = a + lw - .012, z + spring - .07
            box((a, y + .2, z + .01), (b, y + .27, c), frame, .012)
            box((a + lw * .16, y + .165, z + .16), (b - lw * .16, y + .22, z + .8), frame, .035)
            ring([(a + lw * .13, z + .92), (b - lw * .13, z + .92), (b - lw * .13, c - .12), (a + lw * .13, c - .12)], [(a + lw * .2, z + .99), (b - lw * .2, z + .99), (b - lw * .2, c - .19), (a + lw * .2, c - .19)], y + .165, y + .22, frame)
            raw([(a + lw * .16, y + .192, z + .95), (b - lw * .16, y + .192, z + .95), (b - lw * .16, y + .192, c - .15), (a + lw * .16, y + .192, c - .15)], [(0, 1, 2, 3)], 'glass_window')
            hx = b - lw * .09 if i == 0 else a + lw * .07
            rod((hx, y + .13, z + .85), (hx, y + .13, z + 1.25), .02, 'metal_gold', 8)
            for q in (.88, 1.22):
                rod((hx, y + .13, z + q), (hx, y + .21, z + q), .014, 'metal_gold', 6)
        for k, d in ((0, .95), (1, .5)):
            box((x - w / 2 - .5 + k * .18, y - d, 0 if k == 0 else .13), (x + w / 2 + .5 - k * .18, y + .3, .15 + k * .15), step, .03)

    def done(self, outer, mat, back=False):
        wall(outer, self.holes, self.y, self.y + TH, mat, back)
        self.holes = []


def rect(x0, z0, x1, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


# ---------- 花草 ----------
def puff(r, mat, seg=8, rings=5, k=.18, sq=(1, 1, .85)):
    """一团叶子或花：表面有起伏的球"""
    o = Vector((random.random() * 9, random.random() * 9, random.random() * 9))
    vs, fs = [], []
    for i in range(rings + 1):
        for j in range(seg):
            a, b = pi * i / rings, tau * (j + .5 * (i % 2)) / seg
            d = Vector((sin(a) * sin(b), -sin(a) * cos(b), -cos(a)))
            d *= r * (1 + k * noise.noise(d * 2.3 + o) * 2)
            vs.append((d.x * sq[0], d.y * sq[1], d.z * sq[2]))
    fs = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(1, rings - 1) for j in range(seg)]
    fs += [tuple(range(seg, 2 * seg))[::-1], tuple(range((rings - 1) * seg, rings * seg))]
    raw(vs, fs, mat, 80)


def flowerbox(x, y, z, w, blooms, box_mat='timber_white'):
    box((x - w / 2, y - .26, z), (x + w / 2, y + .02, z + .22), box_mat, .02)
    n = max(3, round(w / .2))
    for i in range(n):
        px = x - w / 2 + w * (i + .5) / n
        with at(px, y - .13, z + .24):
            puff(random.uniform(.12, .17), 'leaf_hedge', 7, 4)
        with at(px + random.uniform(-.04, .04), y - .17 + random.uniform(-.05, .05), z + .36 + random.uniform(0, .07)):
            puff(random.uniform(.07, .125), random.choice(blooms), 6, 4)
        if random.random() < .55:
            with at(px, y - .27, z + random.uniform(.06, .18)):
                puff(random.uniform(.07, .11), 'leaf_lime' if random.random() < .6 else random.choice(blooms), 6, 4, sq=(1, .6, random.uniform(1, 1.7)))


def garland(pts, step, r, blooms, leaf='leaf_hedge', jit=.08):
    """沿折线爬的花藤"""
    for i, p in enumerate(resample(pts, step)):
        with at(p.x + random.uniform(-jit, jit), p.y - r * .3, p.z + random.uniform(-jit, jit)):
            puff(r * random.uniform(.8, 1.2), leaf if i % 4 else 'leaf_lime', 7, 4, sq=(1, .7, 1))
            for _ in range(2):
                with at(random.uniform(-r, r) * .8, -r * .55, random.uniform(-r, r) * .8):
                    puff(r * random.uniform(.35, .55), random.choice(blooms), 6, 4)


def bucket(bloom, r=.2, h=.32, mat='metal_steel'):
    lathe([(r * .72, 0), (r, h), (r * 1.06, h + .02), (0, h - .04)], mat, 10)
    for i in range(7) if LOD[-1] > .6 else (0, 2, 4, 6):
        a, q = tau * i / 6, r * .75 if i < 6 else 0
        with at(q * cos(a), q * sin(a), h + .1 + (.12 if i == 6 else random.uniform(0, .05))):
            puff(r * random.uniform(.44, .58), bloom if i % 3 else 'leaf_lime', 6, 4 if LOD[-1] > .6 else 3)


# ---------- 雨篷、招牌 ----------
def awning(x, w, z, A, B, out=1.3, drop=.55, n=None, val=.26, y=0, arms=True):
    """条纹布篷：n 条，前沿垂着扇贝边"""
    n = n or max(5, round(w / .42)) | 1
    sw = w / n
    pf = [(-.02, z), (-out * .34, z - drop * .26), (-out * .68, z - drop * .6), (-out, z - drop)]
    for i in range(n):
        m = A if i % 2 == 0 else B
        a, b = x - w / 2 + sw * i, x - w / 2 + sw * (i + 1)
        top = [(xx, y + yy, zz) for yy, zz in pf for xx in (a, b)]
        bot = [(p[0], p[1], p[2] - .03) for p in top]
        raw(top, [(2 * k + 1, 2 * k, 2 * k + 2, 2 * k + 3) for k in range(3)], m, 60)
        raw(bot, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(3)], m, 60)
        zz = z - drop
        fl = [(a + sw / 2 - sw / 2 * cos(pi * q / 6), zz - val * (.55 + .45 * sin(pi * q / 6))) for q in range(7)]
        prism(fl + [(b, zz), (a, zz)], y - out - .012, y - out + .012, m)
    for s in (-1, 1):
        e = x + s * w / 2
        side = [(y - .02, z - .03), (y - out, z - drop - .03), (y - out, z - drop - val * .5), (y - .02, z - drop - val * .5)]
        for q in (-1, 1):
            f = [(e + q * .006, a, b) for a, b in side]
            raw(f, [(0, 1, 2, 3) if q < 0 else (3, 2, 1, 0)], A)
        if arms:
            rod((e - s * .06, y, z - drop - .5), (e - s * .06, y - out + .03, z - drop - .03), .02, 'metal_iron', 6)
    rod((x - w / 2 - .03, y - out, z - drop), (x + w / 2 + .03, y - out, z - drop), .025, 'metal_iron', 6)
    mould([(y - .1, z - .06), (y - .1, z + .05), (y + .02, z + .08), (y + .02, z - .06)], x - w / 2 - .04, x + w / 2 + .04, 'trim_white')


def dome_awning(x, w, z, A, B, h=None, out=None, n=9, val=.22, y=0):
    """半个瓜形的篷：宽 w，从墙上鼓出来"""
    r, h, out = w / 2, h or w * .42, out or w * .5
    K = 5
    def pt(i, k, d=0):
        a, e = pi * i / n, pi / 2 * k / K
        c = cos(e)
        return (x - (r - d) * cos(a) * c, y - (out - d) * sin(a) * c, z + (h - d) * sin(e))
    for i in range(n):
        m = A if i % 2 == 0 else B
        for d, flip in ((0, 0), (.03, 1)):
            vs = [pt(i + q / 2, k, d) for k in range(K + 1) for q in range(3)]
            fs = [(k * 3 + q, k * 3 + q + 1, k * 3 + q + 4, k * 3 + q + 3) for k in range(K) for q in range(2)]
            raw(vs, [f[::-1] for f in fs] if flip else fs, m, 60)
        a, b = Vector(pt(i, 0)), Vector(pt(i + 1, 0))
        N = 6
        up = [a.lerp(b, q / N) for q in range(N + 1)]
        dn = [p - Vector((0, 0, val * (.5 + .5 * sin(pi * q / N)))) for q, p in enumerate(up)]
        nrm = (b - a).cross(Vector((0, 0, 1))).normalized() * .01
        vs = [p + nrm for p in up + dn] + [p - nrm for p in up + dn]
        M = N + 1
        fs = [(M + q, M + q + 1, q + 1, q) for q in range(N)]
        raw(vs, fs + [tuple(j + 2 * M for j in f)[::-1] for f in fs], m, 60)
    tube([pt(i / 2, 0) for i in range(2 * n + 1)], .022, 'metal_iron', 6)


def fascia(s, x, z, w, h, mat, ink='metal_gold', size=None, y=0, edge='metal_gold', out=.14, gap=.16):
    """店名板：一块镶边的长匾加立体字"""
    box((x - w / 2, y - out, z), (x + w / 2, y + .03, z + h), mat, .03)
    ring(rect(x - w / 2 + .05, z + .05, x + w / 2 - .05, z + h - .05), rect(x - w / 2 + .1, z + .1, x + w / 2 - .1, z + h - .1), y - out - .025, y - out + .02, edge)
    size = size or h * .68
    with at(x, y - out - .02, z + h / 2 - size * .37):
        sign(s, size, ink, gap)


def hang(x, z, draw, r=.5, back='paint_cream', rim='metal_gold', y=0, out=1.15):
    """挑出来的铁艺招牌：圆牌垂直于墙，走在街上两边都看得见；draw() 在牌面坐标里画图案（正面 −Y）"""
    c = y - out * .62
    with at(x, 0, z):
        rod((0, y + .02, .42), (0, y - out, .42), .028, 'metal_iron', 8)
        tube(catmull([(0, y, -.25), (0, y - .1, .05), (0, y - .34, .24), (0, y - .6, .3), (0, y - .72, .16), (0, y - .58, .08), (0, y - .5, .18)], 4), .02, 'metal_iron', 6)
        with at(0, y, .1):
            box((-.06, -.03, -.45), (.06, .02, .45), 'metal_iron', .015)
        with at(0, y - out, .42):
            sphere(.055, 'metal_gold', 8, 6)
        for q in (-.24, .24):
            rod((0, c + q, .42), (0, c + q, .14), .012, 'metal_iron', 5)
        with at(0, c, .2 - r):
            with at(rz=90):
                with at(rx=90):
                    cyl(r, -.04, .04, back, 24)
                    for s in (-1, 1):
                        with at(0, 0, s * .035):
                            torus(r * .95, .035, rim, 24, 5)
                for q in (0, 180):
                    with at(rz=q), at(0, -.05, 0):
                        draw()


# ---------- 屋面 ----------
def slope(a, b, c, d, mat, t=.14, edge=None):
    """一片屋面：四个角从外面看逆时针（a、b 是檐口左右），往里厚 t"""
    q = [Vector(p) for p in (a, b, c, d)]
    n = (q[1] - q[0]).cross(q[3] - q[0]).normalized() * t
    vs = q + [p - n for p in q]
    raw(vs, [(0, 1, 2, 3), (7, 6, 5, 4)], mat)
    raw(vs, [(4, 5, 1, 0), (5, 6, 2, 1), (6, 7, 3, 2), (7, 4, 0, 3)], edge or mat)


def ridge(a, b, r, mat, step=.45):
    """屋脊瓦：一节压一节"""
    a, b = Vector(a), Vector(b)
    n = max(1, round((b - a).length / step))
    for i in range(n):
        tube([a.lerp(b, i / n), a.lerp(b, (i + 1.12) / n)], lambda t: r * (1.12 - .2 * t), mat, 8, smooth=50)


def gutter(x0, x1, y, z, mat='metal_copper'):
    mould([(y, z), (y - .02, z - .1), (y - .08, z - .15), (y - .15, z - .1), (y - .17, z), (y - .14, z), (y - .08, z - .1), (y - .03, z)], x0, x1, mat, 60)


def chimney(x, y, z0, z1, w=1.0, d=.8, mat='stone_rose', pots=2):
    with at(x, y, 0):
        box((-w / 2, -d / 2, z0), (w / 2, d / 2, z1), mat, .03)
        box((-w / 2 - .08, -d / 2 - .08, z1 - .5), (w / 2 + .08, d / 2 + .08, z1 - .36), 'trim_cream', .03)
        box((-w / 2 - .12, -d / 2 - .12, z1 - .02), (w / 2 + .12, d / 2 + .12, z1 + .14), 'trim_cream', .04)
        for i in range(pots):
            with at((i - (pots - 1) / 2) * w / pots, 0, z1 + .12):
                lathe([(.17, 0), (.14, .1), (.12, .4), (.17, .45), (.17, .52), (.11, .52), (.1, .3), (0, .3)], 'roof_terracotta', 12)


def dormer(x, y, z, w, h, deep, kind, roofm, wallm, trim='trim_cream', frame='timber_white', shape='gable'):
    """老虎窗：正面在 y，往后伸 deep 扎进屋面；h = 檐口高"""
    with at(x, y, z):
        f = Front()
        hw, ww, wh = w / 2, w * .52, h * .74
        rise = w * .55 if shape == 'gable' else w * .5
        f.win(0, h * .16, ww, (wh + rise * .35) if kind != 'circle' else 0, kind, trim, frame, 2, 2, .1) if kind != 'circle' else f.win(0, h * .62, w * .55, 0, 'circle', trim, frame, 2, 2, .1)
        top = [(hw, h), (0, h + rise), (-hw, h)] if shape == 'gable' else [(hw * cos(pi * i / 14), h + rise * sin(pi * i / 14)) for i in range(15)]
        f.done([(-hw, 0), (hw, 0)] + top, wallm)
        for s in (-1, 1):
            v = [(s * hw, 0, 0), (s * hw, deep, 0), (s * hw, deep, h), (s * hw, 0, h)]
            raw(v, [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], wallm)
        if shape == 'gable':
            o = .16
            k = rise / hw
            for s in (-1, 1):
                q = [(s * (hw + o), -.18, h - o * k + .1), (s * (hw + o), deep, h - o * k + .1), (0, deep, h + rise + .1), (0, -.18, h + rise + .1)]
                slope(*(q if s > 0 else [q[1], q[0], q[3], q[2]]), roofm, .1, trim)
            strip([(hw + o, h - o * k), (0, h + rise), (-hw - o, h - o * k)], -.16, -.2, -.12, trim)
        else:
            tp = [((hw + .12) * cos(pi * i / 14), h + (rise + .12) * sin(pi * i / 14)) for i in range(15)]
            strip([(p[0] * (hw / (hw + .12)), h + (p[1] - h) * rise / (rise + .12)) for p in tp], .1, -.14, deep, roofm)
            strip([(p[0] * (hw / (hw + .12)), h + (p[1] - h) * rise / (rise + .12)) for p in tp], .14, -.2, -.12, trim)
        box((-hw - .06, -.12, -.1), (hw + .06, .05, .06), trim, .02)


def balcony(x, z, w, out, y=0, mat='metal_iron', slabm='trim_cream', flowers=None):
    box((x - w / 2, y - out, z - .18), (x + w / 2, y + .05, z), slabm, .04)
    for s in (-1, 1):
        px = x + s * (w / 2 - .25)
        loft([[(px - .09, y + .02, z - .7), (px + .09, y + .02, z - .7), (px + .09, y + .05, z - .7), (px - .09, y + .05, z - .7)], [(px - .09, y - out * .75, z - .17), (px + .09, y - out * .75, z - .17), (px + .09, y + .05, z - .17), (px - .09, y + .05, z - .17)]], slabm)
    run = [(x - w / 2 + .06, y, 0), (x - w / 2 + .06, y - out + .06, 0), (x + w / 2 - .06, y - out + .06, 0), (x + w / 2 - .06, y, 0)]
    for zz, r in ((.08, .016), (.82, .03)):
        tube([(a, b, z + zz) for a, b, _ in run], r, mat, 6)
    for p in resample(run, .2):
        lathe_at(p.x, p.y, z, [(.012, .08), (.012, .3), (.04, .42), (.02, .56), (.012, .6), (.012, .82)], mat, 6)
    if flowers:
        flowerbox(x, y - out - .02, z + .45, w * .8, flowers, 'metal_iron')


def lathe_at(x, y, z, prof, mat, seg=12):
    with at(x, y, z):
        lathe(prof, mat, seg, 60)


# ---------- 外壳：侧墙、背墙、店堂 ----------
def shell(h, mat, base='stone_cream', peak=None, back_h=None, awn=None, frame='timber_white'):
    """侧墙到 h（peak = (y, z) 就是屋脊沿 x 的山尖，可以给几个点），背墙；侧面做盲窗，全收在 ±7 以内"""
    c, hw = 5.175, 4.825
    for s in (-1, 1):
        with at(7 * s, c, 0, rz=90 * s):
            pk = [(s * (y - c), z) for y, z in (peak or [])]
            pk.sort(key=lambda p: -p[0])
            raw([(-hw, 0, 0), (hw, 0, 0), (hw, 0, .7), (-hw, 0, .7)], [(0, 1, 2, 3)], base)
            hs = [opening(1.5, 2.2, 'round', q, z) for q in (-2.4, 2.4) for z in (1.4, 4.6) if z + 2.6 < h]
            wall([(-hw, .7), (hw, .7), (hw, h)] + pk + [(-hw, h)], hs, 0, .14, mat)
            for q in hs:
                raw([(a, .14, b) for a, b in q], [tuple(range(len(q)))], mat)
    with at(0, 10, 0, rz=180):
        f = Front()
        f.door(-4, 1.3, 2.5, 'flat', 'timber_dark', 'trim_cream', 1)
        for x in (-1, 2.2, 5):
            f.win(x, 1.4, 1.1, 1.5, 'seg', 'trim_cream', frame, 2, 2, .12)
        for x in (-4, 0, 4):
            f.win(x, 4.9, 1.1, 1.5, 'seg', 'trim_cream', frame, 2, 2, .12)
        f.done(rect(-7, 0, 7, back_h or h), mat)
        band(-6.98, 6.98, 0, .5, 'trim_grey', .06)
        band(-6.98, 6.98, 4.1, .18)
        rod((6.6, -.1, .1), (6.6, -.1, (back_h or h) - .1), .06, 'metal_copper', 8)


def room(mat, depth=2.9, h=3.75, floor='wood_raw', x0=-6.7, x1=6.7, lamps=((-3.6, 1.3), (3.6, 1.3))):
    """一层店堂：一间浅屋子，从橱窗里看进去；吊灯带点光"""
    y0 = TH - .02
    v = [(x, y, z) for x in (x0, x1) for y in (y0, depth) for z in (FL, h)]
    raw(v, [(2, 6, 7, 3), (0, 2, 3, 1), (6, 4, 5, 7)], mat)
    raw(v, [(0, 4, 6, 2)], floor)
    raw(v, [(1, 3, 7, 5)], 'trim_white')
    for x, y in lamps:
        with at(x, y, h):
            rod((0, 0, 0), (0, 0, -.55), .012, 'metal_iron', 5)
            lathe([(.05, -.78), (.09, -.72), (.09, -.62), (.04, -.56)], 'bulb_warm', 10)
            lathe([(.24, -.7), (.2, -.62), (.07, -.52), (.02, -.5)], 'metal_gold', 14)
            lathe([(.02, -.51), (.07, -.53), (.19, -.63), (.24, -.7)], 'metal_gold', 14)
            light(0, 0, -.95, '#ffcf8a', 5)


def shelf(x, y, z, w, h, rows, mat, put, gap=.42, d=.42):
    """靠墙的货架；put(第几层, 第几个) 在格子里摆一件（原点在搁板面上）"""
    for s in (-1, 1):
        box((x + s * w / 2 - .03, y - d, z), (x + s * w / 2 + .03, y, z + h + .06), mat, .012)
    box((x - w / 2 - .05, y - d - .03, z + h), (x + w / 2 + .05, y, z + h + .09), mat, .02)
    for r in range(rows):
        zz = z + .08 + (h - .05) * r / rows
        box((x - w / 2, y - d, zz - .04), (x + w / 2, y, zz), mat, .01)
        n = max(1, int((w - .1) / gap))
        for i in range(n):
            with lod(.4), at(x - w / 2 + .05 + (w - .1) * (i + .5) / n, y - d * .55, zz):
                put(r, i)


def table(x, y, z, w, d, h, mat, cloth=None):
    box((x - w / 2, y - d / 2, z + h - .06), (x + w / 2, y + d / 2, z + h), mat, .015)
    box((x - w / 2 + .06, y - d / 2 + .06, z), (x + w / 2 - .06, y + d / 2 - .06, z + h - .05), cloth or mat, .02)


# ---------- 货 ----------
def loaf(k=1, mat='plush_croissant'):
    with at(0, 0, .09 * k, s=k):
        sphere(.13, mat, 10, 6, (1.5, .9, .75))
        for x in (-.09, 0, .09):
            with at(x, 0, .0, rz=20):
                box((-.012, -.075, .06), (.012, .075, .094), 'plush_cream', 0)


def croissant(k=1, mat='plush_croissant'):
    with at(0, 0, .07 * k, s=k):
        for i in range(7):
            a = radians(-75 + 25 * i)
            with at(.16 * sin(a), -.16 * cos(a) + .08, 0, rz=math.degrees(a)):
                sphere(.075 - abs(i - 3) * .013, mat, 6, 4, (.8, 1, .95))


def baguettes():
    with at(0, 0, 0):
        lathe([(0, 0), (.13, 0), (.16, .28), (.15, .28), (.12, .06), (0, .06)], 'timber_raw', 10)
        for i in range(5):
            a = tau * i / 5
            rod((.05 * cos(a), .05 * sin(a), .05), (.13 * cos(a), .1 * sin(a), .72), .038, 'plush_croissant', 6)


def cake(A='paint_pink', B='paint_cream', k=1, tiers=1):
    with at(s=k):
        cyl(.2, 0, .02, 'metal_gold', 14)
        z = .02
        for i in range(tiers):
            r = .17 - .05 * i
            cyl(r, z, z + .13, A if i % 2 == 0 else B, 14, ch=.02)
            for j in range(7 if LOD[-1] > .6 else 0):
                a = tau * j / (7 if LOD[-1] > .6 else 4)
                with at(r * .92 * cos(a), r * .92 * sin(a), z + .13):
                    sphere(.028, B if i % 2 == 0 else A, 6, 4)
            z += .13
        with at(0, 0, z + .03):
            sphere(.035, 'paint_red', 8, 6)


def hat(i, k=1):
    """帽子：几种轮流"""
    A = ('plush_tomato', 'plush_lilac', 'plush_cream', 'plush_sky', 'plush_aubergine', 'plush_yellow')[i % 6]
    B = ('metal_gold', 'paint_cream', 'paint_red', 'paint_white', 'metal_gold', 'paint_teal')[i % 6]
    with at(s=k):
        t = i % 4
        if t == 0:      # 礼帽
            lathe([(0, .012), (.14, 0), (.2, .03), (.19, .045), (.115, .025), (.105, .1), (.125, .24), (.11, .26), (0, .26)], A, 14, 50)
            lathe([(.112, .03), (.118, .05), (.116, .08), (.106, .085)], B, 14)
        elif t == 1:    # 圆边淑女帽加花
            lathe([(0, .02), (.15, .01), (.23, -.005), (.23, .01), (.13, .04), (.12, .1), (.09, .15), (0, .17)], A, 14, 60)
            with at(.09, -.09, .07):
                puff(.05, 'bloom_pink', 6, 4)
        elif t == 2:    # 尖帽
            lathe([(0, .01), (.2, 0), (.2, .015), (.11, .03), (.06, .2), (.02, .36), (0, .38)], A, 14, 50)
            with at(0, 0, .39):
                sphere(.03, B, 6, 5)
        else:           # 贝雷帽
            lathe([(.09, 0), (.1, .03), (.18, .06), (.17, .11), (.09, .14), (0, .15)], A, 14, 80)
            rod((0, 0, .14), (0, 0, .19), .01, A, 5)


def stand(h, fn, mat='metal_brass'):
    lathe([(.1, 0), (.1, .015), (.02, .04), (.014, h - .02), (.05, h), (0, h)], mat, 10)
    with at(0, 0, h):
        fn()


def plush(i, k=1):
    """坐着的毛绒玩具：茄子、熊、兔、胡萝卜、蘑菇"""
    t = i % 5
    with at(s=k):
        eye, z, f = .016, .2, .12
        if t == 0:
            body([(0, .07, .065), (.03, .125, .115), (.1, .145, .13), (.19, .125, .115), (.29, .088, .083), (.36, .055, .053), (.385, .02, .02)], 'plush_aubergine', 12)
            z = .3
            with at(0, 0, .345):
                lathe([(.078, -.012), (.082, .0), (.06, .035), (.02, .05), (.015, .11), (.018, .13), (0, .135)], 'plush_olive', 10, 80, wob=lambda a, r, z: r * (1 + .1 * cos(8 * a)) if z < .02 else r)
            f, eye = .083, .0095
            tube([(.022 * u, -.1 + .004 * abs(u), .262 - .009 * (1 - u * u)) for u in (-1, -.6, -.2, .2, .6, 1)], .003, 'eye_black', 4)
        elif t == 3:
            lathe([(0, 0), (.04, .02), (.1, .16), (.11, .26), (.05, .31), (0, .31)], 'plush_carrot', 10, 80)
            for a in (-25, 0, 25):
                with at(0, 0, .3, ry=a):
                    lathe([(.015, 0), (.03, .07), (0, .15)], 'plush_leaf', 6, 80)
            f = .1
        elif t == 4:
            lathe([(0, 0), (.07, .01), (.08, .12), (.06, .2)], 'plush_cream', 10, 80)
            lathe([(.05, .17), (.15, .18), (.15, .22), (.1, .3), (0, .34)], 'plush_mushroom', 12, 80)
            z, f = .12, .08
        else:
            m = 'plush_brown' if t == 1 else 'plush_pink'
            with at(0, 0, .11): sphere(.12, m, 10, 6)
            with at(0, -.01, .27): sphere(.095, m, 10, 6)
            for s in (-1, 1):
                with at(s * .06, 0, .35):
                    sphere(.035, m, 6, 5) if t == 1 else sphere(.03, m, 6, 5, (1, .7, 3))
                with at(s * .08, -.1, .04): sphere(.045, m, 6, 5)
            with at(0, -.095, .25): sphere(.035, 'plush_cream', 6, 5)
            z, f = .3, .085
        for s in (-1, 1):
            with at(s * (.026 if t == 0 else .045), -f, z):
                sphere(eye, 'eye_black', 6, 4)


def teapot(A='paint_pink', B='metal_gold', k=1, hi=False):
    seg = 20 if hi else 12
    with at(s=k):
        lathe([(0, 0), (.08, 0), (.09, .015), (.16, .07), (.18, .14), (.14, .22), (.08, .25)], A, seg, 80)
        lathe([(.09, .245), (.09, .26), (.05, .29), (.012, .3), (.02, .32), (.026, .34), (0, .36)], A, seg, 60)
        if LOD[-1] > .6:
            for z in (.247, .012):
                with at(0, 0, z): torus(.088, .009, B, seg, 6 if hi else 4)
        tube(catmull([(.15, 0, .08), (.24, 0, .12), (.27, 0, .21), (.33, 0, .25)], 3 if LOD[-1] > .6 else 1), lambda t: .035 - .018 * t, A, 10 if hi else 5)
        tube(catmull([(-.14, 0, .2), (-.24, 0, .23), (-.28, 0, .14), (-.23, 0, .07), (-.15, 0, .07)], 3 if LOD[-1] > .6 else 1), .015, B, 8 if hi else 5)


def cup(A='paint_mint', k=1):
    with at(s=k):
        lathe([(0, 0), (.05, 0), (.11, .015), (.11, .022), (.05, .01), (.04, .03), (.07, .06), (.078, .1), (.07, .1), (.06, .06), (0, .05)], A, 12, 50)
        with at(.09, 0, .065, rx=90): torus(.024, .007, A, 8, 4)


def jar(m, k=1, lid='metal_gold'):
    """糖罐：罐子里的糖直接做成罐身，上面露一圈球"""
    with at(s=k):
        lathe([(0, 0), (.1, 0), (.12, .03), (.12, .2), (.09, .25), (.09, .28)], m, 12)
        cyl(.1, .28, .32, lid, 12)
        if LOD[-1] > .6:
            with at(0, 0, .34): sphere(.025, lid, 6, 4)
        lathe([(.123, .07), (.123, .16)], 'paint_white', 12)


def lolly(A='paint_pink', B='paint_white', r=.12, h=.4, n=8):
    rod((0, 0, 0), (0, 0, h), r * .08, 'paint_white', 6)
    with at(0, 0, h + r * .8):
        swirl(r, A, B, r * .3, n, 5)


def swirl(r, A, B, t, n=12, K=8, turn=1.6):
    """棒棒糖的旋涡圆盘（立着，两面）：n 瓣交替两色，从圆心拧出去"""
    prof = [(0, t * .62)] + [(r * sin(pi / 2 * k / K), t * (.12 + .5 * cos(pi / 2 * k / K))) for k in range(1, K + 1)]
    K = K if LOD[-1] > .6 else 3
    sub = 3 if K > 5 else 1
    for i in range(n):
        m = A if i % 2 == 0 else B
        for s in (-1, 1):
            vs = []
            for rr, y in prof:
                for q in range(sub + 1):
                    a = tau * (i + q / sub) / n + turn * rr / r
                    vs.append((rr * sin(a), s * y, rr * cos(a)))
            M = sub + 1
            fs = [(k * M + q, k * M + q + 1, (k + 1) * M + q + 1, (k + 1) * M + q) for k in range(K) for q in range(sub)]
            fs[:sub] = [(0, M + q + 1, M + q) for q in range(sub)]
            raw(vs, fs if s < 0 else [f[::-1] for f in fs], m, 60)
        vs = []
        for q in range(sub + 1):
            a = tau * (i + q / sub) / n + turn
            vs += [(r * sin(a), -t * .12, r * cos(a)), (r * sin(a), t * .12, r * cos(a))]
        raw(vs, [(2 * q, 2 * q + 1, 2 * q + 3, 2 * q + 2)[::-1] for q in range(sub)], m, 60)


def camera(k=1, body_='paint_brown', trim='metal_brass'):
    """老式皮腔相机，镜头朝 −Y"""
    with at(s=k):
        box((-.14, .06, 0), (.14, .12, .28), body_, .012)
        for i in range(4):
            q = 1 - i * .13
            box((-.12 * q, .06 - .045 * (i + 1), .14 - .12 * q), (.12 * q, .06 - .045 * i, .14 + .12 * q), 'cord_aubergine', .012)
        box((-.09, -.16, .04), (.09, -.12, .24), body_, .01)
        with at(0, -.16, .14, rx=90):
            lathe([(.055, 0), (.06, .06), (.05, .08), (.042, .07), (0, .06)], trim, 14)
        with at(0, -.222, .14): sphere(.034, 'eye_black', 10, 5, (1, .3, 1))
        box((-.1, -.18, -.02), (.1, .12, .0), body_, .008)


def tripod(h, fn):
    for a in (90, 210, 330):
        rod((.02 * cos(radians(a)), .02 * sin(radians(a)), h), (.28 * cos(radians(a)), .28 * sin(radians(a)), 0), .018, 'timber_honey', 6)
    cyl(.07, h - .03, h + .02, 'metal_brass', 10)
    with at(0, 0, h + .02):
        fn()


def photo(w=.4, h=.5, mat='timber_dark', i=0):
    """挂墙上的相片：框、衬纸、一张小像"""
    ring(rect(-w / 2, 0, w / 2, h), rect(-w / 2 + .04, .04, w / 2 - .04, h - .04), -.05, 0, mat)
    raw([(a, -.01, b) for a, b in rect(-w / 2 + .03, .03, w / 2 - .03, h - .03)], [(0, 1, 2, 3)], ('paint_cream', 'paint_sky', 'paint_mint', 'paint_yellow')[i % 4])
    with at(0, -.012, h * .42, s=(1, .15, 1)):
        with at(s=min(w, h) * 1.7):
            with at(0, 0, -.14):
                plush(i)


def parcel(w, d, h, mat='timber_honey', rib='paint_red'):
    cbox(w, d, h, mat, .012)
    cbox(w + .008, .035, h + .006, rib, 0)
    cbox(.035, d + .008, h + .006, rib, 0)
    for s in (-1, 1):
        with at(s * .035, 0, h + .02, ry=s * 25): sphere(.035, rib, 6, 4, (1.2, .6, .5))


def eggplant(h, mat='paint_aubergine', cap='paint_green', seg=20):
    """茄子形的装饰：立着，底在原点"""
    lathe([(0, 0), (h * .16, h * .02), (h * .27, h * .12), (h * .31, h * .27), (h * .27, h * .45), (h * .19, h * .62), (h * .14, h * .74), (h * .08, h * .82), (0, h * .84)], mat, seg, 80)
    lathe([(h * .2, h * .66), (h * .165, h * .74), (h * .09, h * .83), (h * .035, h * .86), (h * .03, h * .97), (0, h * .98)], cap, 15, 60, wob=lambda a, r, z: r * (1 + .14 * cos(5 * a)) if z < h * .76 else r)


def cup_icon():
    with at(.02, -.03, -.22, s=(1.5, .5, 1.5)): teapot('paint_pink', 'metal_gold')


# ---------- 八间店 ----------
@asset('shop_1', group='street', edge=4.2)
def bakery():
    """茄子面包房：奶油黄，大弧线荷兰山墙，一条通长的茄紫条纹雨篷，烟囱冒着烤炉的热气"""
    W, T, wd = 'plaster_butter', 'trim_cream', 'timber_aubergine'
    f = Front()
    f.show(-4.0, .95, 4.4, 2.35, 'flat', wd, None, 4)
    f.show(4.0, .95, 4.4, 2.35, 'flat', wd, None, 4)
    f.door(0, 1.8, 2.72, 'seg', wd, T)
    f.done(rect(-7, 0, 7, G), W)
    for x in (-6.7, -1.45, 1.45, 6.7):
        pilaster(x, 0, 3.55, .42, .12, T)
    band(-6.98, 6.98, 0, .3, 'trim_grey', .1)
    fascia('茄子面包房', 0, 3.5, 13.2, .72, 'paint_aubergine', 'paint_cream', size=.56, gap=.55)
    cornice(-7, 7, 4.42, T, .34, .3)
    awning(0, 13.3, 3.46, 'canvas_aubergine', 'canvas_cream', 1.35, .55, 31)
    # 二层和山墙
    half = [(7, 7.3)] + [tuple(p)[:2] for p in catmull([(7, 7.75, 0), (6.5, 7.8, 0), (5.7, 8.15, 0), (5.0, 8.9, 0), (4.62, 9.75, 0)], 5)] + [(4.62, 10.15), (3.9, 10.15)] + [tuple(p)[:2] for p in catmull([(3.9, 10.3, 0), (3.35, 10.45, 0), (2.8, 11.1, 0), (2.3, 11.9, 0), (1.3, 12.55, 0), (0, 12.8, 0)], 5)]
    top = half + [(-x, z) for x, z in half[-2::-1]]
    g = Front()
    for x in (-4.4, 4.4):
        g.win(x, 5.05, 1.5, 2.0, 'round', T, 'timber_white', 2, [.3, .62], flowers=['bloom_pink', 'bloom_white', 'bloom_lavender'])
    g.win(0, 4.75, 2.2, 2.6, 'round', T, 'timber_white', 4, [.3, .62], key=True, sill=False)
    g.win(-2.3, 8.35, .9, 1.3, 'round', T, 'timber_white', 2, 2)
    g.win(2.3, 8.35, .9, 1.3, 'round', T, 'timber_white', 2, 2)
    g.done([(-7, G), (7, G)] + top, W, True)
    strip(top[1:-1], .2, -.16, .5, T)
    band(-6.98, 6.98, 7.55, .2, T, .1)
    balcony(0, 4.72, 3.4, .75, flowers=['bloom_lavender', 'bloom_pink'])
    # 卷涡和墩头
    for s in (-1, 1):
        with at(s * 5.55, -.17, 8.95, rx=90):
            for r in (.42, .26):
                torus(r, .06, T, 20, 6)
            sphere(.12, 'metal_gold', 10, 6)
        with at(s * 4.3, .17, 10.35):
            lathe([(.22, 0), (.26, .08), (.12, .18), (.24, .42), (.2, .62), (.06, .76), (0, .8)], T, 14, 60)
    with at(0, .17, 12.95):
        eggplant(1.15, 'paint_aubergine', 'paint_green')
    # 山墙正中：圆匾里一只烤成茄子形的大面包
    with at(0, -.02, 9.55):
        with at(rx=90):
            cyl(1.12, 0, .1, 'paint_cream', 36)
            with at(0, 0, .08): torus(1.1, .12, 'metal_gold', 36, 8)
        with at(0, -.16, -.75, ry=0, s=(1, .5, 1)):
            eggplant(1.7, 'plush_croissant', 'plush_leaf')
        for z in (-.25, .0, .25):
            box((-.26 + abs(z) * .2, -.44 + abs(z - -.25) * .1, z - .1), (.26 - abs(z) * .2, -.3, z - .05), 'paint_cream', .015)
    # 店里
    room('plaster_pink')
    shelf(-3.9, 2.85, FL, 4.6, 2.7, 4, 'timber_honey', lambda r, i: [baguettes, loaf, croissant, lambda: loaf(1.2, 'plush_brown')][(r + i // 2) % 4]() if r else baguettes())
    shelf(3.9, 2.85, FL, 4.6, 2.7, 4, 'timber_honey', lambda r, i: [croissant, lambda: cake('paint_lilac'), loaf][(r + i) % 3](), .46)
    for s in (-1, 1):
        for i in range(8):
            with lod(.7), at(s * 4 - 1.9 + i * .54, .52 + (i % 2) * .14, .97):
                [lambda: cake('paint_pink', 'paint_cream', 1.15, 2), lambda: croissant(1.5), lambda: loaf(1.4), lambda: cake('paint_brown', 'paint_cream', 1.1)][(i + (s > 0)) % 4]()
    hang(6.3, 4.95, lambda: croissant_sign(), .48, 'paint_cream')
    # 屋面、侧墙
    with lod(.5):
        shell(7.3, W, peak=None)
    for s in (-1, 1):
        q = [(s * 7, .3, 7.35), (s * 7, 10, 7.35), (0, 10, 11.6), (0, .3, 11.6)]
        slope(*(q if s > 0 else [q[1], q[0], q[3], q[2]]), 'roof_terracotta')
    ridge((0, .4, 11.62), (0, 10, 11.62), .14, 'roof_terracotta')
    with at(0, 10, 0, rz=180):
        wall([(-7, 7.3), (7, 7.3), (0, 11.45)], [], 0, .2, W)
    chimney(4.6, 5.5, 8, 12.4, 1.4, 1.1)
    light(0, -2.0, 3.7, '#ffcf8a', 6)


def croissant_sign():
    for i in range(7):
        a = radians(-80 + 26.7 * i)
        with at(.24 * sin(a), -.03, .24 * cos(a) - .1, ry=math.degrees(a)):
            sphere(.13 - abs(i - 3) * .022, 'plush_croissant', 8, 6, (.8, .5, 1))


def bow(x, w, z0, z1, out, frame, roof, goods, n=5):
    """弧形凸窗：几面敞着的窗格，石台座、铜皮小顶"""
    def p(i, k=1.0):
        a = pi * i / n
        return (x - w / 2 * cos(a) * k, -out * (sin(a) ** .8 if 0 < i < n else 0) * k)
    line = [p(i) for i in range(n + 1)]
    def slab_(k, a, b, m):
        q = [(x + (px - x) * k, py * k) for px, py in line]
        loft([[(px, py, a) for px, py in q], [(px, py, b) for px, py in q]], m)
    slab_(1.0, 0, z0 - .1, frame)
    slab_(1.06, 0, .25, 'trim_grey')
    slab_(1.07, z0 - .12, z0, frame)
    slab_(1.05, z1, z1 + .18, frame)
    slab_(1.12, z1 + .16, z1 + .28, 'trim_white')
    for (ax, ay), (bx, by) in zip(line, line[1:]):
        a, b = Vector((ax, ay, 0)), Vector((bx, by, 0))
        rod((ax, ay, z0 - .02), (ax, ay, z1 + .02), .05, frame, 8)
        for z in (z0 + (z1 - z0) * .74, ):
            rod((ax, ay, z), (bx, by, z), .028, frame, 6)
        m = (a + b) / 2
        rod((m.x, m.y, z0 + (z1 - z0) * .74), (m.x, m.y, z1), .02, frame, 6)
        d = b - a
        with at(m.x, m.y, 0, rz=math.degrees(math.atan2(d.y, d.x))):
            L = d.length
            box((-L / 2 + .1, -.04, .34), (L / 2 - .1, .02, z0 - .2), frame, .03)
    rod((*line[-1], z0), (*line[-1], z1), .05, frame, 8)
    # 顶：从外沿收到墙上
    K, vs = 6, []
    for k in range(K + 1):
        t = k / K
        for px, py in line:
            q = 1.12 * (1 - t) ** .6
            vs.append((x + (px - x) * q, py * q, z1 + .28 + .75 * t))
    M = n + 1
    raw(vs, [(k * M + i, k * M + i + 1, (k + 1) * M + i + 1, (k + 1) * M + i) for k in range(K) for i in range(n)], roof, 30)
    goods()


@asset('shop_2', group='street', edge=4.2)
def hats():
    """帽子店：薄荷绿，左边两扇弧形凸窗和孟莎顶，右边圆角楼戴着一顶歪尖的大帽子"""
    W, T, wd = 'plaster_mint', 'trim_white', 'timber_white'
    f = Front()
    for x in (-4.9, -1.2):
        f.holes.append(rect(x - 1.35, .8, x + 1.35, 3.0))
    f.door(4.3, 1.7, 2.9, 'round', 'timber_mint', T)
    f.done(rect(-7, 0, 7, G), W)
    band(-6.98, 6.98, 0, .3, 'trim_grey', .1)
    for x in (-4.9, -1.2):
        def goods(x=x):
            for i in range(5):
                with at(x - .95 + i * .475, -.25 + .2 * abs(i - 2) * .6, .8):
                    stand((.5, .3, .75, .3, .5)[i], lambda i=i: hat(i + (x > -2) * 2, 1.25))
        bow(x, 3.1, .8, 3.0, .85, 'paint_teal', 'metal_copper', goods)
    fascia('帽子店', -3.05, 4.14, 3.9, .86, 'paint_teal', 'paint_cream', size=.68, y=-.05, gap=.4)
    cornice(-7, 7, 4.1, T, .28, .26)
    room('plaster_pink', lamps=((-4.9, 1.4), (-1.2, 1.4)))
    for x in (-4.9, -1.2):
        shelf(x, 2.85, FL, 3.2, 2.7, 4, 'timber_white', lambda r, i: hat(r * 2 + i), .54)
    # 二层
    g = Front()
    for i, x in enumerate((-5.4, -3.05, -.7)):
        g.win(x, 5.35, 1.15, 1.7, 'seg', T, wd, 2, 3, shut='timber_mint' if i != 1 else 'timber_mint', key=True)
    g.done(rect(-7, G, 7, 7.5), W)
    cornice(-7, 2.6, 7.75, T, .5, .5, .3)
    with lod(.5):
        shell(7.5, W, peak=[(.9, 7.5), (1.6, 10.2), (8.6, 10.2), (9.7, 7.5)])
    # 孟莎顶
    slope((-7, -.3, 7.7), (7, -.3, 7.7), (7, 1.5, 10.3), (-7, 1.5, 10.3), 'roof_teal')
    slope((7, 10, 7.5), (-7, 10, 7.5), (-7, 8.7, 10.3), (7, 8.7, 10.3), 'roof_teal')
    slope((-7, 1.5, 10.3), (7, 1.5, 10.3), (7, 5.1, 10.9), (-7, 5.1, 10.9), 'roof_teal', .08)
    slope((7, 8.7, 10.3), (-7, 8.7, 10.3), (-7, 5.1, 10.9), (7, 5.1, 10.9), 'roof_teal', .08)
    for s in (-1, 1):
        q = [(s * 7, 1.5, 10.2), (s * 7, 8.7, 10.2), (s * 7, 5.1, 10.88)]
        raw(q, [(0, 1, 2) if s > 0 else (2, 1, 0)], W)
        q = [(s * 7, -.3, 7.55), (s * 7, .9, 7.5), (s * 7, 1.6, 10.2), (s * 7, 1.5, 10.2)]
        raw(q, [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], W)
    mould([(1.3, 10.25), (1.3, 10.42), (1.7, 10.45), (1.7, 10.25)], -7, 7, T)
    for x in (-5.2, -1.1):
        dormer(x, -.02, 7.85, 1.7, 1.15, 1.6, 'round', 'roof_teal', 'trim_white', T, wd, 'round')
    chimney(-6.2, 6, 9.8, 12.2, .9, .9, 'stone_rose', 2)
    # 圆角楼
    with at(4.3, .75, 0):
        R = 1.95
        lathe([(.2, 2.9 + .75), (.5, 3.75), (.9, 3.8), (1.0, 4.0), (1.5, 4.15), (1.6, 4.4), (R + .1, 4.6), (R + .16, 4.75), (R + .02, 4.85)], T, 32, 40)
        lathe([(R, 4.8), (R, 6.2), (R, 7.6), (R, 9.0)], W, 32, 60)
        for z in (7.75, 8.75):
            lathe([(R, z), (R + .1, z + .03), (R + .14, z + .12), (R + .1, z + .2), (R, z + .24)], T, 32, 60)
        for a in (-62, 0, 62):
            with at(rz=a), at(0, -R - .02, 0):
                h = Front()
                h.trim(0, 5.15, 1.05, 2.1, 'round', T, .14, key=True)
                h.glaze(0, 5.15, 1.05, 2.1, 'round', wd, 2, [.33, .66], -.03)
                box((-.74, -.16, 5.02), (.74, .2, 5.15), T, .03)
        for i in range(16):
            with at(rz=-120 + 16 * i), at(0, -R - .05, 8.35):
                star3(.12, 'metal_gold', 5, .45, .3)
        # 帽子：卷边的帽檐、金箍、歪尖
        lathe([(R, 8.95), (R + .5, 8.95), (2.62, 9.12), (2.68, 9.25), (2.6, 9.32), (2.2, 9.22), (1.75, 9.3)], 'roof_aubergine', 40, 60)
        lathe([(1.76, 9.2), (1.8, 9.3), (1.78, 9.85), (1.7, 9.9)], 'metal_gold', 40, 40)
        with at(0, -1.82, 9.56):
            ring(rect(-.34, -.36, .34, .36), rect(-.2, -.22, .2, .22), -.08, .1, 'paint_cream')
        c = catmull([(0, 0, 9.8), (0, 0, 10.6), (-.05, 0, 11.5), (-.2, 0, 12.4), (-.55, 0, 13.2), (-1.1, -.05, 13.65), (-1.65, -.1, 13.5)], 6)
        tube(c, lambda t: 1.72 * (1 - t) ** .85 * (1 + .1 * sin(t * 20)) + .05, 'roof_aubergine', 28)
        with at(-1.72, -.1, 13.3):
            star3(.36, 'metal_gold', 8, .5)
        light(0, -2.4, 3.6, '#ffcf8a', 6)
    # 门上的小瓜篷
    dome_awning(4.3, 2.7, 3.35, 'canvas_yellow', 'canvas_cream', .62, 1.15, 9)
    hang(1.55, 4.95, lambda: hat_sign(), .5)
    for x in (2.75, 5.85):
        with at(x, -.6, 0):
            topiary()


def hat_sign():
    with at(0, 0, -.2, s=(1.7, .5, 1.7)):
        hat(4)


def topiary(h=1.3):
    """盆栽：石盆、一根细干、两团叶球"""
    lathe([(0, 0), (.2, 0), (.26, .05), (.3, .36), (.34, .4), (.34, .46), (.28, .46), (.26, .4), (0, .4)], 'trim_grey', 14)
    rod((0, 0, .4), (0, 0, h), .03, 'timber_dark', 6)
    for z, r in ((h * .62, .3), (h, .22)):
        with at(0, 0, z): puff(r, 'leaf_hedge', 10, 6, .1, (1, 1, 1))


def gable_roof(x0, x1, zE, zP, y0, y1, mat, barge, over=.5, wave=True):
    """屋脊垂直于街的坡顶：封檐板带花边"""
    c = (x0 + x1) / 2
    for s, xe in ((1, x1), (-1, x0)):
        q = [(xe, y0 - over, zE), (xe, y1, zE), (c, y1, zP), (c, y0 - over, zP)]
        slope(*(q if s > 0 else [q[1], q[0], q[3], q[2]]), mat, .16)
        a, b = Vector((xe, zE)), Vector((c, zP))
        strip([tuple(a), tuple(b)] if s > 0 else [tuple(b), tuple(a)], -.34, y0 - over - .08, y0 - over + .02, barge)
        if wave:
            n = round((b - a).length / .42)
            d = (b - a).normalized()
            nr = Vector((-d.y, d.x)) if s > 0 else Vector((d.y, -d.x))
            nr = nr if nr.y < 0 else -nr
            for i in range(n):
                p = a.lerp(b, (i + .5) / n) + nr * .34
                with at(p.x, y0 - over - .03, p.y, rx=90):
                    cyl(.15, -.03, .03, barge, 10, ch=.008)
    ridge((c, y0 - over, zP + .02), (c, y1, zP + .02), .12, mat)


@asset('shop_3', group='street', edge=4.2)
def toys():
    """毛绒玩具店：天蓝，一高一矮两个尖山墙，花边封檐板；高山墙的拱龛里坐着一只大茄子玩偶"""
    W, T, wd = 'plaster_sky', 'trim_white', 'timber_red'
    f = Front()
    f.show(-4.1, .9, 4.4, 2.35, 'flat', wd, None, 3)
    f.show(4.7, .9, 3.2, 2.35, 'flat', wd, None, 3)
    f.door(1.0, 1.8, 3.0, 'round', wd, T)
    f.done(rect(-7, 0, 7, G), W)
    band(-6.98, 6.98, 0, .3, 'trim_grey', .1)
    # 门两边：摞起来的积木
    cs = ['paint_red', 'paint_yellow', 'paint_teal', 'paint_pink', 'paint_blue', 'paint_orange']
    for s in (-1, 1):
        for i in range(5):
            with at(1 + s * 1.5, -.3, i * .66, rz=(8, -7, 5, -9, 6)[i] * s):
                cbox(.62, .62, .64, cs[(i + (s > 0) * 3) % 6], .05)
                for q in (0, 90, -90):
                    with at(rz=q), at(0, -.31, .32):
                        ring(rect(-.24, -.24, .24, .24), rect(-.19, -.19, .19, .19), -.015, .01, 'paint_white')
                        with at(0, -.01, 0):
                            [lambda: star3(.15, 'paint_white', 5, .45, .2), lambda: sphere(.12, 'paint_white', 10, 6, (1, .25, 1)), lambda: swirl(.13, 'paint_white', cs[i], .06, 6, 3)][(i + (q != 0)) % 3]()
    fascia('毛绒玩具店', -3.95, 3.72, 5.5, .82, 'paint_red', 'paint_white', .64, gap=.34, edge='paint_yellow')
    awning(-4.1, 4.9, 3.62, 'canvas_red', 'canvas_cream', 1.25, .5, 11)
    awning(4.7, 3.7, 3.62, 'canvas_red', 'canvas_cream', 1.25, .5, 9)
    band(-6.98, 6.98, 4.55, .16, T, .1)
    # 店里
    room('plaster_pink', lamps=((-4.1, 1.3), (4.7, 1.3)))
    shelf(-4.1, 2.85, FL, 4.6, 2.7, 4, 'timber_white', lambda r, i: plush(r * 3 + i * 2, 1.25), .58)
    shelf(4.7, 2.85, FL, 3.4, 2.7, 4, 'timber_white', lambda r, i: plush(r * 2 + i, 1.25), .58)
    for i in range(6):
        with lod(.75), at(-5.95 + i * .74, .6, .92): plush(i, 1.7 if i % 2 else 2.0)
    for i in range(4):
        with lod(.75), at(3.5 + i * .8, .6, .92): plush(i + 2, 1.8)
    # 二层和两个山墙
    XL, XM, zE = -7, 1.4, 7.5
    pl, pr = (XL + XM) / 2, (XM + 7) / 2
    g = Front()
    g.win(-5.3, 5.2, 1.2, 1.75, 'flat', T, 'timber_white', 2, 3, shut='timber_red')
    g.win(-.35, 5.2, 1.2, 1.75, 'flat', T, 'timber_white', 2, 3, shut='timber_red')
    g.win(3.2, 5.2, 1.15, 1.75, 'flat', T, 'timber_white', 2, 3)
    g.win(5.2, 5.2, 1.15, 1.75, 'flat', T, 'timber_white', 2, 3)
    g.win(pr, 8.55, 1.2, 0, 'circle', T, 'timber_white', 2, 2)
    N = (2.3, 3.0)
    g.holes.append(opening(*N, 'round', pl, 8.0))
    g.trim(pl, 8.0, *N, 'round', T, .2, key=True)
    g.done([(XL, G), (7, G), (7, zE), (pr, 11.2), (XM, zE), (pl, 13.4), (XL, zE)], W)
    # 龛
    with at(pl, 0, 8.0):
        n = opening(*N, 'round')
        raw([(a, 1.1, b) for a, b in n], [tuple(range(len(n)))], 'plaster_butter')
        m = len(n)
        raw([(a, TH - .02, b) for a, b in n] + [(a, 1.1, b) for a, b in n], [((i + 1) % m, (i + 1) % m + m, i + m, i) for i in range(m)], 'plaster_butter', 40)
        with at(0, .3, .05, s=5.6):
            plush(0)
            tube([(.035 * sin(a), -.143 + .012 * abs(a), .165 - .02 * cos(a)) for a in [-1.2 + .3 * i for i in range(9)]], .004, 'eye_black', 5)
        for s in (-1, 1):
            with at(s * .42, -.35, .16, rx=90): lathe([(0, -.2), (.17, -.16), (.2, 0), (.18, .16), (0, .24)], 'cord_brown', 14, 80)
        light(0, -.2, 2.3, '#ffcf8a', 5)
    balcony(pl, 8.0, 3.2, .85, mat='paint_white')
    gable_roof(XL, XM, zE, 13.55, 0, 10, 'roof_terracotta', 'timber_white')
    gable_roof(XM, 7, zE, 11.35, 0, 10, 'roof_terracotta', 'timber_white')
    for x, z in ((pl, 13.55), (pr, 11.35)):
        with at(x, -.5, z): spire(.15, 1.4, 'metal_gold')
    # 山尖里的木花撑
    for x, z, k in ((pl, 12.0, 1.0), (pr, 10.05, .85)):
        box((x - k, -.5, z - .06), (x + k, -.4, z + .06), 'timber_white', .015)
        rod((x, -.45, z), (x, -.45, z + 1.2 * k), .05, 'timber_white', 6)
    with lod(.5):
        shell(zE, W)
    with at(0, 10, 0, rz=180):
        wall([(-7, zE), (7, zE), (-pl, 13.3), (-XM, zE + .01), (-pr, 11.1)], [], 0, .2, W)
    light(-3.9, -2.7, 4.7, '#ffcf8a', 5)
    light(1, -1.5, 3.2, '#ffcf8a', 5)
    hang(2.95, 4.9, lambda: plush_sign(), .5, 'paint_yellow', 'paint_red')
    chimney(-6.1, 7.5, 7.5, 11.2, .8, .8)


def plush_sign():
    with at(0, -.02, -.34, s=(2, .8, 2)):
        plush(1)


def bay(z0, z1, w, out, mat, trim, frame, kind='round'):
    """三面凸窗的筒身：正面宽 w，两侧 45° 收回墙"""
    pts = [(-w / 2 - out, .05), (-w / 2, -out), (w / 2, -out), (w / 2 + out, .05)]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        L = math.hypot(bx - ax, by - ay)
        with at((ax + bx) / 2, (ay + by) / 2, 0, rz=math.degrees(math.atan2(by - ay, bx - ax))):
            yield L
    return pts


def poly_ring(pts, k, z0, z1, mat, k2=None):
    """沿凸窗平面的一圈线脚：以墙面中点为心放大 k 倍"""
    k2 = k2 or k
    loft([[(x * k, min(.06, y * k), z0) for x, y in pts], [(x * k2, min(.06, y * k2), z1) for x, y in pts]], mat)


@asset('shop_4', group='street', edge=4.2)
def tea():
    """下午茶：粉墙，中间两层高的凸窗架在两根柱子上，钟形小顶，顶上一把大茶壶"""
    W, T, wd = 'plaster_pink', 'trim_cream', 'timber_white'
    f = Front()
    for s in (-1, 1):
        f.show(s * 4.6, .85, 3.3, 2.9, 'round', 'timber_mint', T, 3, .5)
    f.door(0, 2.0, 3.1, 'round', 'timber_mint', T)
    f.done(rect(-7, 0, 7, G), W)
    band(-6.98, 6.98, 0, .3, 'trim_grey', .1)
    cornice(-7, 7, 4.42, T, .3, .32, .3)
    for s in (-1, 1):
        dome_awning(s * 4.6, 3.8, 3.02, 'canvas_mint', 'canvas_cream', 1.12, 1.25, 11)
        with at(s * 1.75, -1.15, 0):
            cbox(.62, .62, .45, 'trim_cream', .04)
            lathe([(.24, .45), (.27, .5), (.2, .6), (.19, 2.0), (.17, 3.4), (.22, 3.46), (.22, 3.54), (.3, 3.7), (.3, 3.76)], T, 20)
            cbox(.68, .68, .2, T, .04, 3.74)
            for a in range(10):
                with at(rz=36 * a): box((-.02, -.215, .7), (.02, -.17, 3.35), T, 0)
    # 凸窗
    w, out = 3.2, 1.45
    pts = [(-w / 2 - .95, .06), (-w / 2, -out), (w / 2, -out), (w / 2 + .95, .06)]
    poly_ring(pts, 1.06, 3.92, 4.3, T)
    poly_ring(pts, 1.1, 4.28, 4.45, T)
    for z0, z1 in ((4.4, 7.2), (7.2, 9.9)):
        for i, ((ax, ay), (bx, by)) in enumerate(zip(pts, pts[1:])):
            L = math.hypot(bx - ax, by - ay)
            with at((ax + bx) / 2, (ay + by) / 2, 0, rz=math.degrees(math.atan2(by - ay, bx - ax))):
                g = Front()
                wz, wh = (5.42, 1.42) if z0 < 5 else (z0 + .65, 1.65)
                if i == 1:
                    for x in (-.78, .78):
                        g.win(x, wz, 1.1, wh, 'round', T, wd, 2, [.4], .11)
                else:
                    g.win(0, wz, .95, wh, 'round', T, wd, 2, [.4], .11)
                g.done(rect(-L / 2, z0, L / 2, z1), W)
        poly_ring(pts, 1.05, z1 - .2, z1 + .04, T)
    poly_ring(pts, 1.12, 9.86, 10.05, T)
    fascia('下午茶', 0, 4.47, 2.7, .72, 'paint_teal', 'paint_cream', size=.56, y=-out, gap=.3)
    # 钟形顶和茶壶
    base = [(x * 1.12, min(.06, y * 1.12)) for x, y in pts]
    full = base + [(w / 2 * 1.12, 1.6), (-w / 2 * 1.12, 1.6)]
    ks = [(1.02, 0), (.98, .12), (.8, .4), (.62, .72), (.5, 1.05), (.4, 1.35), (.3, 1.55)]
    cy = -.2
    loft([[(x * k, cy + (y - cy) * k, 10.05 + z) for x, y in full] for k, z in ks], 'roof_teal', smooth=30)
    with at(0, cy, 11.5):
        cyl(.8, 0, .16, T, 24, ch=.04)
        with at(0, 0, .14, s=4.6):
            teapot('paint_cream', 'metal_gold', hi=True)
        for i in range(8):
            with at(rz=45 * i + 22), at(0, -.79, .82):
                sphere(.12, 'paint_pink', 8, 5, (1, .35, 1))
    # 两翼二层
    u = Front()
    for s in (-1, 1):
        u.win(s * 4.85, 5.15, 1.5, 2.0, 'point', T, wd, 2, [.36, .66], key=False, flowers=['bloom_pink', 'bloom_red', 'bloom_white'])
    u.done(rect(-7, G, 7, 7.7), W)
    for s in (-1, 1):
        cornice(*((2.4, 7) if s > 0 else (-7, -2.4)), 7.95, T, .5, .45, .3)
        dormer(s * 4.85, .15, 8.05, 1.6, 1.0, 2.0, 'circle', 'roof_teal', 'trim_cream', T, wd, 'round')
        pilaster(s * 6.72, 4.42, 7.5, .44, .1, T)
    slope((-7, -.35, 7.9), (7, -.35, 7.9), (7, 4.6, 11.0), (-7, 4.6, 11.0), 'roof_teal')
    slope((7, 10.2, 7.6), (-7, 10.2, 7.6), (-7, 4.6, 11.0), (7, 4.6, 11.0), 'roof_teal')
    ridge((-6.98, 4.6, 11.02), (6.98, 4.6, 11.02), .14, 'roof_teal')
    with lod(.5):
        shell(7.6, W, peak=[(.36, 8.2), (4.6, 10.85)])
    # 塔身接到屋面
    for s in (-1, 1):
        q = [(s * 2.55, 0, 7.6), (s * 2.55, 3.2, 7.6), (s * 2.55, 3.2, 10), (s * 2.55, 0, 10)]
        raw(q, [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], W)
    raw([(-2.55, .06, 10.04), (2.55, .06, 10.04), (2.55, 3.2, 10.04), (-2.55, 3.2, 10.04)], [(0, 1, 2, 3)], T)
    chimney(6.1, 7, 9, 12, .9, .9)
    # 店里
    room('plaster_mint', lamps=((-4.6, 1.4), (4.6, 1.4)))
    C = ['paint_pink', 'paint_mint', 'paint_yellow', 'paint_lilac', 'paint_white', 'paint_sky']
    for s in (-1, 1):
        shelf(s * 4.6, 2.85, FL, 3.6, 2.8, 4, 'timber_white', lambda r, i: teapot(C[(r + i) % 6], k=1.1) if (r + i) % 2 else cup(C[(r * 2 + i) % 6], 1.5), .8)
        for i in range(5):
            with lod(.7), at(s * 4.6 - 1.3 + i * .65, .6, .87):
                [lambda: teapot(C[i], k=1.3), lambda: stand(.3, lambda: cake('paint_pink', 'paint_cream', 1.0), 'metal_gold'), lambda: cup(C[i], 1.7), lambda: stand(.45, lambda: cake('paint_yellow', 'paint_white', 1.1, 2), 'metal_gold'), lambda: teapot(C[i], k=1.4)][i]()
    hang(6.55, 4.85, cup_icon, .45)
    light(0, -.8, 3.6, '#ffcf8a', 5)
    light(0, -3.0, 5.2, '#ffcf8a', 5)


def timber(pts, t=.2, y=-.03, mat='timber_dark'):
    """露明木架：pts 是一对对端点 (x0, z0, x1, z1)"""
    for x0, z0, x1, z1 in pts:
        L = math.hypot(x1 - x0, z1 - z0)
        with at((x0 + x1) / 2, 0, (z0 + z1) / 2, ry=-math.degrees(math.atan2(z1 - z0, x1 - x0))):
            dy = random.uniform(0, .008) + (.012 if abs(x1 - x0) > abs(z1 - z0) else 0)
            box((-L / 2, y - dy - .03, -t / 2), (L / 2, y + .08, t / 2), mat, .02)


@asset('shop_5', group='street', edge=4.2)
def flowers():
    """花店：半木架的老屋，厚厚一顶波浪檐的鼠尾草绿大屋顶，右边鼓出一座铁架玻璃花房，花藤爬满墙"""
    W, T, wd = 'plaster_cream', 'trim_cream', 'timber_mint'
    f = Front()
    f.show(-4.4, .9, 3.8, 2.3, 'seg', wd, None, 4, .72)
    f.door(-.9, 1.6, 2.55, 'round', wd, T)
    f.holes.append(rect(1.9, .7, 6.3, 3.6))
    f.done(rect(-7, 0, 7, 3.9), 'stone_cream')
    # 挑出来的二层：地梁和一排梁头
    box((-6.98, -.55, 3.85), (6.98, .05, 4.12), 'timber_dark', .03)
    for i in range(12):
        x = -6.6 + i * 1.2
        box((x - .1, -.68, 3.62), (x + .1, 0, 3.86), 'timber_dark', .03)
    J = -.5
    g = Front(J)
    for x in (-5.2, -2.6):
        g.win(x, 4.95, 1.3, 1.35, 'flat', 'timber_dark', 'timber_white', 3, 2, .1, flowers=['bloom_pink', 'bloom_lavender', 'bloom_white'])
    g.win(4.2, 4.95, 1.9, 1.35, 'flat', 'timber_dark', 'timber_white', 4, 2, .1, flowers=['bloom_red', 'bloom_yellow', 'bloom_pink'])
    g.done(rect(-7, 4.1, 7, 7.0), W)
    for s in (-1, 1):
        raw([(s * 7, J + TH, 4.1), (s * 7, TH, 4.1), (s * 7, TH, 7), (s * 7, J + TH, 7)], [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], W)
    P_ = [(-6.98, 4.22, 6.98, 4.22), (-6.98, 6.65, 6.98, 6.65)] + [(x, 4.3, x, 6.6) for x in (-6.86, -3.9, -1.3, .1, 2.6, 5.8, 6.86)]
    P_ += [(-1.2, 4.35, 0, 6.55), (.2, 6.55, 1.35, 4.35), (1.35, 4.35, 2.5, 6.55), (5.9, 4.35, 6.8, 6.55)]
    timber(P_, y=J)
    # 屋顶：檐口有两道波浪（眉窗）
    nx, zE, zR = 56, 6.85, 12.2
    def eave(x):
        return sum(1.25 * math.exp(-((x - c) / 1.25) ** 2 * 1.4) for c in (-3.9, 3.0))
    rows = [0, .08, .16, .26, .38, .52, .7, .85, 1]
    def rp(x, t, lift=0):
        y = J - .55 + (5 - J + .55) * t
        z = zE + (zR - zE) * t ** .92 + eave(x) * max(0, 1 - t / .5) ** 1.5
        return (x, y, z + lift)
    xs = [-7 + 14 * i / nx for i in range(nx + 1)]
    M = nx + 1
    raw([rp(x, t) for t in rows for x in xs], [(k * M + i, k * M + i + 1, (k + 1) * M + i + 1, (k + 1) * M + i) for k in range(len(rows) - 1) for i in range(nx)], 'roof_sage', 60)
    # 厚檐口
    e = [[rp(x, 0), (x, J - .5, rp(x, 0)[2] - .28), (x, J + .1, rp(x, 0)[2] - .2)] for x in xs]
    raw([p for r in e for p in r], [(3 * i, 3 * i + 1, 3 * i + 4, 3 * i + 3) for i in range(nx)] + [(3 * i + 1, 3 * i + 2, 3 * i + 5, 3 * i + 4) for i in range(nx)], 'timber_honey', 40)
    # 眉窗后面的墙和窗
    for c in (-3.9, 3.0):
        n = 16
        ww = [(c - 1.6 + 3.2 * i / n) for i in range(n + 1)]
        vs = [(x, J + .02, 6.85) for x in ww] + [(x, J + .02, rp(x, 0)[2] - .15) for x in ww]
        raw(vs, [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], W)
        h = Front(J - .02)
        h.trim(c, 6.98, 1.2, .72, 'seg', 'timber_dark', .09)
        h.glaze(c, 6.98, 1.2, .72, 'seg', 'timber_white', 3, [], J - .06)
    slope((7, 10.4, 6.9), (-7, 10.4, 6.9), (-7, 5, zR), (7, 5, zR), 'roof_sage')
    with lod(.5):
        shell(7.0, W, peak=[(p[1], p[2] - .1) for p in (rp(7, t) for t in (.2, .38, .7, 1))] + [(9.9, 7.2)])
    ridge((-6.98, 5, zR + .02), (6.98, 5, zR + .02), .2, 'roof_sage', .5)
    # 山尖里补一小块前挑的侧面
    for s in (-1, 1):
        ps = [(s * 7, *rp(7, t)[1:]) for t in rows[:6]]
        ps = [(p[0], p[1], p[2] - .02) for p in ps]
        raw([(s * 7, TH, 6.9), (s * 7, J, 6.9)] + ps, [tuple(range(len(ps) + 2))[::-1] if s > 0 else tuple(range(len(ps) + 2))], W)
    with at(5.0, 4.0, 0):
        chimney(0, 0, 9.5, 13.4, 1.1, 1.0, 'stone_cream', 3)
    dormer(-.4, 1.05, 8.75, 1.9, 1.25, 2.6, 'round', 'roof_sage', W, 'timber_dark', 'timber_white')
    with at(-.4, 5, zR + .15): spire(.16, 1.5, 'metal_gold')
    # 玻璃花房：半个八角，铁架、洋葱小顶
    cx, R = 4.1, 2.25
    with at(cx, .15, 0):
        A = [-90, -60, -30, 0, 30, 60, 90]
        p = [(R * sin(radians(a)), -R * cos(radians(a)) * .82) for a in A]
        def loop(k, z):
            return [(x * k, y * k, z) for x, y in p] + [(R * k, .1, z), (-R * k, .1, z)]
        loft([loop(1, 0), loop(1, .7)], 'stone_cream')
        loft([loop(1.05, .7), loop(1.05, .82)], T)
        for (ax, ay), (bx, by) in zip(p, p[1:]):
            rod((ax, ay, .8), (ax, ay, 3.1), .045, 'paint_mint', 6)
            mx, my = (ax + bx) / 2, (ay + by) / 2
            rod((mx, my, .8), (mx, my, 3.1), .02, 'paint_mint', 5)
            rod((ax, ay, 2.45), (bx, by, 2.45), .025, 'paint_mint', 5)
            tube([(ax + (bx - ax) * q / 8, ay + (by - ay) * q / 8, 2.47 + .55 * sin(pi * q / 8)) for q in range(9)], .02, 'paint_mint', 5)
        rod((*p[-1], .8), (*p[-1], 3.1), .045, 'paint_mint', 6)
        loft([loop(1.03, 3.05), loop(1.06, 3.22)], 'paint_mint')
        ks = [(1.02, 3.22), (1.02, 3.4), (.96, 3.62)]
        pr = [(1.02, 3.2), (1.0, 3.3), (.82, 3.42), (.5, 3.52)]
        for (k0, z0), (k1, z1) in zip(pr, pr[1:]):
            n = len(p)
            raw([(x * k0, y * k0, z0) for x, y in p] + [(x * k1, y * k1, z1) for x, y in p], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], 'glass_teal', 20)
        for x, y in p:
            tube([(x * k, y * k, z + .02) for k, z in pr], .03, 'paint_mint', 5)
        # 里面三层花台
        for j, (k, z, h) in enumerate(((.82, .82, .1), (.58, .82, .5), (.34, .82, .95))):
            loft([[(x * k, y * k, z) for x, y in p] + [(R * k, .1, z), (-R * k, .1, z)], [(x * k, y * k, z + h) for x, y in p] + [(R * k, .1, z + h), (-R * k, .1, z + h)]], 'timber_honey')
            for i, a in enumerate((-72, -44, -15, 15, 44, 72)):
                with at(R * k * .88 * sin(radians(a)), -R * k * .7 * cos(radians(a)), z + h):
                    bucket(['bloom_pink', 'bloom_yellow', 'bloom_lavender', 'bloom_red', 'bloom_white', 'bloom_orange'][(i + j * 2) % 6], .17, .2, 'paint_white')
        light(0, -.8, 2.8, '#ffe0a8', 5)
    fascia('花店', -.9, 3.2, 1.9, .68, 'paint_cream', 'paint_green', .54, gap=.3, y=-.62, edge='paint_green')
    awning(-4.4, 4.3, 3.45, 'canvas_mint', 'canvas_cream', 1.15, .5, 11)
    # 店里
    room('plaster_mint', h=3.5, lamps=((-4.4, 1.3),), x1=1.6)
    room('plaster_butter', h=3.8, lamps=(), x0=1.65)
    B = ['bloom_pink', 'bloom_yellow', 'bloom_lavender', 'bloom_red', 'bloom_white', 'bloom_orange']
    shelf(-4.4, 2.85, FL, 4.0, 2.4, 3, 'timber_honey', lambda r, i: bucket(B[(r * 2 + i) % 6], .17, .24, ('paint_white', 'paint_mint', 'metal_copper')[(r + i) % 3]), .5, .5)
    for i in range(6):
        with at(-5.95 + i * .62, .58, .92): bucket(B[i], .2, .28, ('metal_copper', 'paint_white')[i % 2])
    # 门口的花桶、爬藤
    for x, y, i, k in ((-2.45, -.5, 0, 1.3), (-2.0, -.95, 1, 1.1), (-6.4, -.55, 2, 1.3), (-5.7, -.7, 3, 1.1), (.6, -.7, 4, 1.3), (1.15, -1.15, 5, 1.1), (-3.2, -.65, 5, 1.2)):
        with at(x, y, 0, s=k): bucket(B[i], .22, .36, ('metal_steel', 'metal_copper', 'paint_white')[i % 3])
    garland([(-1.95, -.12, .3), (-2.0, -.12, 2.2), (-1.7, -.2, 3.2), (-.9, -.7, 4.05), (.2, -.7, 4.4), (1.2, -.62, 4.9), (1.6, -.62, 6.2)], .27, .21, ['bloom_pink', 'bloom_white'])
    garland([(-7 + .3, -.62, 6.3), (-6.7, -.65, 5.2), (-6.5, -.7, 4.2)], .3, .2, ['bloom_lavender', 'bloom_pink'])
    hang(.75, 5.35, flower_sign, .46, 'paint_cream', 'paint_green', y=J)


def flower_sign():
    for i in range(6):
        a = tau * i / 6
        with at(.17 * cos(a), -.02, .17 * sin(a), ry=-math.degrees(a)):
            sphere(.13, 'paint_pink', 8, 6, (1, .3, .7))
    with at(0, -.05, 0): sphere(.1, 'paint_yellow', 10, 6, (1, .5, 1))


def cane(h, r=.13, A='paint_red', B='paint_white', hook=.45, n=None):
    """拐杖糖柱：两色螺旋"""
    path = [(0, 0, h * i / 24) for i in range(25)]
    if hook:
        path += [(hook - hook * cos(pi * i / 10), 0, h + hook * sin(pi * i / 10)) for i in range(1, 11)]
    n, S = len(path), 12
    pts = [Vector(p) for p in path]
    L, vs, fs, ms = 0, [], [], []
    for i, p in enumerate(pts):
        t = (pts[min(n - 1, i + 1)] - pts[max(0, i - 1)]).normalized()
        L += (p - pts[i - 1]).length if i else 0
        side = Vector((0, -1, 0))
        up = t.cross(side)
        for j in range(S):
            a = tau * j / S + L * 5.2
            vs.append(p + (side * cos(a) + up * sin(a)) * r)
    for i in range(n - 1):
        for j in range(S):
            q = (i * S + j, i * S + (j + 1) % S, (i + 1) * S + (j + 1) % S, (i + 1) * S + j)
            fs.append(q[::-1])
            ms.append(A if j % 6 < 3 else B)
    fs += [tuple(range((n - 1) * S, n * S))[::-1], tuple(range(S))]
    ms += [A, A]
    v = sum(vs[f[0]].cross(vs[f[1]]).dot(vs[f[2]]) for f in fs)
    raw(vs, fs if v > 0 else [f[::-1] for f in fs], ms, 60)


def softserve(r, A='paint_cream', cone='timber_honey', h=None):
    """冰淇淋顶：蛋筒座上三圈奶油，尖顶打个弯"""
    lathe([(r * .55, 0), (r * .95, r * .9), (r * 1.08, r * .95), (r * 1.08, r * 1.15), (0, r * 1.15)], cone, 20, 40)
    pts = []
    for i in range(64):
        t = i / 63
        a, q = tau * 3.2 * t, r * .72 * (1 - t) ** .8
        pts.append((q * cos(a), q * sin(a), r * (1.35 + 2.1 * t)))
    tube(pts, lambda t: r * (.42 - .3 * t), A, 8)
    lathe([(r * .8, r * 1.1), (r * .7, r * 1.7), (r * .4, r * 2.5), (0, r * 3.2)], A, 16, 80)


@asset('shop_6', group='street', edge=4.2)
def candy():
    """糖果铺：粉白条纹墙，屋顶立着一只大旋涡棒棒糖当山墙，两角两座冰淇淋小塔"""
    T = 'trim_white'
    def stripes(z0, z1, holes, y=0):
        n = 14
        for i in range(n):
            a, b = -7 + 14 * i / n, -7 + 14 * (i + 1) / n
            m = 'plaster_pink' if i % 2 == 0 else 'plaster_white'
            yield a, b, m
    f = Front()
    f.show(-4.35, .85, 3.9, 2.5, 'seg', 'timber_white', 'trim_white', 4)
    f.show(4.35, .85, 3.9, 2.5, 'seg', 'timber_white', 'trim_white', 4)
    f.door(0, 1.9, 3.0, 'round', 'paint_pink', T)
    f.done(rect(-7, 0, 7, G), 'plaster_pink')
    band(-6.98, 6.98, 0, .3, 'paint_pink', .1)
    # 二层：粉白竖条（白条稍微鼓出来）
    zT = 7.6
    g = Front()
    W3 = (-4.4, 4.4)
    for x in W3:
        g.win(x, 5.1, 1.7, 1.7, 'round', T, 'timber_white', 2, [.45], key=False, flowers=['bloom_pink', 'bloom_yellow', 'bloom_white'])
    g.win(0, 5.0, 2.2, 0 + 1.9, 'round', T, 'timber_white', 4, [.42], flowers=['bloom_white', 'bloom_pink'])
    g.done(rect(-7, G, 7, zT), 'plaster_white')
    for i in range(12):
        x = -6.6 + i * 1.2
        if min(abs(x - q) for q in (-4.4, 0, 4.4)) > 1.25:
            box((x - .27, -.05, G + .3), (x + .27, .05, zT - .1), 'plaster_pink', .02)
    cornice(-7, 7, 4.45, T, .34, .34)
    # 奶油滴边的檐口
    cornice(-7, 7, 7.95, T, .5, .4)
    d = []
    for i in range(29):
        x = -7 + i * .5
        dr = .16 + .34 * abs(sin(i * 2.4))
        d += ([(x + .02, 7.55)] + [(x + .23 - .17 * cos(pi * q / 6), 7.55 - dr - .1 * sin(pi * q / 6)) for q in range(7)] + [(x + .44, 7.55)]) if x < 6.9 else []
    prism([(p[0], p[1]) for p in d] + [(6.98, 7.62), (-6.98, 7.62)], -.42, -.26, 'paint_pink')
    # 旋涡大糖
    with at(0, .1, 10.75):
        with at(0, -.12, 0): swirl(2.55, 'paint_pink', 'paint_white', .85, 16, 11, 1.9)
        with at(0, -.5, 0): sphere(.34, 'paint_red', 20, 10, (1, .6, 1))
        with at(rx=90):
            torus(2.62, .22, 'paint_cream', 56, 10)
        for i in range(24):
            a = tau * i / 24
            with at(2.62 * cos(a), -.22, 2.62 * sin(a)):
                sphere(.09, 'bulb_white' if i % 2 else 'bulb_pink', 8, 6)
    # 两侧托住圆盘的弧肩
    for s in (-1, 1):
        q = [(4.7, 7.9)] + [(4.7 - 2.7 * sin(pi / 2 * i / 8), 7.9 + 1.5 * (1 - cos(pi / 2 * i / 8))) for i in range(1, 9)] + [(0, 9.4), (0, 7.9)]
        with at(s=(s, 1, 1)):
            prism(q, .02, .45, 'plaster_pink')
            strip(q[:-1], .14, -.08, .52, T)
            # 冰淇淋小塔
            with at(5.85, .85, 7.9):
                lathe([(1.0, 0), (1.0, .2), (.92, .28), (.92, 1.1), (1.05, 1.2), (1.05, 1.34)], T, 24, 40)
                softserve(1.0, 'paint_cream' if s > 0 else 'paint_pink')
                with at(.05, 0, 3.45): sphere(.24, 'paint_red', 14, 10)
                for _ in around(6, .93, 30):
                    sphere(.1, 'bulb_pink', 8, 6)
    # 屋面
    prof = [(.5, 7.8), (.6, 9.0), (1.4, 10.1), (3.0, 10.7), (5, 10.9), (7, 10.7), (8.6, 10.1), (9.6, 9.0), (10.1, 7.6)]
    for a, b in zip(prof, prof[1:]):
        slope((-7, *a), (7, *a), (7, *b), (-7, *b), 'roof_pink', .1)
    with lod(.5):
        shell(zT, 'plaster_pink', peak=[(y, z - .06) for y, z in prof[1:-1]])
    # 门口：拐杖糖柱、瓜篷、大棒棒糖
    for s in (-1, 1):
        with at(s * 1.42, -.95, 0, rz=0 if s < 0 else 180):
            cyl(.26, 0, .22, 'paint_white', 16, ch=.05)
            cane(3.1, .14, hook=.42)
        with at(s * 6.72, -.45, 0):
            cyl(.2, 0, .18, 'paint_white', 14, ch=.05)
            rod((0, 0, .1), (0, 0, 2.1), .045, 'paint_white', 8)
            with at(0, 0, 2.45, rz=0): swirl(.4, *(('paint_yellow', 'paint_orange') if s < 0 else ('paint_mint', 'paint_white')), .3, 10, 5)
    dome_awning(0, 3.6, 3.45, 'canvas_pink', 'canvas_cream', .85, 1.5, 9)
    for s in (-1, 1):
        awning(s * 4.4, 4.5, 3.55, 'canvas_pink', 'canvas_cream', 1.1, .42, 11, .3)
    fascia('糖果铺', -4.4, 3.62, 3.5, .8, 'paint_white', 'paint_red', .64, edge='paint_pink', gap=.4)
    for i in range(5):
        with at(3.0 + i * .7, -.14, 4.02): swirl(.27, *(('paint_red', 'paint_white'), ('paint_mint', 'paint_white'), ('paint_yellow', 'paint_orange'))[i % 3], .16, 8, 5)
    # 店里
    room('plaster_mint', lamps=((-4.35, 1.3), (4.35, 1.3)))
    C = ['paint_red', 'paint_yellow', 'paint_mint', 'paint_lilac', 'paint_orange', 'paint_sky', 'paint_pink', 'paint_green']
    for s in (-1, 1):
        shelf(s * 4.35, 2.85, FL, 4.2, 2.8, 4, 'timber_white', lambda r, i: jar(C[(r * 3 + i) % 8], 1.4), .6)
        for i in range(8):
            with lod(.7), at(s * 4.35 - 1.65 + i * .47, .5 + .16 * (i % 2), .87):
                jar(C[i], 1.35) if i % 2 == 0 else lolly(C[(i + 3) % 8], 'paint_white', .17, .5)
    hang(-2.05, 5.0, lambda: swirl(.4, 'paint_red', 'paint_white', .1, 12, 5), .48, 'paint_white', 'paint_pink')
    light(0, -.9, 3.2, '#ffc0d0', 6)


@asset('shop_7', group='street', edge=4.2)
def photo_studio():
    """照相馆：整个二层就是一台相机——大圆窗是镜头，屋顶上有取景器、闪光灯和快门；后面是斜玻璃顶的影棚"""
    W, T, wd = 'plaster_coral', 'trim_cream', 'timber_dark'
    f = Front()
    f.show(-4.75, .85, 3.3, 2.4, 'flat', wd, None, 3)
    f.show(-.9, .85, 2.9, 2.4, 'flat', wd, None, 3)
    f.show(5.5, .85, 1.8, 2.4, 'flat', wd, None, 2)
    f.door(2.9, 1.8, 2.9, 'flat', wd, T)
    f.done(rect(-7, 0, 7, G), 'stone_cream')
    band(-6.98, 6.98, 0, .3, 'trim_grey', .1)
    # 影院式的灯牌雨棚
    m = [(-6.8, 0), (-6.3, -1.3), (6.3, -1.3), (6.8, 0)]
    loft([[(x, y, 3.42) for x, y in m], [(x, y, 4.2) for x, y in m]], 'paint_teal')
    for z in (3.42, 4.18):
        tube([(x, y - .01, z) for x, y in m], .05, 'metal_gold', 6)
    line = [(-6.72, -.2, 0), (-6.32, -1.33, 0), (6.32, -1.33, 0), (6.72, -.2, 0)]
    for z in (3.52, 4.08):
        bulbs([(p.x, p.y, z) for p in resample(line, .42)], .045, 'bulb_warm')
    with at(0, -1.33, 3.58): sign('照相馆', .58, 'bulb_white', .8)
    for i in range(9):
        with at(-5.6 + i * 1.4, -.7, 3.42): lathe([(0, -.05), (.08, -.04), (.1, 0)], 'bulb_warm', 8)
    # 相机：机身
    zT, cx, cz, R = 9.5, -1.6, 6.95, 1.95
    g = Front()
    g.holes.append(opening(2 * R - .5, 0, 'circle', cx, cz, 20))
    g.win(4.9, 5.3, 1.5, 2.3, 'flat', T, 'timber_dark', 3, 4, .14)
    g.win(2.5, 5.3, .8, 2.3, 'flat', T, 'timber_dark', 1, 4, .14)
    g.done(rect(-7, G, 7, zT), W, True)
    for x in (-6.72, 6.72):
        pilaster(x, 4.25, 9.0, .5, .16, T)
    # 镜头：一圈套一圈，越往里越深
    with at(cx, 0, cz, rx=90):
        lathe([(R + .5, -.05), (R + .5, .16), (R + .42, .22), (R + .28, .22), (R + .22, .16)], T, 56, 40)
        lathe([(R + .24, -.05), (R + .24, .5), (R + .18, .58), (R + .02, .58), (R - .02, .5), (R - .04, .3)], 'paint_black', 56, 40)
        for i in range(40):
            with at(rz=9 * i): box((-.05, -R - .275, .2), (.05, -R - .22, .46), 'metal_iron', 0)
        lathe([(R - .02, .3), (R - .02, .44), (R - .1, .48), (R - .22, .44), (R - .22, .12)], 'metal_gold', 56, 40)
        lathe([(R - .2, .12), (R - .2, .2), (R - .42, .16), (R - .46, -.05)], 'paint_black', 56, 40)
        lathe([(R - .43, -.12), (1.0, .05), (.5, .13), (0, .16)], 'glass_window', 40, 80)
        for i in range(6):   # 光圈叶片做窗棂
            a = tau * i / 6
            b = a + 1.05
            rod(((R - .45) * cos(a), (R - .45) * sin(a), .0), (.62 * cos(b), .62 * sin(b), .16), .04, 'metal_brass', 6)
            c = a + tau / 6 + 1.05
            rod((.62 * cos(b), .62 * sin(b), .16), (.62 * cos(c), .62 * sin(c), .16), .04, 'metal_brass', 6)
    # 顶盖
    cornice(-7, 7, zT + .3, T, .42, .55, .35)
    band(-6.98, 6.98, zT + .28, .5, 'trim_cream', .06)
    box((-6.98, .0, zT + .3), (6.98, .4, zT + .82), T, .04)
    # 取景器
    with at(cx, .9, zT + .5):
        loft([[(-1.9, -1.0, 0), (1.9, -1.0, 0), (1.9, 1.2, 0), (-1.9, 1.2, 0)], [(-1.8, -1.0, .75), (1.8, -1.0, .75), (1.8, 1.2, .75), (-1.8, 1.2, .75)], [(-1.0, -.8, 1.75), (1.0, -.8, 1.75), (1.0, 1.0, 1.75), (-1.0, 1.0, 1.75)]], 'roof_teal', smooth=20)
        cbox(2.3, 2.1, .16, T, .04, 1.7)
        with at(0, -1.02, .1):
            box((-.95, -.12, 0), (.95, .1, .62), 'metal_brass', .05)
            box((-.8, -.14, .1), (.8, .0, .52), 'glass_window', .02)
        cbox(.9, .7, .2, 'metal_iron', .04, 1.84)
    # 快门钮、过片轮
    with at(-5.6, .75, zT + .3):
        lathe([(.62, 0), (.62, .6), (.5, .68), (.46, .68), (.46, .8), (.4, .92), (0, .96)], 'metal_brass', 24, 40)
        cyl(.34, .9, 1.15, 'paint_red', 20, ch=.08)
    with at(3.1, .85, zT + .3):
        lathe([(.7, 0), (.7, .62), (.66, .68), (0, .7)], 'metal_iron', 28, 30)
        for i in range(20):
            with at(rz=18 * i): box((-.04, -.74, .55 - .4), (.04, -.69, .6), 'metal_brass', 0)
        cyl(.3, .68, .82, 'metal_brass', 16)
    # 闪光灯
    with at(5.4, .7, zT + .3):
        rod((0, 0, 0), (0, 0, 1.3), .12, 'metal_iron', 10)
        box((-.55, -.35, 1.15), (.55, .35, 2.0), 'paint_black', .08)
        with at(0, -.35, 1.75, rx=90):
            lathe([(.1, 0), (.32, 0), (.66, .26), (.74, .5), (.7, .5), (.62, .3), (.3, .06), (0, .02)], 'metal_steel', 28, 60)
            with at(0, 0, .28): sphere(.2, 'bulb_white', 14, 10)
    # 影棚：斜玻璃顶
    pr = [(.4, zT), (2.6, zT + .1), (7.0, 12.0), (9.9, 8.0)]
    slope((-7, .4, zT + .1), (7, .4, zT + .1), (7, 2.7, zT + .1), (-7, 2.7, zT + .1), 'trim_grey', .1)
    slope((-7, 2.6, zT), (7, 2.6, zT), (7, 6.6, 12.0), (-7, 6.6, 12.0), 'glass_window', .1, 'metal_iron')
    slope((7, 10.2, 8.0), (-7, 10.2, 8.0), (-7, 6.6, 12.0), (7, 6.6, 12.0), 'roof_teal')
    for i in range(11):
        x = -6.95 + 1.39 * i
        rod((x, 2.6, zT + .05), (x, 6.6, 12.05), .05, 'metal_iron', 6)
    for t in (.0, .33, .66, 1):
        rod((-6.98, 2.6 + 4 * t, zT + .05 + (12 - zT) * t), (6.98, 2.6 + 4 * t, zT + .05 + (12 - zT) * t), .05, 'metal_iron', 6)
    with lod(.5):
        shell(8.0, W, peak=[(.36, zT), (2.6, zT - .02), (6.6, 11.9)], base='stone_cream')
    # 店里
    room('plaster_sky', lamps=((-4.7, 1.3), (-.9, 1.3), (5.5, 1.3)), h=3.7)
    for x0, n in ((-6.1, 5), (-2.1, 4), (4.95, 2)):
        for i in range(n):
            for j in range(3):
                with lod(.4), at(x0 + i * .66, 2.86, 1.0 + j * .82): photo(.48, .64, ('timber_dark', 'metal_gold', 'timber_white')[(i + j) % 3], i + j * 2)
    for x, h in ((-5.7, 1.45), (-3.8, 1.6), (-.9, 1.5), (5.5, 1.35)):
        with lod(.7), at(x, 1.0, FL): tripod(h, lambda: camera(1.5))
    for i, x in enumerate((-4.75, -1.8, 0.05, 4.95, 6.05)):
        with at(x, .5, .87):
            camera(1.25, ('paint_brown', 'paint_teal', 'paint_red')[i % 3]) if i % 2 == 0 else photo(.4, .5, 'metal_gold', i)
    hang(1.45, 5.35, camera_sign, .48)
    light(0, -1.0, 3.2, '#ffd08a', 6)


def camera_sign():
    box((-.3, -.05, -.18), (.3, .0, .16), 'paint_black', .03)
    box((-.12, -.05, .14), (.12, .0, .25), 'paint_black', .02)
    with at(0, -.05, -.01, rx=90):
        lathe([(.15, 0), (.15, .04), (.11, .05), (.1, .03), (0, .04)], 'metal_gold', 18)


def clockface(r, mat='paint_white', y=0):
    """钟盘，立着朝 −Y"""
    with at(0, y, 0):
        with at(rx=90):
            cyl(r, 0, .06, mat, 32)
            with at(0, 0, .05): torus(r, r * .09, 'metal_gold', 32, 8)
        for i in range(12):
            with at(ry=30 * i): box((-.025 * r * (2 if i % 3 == 0 else 1), -.085, r * .7), (.025 * r * (2 if i % 3 == 0 else 1), -.05, r * .86), 'paint_aubergine', 0)
        for a, l, w in ((-55, .5, .06), (62, .72, .04)):
            with at(ry=a): prism([(-w * r, -.08 * r), (w * r, -.08 * r), (w * r * .9, l * r * .7), (0, l * r), (-w * r * .9, l * r * .7)], -.11 - .01 * w * 100, -.095 - .01 * w * 100, 'paint_aubergine')
        with at(0, -.12, 0): sphere(r * .08, 'metal_gold', 10, 6, (1, .6, 1))


@asset('shop_8', group='street', edge=4.2)
def post():
    """邮局：奶油石墙，三联拱廊，女儿墙花栏杆，正中一座四面钟塔"""
    W, S, T, wd = 'plaster_cream', 'stone_cream', 'trim_cream', 'timber_red'
    f = Front()
    for s in (-1, 1):
        f.show(s * 4.5, .8, 3.2, 2.95, 'round', wd, T, 3, .5)
    f.door(0, 2.1, 3.3, 'round', wd, T)
    f.done(rect(-7, 0, 7, G), S)
    band(-6.98, 6.98, 0, .35, 'trim_grey', .12)
    for x in (-6.65, -2.35, 2.35, 6.65):
        pilaster(x, 0, 4.1, .55, .2, T)
    cornice(-7, 7, 4.5, T, .42, .42, .3)
    fascia('邮局', 0, 4.52, 3.4, .84, 'paint_red', 'paint_cream', size=.66, y=-.18, gap=.7)
    # 二层
    zT = 8.0
    g = Front()
    for x in (-5.3, -3.4, 3.4, 5.3):
        g.win(x, 5.1, 1.05, 1.9, 'round', T, 'timber_white', 2, [.35, .66], .13, key=True)
    g.win(0, 5.75, 1.6, 1.5, 'round', T, 'timber_white', 3, [.45], .14)
    g.done(rect(-7, G, 7, zT), W)
    for x in (-6.65, -4.35, -2.3, 2.3, 4.35, 6.65):
        pilaster(x, 4.5, 7.7, .4, .12, T)
    cornice(-7, 7, zT + .15, T, .5, .5, .3)
    # 女儿墙栏杆
    for s in (-1, 1):
        a, b = (2.0, 6.95) if s > 0 else (-6.95, -2.0)
        box((a, -.18, zT + .15), (b, .16, zT + .33), T, .03)
        box((a, -.2, zT + .95), (b, .18, zT + 1.1), T, .04)
        n = 13
        for i in range(n):
            lathe_at(a + (b - a) * (i + .5) / n, 0, zT + .32, [(.07, 0), (.05, .06), (.1, .22), (.05, .46), (.07, .56), (.07, .64)], T, 10)
        for x in (a + .2, b - .2) if s > 0 else (a + .2, b - .2):
            box((x - .24, -.24, zT + .15), (x + .24, .22, zT + 1.2), T, .04)
        with at(s * 6.72, 0, zT + 1.2):
            lathe([(.12, 0), (.18, .08), (.26, .28), (.2, .46), (.06, .56), (.05, .66), (0, .74)], 'metal_gold', 14, 60)
    # 钟塔
    with at(0, 1.45, 0):
        hw = 1.65
        for a in (0, 90, 180, 270):
            with at(rz=a), at(0, -hw, 0):
                raw([(-hw, 0, zT - .3), (hw, 0, zT - .3), (hw, 0, 11.9), (-hw, 0, 11.9)], [(0, 1, 2, 3)], W)
                for s in (-1, 1):
                    box((s * hw - .2, -.1, zT + .1), (s * hw + .2, .3, 11.6), T, .04) if s > 0 else None
                with at(0, -.03, 10.3): clockface(1.12)
                band(-hw, hw, zT + .7, .2, T, .1)
                # 钟上的小山花
                strip([(hw + .25, 11.75), (1.1, 11.8), (.7, 12.2), (0, 12.5), (-.7, 12.2), (-1.1, 11.8), (-hw - .25, 11.75)], .2, -.32, .1, T)
                prism([(-1.15, 11.6), (1.15, 11.6), (1.1, 11.8), (.7, 12.2), (0, 12.5), (-.7, 12.2), (-1.1, 11.8)], -.1, .3, W)
        def sq(k, z):
            return [(-k, -k, z), (k, -k, z), (k, k, z), (-k, k, z)]
        loft([sq(hw + .22, 11.7), sq(hw + .3, 11.8), sq(hw + .3, 11.95)], T)
        loft([sq(1.85, 11.95), sq(1.5, 12.3), sq(1.1, 12.8), sq(.72, 13.4), sq(.42, 13.9), sq(.3, 14.1)], 'roof_blue', smooth=20)
        with at(0, 0, 14.08): spire(.2, .92, 'metal_gold')
    # 屋面
    slope((-7, .3, zT), (7, .3, zT), (7, 5.2, 9.9), (-7, 5.2, 9.9), 'roof_blue')
    slope((7, 10.2, 7.7), (-7, 10.2, 7.7), (-7, 5.2, 9.9), (7, 5.2, 9.9), 'roof_blue')
    ridge((-6.98, 5.2, 9.92), (6.98, 5.2, 9.92), .13, 'roof_blue')
    with lod(.5):
        shell(7.7, W, peak=[(.36, 7.95), (5.2, 9.75)], base=S)
    chimney(-5.5, 6.5, 8.8, 11, .9, .8)
    # 门口：邮筒、灯、雨篷
    dome_awning(0, 3.0, 2.95, 'canvas_red', 'canvas_cream', 1.0, 1.25, 9)
    with at(-2.35, -.75, 0): mailbox()
    room('plaster_sky', lamps=((-4.5, 1.4), (4.5, 1.4)))
    P3 = ['timber_honey', 'timber_raw', 'paint_pink', 'paint_cream', 'paint_yellow']
    def pack(r, i):
        k = (r * 3 + i) % 5
        parcel(.3 + .02 * k, .26, .16 + .05 * (k % 3), P3[k], ('paint_red', 'paint_white', 'paint_teal')[(r + i) % 3])
        if k == 1:
            with at(.02, 0, .24): parcel(.2, .18, .12, 'paint_pink', 'paint_white')
    for s in (-1, 1):
        shelf(s * 4.5, 2.85, FL, 3.7, 2.85, 4, 'timber_honey', pack, .46)
        for i in range(4):
            with at(s * 4.5 - 1.15 + i * .77, .6, .82, rz=(6, -9, 4, 12)[i]):
                parcel(.5, .36, .26 + .1 * (i % 2), P3[(i + (s > 0)) % 5], 'paint_red' if i % 2 else 'paint_white')
                with at(.0, 0, .27 + .1 * (i % 2), rz=20): parcel(.3, .24, .16, P3[(i + 2) % 5], 'paint_teal')
    hang(6.65, 5.0, letter_sign, .46, 'paint_red', y=-.12)
    for s in (-1, 1):
        with at(s * 1.65, -.2, 3.3):
            rod((0, 0, 0), (0, -.3, .05), .02, 'metal_iron', 6)
            with at(0, -.3, -.28):
                lathe([(0, -.02), (.1, 0), (.13, .22), (.05, .32)], 'bulb_warm', 8, 30)
                lathe([(.16, .2), (.06, .34), (.02, .42), (0, .42)], 'metal_iron', 8, 30)
    light(0, -.8, 3.2, '#ffcf8a', 6)


def letter_sign():
    box((-.3, -.05, -.19), (.3, .0, .19), 'paint_white', .02)
    prism([(-.29, .18), (0, -.06), (.29, .18), (.25, .18), (0, -.02), (-.25, .18)], -.065, -.045, 'paint_red')
    with at(0, -.06, -.04): sphere(.05, 'metal_gold', 8, 6, (1, .5, 1))


def mailbox():
    """红邮筒，高 1.5"""
    lathe([(0, 0), (.33, 0), (.33, .12), (.28, .16), (.27, 1.15), (.35, 1.2), (.35, 1.28), (.28, 1.36), (.12, 1.44), (0, 1.46)], 'paint_red', 24, 40)
    box((-.17, -.31, .98), (.17, -.22, 1.07), 'paint_black', .02)
    box((-.19, -.33, 1.06), (.19, -.22, 1.1), 'metal_gold', .01)
    box((-.15, -.3, .5), (.15, -.24, .82), 'paint_white', .02)
    with at(0, 0, .16): torus(.285, .02, 'metal_gold', 24, 6)


if __name__ == '__main__':
    main()
