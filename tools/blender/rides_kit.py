"""设施共用的零件：曲面、开口的壳子（杯子、车厢、吊舱）、萼叶、绒布脸、骑手的净空检查。
骑手挂点用 seat()：DUMMY=1 时在座位上摆一个茄子玩偶看比例；并把切进玩偶身子的东西记进 .cache/clearance.txt。"""
import os
import kit
from kit import *

DUMMY = os.environ.get('DUMMY')
CROP = [float(x) for x in os.environ.get('CROP', '').split(':') if x]        # CROP=46:58 只留这段高度并放到地面上，看高的东西的局部
SEATS = []


def ride(name, **kw):
    """登记一件设施，建完检查每个 seat 的净空"""
    def deco(fn):
        def run():
            SEATS.clear()
            fn()
            check(name)
            if CROP:
                keep = [i for i, f in enumerate(F) if CROP[0] <= V[f[0]].z <= CROP[1]]
                for l in (F, FM, FS):
                    l[:] = [l[i] for i in keep]
                for i, p in enumerate(V):
                    V[i] = p - Vector((0, 0, CROP[0]))
            if DUMMY:
                for M in SEATS:
                    kit._m.append(M)
                    doll()
                    kit._m.pop()
        return asset(name, group='rides', **kw)(run)
    return deco


def body_r(z):
    """坐着的玩偶在屁股以上 z 处的半径"""
    if z < .05 or z > 1.12:
        return 0
    if z > .84:
        return .2 if z < .92 else .06
    return .3 * min(1, sqrt(z / .25)) if z < .25 else .3 - .13 * ((z - .25) / .59) ** 1.5


def doll():
    lathe([(0, 0), (.17, .03), (.27, .12), (.3, .27), (.27, .5), (.2, .75), (.12, .87), (0, .9)], 'plush_aubergine', 16, 80)
    with at(0, 0, .885):
        calyx(.2, .12, 'plush_leaf', stem=.18)
    for s in (-1, 1):
        rod((s * .1, -.15, .06), (s * .1, -.45, .03), .06, 'cord_brown')
        with at(s * .11, -.235, .5):
            sphere(.03, 'eye_black', 8, 6)


def seat(name, x=0, y=0, z=0):
    """骑手挂点：屁股的位置，脸朝当前坐标系的 -Y"""
    socket(name, x, y, z)
    SEATS.append(kit._m[-1] @ Matrix.Translation((x, y, z)))


def check(name):
    for k, M in enumerate(SEATS):
        I, bad = M.inverted(), {}
        for f, m in zip(F, FM):
            ps = [I @ V[i] for i in f]
            c = sum(ps, Vector()) / len(ps)
            for p in [c] + ps + [(a + b) / 2 for a, b in zip(ps, ps[1:] + ps[:1])]:
                r = body_r(p.z)
                if r and math.hypot(p.x, p.y) < r - .015:
                    bad.setdefault(m, p)
        for m, p in bad.items():
            if DUMMY:
                with open(os.path.join(ROOT, '.cache', 'clearance.txt'), 'a', encoding='utf8') as f:
                    f.write(f'{name} 座位 {k}：{m} 切进身子 ({p.x:.2f}, {p.y:.2f}, {p.z:.2f})\n')


# ---------- 曲面 ----------
def surf(f, nu, nv, mat, wrap=False, smooth=60, flip=False):
    """参数曲面 f(u, v)，u、v 从 0 到 1；du × dv 朝外。mat 可以是 (i, j) → 材质名；wrap = u 方向首尾相接"""
    n = nu if wrap else nu + 1
    vs = [f(i / nu, j / nv) for j in range(nv + 1) for i in range(n)]
    fs, ms = [], []
    for j in range(nv):
        for i in range(nu):
            a, b = i, (i + 1) % n
            q = (j * n + a, j * n + b, (j + 1) * n + b, (j + 1) * n + a)
            fs.append(q[::-1] if flip else q)
            ms.append(mat(i, j) if callable(mat) else mat)
    raw(vs, fs, ms, smooth)


def petal(pts, w, mat, th=.03, cup=0, smooth=70):
    """一片有厚度的叶子 / 花瓣：pts = 中线 [(y, z) …]（在 x = 0 平面里，从根到尖），w(t) = 半宽，cup = 两边往上翘多少（× 半宽）"""
    P2 = [Vector((0, y, z)) for y, z in pts]
    n, vs, fs = len(P2), [], []
    for i, p in enumerate(P2):
        t = (P2[min(n - 1, i + 1)] - P2[max(0, i - 1)]).normalized()
        up = Vector((0, -t.z, t.y))
        if up.z < 0 and abs(t.y) > .3 or (abs(t.y) <= .3 and up.y > 0):
            up = -up
        h = max(.004, w(i / (n - 1)))
        k = min(1, h / th)
        X = Vector((1, 0, 0))
        e = up * cup * h
        vs += [p - X * h + e, p - up * th * .5 * k, p + X * h + e, p + up * th * .5 * k]
    for i in range(n - 1):
        for j in range(4):
            a, b = i * 4 + j, i * 4 + (j + 1) % 4
            fs.append((a, b, b + 4, a + 4))
    fs += [(3, 2, 1, 0), tuple(range(4 * n - 4, 4 * n))]
    vol = sum(vs[f[0]].dot(vs[f[1]].cross(vs[f[2]])) + vs[f[0]].dot(vs[f[2]].cross(vs[f[3]])) for f in fs)
    raw(vs, [f[::-1] for f in fs] if vol < 0 else fs, mat, smooth)


