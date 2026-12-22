"""城堡一家：城堡、过湖石桥、园区大门、喷泉。共用的洋葱顶、尖拱花窗、小拱券檐在前半截"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from kit import _m

WALL, TRIM, STONE, ROOF, TILE, GOLD = 'plaster_aubergine', 'trim_cream', 'stone_cream', 'roof_sage', 'roof_terracotta', 'metal_gold'


# ---------- 展开面：u 沿墙走，d 往外，z 往上；平墙和圆塔用同一套零件 ----------
def flat(y=0):
    return lambda u, d, z: (u, y - d, z)


def bent(r):
    return lambda u, d, z: ((r + d) * sin(u / r), -(r + d) * cos(u / r), z)


def mould(mp, L, prof, mat, n=1, ends=True, smooth=35):
    """线脚：截面 prof = [(往外, 高), …] 由下往上，沿墙拉 L 米"""
    k = len(prof)
    vs = [mp(-L / 2 + L * i / n, d, z) for i in range(n + 1) for d, z in prof]
    fs = [(i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1) for i in range(n) for j in range(k - 1)]
    if ends:
        fs += [tuple(range(k))[::-1], tuple(range(n * k, n * k + k))]
    raw(vs, fs, mat, smooth)


def corbels(mp, L, n, z0, h, d, mat=TRIM, k=5):
    """一排小拱券托檐：n 个拱，底下是收进墙里的小牛腿"""
    w = L / n
    p = .15 * w
    ra = w / 2 - p
    zs, zt = z0 + h * .45, z0 + h
    rise = min(ra, h * .42)
    for i in range(n):
        c = -L / 2 + (i + .5) * w
        a = [(c + ra * cos(pi * j / k), zs + rise * sin(pi * j / k)) for j in range(k + 1)]
        m = k + 1
        vs = [mp(x, d, z) for x, z in a] + [mp(x, d, zt) for x, _ in a] + [mp(x, -.05, z) for x, z in a]
        vs += [mp(c + ra, d, zs), mp(c + ra + 2 * p, d, zs), mp(c + ra + 2 * p, d, zt), mp(c + ra, d, zt)]
        fs = [(j, m + j, m + j + 1, j + 1) for j in range(k)] + [(j, j + 1, 2 * m + j + 1, 2 * m + j) for j in range(k)] + [(3 * m, 3 * m + 1, 3 * m + 2, 3 * m + 3)]
        raw(vs, fs, mat, 40)
        u = c + w / 2
        lv = [(z0, .08, .55), (z0 + h * .1, .34, .8), (z0 + h * .26, .5, .8), (z0 + h * .34, .92, 1), (zs, 1, 1)]
        vs = [mp(u + s * p * f, dd, z) for z, e, f in lv for s, dd in ((-1, -.05), (-1, d * e), (1, d * e), (1, -.05))]
        raw(vs, [(3, 2, 1, 0)] + [(q * 4 + i, q * 4 + i + 1, q * 4 + i + 5, q * 4 + i + 4) for q in range(4) for i in range(3)], mat, 30)


# ---------- 尖拱 ----------
def pointed(w, h, n=8, rise=None, foot=0):
    """尖拱的轮廓：右脚 → 尖 → 左脚"""
    rise = rise or w * .78
    s = h - rise
    R = (w * w / 4 + rise * rise) / w
    am = math.asin(min(1, rise / R))
    q = [(w / 2 - R + R * cos(am * i / n), s + R * sin(am * i / n)) for i in range(n + 1)]
    q[-1] = (0, h)
    return [(w / 2, foot)] + q + [(-x, z) for x, z in q[-2::-1]] + [(-w / 2, foot)]


def ogee(w, h, rise, n=8, foot=0):
    """葱头拱：先鼓后收成一个尖，点数和 pointed 对得上"""
    s = h - rise
    a, b, c, d = (w / 2, s), (w / 2 * 1.04, s + rise * .62), (w * .05, s + rise * .5), (0, h)
    q = []
    for i in range(n + 1):
        t = i / n
        k = ((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3)
        q.append(tuple(sum(g * p[e] for g, p in zip(k, (a, b, c, d))) for e in (0, 1)))
    return [(w / 2, foot)] + q + [(-x, z) for x, z in q[-2::-1]] + [(-w / 2, foot)]


def band(a, b, y0, y1, mat, inner=True, outer=True, smooth=40, closed=False, back=False):
    """两条轮廓之间的一圈（a 里 b 外），正面在 y0，往后到 y1"""
    n = len(a)
    vs = [(x, y0, z) for x, z in a] + [(x, y0, z) for x, z in b] + [(x, y1, z) for x, z in a] + [(x, y1, z) for x, z in b]
    fs = []
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        fs.append((i, n + i, n + j, j))
        if inner:
            fs.append((i, j, 2 * n + j, 2 * n + i))
        if outer:
            fs.append((n + i, 3 * n + i, 3 * n + j, n + j))
        if back:
            fs.append((2 * n + i, 2 * n + j, 3 * n + j, 3 * n + i))
    if not closed:
        fs += [(0, 2 * n, 3 * n, n), (n - 1, 2 * n - 1, 4 * n - 1, 3 * n - 1)]
    raw(vs, fs, mat, smooth)


def pane(path, y, mat):
    raw([(x, y, z) for x, z in path], [tuple(range(len(path)))], mat, 10)


def ring2(cx, cz, r0, r1, y0, y1, mat, n=14, outer=False):
    c = lambda r: [(cx + r * cos(tau * i / n), cz + r * sin(tau * i / n)) for i in range(n)]
    band(c(r0), c(r1), y0, y1, mat, outer=outer, closed=True)


def arch_block(w, h, ow, oh, y0, y1, mat, n=8, rise=None):
    """实心墙块，中间一个打通的尖拱洞"""
    q = pointed(ow, oh, n, rise)
    m = len(q) // 2
    prism([(w / 2, 0), (w / 2, h), (0, h)] + q[:m + 1][::-1], y0, y1, mat)
    prism([(-w / 2, h), (-w / 2, 0)] + q[m:][::-1] + [(0, h)], y0, y1, mat)


def knob(r, mat=GOLD, seg=8):
    """小宝珠带尖，底在原点"""
    lathe([(r * .55, 0), (r * .4, r * .25), (r, r * .95), (r * .85, r * 1.5), (r * .22, r * 2.2), (0, r * 3)], mat, seg, 70)


def dots(pts, r=.07, mat='bulb_warm'):
    for p in pts:
        with at(*p):
            lathe([(0, -r), (r * .87, -r * .5), (r * .87, r * .5), (0, r)], mat, 5, 90)


def win(w, h, lights=2, glass='glass_window', t=.3, out=.3, depth=.45, n=6, hood=True, sill=True, tip=True):
    """花窗：洞底居中在原点，墙面在 y = 0。奶油石套往外凸，玻璃收在里面"""
    r1 = w * .78
    a, b = pointed(w, h, n), pointed(w + .24, h + .16, n, r1 + .1)
    c = ogee(w + 2 * t, h + t * 1.1 + w * .3, r1 + t * 1.1 + w * .3, n) if hood else pointed(w + 2 * t, h + t * 1.2, n, r1 + t * .8)
    band(b, c, -out, depth, TRIM)
    band(a, b, -out + .12, .1, TRIM, outer=False)
    pane(a, -.05, glass)
    f, g = -.05 - out * .4, .05 + w * .012       # 窗棂的正面、半宽
    s = h - r1
    if lights == 2:
        ww = w / 2
        for sx in (-1, 1):
            q, q2 = pointed(ww - 2 * g, s + ww * .55, 4, ww * .6), pointed(ww, s + ww * .55 + g * 1.4, 4, ww * .66)
            band([(x + sx * ww / 2, z) for x, z in q], [(x + sx * ww / 2, z) for x, z in q2], f, 0, TRIM, outer=False)
        ring2(0, s + ww * 1.02, w * .13, w * .13 + g * 1.5, f, 0, TRIM, 10, True)
    elif lights == 3:
        ww = w / 3
        for sx, top in ((-1, .3), (0, .95), (1, .3)):
            q, q2 = pointed(ww - 2 * g, s + ww * top, 5, ww * .62), pointed(ww, s + ww * top + g * 1.5, 5, ww * .68)
            band([(x + sx * ww, z) for x, z in q], [(x + sx * ww, z) for x, z in q2], f, 0, TRIM, outer=False)
        pane([(w * .11 * cos(tau * i / 12), s + w * .56 + w * .11 * sin(tau * i / 12)) for i in range(12)], -.09, 'glass_stained')
        ring2(0, s + w * .56, w * .1, w * .1 + g * 1.6, f, 0, TRIM, 12, True)
        for sx in (-1, 1):
            pane([(sx * ww * .78 + w * .095 * cos(tau * i / 12), s + w * .32 + w * .095 * sin(tau * i / 12)) for i in range(12)], -.09, 'glass_stained')
            ring2(sx * ww * .78, s + w * .32, w * .085, w * .085 + g * 1.6, f, 0, TRIM, 10, True)
        for k in range(1, 4):
            box((-w / 2, -.12, s * k / 4 - .03), (w / 2, 0, s * k / 4 + .03), TRIM, 0)
    else:
        box((-g * .7, f + .04, 0), (g * .7, 0, h - .1), TRIM, 0)
        box((-w / 2, f + .06, s * .55 - g * .6), (w / 2, 0, s * .55 + g * .6), TRIM, 0)
    if sill:
        k = w / 2 + t + .16
        box((-k, -out - .2, -.3), (k, depth, 0), TRIM, .05)
        box((-k + .14, -out - .06, -.5), (k - .14, depth, -.28), TRIM, 0)
        for sx in (-1, 1):
            box((sx * (w / 2 + t * .4) - .1, -out - .02, -.85), (sx * (w / 2 + t * .4) + .1, depth, -.45), TRIM, 0)
    if hood:
        for sx in (-1, 1):
            box((sx * (w / 2 + .1), -out - .07, s - .14), (sx * (w / 2 + t + .12), depth, s + .1), TRIM, .03 if w > 2 else 0)
        if tip:
            with at(0, -out * .5, h + t * 1.1 + w * .3 - .06):
                knob(.07 + w * .05, GOLD, 6)


# ---------- 洋葱顶、尖顶饰、圆塔 ----------
def star2(r, mat=GOLD):
    """两颗八角星十字插着，哪边看都是星"""
    star3(r, mat, 8, .4, .2)
    with at(rz=90):
        star3(r * .97, mat, 8, .4, .2)


def onion_prof(r, R, h, per=2):
    q = [(r, 0), (r + (R - r) * .72, .075), (R * .985, .2), (R, .31), (R * .965, .43), (R * .86, .56), (R * .66, .69), (R * .42, .8), (R * .235, .89), (R * .13, 1)]
    return [(p.x, p.y * h) for p in catmull([(a, b, 0) for a, b in q], per)]


def onion(r, R, h, ribs=10, mat=ROOF, rib=GOLD, sub=4, puff=.04, per=2, stars=True, rr=None):
    """洋葱顶：底半径 r、肚子半径 R、高 h（到脖子）。瓣是鼓的，金棱压在瓣与瓣的缝上"""
    pr = onion_prof(r, R, h, per)
    lathe(pr, mat, ribs * sub, 60, wob=lambda a, q, z: q * (1 - puff * (1 - abs(sin(a * ribs / 2))) ** 1.6))
    rr = rr or R * .017
    for i in around(ribs):
        tube([(0, -q * (1 - puff) - rr * .5, z) for q, z in pr], lambda t: rr * (1.15 - .4 * t), rib, 5 if R > 6 else 3)
        if stars:
            for k in ((.3, .74) if i % 2 else (.53,)):
                j = min(range(1, len(pr) - 1), key=lambda j: abs(pr[j][1] - k * h))
                (q0, z0), (q, z), (q1, z1) = pr[j - 1], pr[j], pr[j + 1]
                with at(0, -q * (1 - puff) - rr * 1.7, z, rx=-math.degrees(math.atan2(q0 - q1, z1 - z0))):
                    star3(R * .072, rib, 8, .45, .35)


def pinnacle(r, h):
    """尖顶饰：金箍、一个小洋葱、一串葫芦、八角星。r = 小洋葱的半径，h = 到星尖"""
    lathe([(r * .86, -.04 * h), (r * .98, .0), (r * .98, .03 * h), (r * .66, .05 * h), (r * .5, .1 * h), (r * .72, .125 * h), (r * .72, .145 * h), (r * .5, .16 * h)], GOLD, 14, 40)
    with at(0, 0, .155 * h):
        onion(r * .5, r, .27 * h, 6, sub=2, per=1, stars=False, puff=.03, rr=r * .05)
    k, z = r * .3, .41 * h
    lathe([(k * .7, z), (k * 1.3, z + .015 * h), (k * 1.3, z + .03 * h), (k * .6, z + .05 * h), (k * .55, z + .08 * h), (k * 1.15, z + .115 * h), (k * 1.15, z + .135 * h), (k * .45, z + .17 * h), (k * .4, z + .2 * h),
           (k * .8, z + .225 * h), (k * .8, z + .24 * h), (k * .3, z + .27 * h), (k * .2, h * .86)], GOLD, 10, 60)
    rs = max(.105 * h, r * .5)
    with at(0, 0, h - rs):
        star2(rs)


def egg(h, mat, seg=20, cap=GOLD):
    """立着的茄子，高 h：圆滚滚的身子、五瓣萼、把"""
    pr = catmull([(0, 0, 0), (.2, .02, 0), (.33, .13, 0), (.35, .27, 0), (.28, .46, 0), (.19, .62, 0), (.12, .74, 0), (0, .78, 0)], 3)
    lathe([(max(0, p.x) * h * .86, p.y * h) for p in pr], mat, seg, 80)
    lathe([(.26 * h, .48 * h), (.21 * h, .61 * h), (.145 * h, .73 * h), (.075 * h, .79 * h), (.05 * h, .86 * h), (.06 * h, .98 * h), (0, h)], cap, 20, 60, wob=lambda a, r, z: r * (1 - .3 * abs(sin(a * 2.5)) * (z < .7 * h)) if r > .2 * h else r)


def crown(r, zc, R, hd, hs, ribs, n, seg=48, bulb=True):
    """塔头：小拱券托檐、檐口、洋葱顶、尖顶饰。zc = 檐口顶的高；返回星尖的高"""
    d, hc = r * .15 + .2, r * .3 + .75
    zb = zc - .62 - hc
    lathe([(r, zb - .3), (r + .14, zb - .24), (r + .14, zb - .08), (r + .03, zb), (r + .03, zb + .1)], TRIM, seg)
    corbels(bent(r), tau * r, n, zb, hc, d)
    if r > 2:
        lathe([(r + .02, zb - 1.32), (r + .07, zb - 1.28), (r + .07, zb - 1.2), (r + .02, zb - 1.16)], TRIM, seg)
        mp, m = bent(r), n
        for i in range(m):
            u = tau * r * i / m
            w = .2 + r * .02
            raw([mp(u, .02, zb - .78 - w * 1.4), mp(u + w, .02, zb - .78), mp(u, .02, zb - .78 + w * 1.4), mp(u - w, .02, zb - .78), mp(u, .1, zb - .78)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], GOLD, 10)
    a = r + d
    lathe([(a - .05, zc - .62), (a + .06, zc - .62), (a + .06, zc - .5), (a + .16, zc - .44), (a + .34, zc - .24), (a + .42, zc - .2), (a + .42, zc - .04), (a + .36, zc), (a * .8, zc + .02)], TRIM, seg)
    q = a * .93
    lathe([(q, zc), (q, zc + .16), (q - .08, zc + .24)], GOLD, seg)
    with at(0, 0, zc + .2):
        onion(q - .1, R, hd, ribs, per=3 if R > 6 else 2, sub=6 if R > 6 else 4)
    if bulb:
        dots([((a + .4) * sin(tau * i / n), -(a + .4) * cos(tau * i / n), zc - .32) for i in range(n)], .08)
    with at(0, 0, zc + .2 + hd):
        pinnacle(R * .155 + .1, hs)
    return zc + .2 + hd + hs


def shaft(r, z1, z0=0, seg=48, base=True, belt=None):
    """塔身：石脚、灰泥墙，belt = 中间腰线的高（腰线以下粗一点）"""
    e = .14
    if base:
        lathe([(r + .42, z0), (r + .42, z0 + .5), (r + .34, z0 + .6), (r + .34, z0 + 1.35), (r + .42, z0 + 1.42), (r + .42, z0 + 1.56), (r + e, z0 + 1.7)], STONE, seg)
    if belt:
        lathe([(r + e, z) for z in (z0 + 1.6, z0 + 2.6, belt - 1.2, belt - .2)], WALL, seg)
        lathe([(r + e, belt - .32), (r + .3, belt - .24), (r + .34, belt - .1), (r + .34, belt + .02), (r + .1, belt + .16), (r, belt + .2)], TRIM, seg)
        z0 = belt
    lathe([(r, z) for z in (z0, z0 + 1.2, z1 - 3, z1 - 2, z1)], WALL, seg)


# ---------- 栏杆、卷涡、柱子、吊灯 ----------
def rail(pts, w, h, z, mat=TRIM):
    """方截面的横杆，沿 (x, y[, z]) 折线走"""
    q = [Vector(p) if len(p) > 2 else Vector((*p, 0)) for p in pts]
    vs, n = [], len(q)
    for i, p in enumerate(q):
        t = (q[min(n - 1, i + 1)] - q[max(0, i - 1)]).normalized()
        s = Vector((t.y, -t.x, 0)).normalized() * w / 2
        vs += [(p.x + e * s.x, p.y + e * s.y, p.z + z + f * h) for e, f in ((-1, 0), (1, 0), (1, .8), (.8, 1), (-.8, 1), (-1, .8))]
    raw(vs, [(i * 6 + j, (i + 1) * 6 + j, (i + 1) * 6 + (j + 1) % 6, i * 6 + (j + 1) % 6) for i in range(n - 1) for j in range(6)] + [tuple(range(6))[::-1], tuple(range(n * 6 - 6, n * 6))], mat, 30)


def balustrade(pts, h=1.05, step=.42, post=None, mat=TRIM, ball=True, seg=6):
    """石栏杆：茄子形的小栏杆柱，沿 (x, y[, z]) 折线；post = 隔几米一根大柱子"""
    pts = [Vector(p) if len(p) > 2 else Vector((*p, 0)) for p in pts]
    rail(pts, .3, .14, 0, mat)
    rail(pts, .34, .16, h - .16, mat)
    H = h - .3
    for p in resample(pts, step)[1:-1]:
        with at(p.x, p.y, p.z + .14):
            lathe([(.08, 0), (.05, H * .1), (.115, H * .32), (.1, H * .5), (.045, H * .78), (.08, H)], mat, seg, 70)
    for p in ([pts[0], pts[-1]] if not post else resample(pts, post)):
        with at(p.x, p.y, p.z - .05):
            cbox(.42, .42, h + .11, mat, .03)
            cbox(.54, .54, .1, mat, 0, h + .09)
            if ball:
                with at(0, 0, h + .18):
                    knob(.15, GOLD, 6)


def volute(r, turns, y0, y1, w, mat=TRIM, n=26, a0=0):
    """卷涡：绕原点往里卷的带子，起点角度 a0（度）"""
    a, b = [], []
    for i in range(n + 1):
        t = i / n
        q, th = r * (1 - t) ** .8 + r * .12, radians(a0) + tau * turns * t
        k = max(.03, q - w * (1 - .55 * t))
        a.append((k * cos(th), k * sin(th)))
        b.append((q * cos(th), q * sin(th)))
    band(a, b, y0, y1, mat, smooth=60, back=True)
    with at(0, y1, 0, rx=90):
        cyl(r * .2, 0, y1 - y0 + .06, GOLD, 12)


def strip(path, t, y0, y1, mat=TRIM):
    """沿 (x, z) 曲线的压顶，厚 t（往右手边长）"""
    a, b = [], []
    for i, p in enumerate(path):
        u, v = path[max(0, i - 1)], path[min(len(path) - 1, i + 1)]
        l = math.hypot(v[0] - u[0], v[1] - u[1])
        a.append(p)
        b.append((p[0] + (v[1] - u[1]) / l * t, p[1] - (v[0] - u[0]) / l * t))
    band(a, b, y0, y1, mat, back=True)


def column(r, h, mat=TRIM, seg=14):
    """圆柱：柱础、柱身、花瓣柱头"""
    cbox(r * 3, r * 3, r * .9, mat, .03)
    lathe([(r * 1.4, r * .9), (r * 1.45, r * 1.2), (r * 1.05, r * 1.6), (r, r * 2), (r * .9, h - r * 3.2), (r * 1.15, h - r * 3.1), (r * 1.15, h - r * 2.8), (r * .95, h - r * 2.7), (r * 1.2, h - r * 1.6), (r * 1.6, h - r * .8)], mat, seg)
    cbox(r * 3.4, r * 3.4, r * .8, mat, .03, h - r * .8)


def lantern(drop, s=1):
    """吊灯：链子、金箍、茄子形的灯泡。原点在吊点"""
    rod((0, 0, 0), (0, 0, -drop), .03, 'metal_iron', 6)
    with at(0, 0, -drop, s=s):
        lathe([(0, -1.25), (.05, -1.2), (.3, -1.0), (.36, -.72), (.26, -.36), (.16, -.16)], 'bulb_warm', 14, 80)
        lathe([(.2, -.2), (.42, -.3), (.3, -.1), (.1, .04), (.05, .2), (0, .22)], GOLD, 14)
        for _ in around(6):
            tube([(0, -.19, -.18), (0, -.3, -.36), (0, -.4, -.72), (0, -.34, -1.0), (0, -.04, -1.27)], .022, GOLD, 3)
        with at(0, 0, -1.3, rx=180):
            knob(.07)


def spread(path, step):
    return [(p.x, p.y) for p in resample([(x, z, 0) for x, z in path], step)]


def win_row(rows, lights=1, **k):
    for x, z, w, h in rows:
        with at(x, 0, z):
            win(w, h, lights, n=5, **k)


# ---------- 城堡 ----------
@asset('castle', group='arch', ao=2.6, edge=6)
def castle():
    # 主塔：从正立面里鼓出来，往上收成全园最大的洋葱顶
    ty, tr = -8.0, 5.5
    with at(0, ty, 0):
        shaft(tr, 28.9, 10.6, 64, base=False)
        lathe([(tr, 25.0), (tr + .16, 25.08), (tr + .16, 25.3), (tr, 25.4)], TRIM, 64)
        socket('fire0', 0, 0, crown(tr, 29.4, 8.5, 12.0, 8.4, 12, 28, 72))
        with at(0, -tr, 12.7):
            win(4.7, 8.6, 3, 'glass_window', .55, .55, 1.4, 9)
            for x, z in ogee(5.8, 10.615, 5.681, 9)[4:18]:
                if abs(x) > .3:
                    with at(x, -.4, z - .06):
                        knob(.13, TRIM, 6)
        for s in (-1, 1):
            with at(rz=s * 78), at(0, -tr, 18.6):
                win(1.3, 3, 1, depth=.6, n=4)
    # 正立面和打通的门洞
    fy, by, hw = -12.0, 12.5, 7.6
    arch_block(2 * hw, 14, 6.9, 8.6, fy, by, WALL, rise=5)
    q = pointed(6.5, 8.35, 8, 4.85)
    raw([(x, y, z) for y in (fy - 1.6, by + 1.2) for x, z in q], [(i, i + 1, i + 1 + len(q), i + len(q)) for i in range(len(q) - 1)], STONE, 40)
    box((-3.3, fy - 2.6, -.3), (3.3, by + 1.6, .03), 'paver_cream', 0)
    for y in (-9.4, -5, -.6, 3.8, 8.2):
        for rz in (0, 180):
            with at(0, y, 0, rz=rz):
                band(pointed(6.0, 8.0, 8, 4.65), pointed(6.5, 8.35, 8, 4.85), -.3, .3, TRIM, inner=rz == 0, outer=False)
        for s in (-1, 1):
            box((s * 2.92, y - .4, 0), (s * 3.3, y + .4, 1.1), STONE, .04)
            box((s * 2.9, y - .42, 3.15), (s * 3.3, y + .42, 3.4), TRIM, .04)
    for i, y in enumerate((-7.2, 1.6, 10.2)):
        with at(0, y, 7.9):
            lantern(1.7, 1.15)
            if i == 1:
                light(0, 0, -2.6, '#ffca80', 17, 1.5)
    for back in (0, 1):
        with at(rz=180 * back), at(0, -by if back else fy, 0):
            portal(1.3 if back else 2.8)
    # 阳台：往外弓的石栏杆
    bow = [(-5.4 * cos(pi * i / 18), -13.6 - 2.75 * max(0, sin(pi * i / 18)) ** .8) for i in range(19)]
    slab([(-5.6, -11.5)] + [(x * 1.02, y - .1) for x, y in bow] + [(5.6, -11.5)], 10.78, 11, TRIM, .05)
    slab([(-5.0, -11.5)] + [(x * .9, y + .55) for x, y in bow] + [(5.0, -11.5)], 10.35, 10.8, TRIM, .05)
    with at(0, 0, 11):
        balustrade([(-5.4, -12.2)] + bow + [(5.4, -12.2)], 1.1, .44, 3.1)
        light(0, -15.6, 2.6, '#ffd08a', 14, 1.3)
        light(0, -19.5, -5.5, '#ffca80', 14, 1)
        socket('balcony', 0, -14.4, 0)
    for s in (-1, 1):
        with at(s=(s, 1, 1)):
            gable(fy)
            wing()
        with at(0, fy, 0):
            ivy(flat(), [(s * 5.75, 5.6), (s * 5.95, 8), (s * 5.5, 10.6), (s * 5.7, 13.4), (s * 5.1, 15.6), (s * 4.5, 17.4)] if s < 0 else [(5.8, .4), (5.5, 3.4), (5.95, 6.5), (5.6, 9.4), (5.2, 13.2), (5.35, 15)])
    ivy_towers()
    # 主塔后面的正殿，背面也有一面带卷涡的山墙
    box((-6.2, -3, 13.5), (6.2, by - .3, 18.2), WALL, .05)
    for s in (-1, 1):
        with at(s * 6.2, 4.6, 0, rz=90 * s):
            corbels(flat(), 15.4, 11, 16.4, 1.3, .35, k=4)
            mould(flat(), 15.8, [(-.1, 17.65), (.42, 17.65), (.5, 17.8), (.72, 18), (.72, 18.2), (-.1, 18.25)], TRIM)
            for x in (-4.2, 0, 4.2):
                with at(x, 0, 14.4):
                    win(.9, 1.6, 1, n=4, sill=False, tip=False)
    raw([(-6.9, -4, 18.2), (6.9, -4, 18.2), (6.9, by - .6, 18.2), (-6.9, by - .6, 18.2), (0, -4, 24), (0, by - .6, 24)], [(1, 2, 5, 4), (3, 0, 4, 5), (0, 3, 2, 1), (0, 1, 4), (2, 3, 5)], TILE)
    tube([(0, -4, 24.02), (0, by - .4, 24.02)], .2, TRIM, 8)
    with at(0, by, 0, rz=180):
        back_gable()
        for s in (-1, 1):
            box((s * 5.6, -.25, 0), (s * 7.8, .1, 1.5), STONE, .06)
            box((s * 6.9, -.22, 1.5), (s * 7.75, .1, 13.6), TRIM, .06)
        mould(flat(), 15.6, [(-.05, 13.4), (.24, 13.4), (.34, 13.6), (.34, 13.8), (-.05, 13.9)], TRIM)
    # 六座圆塔：前排两座大的、两翼两座矮的、后面两座瘦高的，左右不一样高
    for i, (x, y, r, zc, R, hd, hs, n) in enumerate(((-14.5, -8.7, 3.5, 20.6, 5.2, 7.5, 6.2, 20), (14.5, -8.7, 3.5, 20.6, 5.2, 7.5, 6.2, 20),
                                                     (-23.9, -4.6, 2.65, 15.2, 4.05, 5.9, 5.0, 16), (23.9, -4.6, 2.65, 15.2, 4.05, 5.9, 5.0, 16),
                                                     (-11.2, 10.2, 2.7, 27.6, 4.0, 5.8, 5.4, 16), (11.6, 10.4, 2.6, 24.2, 3.8, 5.5, 5.0, 16))):
        with at(x, y, 0):
            big = i < 2
            shaft(r, zc - .5, 0, 36, True, 8.2 if big else 6.7)
            t = crown(r, zc, R, hd, hs, 10, n, 36)
            if i < 5:
                socket(f'fire{i + 1}', 0, 0, t)
            if i < 4:
                with at(0, -r - .14, 2.1):
                    win(1.15 if big else .95, 3.5 if big else 2.7, 1, 'glass_stained', .28, .26, .5, 5)
                with at(0, -r, 11.0 if big else 8.9):
                    win(2.2 if big else 1.7, 4.0 if big else 2.9, 2, 'glass_window', .4, .36, .75, 7)
                for a in (-90, 90) if big else (90,) if x > 0 else (-90,):
                    with at(rz=a), at(0, -r, 14.9 if big else 9.2):
                        win(1, 2.2, 1, n=4)
            else:
                for a, z in ((180, 3), (180, 12), (180, 19), (0, 20.2), (-90 if x < 0 else 90, 15)):
                    with at(rz=a), at(0, -r - (.14 if z < 6 else 0), z):
                        win(1.1, 2.6, 1, depth=.5, n=4)


def ivy_towers():
    with at(-14.5, -8.7, 0):
        ivy(bent(3.64), [(-2.6, 1.7), (-2.2, 4), (-2.7, 6), (-2.0, 7.9)])
        ivy(bent(3.5), [(-2.1, 8.4), (-2.5, 10.4), (-2.0, 12.6)], .34)
    with at(14.5, -8.7, 0):
        ivy(bent(3.64), [(2.9, 1.7), (2.3, 3.6), (2.6, 5.4)])
        ivy(bent(3.5), [(2.0, 16.6), (2.6, 15.0), (2.3, 13), (2.8, 11)], .36)
    with at(23.9, -4.6, 0):
        ivy(bent(2.79), [(-1.5, 1.7), (-1.9, 3.4), (-1.4, 5.2), (-1.7, 6.6)])
        ivy(bent(2.65), [(-1.7, 7), (-1.4, 9), (-1.8, 11)], .34)


def portal(p):
    """门套：一层层往里收的券，两侧圆柱和壁柱，上面一道檐。墙面在 y = 0，往外凸 p"""
    arch_block(10.4, 10.2, 8.5, 9.75, -p, .2, STONE, 10, rise=6.0)
    w, h, r = [6.0, 6.9, 7.7, 8.5], [8.0, 8.65, 9.2, 9.75], [4.65, 5.1, 5.55, 6.0]
    for i in range(3):
        band(pointed(w[i], h[i], 10, r[i]), pointed(w[i + 1], h[i + 1], 10, r[i + 1]), -p + .75 - i * .3, -p + 1.4, 'plaster_pink' if i == 1 else TRIM, outer=False)
        if i:
            for s in (-1, 1):
                with at(s * (w[i] / 2 + .12), -p + .72 - i * .3 + .3, 0):
                    column(.13, h[i] - r[i], TRIM, 10)
    dots([(x, -p + .1, z) for x, z in spread(pointed(8.1, 9.48, 10, 5.78), .62)], .075)
    with at(0, -p - .12, 9.55):
        star3(.5, GOLD, 8, .45, .3)
    for s in (-1, 1):
        with at(s * 3.35, -p, 8.55):
            ring2(0, 0, .72, .9, -.14, .02, TRIM, 20, True)
            pane([(.74 * cos(tau * i / 20), .74 * sin(tau * i / 20)) for i in range(20)], -.03, 'plaster_pink')
            with at(0, -.04, 0, ry=s * 28):
                emblem(.52)
    for s in (-1, 1):
        with at(s * 4.78, -p - .12, 0):
            column(.3, 10.2)
        box((s * 5.2, -p + .2, 0), (s * 5.6, .1, 10.2), TRIM, .04)
        box((s * 4.3, -p - .5, 0), (s * 5.75, .1, .7), STONE, .05)
    mould(flat(-p + .1), 11.6, [(-.3, 10.15), (.25, 10.15), (.3, 10.3), (.52, 10.5), (.6, 10.56), (.6, 10.74), (.5, 10.8), (-.3, 10.8)], TRIM)


def emblem(r):
    """浮雕茄子，高约 2r"""
    with at(s=(1, .4, 1)):
        lathe([(0, -r), (r * .34, -r * .95), (r * .56, -r * .66), (r * .56, -r * .34), (r * .36, r * .1), (r * .26, r * .42), (0, r * .5)], 'trim_aubergine', 14, 80)
        lathe([(r * .5, r * .1), (r * .3, r * .44), (r * .1, r * .62), (r * .08, r * .98), (0, r)], GOLD, 5, 40)


def ivy(mp, path, step=.3, leaf=.26, side=.45):
    """爬墙藤：path = 墙面上的 (u, z)，两边长叶子，间或一朵金花"""
    pts = catmull([(u, z, 0) for u, z in path], 6)
    tube([mp(p.x, .05, p.y) for p in pts], lambda t: .055 * (1 - .7 * t), 'timber_dark', 4)
    for i, p in enumerate(resample(pts, step)):
        for k in range(2):
            u, z, a = p.x + random.uniform(-side, side), p.y + random.uniform(-side, side) * .8, random.uniform(-.9, .9)
            l = leaf * random.uniform(.8, 1.35)
            c, s = cos(a), sin(a)
            q = [(0, .12, -l), (l * .62, .06, -l * .1), (0, .2, l * .75), (-l * .62, .06, -l * .1), (0, .22, -l * .1)]
            raw([mp(u + x * c - zz * s, d + .02 * k, z + x * s + zz * c) for x, d, zz in q], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], random.choice(('leaf_lime', 'leaf_hedge', 'leaf_lime', GOLD)), 80)


def gable(fy):
    """正立面右半边：往塔身上卷的山墙肩、角柱、小窗"""
    c = [(p.x, p.y) for p in catmull([(6.75, 15.3, 0), (5.95, 16.2, 0), (5.35, 18, 0), (4.85, 20.5, 0), (4.5, 23.4, 0), (4.2, 26.6, 0)], 4)]
    prism([(3, 13.6), (7.6, 13.6), (7.6, 14.9), (6.75, 14.9)] + c + [(3, 26.6)], fy, fy + 1.4, WALL)
    strip(c, .5, fy - .35, fy + 1.55)
    with at(6.55, 0, 15.75):
        volute(1.0, 1.6, fy - .5, fy + 1.5, .4, a0=130)
    # 角上的大壁柱，顶着一只小洋葱
    box((6.7, fy - .5, 0), (8.1, fy + .9, 1.5), STONE, .06)
    box((6.85, fy - .35, 1.4), (7.95, fy + .75, 14.1), TRIM, .08)
    box((7.12, fy - .43, 2.2), (7.68, fy, 12.9), 'plaster_pink', .04)
    for z, k in ((13.2, .1), (14.1, .2), (14.35, .34)):
        box((6.85 - k, fy - .35 - k, z), (7.95 + k, fy + .75 + k, z + .27), TRIM, .06)
    with at(7.4, fy + .2, 14.6):
        lathe([(.55, 0), (.5, .1), (.4, .5), (.6, .62), (.6, .74), (.45, .8)], TRIM, 16)
        with at(0, 0, .78):
            onion(.42, .72, 1.15, 8, sub=3, per=1, stars=False, rr=.03)
        with at(0, 0, 1.9):
            knob(.17)
    with at(6.15, fy, 1.6):
        win(.75, 3.2, 1, 'glass_stained', .2, .22, .2, 4)
    with at(6.0, fy, 10.9):
        win(.8, 1.7, 1, 'glass_window', .2, .22, .2, 4)


def back_gable():
    """背面的山墙：两边卷涡，中间一扇圆花窗"""
    c = [(p.x, p.y) for p in catmull([(6.9, 14.6, 0), (6.7, 17.2, 0), (5.6, 19, 0), (3.6, 20.2, 0), (2.3, 22, 0), (1.9, 24.2, 0)], 5)]
    a = [(1.9 * cos(radians(t)), 24.2 + .9 * sin(radians(t))) for t in (30, 60)] + [(0, 25.1)]
    e = c + a
    prism([(-7.2, 13.6), (7.2, 13.6)] + e + [(-x, z) for x, z in e[-2::-1]], 0, .9, WALL)
    for s in (-1, 1):
        with at(s=(s, 1, 1)):
            strip(e, .42, -.22, 1.05)
            with at(6.55, 0, 15.2):
                volute(.75, 1.4, -.35, 1.0, .3, a0=80)
    with at(0, .4, 25.4):
        knob(.42, GOLD, 12)
    ring2(0, 17.6, 1.65, 2.2, -.32, .1, TRIM, 24, True)
    pane([(1.7 * cos(tau * i / 24), 17.6 + 1.7 * sin(tau * i / 24)) for i in range(24)], -.05, 'glass_stained')
    ring2(0, 17.6, .42, .55, -.2, 0, TRIM, 14, True)
    for i in range(8):
        with at(0, 0, 17.6, ry=45 * i):
            box((-.05, -.17, .5), (.05, 0, 1.68), TRIM, 0)
    win_row(((-4.6, 14.6, 1, 2.2), (4.6, 14.6, 1, 2.2)))
    win_row(((0, 11.6, 1.5, 2.2),), 2)


def wing():
    """右翼楼：底层拱廊、二层窗、小拱券檐、陶瓦屋顶。x 7.6…24，y −6…10"""
    x0, x1, y0, y1, H = 7.6, 24.0, -6.0, 10.0, 13.9
    box((x0 - .3, y0, 0), (x1, y1, H), WALL, .05)
    box((x0, y0 - .25, 0), (x1 + .25, y1 + .25, 1.3), STONE, .06)
    for L, x, y, rz, n in ((16.4, 15.8, y0, 0, 16), (16.4, 15.8, y1, 180, 12), (16, x1, 2, 90, 12)):
        with at(x, y, 0, rz=rz):
            corbels(flat(), L, n, 12.2, 1.2, .38, k=4)
            mould(flat(), L + .9, [(-.1, 13.35), (.45, 13.35), (.5, 13.5), (.78, 13.72), (.86, 13.76), (.86, 13.95), (.78, 14), (-.1, 14)], TRIM)
            mould(flat(), L + .1, [(-.1, 6.55), (.2, 6.55), (.28, 6.7), (.28, 6.85), (.1, 7), (-.1, 7)], TRIM)
            with at(0, -.45, 14):
                balustrade([(-L / 2, 0), (L / 2, 0)], .95, .72 if rz == 0 else 1.25, 4.1, seg=5)
    # 屋顶
    a, b, z0, z1 = [(x0, y0 + .3), (x1 - .3, y0 + .3), (x1 - .3, y1 - .3), (x0, y1 - .3)], [(x0, 1.9), (18.6, 1.9), (18.6, 2.1), (x0, 2.1)], 14, 20.4
    raw([(*p, z0) for p in a] + [(*p, z1) for p in b], [(i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)] + [(4, 5, 6, 7)], TILE)
    tube([(x0, 2, z1 + .05), (18.6, 2, z1 + .05)], .2, TRIM, 8)
    for p in ((x1 - .3, y0 + .3), (x1 - .3, y1 - .3)):
        tube([(*p, z0 + .05), (18.6, 2, z1 + .05)], .15, TRIM, 6)
    with at(18.6, 2, z1 + .1):
        knob(.4, GOLD, 10)
    for x, y, rz in ((19.8, -2.8, 0), (12.2, 6.8, 180), (18.4, 6.8, 180)):
        with at(x, y, 15.9, rz=rz):
            dormer()
    # 前面的拱廊：真有进深的一条廊
    for cx, w in ((9.4, 4.0), (19.8, 4.4)):
        with at(cx, 0, 0):
            with at(0, -9.2, 0):
                arch_block(w, 6.3, 2.5, 5.2, 0, .8, STONE, 7, 2.1)
                band(pointed(2.5, 5.2, 7, 2.1), pointed(3.1, 5.6, 7, 2.35), -.16, .1, TRIM)
                mould(flat(0), w, [(-.7, 6.2), (.1, 6.2), (.18, 6.36), (.42, 6.55), (.42, 6.75), (-.7, 6.75)], TRIM)
                for s in (-1, 1):
                    with at(s * 1.42, -.1, 0):
                        column(.17, 3.2, TRIM, 10)
                with at(0, -.2, 5.62):
                    knob(.16)
            box((-w / 2, -9.0, 6.3), (w / 2, -5.9, 6.7), TRIM, 0)
            with at(0, -9.2, 6.74):
                balustrade([(-w / 2 + .1, 0), (w / 2 - .1, 0)], .95, .42)
            box((-w / 2, -9.2, 0), (w / 2, -5.9, .04), 'paver_cream', 0)
            with at(0, -6.25, 0):          # 廊里的门
                band(pointed(1.9, 3.9, 6), pointed(2.4, 4.3, 6, 1.75), -.2, .3, TRIM)
                pane(pointed(1.9, 3.9, 6), -.04, 'glass_window')
                for s in (-1, 1):
                    box((s * .08, -.12, .05), (s * .93, 0, 1.2), 'timber_dark', .02)
                    box((s * .02, -.14, 0), (s * .1, 0, 3.7), 'timber_dark', 0)
                    box((s * .82, -.14, 0), (s * .95, 0, 2.6), 'timber_dark', 0)
                box((-.95, -.15, 2.4), (.95, 0, 2.55), 'timber_dark', 0)
            with at(0, -7.6, 6.3):
                lantern(.7, .7)
            if cx < 10:
                light(.6, -12.4, 5.4, '#ffca80', 14, 1.2)
            with at(0, -6, 8.3):
                win(1.35 if cx < 10 else 1.5, 2.7, 2, 'glass_window', .3, .3, .2, 5)
    # 侧面、后面
    with at(x1, 0, 0, rz=90):
        win_row(((2.6, 8.3, 1.2, 2.6), (6.2, 8.3, 1.2, 2.6)))
        win_row(((2.6, 2.2, 1.2, 2.8), (6.2, 2.2, 1.2, 2.8)))
    with at(0, y1, 0, rz=180):
        win_row(((-17, 8.3, 1.3, 2.7), (-21, 8.3, 1.3, 2.7), (-17, 2.2, 1.3, 2.9), (-21, 2.2, 1.3, 2.9)), 2)
        for x in (-15.1, -19.0):
            box((x - .45, -.4, 0), (x + .45, .1, 12.3), TRIM, .06)
            box((x - .6, -.6, 0), (x + .6, .1, 1.6), STONE, .06)
    # 后角的小角楼
    with at(23.6, 9.6, 0):
        shaft(1.5, 17.5, 0, 24, True, 6.7)
        crown(1.5, 18, 2.4, 3.6, 3.2, 8, 12, 24, False)
        for a in (90, 180):
            with at(rz=a), at(0, -1.5, 9):
                win(.8, 2.2, 1, n=4)


def dormer():
    """屋顶上的小老虎窗"""
    box((-1.0, 0, -1.2), (1.0, 3.2, 1.5), WALL, .03)
    win(1.0, 1.9, 1, 'glass_window', .24, .25, .2, 5, sill=False)
    box((-1.2, -.35, -.25), (1.2, .1, 0), TRIM, .04)
    raw([(-1.3, .1, 1.35), (1.3, .1, 1.35), (1.3, 4.5, 1.35), (-1.3, 4.5, 1.35), (0, .1, 2.7), (0, 4.5, 2.7)], [(1, 2, 5, 4), (3, 0, 4, 5), (0, 1, 4), (0, 3, 2, 1)], TILE)


# ---------- 石桥 ----------
def humped(n=24):
    """桥面的起伏：中间比两头高 1.2"""
    return [(-19 + 38 * i / n, 1.2 * (1 - ((-19 + 38 * i / n) / 19) ** 2)) for i in range(n + 1)]


def post_lamp(h=2.6):
    """栏杆柱上的灯：石墩、铁杆、一盏茄子灯"""
    lathe([(.2, 0), (.12, .15), (.08, .5), (.06, h - .5), (.12, h - .4), (.12, h - .3), (.05, h - .2)], 'metal_iron', 10)
    with at(0, 0, h - .22):
        lathe([(0, 0), (.16, .02), (.3, .22), (.33, .42), (.25, .72), (.14, .95)], 'bulb_warm', 12, 80)
        lathe([(.2, .86), (.36, .78), (.2, 1.02), (.07, 1.14), (.04, 1.3), (0, 1.32)], GOLD, 12)
        for _ in around(5):
            tube([(0, -.1, -.02), (0, -.33, .22), (0, -.355, .42), (0, -.27, .74)], .02, GOLD, 4)
        light(0, 0, .4, '#ffd08a', 11)


@asset('castle_bridge', group='arch', ao=2.0, edge=3.5, ground=False)
def castle_bridge():
    top = humped()
    zt = lambda x: 1.2 * (1 - (x / 19) ** 2)
    arches = [(-11.0, 4.2, 2.75), (0, 5.0, 3.35), (11.0, 4.2, 2.75)]      # 圆心、半跨、矢高
    zs = -3.1
    with at(rz=90):          # 这里面 x 沿桥，y 横着
        low = [(-19, -5)]
        for c, r, h in arches:
            low += [(c - r, -5)] + arc(c, zs, r, 180, 0, 16, h) + [(c + r, -5)]
        low += [(19, -5)]
        prism(low + [(x, z - .12) for x, z in top[::-1]], -4.9, 4.9, STONE)
        for s in (0, 180):
            with at(rz=s):
                for c, r, h in arches:
                    band([(c + r, -5)] + arc(c, zs, r, 0, 180, 16, h) + [(c - r, -5)], [(c + r + .6, -5)] + arc(c, zs, r + .6, 0, 180, 16, h + .6) + [(c - r - .6, -5)], -5.1, -4.8, TRIM)
                    with at(c, 0, zs + h):          # 拱心石
                        loft([[(-.26, -5.2, -.12), (.26, -5.2, -.12), (.26, -4.8, -.12), (-.26, -4.8, -.12)], [(-.4, -5.26, .72), (.4, -5.26, .72), (.4, -4.8, .72), (-.4, -4.8, .72)]], TRIM)
                for x in (-5.9, 5.9):          # 分水尖和上面的半圆墩，灯柱就站在上面
                    with at(x, -4.9, 0):
                        lathe([(1.5, -5), (1.5, -1.9), (1.62, -1.8), (1.62, -1.6)], STONE, 20)
                        lathe([(1.5, -1.95), (1.72, -1.8), (1.72, -1.6), (1.62, -1.52), (1.42, -1.1), (1.1, -.72), (.95, -.55)], TRIM, 20, 50)
                        lathe([(.95, -.6), (.95, .3)], STONE, 20)
                        lathe([(.95, .2), (1.15, .42), (1.2, .5), (1.2, .66), (1.0, .8)], TRIM, 20)
                # 檐线、栏杆
                rail([(x, -5.0, z) for x, z in top], .6, .34, -.36)
                P3 = [(x, -4.82, z) for x, z in top]
                balustrade(P3, 1.1, .5, 38 / 6)
                for x in (-12.66, 0, 12.66):
                    with at(x, -4.82, zt(x)):
                        cbox(.8, .8, 1.5, TRIM, .05, -.4)
                        cbox(1.0, 1.0, .16, TRIM, .04, 1.1)
                        with at(0, -.41, .45):
                            emblem(.3)
                        with at(0, 0, 1.26):
                            post_lamp()
        # 桥面
        for a, b, m, dz in ((-4.7, -3.6, TRIM, .0), (-3.6, 3.6, 'paver_rose', -.03), (3.6, 4.7, TRIM, .0)):
            vs = [(x, y, z + dz) for x, z in top for y in (a, b)]
            raw(vs, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(top) - 1)], m, 40)


# ---------- 大门 ----------
def glyph_bulbs(s, size, y, step=.2, r=.05, mat='bulb_white'):
    """沿汉字的轮廓钉一圈小灯泡"""
    b = len(V)
    n = [len(l) for l in (F, FM, FS, VW)]
    text(s, size, GOLD, 0, 0)
    fs, vs = F[n[0]:], [_m[-1].inverted() @ v for v in V[b:]]
    del V[b:], F[n[0]:], FM[n[1]:], FS[n[2]:], VW[n[3]:]
    key = lambda i: (round(vs[i - b].x, 4), round(vs[i - b].z, 4))
    cnt = {}
    for f in fs:
        if abs((vs[f[1] - b] - vs[f[0] - b]).cross(vs[f[2] - b] - vs[f[0] - b]).y) < 1e-9:
            continue
        for i, j in zip(f, f[1:] + f[:1]):
            e = tuple(sorted((key(i), key(j))))
            cnt[e] = cnt.get(e, 0) + 1
    m = min(cnt.values())
    nx = {}
    for (p, q), c in cnt.items():
        if c == m and p != q:
            nx.setdefault(p, []).append(q)
            nx.setdefault(q, []).append(p)
    seen = set()
    for p0 in list(nx):
        if p0 in seen:
            continue
        loop, p = [p0], p0
        seen.add(p0)
        while True:
            q = next((k for k in nx[p] if k not in seen), None)
            if q is None:
                break
            seen.add(q)
            loop.append(q)
            p = q
        for q in resample([(x, y, z) for x, z in loop + [p0]], step)[:-1]:
            with at(*q):
                raw([(0, -r * 1.2, 0), (r, 0, 0), (0, 0, r), (-r, 0, 0), (0, 0, -r)], [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1)], mat, 90)


@asset('gate', group='arch', ao=1.8, edge=4)
def gate():
    # 中间的大拱
    arch_block(8, 9.4, 7.5, 6.95, -1.0, 1.0, STONE, 10, 4.6)
    for rz in (0, 180):
        with at(rz=rz):
            band(pointed(7.0, 6.6, 10, 4.4), pointed(7.5, 6.95, 10, 4.6), -1.12, 0, TRIM, outer=False)
            band(pointed(7.5, 6.95, 10, 4.6), pointed(8.0, 7.3, 10, 4.8), -1.25, -.9, 'plaster_pink')
    # 拱上面的卷涡山花
    c = [(p.x, p.y) for p in catmull([(3.9, 9.3, 0), (3.5, 9.9, 0), (2.3, 10.3, 0), (1.4, 11.2, 0), (0, 11.9, 0)], 5)]
    prism([(-3.9, 9.3)] + c + [(-x, z) for x, z in c[-2:0:-1]], -.8, .8, WALL)
    for s in (-1, 1):
        with at(s=(s, 1, 1)):
            strip(c, .32, -1.05, 1.05)
    with at(0, 0, 12.1):
        lathe([(.3, 0), (.36, .1), (.16, .22), (.14, .4)], GOLD, 12)
        with at(0, 0, 1.1):
            star2(.78)
    for rz in (0, 180):
        with at(rz=rz), at(0, -.82, 10.72):
            emblem(.62)
    # 招牌：压在两座塔前面，立体大字，灯泡描边
    def plaque(k):
        q = [(5.75 + k, 6.85 - k * .6), (5.75 + k, 8.9 + k)] + [(x, z + k) for x, z in arc(0, 8.9, 5.2, 0, 180, 24, .75)] + [(-5.75 - k, 8.9 + k), (-5.75 - k, 6.85 - k * .6)]
        return q + arc(0, 6.85 - k * .6, 5.2 + k * .5, 180, 0, 20, .5)
    with at(0, -2.2, 0):
        prism(plaque(0), -.1, .2, 'paint_aubergine')
        band(plaque(0), plaque(.22), -.24, .26, GOLD, closed=True)
        for i, c in enumerate('茄子乐园'):
            with at((i - 1.5) * 2.55, 0, 7.12 + (.12 if i in (1, 2) else 0)):
                text(c, 2.75, GOLD, .16, .07, -.16)
                text(c, 2.75, 'paint_cream', .2, .012, -.26)
                glyph_bulbs(c, 2.75, -.39, .27, .042)
        dots([(x, -.27, z) for x, z in spread(plaque(.11), .4)], .075)
        for s in (-1, 1):
            box((s * 5.2 - .15, .2, 7.2), (s * 5.2 + .15, .8, 8.9), 'metal_iron', .02)
    for s in (-1, 1):
        with at(s=(s, 1, 1)):
            gate_side()
            # 票亭上的字不能镜像
        with at(s * 14.75, 0, 0):
            ticket(s)
    light(0, -4.2, 6.2, '#ffd08a', 14, 1.4)
    light(0, 3.5, 5, '#ffca80', 11)
    for s in (-1, 1):
        light(s * 9.2, -2.4, 4.6, '#ffca80', 9)
        light(s * 14.75, -2.6, 2.7, '#ffd9a0', 7)


def gate_side():
    """右半边：方塔、小拱、端柱、敞开的铁门"""
    with at(5.7, 0, 0):
        cbox(3.9, 3.9, 1.3, STONE, .08)
        cbox(4.1, 4.1, .22, TRIM, .05, 1.2)
        cbox(3.4, 3.4, 8.2, WALL, .06, 1.2)
        for sx in (-1, 1):
            for sy in (-1, 1):
                box((sx * 1.4, sy * 1.4, 1.4), (sx * 1.82, sy * 1.82, 8.2), TRIM, .06)
        for rz in range(0, 360, 90):
            with at(rz=rz), at(0, -1.7, 0):
                corbels(flat(), 3.4, 5, 7.95, .95, .35, k=5)
                if rz % 180 == 0:
                    with at(0, 0, 2.5):
                        win(1.1, 3.2, 2, 'glass_window', .26, .24, .1, 6)
        cbox(4.3, 4.3, .22, TRIM, .04, 8.88)
        cbox(4.7, 4.7, .3, TRIM, .08, 9.1)
        lathe([(1.75, 9.4), (1.75, 9.75), (1.95, 9.85), (1.95, 10.0), (1.6, 10.06)], TRIM, 32)
        dots([(1.98 * sin(tau * i / 16), -1.98 * cos(tau * i / 16), 9.92) for i in range(16)], .06)
        with at(0, 0, 10):
            onion(1.55, 2.3, 3.05, 8, sub=6)
        with at(0, 0, 13.05):
            pinnacle(.42, 1.95)
        for sx in (-1, 1):
            for sy in (-1, 1):
                with at(sx * 2.05, sy * 2.05, 9.4):
                    knob(.22)
    # 小拱
    with at(9.2, 0, 0):
        arch_block(3.7, 6.0, 3.3, 4.75, -.8, .8, STONE, 8, 2.6)
        for rz in (0, 180):
            with at(rz=rz):
                band(pointed(3.0, 4.5, 8, 2.4), pointed(3.3, 4.75, 8, 2.6), -.9, 0, TRIM, outer=False)
                band(pointed(3.3, 4.75, 8, 2.6), pointed(3.64, 5.0, 8, 2.7), -1.0, -.7, TRIM)
                mould(flat(-.8), 3.7, [(-.1, 5.75), (.12, 5.75), (.3, 6.0), (.3, 6.2), (-.1, 6.2)], TRIM)
        rail([(-1.85, 0), (1.85, 0)], 1.8, .16, 6.1)
        with at(0, 0, 6.24):
            balustrade([(-1.8, 0), (1.8, 0)], .9, .4, 1.8)
        with at(0, 0, 4.5):
            lantern(.35, .62)
    # 端柱
    with at(11.75, 0, 0):
        cbox(1.9, 2.4, 1.3, STONE, .08)
        cbox(1.5, 2.0, 5.2, WALL, .05, 1.2)
        for rz in (0, 180):
            with at(rz=rz):
                box((-.42, -1.08, 1.7), (.42, -.9, 5.7), TRIM, .04)
        cbox(1.9, 2.4, .3, TRIM, .06, 6.2)
        cbox(2.2, 2.7, .25, TRIM, .06, 6.5)
        with at(0, 0, 6.75):
            lathe([(.7, 0), (.62, .3), (.78, .4), (.7, .5)], TRIM, 20)
            with at(0, 0, .48):
                onion(.62, .98, 1.45, 8, sub=4, stars=False)
            with at(0, 0, 1.92):
                pinnacle(.2, .95)
    # 敞开的铁门扇
    with at(3.45, .9, 0, rz=78):
        n = 7
        for i in range(n + 1):
            x = .1 + 2.9 * i / n
            z = 3.4 + 1.5 * (1 - i / n) ** 1.5
            rod((x, 0, .12), (x, 0, z), .035 if 0 < i < n else .06, 'metal_iron', 6)
            with at(x, 0, z):
                knob(.08, GOLD, 6)
        for z in (.35, 1.5, 3.2):
            box((.05, -.035, z - .04), (3.05, .035, z + .04), 'metal_iron', 0)
        for i in range(n):
            with at(.1 + 2.9 * (i + .5) / n, 0, 1.75, rx=90):
                torus(.17, .022, GOLD, 12, 5)


def ticket(s):
    """票亭：八角小亭子，条纹雨篷，洋葱小顶"""
    k = 1 / cos(pi / 8)
    with at(rz=22.5):
        lathe([(0, 0), (2.0 * k, 0), (2.0 * k, .3), (1.8 * k, .36)], STONE, 8, 20)
        lathe([(1.7 * k, .3), (1.7 * k, 1.15), (1.82 * k, 1.2), (1.82 * k, 1.3), (1.62 * k, 1.34)], 'paint_mint', 8, 20)
        lathe([(1.45 * k, 1.3), (1.45 * k, 3.1)], 'glass_window', 8, 20)
        lathe([(1.6 * k, 2.95), (1.72 * k, 3.05), (1.72 * k, 3.35), (1.95 * k, 3.5), (1.95 * k, 3.62), (1.4 * k, 3.7)], TRIM, 8, 20)
        for _ in around(8, 1.6 * k):
            cbox(.26, .26, 3.0, TRIM, .03, .3)
        pr = [(1.85, 3.66), (1.9, 3.8), (1.62, 4.15), (1.1, 4.5), (.62, 4.9), (.34, 5.3)]
        lathe([(r * k, z) for r, z in pr], ROOF, 32, 60, wob=lambda a, r, z: r * (.955 + .045 * abs(cos(a * 4))))
        for _ in around(8):
            tube([(0, -r * k - .01, z + .01) for r, z in pr], .04, GOLD, 5)
    with at(0, 0, 5.28):
        pinnacle(.3, 1.35)
    for a in range(8):
        with at(rz=45 * a), at(0, -1.66, 0):
            box((-.5, -.06, .5), (.5, .06, 1.02), TRIM, .02)
            if a in (0, 1, 7):
                # 窗台和雨篷
                box((-.68, -.42, 1.24), (.68, .15, 1.34), 'timber_honey', .02)
                for i in range(6):
                    x0, x1 = -.72 + .24 * i, -.48 + .24 * i
                    m = 'canvas_cream' if i % 2 else 'canvas_aubergine'
                    f = 1.18
                    loft([[(x0 * f, -.95, 2.42), (x1 * f, -.95, 2.42), (x1 * f, -.93, 2.44), (x0 * f, -.93, 2.44)], [(x0 * f, -.95, 2.62), (x1 * f, -.95, 2.62), (x1 * f, -.91, 2.62), (x0 * f, -.91, 2.62)], [(x0 * .86, .0, 3.02), (x1 * .86, .0, 3.02), (x1 * .86, .04, 3.0), (x0 * .86, .04, 3.0)]], m)
            else:
                box((-.62, -.05, 2.1), (.62, .1, 2.18), TRIM, 0)
    with at(0, -2.05, 3.62):
        box((-.85, -.06, 0), (.85, .08, .78), 'paint_aubergine', .04)
        box((-.92, .0, -.06), (.92, .12, .84), GOLD, .03)
        with at(0, 0, .16):
            text('售票', .6, 'paint_cream', .05, .008, -.08)


# ---------- 喷泉 ----------
def bowl(R, z, lip, lobes, mat=TRIM):
    """花瓣盘：外面一瓣一瓣鼓着，盘沿是波浪边；z = 盘沿高"""
    wob = lambda a, r, zz: r * (1 + (.085 * abs(sin(a * lobes / 2)) - .05) * min(1, max(0, (r - R * .25) / (R * .4))))
    H = R * .42
    lathe([(R * .16, z - H), (R * .3, z - H * .96), (R * .62, z - H * .74), (R * .86, z - H * .42), (R * .93, z - H * .22), (R * .9, z - lip * 1.3), (R * .97, z - lip), (R * 1.0, z - lip * .45), (R * .985, z), (R * .93, z), (R * .9, z - lip * .4), (R * .87, z - lip * 1.1)], mat, lobes * 6, 50, wob=wob)
    lathe([(R * .9, z - lip * .55), (0, z - lip * .55)], 'water_still', lobes * 6, wob=wob)


@asset('fountain', group='arch', ao=1.2)
def fountain():
    # 池子
    lathe([(5.5, 0), (5.5, .18), (5.36, .24), (5.3, .3), (5.3, .56), (5.42, .62), (5.5, .7), (5.5, .8), (5.4, .88), (4.86, .88), (4.76, .8), (4.76, .3)], TRIM, 72)
    lathe([(5.31, .28), (5.31, .58)], STONE, 72)
    lathe([(4.8, .5), (0, .5)], 'water_still', 72)
    for i in around(8, 5.13):
        cbox(.74, .86, .96, TRIM, .04)
        cbox(.86, .98, .12, TRIM, .04, .92)
        with at(0, 0, 1.03):
            lathe([(.24, 0), (.16, .06), (.12, .12)], GOLD, 12)
            with at(0, 0, .08):          # 柱头上蹲着一只石茄子
                egg(.95, 'trim_aubergine' if i % 2 == 0 else TRIM)
    # 花瓶座和两层盘
    fl = lambda k, n: (lambda a, r, z: r * (1 + k * abs(sin(a * n / 2))))
    lathe([(1.5, .3), (1.5, .72), (1.36, .8), (1.3, .86), (.9, .88)], TRIM, 32)
    lathe([(1.1, .84), (1.16, .95), (.98, 1.05), (.72, 1.2), (.6, 1.36), (.72, 1.5), (.74, 1.56), (.52, 1.64), (.5, 1.72)], TRIM, 48, 50, wob=fl(.07, 12))
    bowl(2.55, 2.62, .16, 20)
    lathe([(.7, 2.4), (.76, 2.62), (.62, 2.74), (.42, 2.95), (.36, 3.15), (.52, 3.4), (.5, 3.5), (.34, 3.62), (.34, 3.75)], TRIM, 40, 50, wob=fl(.07, 10))
    bowl(1.6, 4.3, .12, 12)
    lathe([(.42, 4.1), (.46, 4.32), (.34, 4.42), (.22, 4.6), (.2, 4.75), (.3, 4.92), (.2, 5.02), (.16, 5.16)], TRIM, 32, 50, wob=fl(.06, 8))
    bowl(.72, 5.38, .07, 8)
    # 顶上一只金萼茄子，水从把上喷出来
    with at(0, 0, 5.3):
        egg(1.2, 'trim_aubergine')
    for i in around(4, 2.15):
        light(0, -.6, 1.1, '#bfe6ff', 6)
    socket('jet', 0, 0, 6.5)
    socket('rim1', 2.55, 0, 2.62)
    socket('rim2', 1.6, 0, 4.3)


if __name__ == '__main__':
    main()