def calyx(r, drop, mat='plush_leaf', n=5, stem=.3, stem_r=None, th=None, curl=.25, stem_mat=None, fine=7, sides=9):
    """茄子的萼叶和弯把：原点在茄子顶上，叶子盖到半径 r、往下垂 drop；stem = 把的长度（0 = 不要）"""
    th = th or r * .14
    lathe([(r * .5, -drop * .12), (r * .42, th * .7), (r * .2, th * 1.5), (0, th * 1.7)], mat, 14, 80)
    for _ in around(n):
        pts = [(-r * (.1 + .9 * sin(t * pi / 2) ** .9) * (1 + curl * max(0, t - .75)), th * .4 - drop * t ** 2.1 + curl * drop * max(0, t - .8) * 2) for t in [i / fine for i in range(fine + 1)]]
        petal(pts, lambda t: r * .53 * (.55 + .45 * sin(min(1, t * 2.6) * pi / 2)) * max(0, 1 - max(0, t - .28) / .72) ** .95, mat, th)
    if stem:
        s = stem_r or r * .15
        tube(catmull([(0, 0, 0), (0, 0, stem * .4), (stem * .1, 0, stem * .75), (stem * .34, 0, stem)], 4 if fine > 5 else 2), lambda t: s * (1.25 - .55 * sin(t * pi * .8) + .25 * t * t), stem_mat or mat, sides, smooth=70)


def tub(rx, ryf, ryb, hb, ht, zc, rim, out, inn, th=.05, floor=None, seg=36, rows=7, p=1.0, plan=2.0, low=-78, rimmat='metal_gold', rimr=.03, wob=None, inrows=4):
    """开口的壳子（椭球切掉上面一块）：半宽 rx、前后半长 ryf / ryb，腰高 zc，往下 hb、往上 ht；rim(a) = 开口在角度 a（弧度，0 = 正前，逆时针）处的纬度（度）。
    p < 1 更方更饱满；plan > 2 俯视更方；out 可以是 (i, j) → 材质；wob(a, φ) 再乘一个半径倍数"""
    HT = ht if callable(ht) else (lambda a: ht)
    floor = zc - hb * .8 if floor is None else floor
    def pt(a, ph, d=0):
        k = max(0, cos(ph)) ** p
        c, s = cos(a), sin(a)
        ry = (ryf if c > 0 else ryb) - d
        q = (abs(c) ** plan + abs(s) ** plan) ** (-1 / plan)
        if wob:
            k *= wob(a, ph)
        z = zc + (HT(a) - d if ph > 0 else hb - d) * (abs(sin(ph)) ** max(.6, p)) * (1 if ph > 0 else -1)
        return Vector(((rx - d) * k * q * s, -ry * k * q * c, z))
    lo = radians(low)
    A = lambda u: tau * u
    R = lambda a: radians(rim(a) if callable(rim) else rim)
    surf(lambda u, v: pt(A(u), lo + (R(A(u)) - lo) * v), seg, rows, out, wrap=True)
    def inner(u, v):
        a = A(u)
        top = pt(a, R(a), th)
        z = top.z + (floor - top.z) * v
        s = max(-1, min(1, (z - zc) / ((HT(a) if z > zc else hb) - th)))
        ph = math.asin(max(-1, min(1, abs(s) ** (1 / max(.6, p)))) * (1 if s > 0 else -1))
        q = pt(a, min(ph, R(a)), th)
        return Vector((q.x, q.y, z))
    surf(inner, seg, inrows, inn, wrap=True)
    ring = [inner(i / seg, 1) for i in range(seg)]
    c = sum(ring, Vector()) / seg
    raw(ring + [c], [(i, (i + 1) % seg, seg) for i in range(seg)], inn if isinstance(inn, str) else inn(0, 0), 60)
    base = [pt(A(i / seg), lo) for i in range(seg)]
    raw(base, [tuple(range(seg))[::-1]], out if isinstance(out, str) else out(0, 0), 60)
    path = [(pt(A(i / seg), R(A(i / seg))) + pt(A(i / seg), R(A(i / seg)), th)) / 2 for i in range(seg)]
    tube(path, max(rimr, th * .62), rimmat, 7, closed=True)
    return pt


def mix(*kv):
    """按角度平滑插值：mix((度, 值), …) 左右对称，返回 f(弧度)"""
    def f(a):
        d = abs((math.degrees(a) + 180) % 360 - 180)
        for (a0, v0), (a1, v1) in zip(kv, kv[1:]):
            if d <= a1:
                t = (d - a0) / (a1 - a0)
                t = t * t * (3 - 2 * t)
                return v0 + (v1 - v0) * t
        return kv[-1][1]
    return f


# ---------- 小件 ----------
def dot(r, mat='bulb_warm'):
    sphere(r, mat, 7, 4)


def dots(pts, r, mat='bulb_warm', step=None):
    """一串灯泡（比 bulbs 省面）；mat 可以是列表，轮着来"""
    for i, p in enumerate(resample(pts, step) if step else pts):
        with at(*p):
            dot(r, mat if isinstance(mat, str) else mat[i % len(mat)])


def ring_pts(r, z, n, a0=0, a1=360):
    k = n if a1 - a0 == 360 else n - 1
    return [(r * sin(radians(a0 + (a1 - a0) * i / k)), -r * cos(radians(a0 + (a1 - a0) * i / k)), z) for i in range(n)]


def face(gap, eye, smile, y=0, z=0, thread='plush_black', drop=.32):
    """绒布脸：两颗豆眼和一道绣线微笑，贴在 -Y 面上。gap = 眼距的一半，smile = 嘴的半宽"""
    for s in (-1, 1):
        with at(s * gap, y, z):
            sphere(eye, 'eye_black', 12, 8)
    tube([(smile * t, y + (gap * gap - (smile * t) ** 2) * -.35, z - gap * drop - smile * .55 * (1 - t * t)) for t in [i / 5 - 1 for i in range(11)]], eye * .28, thread, 5)


def wheel(r, w, mat='metal_iron', hub='metal_gold', x=0, y=0, z=None, spokes=0):
    """轮子，轴沿 x"""
    with at(x, y, r if z is None else z, ry=90):
        lathe([(r * .55, -w / 2), (r * .92, -w / 2), (r, -w / 4), (r, w / 4), (r * .92, w / 2), (r * .55, w / 2), (r * .55, -w / 2)], mat, 18, 40)
        lathe([(0, -w * .35), (r * .56, -w * .35), (r * .56, w * .35), (0, w * .35)], hub if not spokes else mat, 14)
        lathe([(0, -w * .75), (r * .2, -w * .7), (r * .24, 0), (r * .2, w * .7), (0, w * .75)], hub, 10, 60)


def baluster(h, mat='paint_cream', cap='metal_gold', r=.06):
    """茄子形的栏杆柱，底在 0"""
    lathe([(r * .9, 0), (r, h * .06), (r * .5, h * .12), (r * .55, h * .16), (r * 1.25, h * .36), (r * 1.05, h * .56), (r * .6, h * .76), (r * .42, h * .84)], mat, 9, 70)
    lathe([(r * .75, h * .74), (r * .5, h * .84), (r * .4, h)], cap, 9, 60, wob=None)


def rail_ring(R, z, h, a0, a1, step=.55, post='paint_aubergine', top='metal_gold', fill='paint_cream'):
    """弧形矮栏杆：角度 a0…a1（度，0 = 正前）"""
    n = max(2, round(radians(a1 - a0) * R / step))
    arcp = [Vector(p) for p in ring_pts(R, 0, n * 2 + 1, a0, a1)]
    tube([p + Vector((0, 0, z + h)) for p in arcp], .05, top, 8)
    tube([p + Vector((0, 0, z + .1)) for p in arcp], .03, top, 6)
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        with at(rz=a), at(0, -R, z):
            if i % 5 == 0 or i == n:
                lathe([(.1, 0), (.1, .08), (.07, .12), (.07, h - .02), (.11, h + .02), (.11, h + .08)], post, 10)
                with at(0, 0, h + .08):
                    lathe([(.05, 0), (.1, .07), (.1, .13), (.05, .22), (0, .24)], top, 10, 70)
            else:
                with at(0, 0, .1):
                    baluster(h - .12, fill, top, .05)


def swirl(R, z0, z1, r, mat, turns, sides=9, n=36, lobes=2, amp=.35):
    """拧成麻花的杆子"""
    surf(lambda u, v: (cos(tau * u) * r * (1 + amp * cos(lobes * tau * u - tau * turns * v)), sin(tau * u) * r * (1 + amp * cos(lobes * tau * u - tau * turns * v)), z0 + (z1 - z0) * v), sides, n, mat, wrap=True, smooth=80)


def medal(w, h, y, mat, frame='metal_gold', seg=16):
    """立着的椭圆画框，正面 -Y，中心在原点"""
    with at(0, y, 0, rx=90), at(s=(1, h / w, 1)):
        lathe([(0, .025), (w * .82, .015)][::-1], mat, seg)
        torus(w * .9, w * .12, frame, seg, 6)


def mini_eggplant(h, mat='paint_aubergine', leaf='paint_green', seg=12):
    """装饰用的立体小茄子，底在 0，高 h"""
    lathe([(0, 0), (h * .2, h * .04), (h * .29, h * .2), (h * .25, h * .42), (h * .16, h * .66), (0, h * .74)], mat, seg, 80)
    with at(0, 0, h * .7):
        calyx(h * .19, h * .16, leaf, stem=h * .24, th=h * .035, fine=4, sides=6)
