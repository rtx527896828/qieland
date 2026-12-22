"""角色：一家子绒布玩偶，同一副骨架、同样的豆眼、绣线嘴和灯芯绒腿。脸朝 -Y，角色自己的左边 = +x。
身子先做好，再用射线在它表面上找点（Skin），眼睛、嘴、补丁、缝线都按那一点的位置和法线贴上去。"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from mathutils.bvhtree import BVHTree


def ss(a, b, x):
    t = max(0, min(1, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def spline(pts, per):
    """过控制点的光滑曲线，点可以是任意维（半径也一起插）"""
    k, out = len(pts[0]), []
    for i in range(len(pts) - 1):
        a, b, c, d = (pts[max(0, min(len(pts) - 1, j))] for j in (i - 1, i, i + 1, i + 2))
        for j in range(per):
            t = j / per
            out.append([.5 * (2 * b[m] + (c[m] - a[m]) * t + (2 * a[m] - 5 * b[m] + 4 * c[m] - d[m]) * t * t + (3 * b[m] - a[m] - 3 * c[m] + d[m]) * t ** 3) for m in range(k)])
    return out + [list(pts[-1])]


# ---------- 表面 ----------
class Skin:
    """已经建好的一块网格的表面：front / polar / ray 给出 (点, 法线)"""
    def __init__(self, v0, f0, rows=None):
        self.t = BVHTree.FromPolygons([v[:] for v in V[v0:]], [[k - v0 for k in f] for f in F[f0:]])
        self.rows = rows

    def ray(self, o, d):
        o, d = Vector(o), Vector(d).normalized()
        p, n, _, _ = self.t.ray_cast(o, d)
        assert p, f'射线没打到身子 {o[:]} {d[:]}'
        u = d.orthogonal().normalized()
        w = d.cross(u)
        for q in (u, w, -u, -w):            # 周围再打几下，法线取平均，不受单个面影响
            h = self.t.ray_cast(o + q * .018, d)
            if h[0] and (h[0] - p).length < .06:
                n = n + h[1]
        return p, n.normalized()

    def front(self, x, z):
        return self.ray((x, -4, z), (0, 1, 0))

    def polar(self, a, z, x0=0, y0=0):
        s, c = sin(radians(a)), -cos(radians(a))
        return self.ray((x0 + 4 * s, y0 + 4 * c, z), (-s, -c, 0))


def frame(p, n):
    """贴在表面上的坐标系：Z = 法线，Y 尽量朝上"""
    z = Vector(n).normalized()
    x = Vector((0, 0, 1)).cross(z)
    x = x.normalized() if x.length > .05 else Vector((1, 0, 0))
    M = Matrix((x, z.cross(x), z)).transposed().to_4x4()
    M.translation = p
    return M


def plump(ctrl, mat, per=3, seg=40, seams=(), wob=None, dents=(), smooth=80):
    """圆身子：ctrl = [(半宽, 高[, 厚 / 宽, 往前后挪 y0, 往左右挪 x0]), …] 由下往上，头尾半径 0。
    seams = [(角度, 深, 起高, 止高)] 竖着的缝线沟；dents = [(x, z, 半径, 深)] 正面的小窝；mat 可以是 (行 0..1, 角度, 高) 的函数"""
    ctrl = [(*c, *(.95, 0, 0)[len(c) - 2:]) for c in ctrl]
    rows = spline(ctrl, per)
    ang = {round(360 * i / seg, 3) for i in range(seg)}
    for a0, *_ in seams:
        ang = {a for a in ang if abs((a - a0 + 180) % 360 - 180) > 4} | {round((a0 + d) % 360, 3) for d in (-2.6, -1.1, 0, 1.1, 2.6)}
    ang = sorted(ang)
    n, m, v0, f0 = len(ang), len(rows), len(V), len(F)
    vs = []
    for r, z, k, y0, x0 in rows[1:-1]:
        r = max(.004, r)
        for a in ang:
            rr = r
            for a0, dep, z0, z1 in seams:
                d = abs((a - a0 + 180) % 360 - 180)
                rr -= dep * math.exp(-(d / 1.05) ** 2) * ss(z0 - .001, z0 + .05, z) * ss(z1 + .001, z1 - .05, z) * min(1, r / .1)
            if wob:
                rr = wob(radians(a), rr, z)
            p = Vector((x0 + rr * sin(radians(a)), y0 - k * rr * cos(radians(a)), z))
            if p.y < y0:
                for dx, dz, dr, dd in dents:
                    p.y += dd * math.exp(-((p.x - dx) ** 2 + (p.z - dz) ** 2) / dr ** 2)
            vs.append(p)
    b, t = len(vs), len(vs) + 1
    vs += [(rows[0][4], rows[0][3], rows[0][1]), (rows[-1][4], rows[-1][3], rows[-1][1])]
    fs, ms = [], []
    pick = mat if callable(mat) else lambda *_: mat
    for i in range(n):
        j = (i + 1) % n
        fs.append((b, j, i))
        ms.append(pick(0, ang[i], rows[0][1]))
        for q in range(m - 3):
            fs.append((q * n + i, q * n + j, (q + 1) * n + j, (q + 1) * n + i))
            ms.append(pick((q + 1.5) / (m - 1), ang[i], (rows[q + 1][1] + rows[q + 2][1]) / 2))
        fs.append(((m - 3) * n + i, (m - 3) * n + j, t))
        ms.append(pick(1, ang[i], rows[-1][1]))
    raw(vs, fs, ms, smooth)
    return Skin(v0, f0, rows)


def sweep(ctrl, mat, per=4, sides=12, wob=None, smooth=80, up=None):
    """沿曲线的软管：ctrl = [(x, y, z, 半径), …]，两头半径写 0 就收圆"""
    pts = spline(ctrl, per)
    v0, f0, vs = len(V), len(F), []
    n = len(pts)
    up = Vector(up) if up else None
    for i, q in enumerate(pts):
        t = (Vector(pts[min(n - 1, i + 1)][:3]) - Vector(pts[max(0, i - 1)][:3])).normalized()
        if up is None:
            up = t.orthogonal()
        up = (up - t * up.dot(t)).normalized()
        s = t.cross(up)
        for j in range(sides):
            a = tau * j / sides
            r = max(.0015, q[3])
            r = wob(a, r, i / (n - 1)) if wob else r
            vs.append(Vector(q[:3]) + (up * cos(a) + s * sin(a)) * r)
    fs = [(i * sides + j, i * sides + (j + 1) % sides, (i + 1) * sides + (j + 1) % sides, (i + 1) * sides + j) for i in range(n - 1) for j in range(sides)]
    raw(vs, fs + [tuple(range(sides))[::-1], tuple(range((n - 1) * sides, n * sides))], mat, smooth)
    return Skin(v0, f0)


def leaf(ctrl, mat, th=.012, per=4, cup=.25, up=(0, 0, 1), smooth=75):
    """一片厚绒叶：ctrl = [(x, y, z, 半宽), …] 从根到尖；cup = 两边往上卷多少；up = 叶面大致朝哪"""
    pts = spline(ctrl, per)
    n, vs = len(pts), []
    for i, q in enumerate(pts):
        t = (Vector(pts[min(n - 1, i + 1)][:3]) - Vector(pts[max(0, i - 1)][:3])).normalized()
        s = t.cross(Vector(up)).normalized()
        nn = s.cross(t).normalized()
        w = max(.003, q[3])
        h = min(th, w * .8)
        for x, y in ((-1, 0), (-.55, -.8), (0, -1), (.55, -.8), (1, 0), (.55, .8), (0, .55), (-.55, .8)):
            vs.append(Vector(q[:3]) + s * (x * w) + nn * (y * h + cup * w * x * x))
    fs = [(i * 8 + j, i * 8 + (j + 1) % 8, (i + 1) * 8 + (j + 1) % 8, (i + 1) * 8 + j) for i in range(n - 1) for j in range(8)]
    fs += [tuple(range(8))[::-1], tuple(range((n - 1) * 8, n * 8))]
    raw(vs, fs, mat, smooth)


def calyx(rows, n, tip, notch, mat, th=.02, flare=.04, rot=0, p=1.25, m=10, puff=.008, below=False, curl=.5, lift=0, gap=0):
    """萼叶：贴着身子的经线从顶上（below = 从底下）铺开 n 瓣。tip / notch = 瓣尖、瓣间离中心的弧长；th 厚；flare 瓣尖往外翘多少"""
    q = rows if below else rows[::-1]
    L = [0]
    for a, b in zip(q, q[1:]):
        L.append(L[-1] + math.hypot(a[0] - b[0], a[1] - b[1]))
    def mer(l):
        k = max(i for i in range(len(L) - 1) if L[i] <= l or i == 0)
        t = (l - L[k]) / (L[k + 1] - L[k])
        c = [x + (y - x) * t for x, y in zip(q[k], q[k + 1])]
        def nrm(i):
            a, b = q[max(0, i - 1)], q[min(len(q) - 1, i + 1)]
            d = Vector((b[0] - a[0], b[1] - a[1])).normalized()
            return Vector((-d.y, d.x)) if not below else Vector((d.y, -d.x))
        return c, (nrm(k).lerp(nrm(k + 1), t)).normalized()
    top = (.12, .3, .5, .68, .82, .92, .98)
    bot = (1, .95, .82, .6, .35)
    cols, vs, fs = n * m, [], []
    span = tip - notch * .55
    for j in range(cols):
        a = tau * j / cols + radians(rot)
        u = abs((j / m + .5) % 1 - .5) * 2
        LL = notch + (tip - notch) * (max(0, 1 - (u / (1 - gap)) ** p) ** .5 if gap else 1 - u ** p)      # gap > 0：圆头的指头，指缝占这么多
        for s, up in [(s, 1) for s in top] + [(s, 0) for s in bot]:
            l = s * LL
            (r, z, k, y0, x0), nn = mer(l)
            f = max(0, (l - notch * .55) / span)
            h = lift + flare * f ** 2
            if up:
                h += th * (1 - s ** 7) ** .5 * (.55 + .45 * (1 - u ** 4)) + puff * (1 - u * u) * sin(pi * min(1, s * 1.05))
            elif s == 1:
                h += th * .25
            else:
                h -= .004
            w = r + h * nn.x + curl * flare * f ** 3 * .4
            vs.append((x0 + w * sin(a), y0 - k * w * cos(a), z + h * nn.y + (-1 if below else 1) * curl * flare * f ** 4))
    R = len(top) + len(bot)
    for j in range(cols):
        i = (j + 1) % cols
        for r in range(R - 1):
            f = (j * R + r, j * R + r + 1, i * R + r + 1, i * R + r)
            fs.append(f if not below else f[::-1])
    (r, z, k, y0, x0), nn = mer(0)
    vs.append((x0, y0, z + (-1 if below else 1) * (th + lift)))
    for j in range(cols):
        f = (len(vs) - 1, j * R, ((j + 1) % cols) * R)
        fs.append(f if not below else f[::-1])
    raw(vs, fs, mat, 70)


# ---------- 骨架 ----------
class Rig:
    """同一副骨架；body / leg / stem 是给 bone() 用的权重函数，关节附近平滑过渡"""
    def __init__(self, hips, spine, head, stem, leg, ankle=.09, span=None):
        """hips、spine、head = 高；stem = (x, y, z)；leg = (x, y, z)；span = 头的权重从哪个高到哪个高匀着加满（矮胖的身子要摊开，不然转头会折）"""
        self.h, self.s, self.d, self.st, self.l, self.a = hips, spine, head, stem, leg, ankle
        self.span = span
        for n, p, q in (('root', None, (0, 0, 0)), ('hips', 'root', (0, 0, hips)), ('spine', 'hips', (0, 0, spine)), ('head', 'spine', (0, 0, head)), ('stem', 'head', stem),
                        ('legL', 'hips', leg), ('footL', 'legL', (leg[0], leg[1], ankle)), ('legR', 'hips', (-leg[0], leg[1], leg[2])), ('footR', 'legR', (-leg[0], leg[1], ankle))):
            joint(n, p, *q)

    def body(self, q):
        s = ss(self.h - .06, self.s + .06, q.z)
        if self.span:
            t = max(0, min(1, (q.z - self.span[0]) / (self.span[1] - self.span[0])))
            s = max(s, t)
            t = t / s if s else 0
        else:
            t = ss(self.s - .02, self.d + .16, q.z)
        w = {'hips': 1 - s, 'spine': s * (1 - t), 'head': s * t}
        for n, k in (('legL', 1), ('legR', -1)):       # 腿根边上的绒布被腿轻轻带着走
            d2 = (q.x - k * self.l[0]) ** 2 + (q.y - self.l[1]) ** 2 + (q.z - self.l[2]) ** 2
            g = .28 * math.exp(-d2 / .075 ** 2)
            if g > .01:
                w = {a: b * (1 - g) for a, b in w.items()}
                w[n] = g
        return {a: b for a, b in w.items() if b > .001}

    def stem(self, q, reach=.09):
        k = ss(self.st[2] - .01, self.st[2] + reach, q.z)
        return {'head': 1 - k, 'stem': k}

    def leg(self, side):
        def w(q):
            hip = ss(self.l[2] - .035, self.l[2] + .05, q.z)
            ft = ss(self.a + .025, self.a - .025, q.z)
            return {'hips': hip, 'leg' + side: (1 - hip) * (1 - ft), 'foot' + side: (1 - hip) * ft}
        return w

    def pin(self, p):
        """整块硬的小东西（眼睛）按贴着的那一点取权重"""
        w = self.body(Vector(p))
        return lambda q: w


def legs(rig, mat, r=.048, foot=(.078, .108, .085), toe=12, ribs=16, bell=False):
    """两条灯芯绒短腿和圆脚：竖棱从腿一直顺到脚尖。foot = (半宽, 半长, 高)"""
    x, y, zj = rig.l
    fx, fy, fh = foot
    za = rig.a
    rows = [(zj + .055, r * .45, r * .45, 0), (zj + .035, r * .88, r * .88, 0), (zj, r, r, 0), ((zj + za) / 2 + .005, r * 1.02, r * 1.02, 0), (za + .018, r * 1.06, r * 1.06, 0),
            (za + .002, r * .98, r * .98, -.004), (fh - .008, r * 1.28, r * 1.34, -.012), (fh * .74, fx * .93, fy * .9, -.026), (fh * .48, fx, fy, -.032), (fh * .24, fx * .96, fy * .96, -.032), (fh * .08, fx * .8, fy * .84, -.031), (0, fx * .52, fy * .58, -.03)]
    if bell:                                        # 靴子一样的脚：从脚踝一路放宽到底
        rows = rows[:4] + [(za + .01, r * 1.0, r * 1.0, 0), (fh * .96, r * 1.04, r * 1.06, -.003), (fh * .84, fx * .7, fy * .66, -.01), (fh * .64, fx * .82, fy * .8, -.02), (fh * .42, fx * .94, fy * .93, -.028), (fh * .22, fx, fy, -.032), (fh * .08, fx * .93, fy * .94, -.032), (0, fx * .72, fy * .74, -.03)]
    n = ribs * 2
    for side, k in (('L', 1), ('R', -1)):
        with bone(rig.leg(side)), at(k * x, y, 0, rz=k * toe):
            vs = []
            for i, (z, a, b, y0) in enumerate(rows):
                g = .075 if 0 < i < len(rows) - 2 else .04
                for j in range(n):
                    c = 1 + (g * .5 if j % 2 else -g * .5)
                    vs.append((a * c * sin(tau * j / n), y0 - b * c * cos(tau * j / n), z))
            m = len(rows)
            vs += [(0, 0, rows[0][0] + .012), (0, -.03, 0)]
            fs = [(q * n + j, (q + 1) * n + j, (q + 1) * n + (j + 1) % n, q * n + (j + 1) % n) for q in range(m - 1) for j in range(n)]
            fs += [(m * n, j, (j + 1) % n) for j in range(n)] + [(m * n + 1, (m - 1) * n + (j + 1) % n, (m - 1) * n + j) for j in range(n)]
            raw(vs, fs, mat, 80)


# ---------- 脸和小零件 ----------
def eyes(skin, rig, x, z, r=.028, cx=0, squint=1):
    for k in (-1, 1):
        p, n = skin.front(cx + k * x, z)
        c = p + n * r * .32
        with bone(rig.pin(p)), at(*c):
            with at(s=(1, 1, squint)):
                sphere(r, 'paint_black', 14, 10)
            d = Vector((-.42, -.72, .55)).normalized() * r * .8       # 一点高光，远处眼睛也是活的
            with at(*d):
                sphere(r * .3, 'paint_white', 8, 6)


def thread(skin, rig, pts, r, mat, taper=True, lift=.35):
    """绣线：pts 是 [(点, 法线), …]，贴着表面走，两头略收"""
    with bone(rig.body):
        tube([p + n * r * lift for p, n in pts], (lambda t: r * (.42 + .58 * min(1, sin(pi * t) * 2.2))) if taper else r, mat, 6)


def smile(skin, rig, z, w=.15, sag=.035, r=.0085, cx=0, tilt=0, mat='rubber_black', n=14):
    """绣线微笑：嘴角在 z，中间往下弯 sag；tilt = 一边高一边低（坏笑）"""
    pts = []
    for i in range(n + 1):
        u = 2 * i / n - 1
        pts.append(skin.front(cx + u * w / 2, z - sag * (1 - abs(u) ** 2.2) + tilt * u))
    thread(skin, rig, pts, r, mat)


def patch(p, n, r, mat, skin, rig, lift=.007, sq=(1, 1), seg=16, w=None):
    """缝在表面上的一块圆布：腮红、斑点"""
    M = frame(p, n)
    vs = []
    for k, h in ((1, -.004), (.97, lift * .6), (.86, lift), (.45, lift * 1.15)):
        for i in range(seg):
            a = tau * i / seg
            q = M @ Vector((r * k * sq[0] * cos(a), r * k * sq[1] * sin(a), 0))
            hit = skin.t.ray_cast(q + n * .25, -n)
            vs.append((hit[0] if hit[0] else q) + n * h)
    hit = skin.t.ray_cast(p + n * .25, -n)
    vs.append((hit[0] or p) + n * lift * 1.2)
    fs = [(a * seg + i, a * seg + (i + 1) % seg, (a + 1) * seg + (i + 1) % seg, (a + 1) * seg + i) for a in range(3) for i in range(seg)]
    fs += [(3 * seg + i, 3 * seg + (i + 1) % seg, 4 * seg) for i in range(seg)]
    with bone(w or rig.body):
        raw(vs, fs, mat, 80)


def cheeks(skin, rig, x, z, r=.03, mat='plush_pink'):
    for k in (-1, 1):
        patch(*skin.front(k * x, z), r, mat, skin, rig, .004, (1.15, .85), 14)


def sockets(hat, back):
    socket('hat', *hat)
    with at(*back, rz=180):
        socket('back')


def resize(k):
    """整个角色放大：顶点、关节、挂点"""
    for v in V:
        v *= k
    for j in JOINTS:
        j['p'] = [c * k for c in j['p']]
    for s in SOCKETS.values():
        s['p'] = [c * k for c in s['p']]


CAST = dict(group='cast', moving=True, ao=.3, ground=False)


# ---------- 主角：大中小三只茄子，轮廓、五官位置都按 reference/ 里三张照片量 ----------
def dots(skin, rig, x, z, w, h, cx=0):
    """绣出来的豆眼：小、扁、竖着的椭圆，没有高光"""
    for k in (-1, 1):
        patch(*skin.front(cx + k * x, z), 1, 'thread_black', skin, rig, .006, (w, h), 16)


def aubergine(size='s'):
    """s = 挂件款：短身子、圆花边萼叶、短把、浅棕灯芯绒腿；m = 经典款：细长瓶身、八根圆指头萼叶、直把；l = 大号：胖水滴、尖一点的八瓣、长歪把。m、l 没有腿，坐在地上"""
    if size == 's':
        rig = Rig(.33, .56, .76, (.012, 0, 1.13), (.112, 0, .315), .165)
        body = [(0, .272), (.13, .278, .9), (.205, .318, .88), (.243, .385, .87), (.268, .455, .87), (.278, .53, .87), (.275, .6, .87), (.262, .68, .88), (.238, .77, .89), (.212, .86, .9), (.184, .94, .92), (.156, 1.005, .95), (.118, 1.07, .98), (.07, 1.115, 1), (0, 1.132)]
        cal = dict(n=9, tip=.205, notch=.165, th=.034, flare=.004, p=2.4, puff=.014, gap=.02)
        stem = [(.012, 0, 1.11, .05), (.012, 0, 1.145, .043), (.016, -.002, 1.17, .04), (.03, -.004, 1.2, .044), (.047, -.006, 1.222, .044), (.064, -.008, 1.235, .03), (.074, -.009, 1.24, 0)]
        face = dict(x=.053, z=.93, w=.0145, h=.019, mz=.868, mw=.078, sag=.03, r=.0062)
        dart, top = (.29, .47), 1.15
    elif size == 'm':
        rig = Rig(.04, .42, .74, (0, 0, 1.2), (.1, 0, .06), .02)
        body = [(0, .012), (.17, .006, .92), (.247, .03, .9), (.3, .085, .9), (.335, .165, .9), (.352, .26, .9), (.352, .35, .9), (.341, .435, .9), (.313, .52, .91), (.282, .607, .92), (.256, .695, .93), (.236, .782, .94), (.206, .869, .95), (.177, .956, .96), (.15, 1.044, .98), (.12, 1.115, 1), (.074, 1.17, 1), (0, 1.192)]
        cal = dict(n=8, tip=.25, notch=.135, th=.046, flare=.014, p=5, puff=.014, gap=.2)
        stem = [(0, 0, 1.17, .056), (-.002, 0, 1.205, .044), (-.008, 0, 1.25, .037), (-.012, 0, 1.31, .036), (-.006, -.002, 1.37, .038), (.008, -.004, 1.415, .042), (.018, -.005, 1.44, .032), (.022, -.005, 1.45, 0)]
        face = dict(x=.066, z=.938, w=.0155, h=.0195, mz=.848, mw=.096, sag=.028, r=.0062)
        dart, top = (.03, .24), 1.215
    else:
        rig = Rig(.04, .42, .74, (0, 0, 1.22), (.1, 0, .06), .02)
        body = [(0, .01), (.22, .004, .92), (.31, .03, .9), (.356, .085, .9), (.387, .165, .9), (.401, .26, .9), (.395, .35, .9), (.378, .436, .9), (.354, .524, .9), (.331, .612, .91), (.3, .7, .92), (.268, .788, .93), (.232, .876, .94), (.192, .964, .95), (.158, 1.045, .97), (.122, 1.125, 1), (.074, 1.19, 1), (0, 1.215)]
        cal = dict(n=8, tip=.315, notch=.195, th=.038, flare=.022, p=1.8, puff=.014, gap=0)
        stem = [(0, 0, 1.19, .058), (.0, 0, 1.23, .045), (.002, 0, 1.285, .041), (.012, 0, 1.345, .043), (.03, -.002, 1.4, .049), (.052, -.004, 1.445, .054), (.07, -.005, 1.478, .046), (.082, -.006, 1.496, .024), (.086, -.006, 1.5, 0)]
        face = dict(x=.069, z=.918, w=.0125, h=.0155, mz=.82, mw=.09, sag=.021, r=.0055)
        dart, top = (.03, .22), 1.235
    with bone(rig.body):
        skin = plump(body, 'plush_aubergine', 3, 48, seams=[(0, .007, *dart), (180, .008, .03 if size != 's' else .3, 1.08), (90, .008, .03 if size != 's' else .3, 1.08), (-90, .008, .03 if size != 's' else .3, 1.08)])
    with bone('head'):
        calyx(skin.rows, cal['n'], cal['tip'], cal['notch'], 'plush_olive', cal['th'], cal['flare'], rot=22.5, p=cal['p'], m=16, puff=cal['puff'], curl=.2, gap=cal['gap'])
    with bone(rig.stem):
        sweep(stem, 'plush_olive', 3, 14)
    dots(skin, rig, face['x'], face['z'], face['w'], face['h'])
    smile(skin, rig, face['mz'], face['mw'], face['sag'], face['r'], mat='thread_black')
    if size == 's':
        legs(rig, 'cord_tan', .05, (.098, .118, .17), 10, 14, True)
    sockets((stem[1][0], 0, top + .02), (0, .27, .6))
    return skin, rig


@asset('eggplant', **CAST)
def eggplant():
    aubergine('s')


@asset('eggplant_m', **CAST)
def eggplant_m():
    aubergine('m')


@asset('eggplant_l', **CAST)
def eggplant_l():
    aubergine('l')


@asset('eggplant_giant', **{**CAST, 'ao': 1})
def eggplant_giant():
    """巡游的大茄子：就是大号那只，高 4.2"""
    aubergine('l')
    resize(4.2 / 1.5)


@asset('tomato', **CAST)
def tomato():
    """矮墩墩、笑得最大的一个"""
    rig = Rig(.26, .37, .48, (0, 0, .69), (.13, 0, .195), .085, (.14, .7))
    lobes = lambda a, r, z: r * (1 + .03 * cos(6 * a) * ss(.12, .4, z))
    with bone(rig.body):
        skin = plump([(0, .15), (.15, .152), (.285, .21), (.362, .33), (.375, .45), (.335, .58), (.235, .672), (.11, .695), (0, .67)], 'plush_tomato', 3, 48, [(180, .01, .15, .68)], lobes)
    with bone('head'):
        calyx(skin.rows, 6, .29, .07, 'plush_leaf', .016, .05, 30, .8, 10, .006)
    with bone(rig.stem):
        sweep([(0, 0, .67, .036), (0, 0, .73, .026), (-.012, 0, .79, .026), (-.04, 0, .84, .03), (-.055, 0, .848, .02), (-.062, 0, .85, 0)], 'plush_leaf', 3, 10)
    eyes(skin, rig, .15, .475)
    smile(skin, rig, .425, .21, .06, .009)
    legs(rig, 'cord_green', .05)
    sockets((0, 0, .715), (0, .35, .42))


@asset('corn', **CAST)
def corn():
    """瘦高个，一粒粒的身子，外面披着剥开的苞叶"""
    rig = Rig(.32, .5, .72, (0, 0, 1.24), (.085, 0, .21))
    def grain(a, r, z):
        face = ss(.17, .1, abs(r * sin(a))) * ss(.18, .11, abs(z - .845)) if cos(a) > 0 else 0
        row = z / .064
        return r + .021 * (1 - face) * (abs(sin(a * 7)) ** .7 * abs(sin(pi * row)) ** .7 - .5) * min(1, r / .1)
    with bone(rig.body):
        skin = plump([(0, .165, 1), (.1, .172, 1), (.168, .23, 1), (.195, .4, 1), (.202, .6, 1), (.195, .8, 1), (.17, .98, 1), (.12, 1.13, 1), (.06, 1.215, 1), (0, 1.24, 1)], 'plush_corn', 6, 42, wob=grain)
        calyx(skin.rows, 4, .78, .3, 'plush_pea', .016, .085, 45, 1.7, 12, .008, True, .2, .012)
    with bone(rig.stem):
        for i in range(9):
            a = tau * i / 9
            x, y = sin(a), -cos(a)
            sweep([(x * .02, y * .02, 1.21, .012), (x * .035, y * .035, 1.28, .011), (x * .075, y * .075, 1.335 + .012 * (i % 3), .011), (x * .125, y * .125, 1.3 + .02 * (i % 2), .009), (x * .14, y * .14, 1.27 + .02 * (i % 2), 0)], 'plush_cream', 2, 6)
    eyes(skin, rig, .085, .875, .026)
    smile(skin, rig, .815, .1, .03, .008)
    legs(rig, 'cord_cream', .044, (.07, .1, .08))
    sockets((0, 0, 1.235), (0, .2, .7))


@asset('avocado', **CAST)
def avocado():
    """切开的半只牛油果，果核当肚皮，慢吞吞的"""
    rig = Rig(.28, .43, .62, (0, 0, 1.06), (.115, .02, .21))
    side = spline([(0, .16), (.14, .175), (.25, .26), (.29, .4), (.262, .56), (.2, .72), (.165, .86), (.13, .98), (.07, 1.045), (0, 1.06)], 3)
    out = [(x, z) for x, z in side] + [(-x, z) for x, z in side[-2:0:-1]]
    n, cz = len(out), .5
    rows = [(.22, .204), (.42, .199), (.62, .186), (.8, .162), (.94, .1), (1, .02), (.995, -.05), (.95, -.1), (.9, -.118), (.868, -.112), (.835, -.112), (.65, -.128), (.35, -.138)]
    v0, f0 = len(V), len(F)
    vs = [(x * s, y, cz + (z - cz) * s) for s, y in rows for x, z in out] + [(0, .205, cz), (0, -.141, cz)]
    fs, ms = [], []
    for q in range(len(rows) - 1):
        for i in range(n):
            j = (i + 1) % n
            fs.append((q * n + i, q * n + j, (q + 1) * n + j, (q + 1) * n + i))
            ms.append('plush_avoflesh' if q >= 9 else 'plush_pea' if q == 8 else 'plush_avocado')
    for i in range(n):
        j = (i + 1) % n
        fs += [(len(vs) - 2, j, i), (len(vs) - 1, (len(rows) - 1) * n + i, (len(rows) - 1) * n + j)]
        ms += ['plush_avocado', 'plush_avoflesh']
    with bone(rig.body):
        raw(vs, fs, ms, 80)
        skin = Skin(v0, f0)
        with at(0, -.115, .405):
            sphere(.135, 'plush_pit', 24, 14, (1, .62, 1.06))
        thread(skin, rig, [skin.ray((0, 4, .2 + .045 * i), (0, -1, 0)) for i in range(18)], .005, 'cord_green')
    with bone(rig.stem):
        sweep([(0, .01, 1.03, .03), (0, .01, 1.07, .024), (.008, .01, 1.12, .022), (.02, .01, 1.15, .02), (.026, .01, 1.158, 0)], 'plush_brown', 3, 10)
        leaf([(.01, .01, 1.09, .008), (.06, .005, 1.125, .035), (.13, 0, 1.14, .048), (.2, 0, 1.11, .03), (.235, 0, 1.08, 0)], 'plush_leaf', .012, 3)
    eyes(skin, rig, .09, .79, .026)
    smile(skin, rig, .725, .1, .024, .008)
    legs(rig, 'cord_brown')
    sockets((0, .01, 1.068), (0, .2, .5))


@asset('carrot', **CAST)
def carrot():
    """上宽下尖的急性子，头顶一大蓬叶子"""
    rig = Rig(.3, .46, .66, (0, 0, 1.0), (.072, 0, .225))
    with bone(rig.body):
        skin = plump([(0, .165, 1), (.075, .172, 1), (.122, .23, 1), (.165, .38, 1), (.203, .57, 1), (.233, .75, 1), (.235, .87, 1), (.19, .965, 1), (.1, 1.003, 1), (0, .99, 1)], 'plush_carrot', 3, 36, [(180, .01, .17, .97)])
    for a, z, w in ((38, .4, 30), (-48, .5, 26), (30, .57, 22), (150, .45, 30), (-140, .62, 34), (140, .78, 30), (-95, .8, 28), (95, .68, 28), (-20, .32, 24), (-150, .34, 28)):
        thread(skin, rig, [skin.polar(a + w * (i / 6 - .5), z + .006 * sin(pi * i / 6)) for i in range(7)], .006, 'plush_pit')
    with bone(rig.stem):
        for i in range(8):
            a, k = tau * i / 8 + .3, (1, .82)[i % 2]
            x, y = sin(a), -cos(a)
            o = .11 * k + (.05 if i % 2 else 0)
            leaf([(x * .02, y * .02, .97, .018), (x * .05, y * .05, 1.08, .024), (x * (.05 + o * .5), y * (.05 + o * .5), 1.08 + .15 * k, .046), (x * (.06 + o), y * (.06 + o), 1.09 + .23 * k, .044), (x * (.1 + o * 1.3), y * (.1 + o * 1.3), 1.09 + .24 * k, .0)],
                 'plush_leaf' if i % 2 else 'plush_pea', .012, 3, .3, (-x, -y, .4))
        sweep([(0, 0, .97, .04), (0, 0, 1.08, .034), (.005, 0, 1.2, .03), (.02, 0, 1.31, .03), (.028, 0, 1.34, 0)], 'plush_leaf', 2, 8)
    eyes(skin, rig, .11, .79)
    smile(skin, rig, .73, .12, .028)
    legs(rig, 'cord_green', .042, (.068, .1, .08), 14)
    sockets((0, 0, 1.05), (0, .22, .65))


@asset('mushroom', **CAST)
def mushroom():
    """害羞的一个，躲在大伞盖底下"""
    rig = Rig(.27, .4, .56, (0, 0, 1.02), (.1, 0, .205), .088)
    with bone(rig.body):
        skin = plump([(0, .155), (.13, .16), (.202, .215), (.222, .32), (.205, .46), (.185, .58), (.18, .68), (.12, .73), (0, .735)], 'plush_cream', 3, 36, [(180, .009, .16, .7)])
    with bone('head'), at(0, 0, .68, ry=5, rx=-3), at(0, 0, -.68):
        cap = plump([(0, .69, 1), (.2, .675, 1), (.36, .635, 1), (.418, .64, 1), (.438, .69, 1), (.405, .81, 1), (.3, .94, 1), (.15, 1.015, 1), (0, 1.035, 1)], lambda t, a, z: 'plush_cream' if t < .37 else 'plush_mushroom', 3, 44, [(180, .008, .72, 1.03)])
    for a, e, r in ((8, 32, .062), (62, 48, .05), (72, 14, .045), (118, 34, .068), (172, 22, .055), (200, 52, .062), (238, 26, .07), (292, 44, .06), (318, 14, .042), (25, 66, .042), (150, 72, .04), (268, 8, .036)):
        d = Vector((sin(radians(a)) * cos(radians(e)), -cos(radians(a)) * cos(radians(e)), sin(radians(e))))
        c = Vector((0, 0, .69))
        patch(*cap.ray(c + d * 2, -d), r, 'plush_white', cap, rig, .009, w='head')
    eyes(skin, rig, .084, .48, .027)
    smile(skin, rig, .418, .08, .022, .008)
    cheeks(skin, rig, .132, .415, .024)
    legs(rig, 'cord_cream', .046)
    sockets((-.0, 0, 1.03), (0, .2, .4))


@asset('pea', **CAST)
def pea():
    """豆荚里坐着三颗豆，最上面那颗是脸；个子最小"""
    rig = Rig(.27, .4, .58, (0, .02, .96), (.085, .03, .205), .085)
    def slit(a, r, z):
        d = abs((a + pi) % tau - pi)
        e = ss(.17, .34, z) * ss(.97, .82, z)
        return r * (1 - .5 * e * ss(1.0, .62, d) + .07 * e * math.exp(-((d - 1.12) / .22) ** 2))
    with bone(rig.body):
        skin = plump([(0, .155, 1, .02), (.09, .162, 1, .02), (.17, .225, 1, .015), (.215, .37, 1, .01), (.226, .55, 1, .008), (.212, .72, 1, .012), (.155, .86, 1, .022), (.075, .945, 1, .03), (0, .975, 1, .032)], 'plush_leaf', 3, 44, [(180, .012, .17, .94)], slit)
        with at(0, -.07, .345):
            sphere(.115, 'plush_pea', 20, 12)
        with at(0, -.095, .52):
            sphere(.125, 'plush_pea', 20, 12)
        v0, f0 = len(V), len(F)
        with at(0, -.095, .722):
            sphere(.15, 'plush_pea', 26, 16)
        face = Skin(v0, f0)
    with bone('head'):
        calyx(skin.rows, 5, .15, .06, 'plush_pea', .014, .03, 36, 1, 8, .004)
    with bone(rig.stem):
        sweep([(0, .032, .95, .028), (0, .034, 1.01, .02), (.02, .03, 1.06, .018), (.065, .02, 1.075, .017), (.085, .01, 1.045, .015), (.066, .005, 1.02, .012), (.045, .004, 1.035, 0)], 'plush_leaf', 4, 8)
    eyes(face, rig, .062, .742, .025)
    smile(face, rig, .692, .085, .026, .0075)
    legs(rig, 'cord_brown', .042, (.068, .095, .078))
    sockets((0, .032, .985), (0, .235, .5))


@asset('radish', **CAST)
def radish():
    """歪着嘴坏笑的小萝卜，屁股后面拖着一条根须"""
    rig = Rig(.27, .4, .55, (0, 0, .78), (.1, 0, .2), .086, (.16, .78))
    with bone(rig.body):
        skin = plump([(0, .15), (.09, .156), (.2, .2), (.283, .32), (.312, .46), (.292, .61), (.212, .73), (.105, .782), (0, .775)], lambda t, a, z: 'plush_white' if z < .3 else 'plush_radish', 4, 42, [(180, .01, .3, .76)])
        sweep([(0, .12, .2, .06), (0, .22, .2, .045), (0, .32, .165, .028), (.02, .4, .175, .018), (.03, .45, .23, .011), (.02, .47, .27, 0)], 'plush_white', 4, 10)
    with bone(rig.stem):
        for i, (a, h, o) in enumerate(((20, .36, .1), (95, .33, .17), (165, .4, .12), (235, .31, .18), (305, .35, .15))):
            x, y = sin(radians(a)), -cos(radians(a))
            leaf([(x * .02, y * .02, .75, .022), (x * .04, y * .04, .85, .02), (x * (.03 + o * .6), y * (.03 + o * .6), .77 + h * .6, .062), (x * (.04 + o), y * (.04 + o), .77 + h * .92, .078), (x * (.07 + o * 1.25), y * (.07 + o * 1.25), .77 + h, .045), (x * (.08 + o * 1.35), y * (.08 + o * 1.35), .77 + h, 0)],
                 'plush_leaf' if i % 2 else 'plush_pea', .014, 4, .22, (-x, -y, .5))
    eyes(skin, rig, .115, .555)
    smile(skin, rig, .485, .15, .03, .009, .02, .018)
    cheeks(skin, rig, .185, .475, .028)
    legs(rig, 'cord_red', .046)
    sockets((0, 0, .79), (0, .29, .46))


@asset('pumpkin', **CAST)
def pumpkin():
    """最宽的一个，十瓣鼓鼓的肚子，走路要侧着让人"""
    rig = Rig(.25, .35, .45, (0, 0, .64), (.16, 0, .2), .085, (.12, .66))
    lobes = lambda a, r, z: r * (1 - .13 * (1 - abs(sin(5 * a + pi / 2)) ** .55) * min(1, r / .2))
    with bone(rig.body):
        skin = plump([(0, .16), (.17, .15), (.33, .195), (.435, .3), (.462, .41), (.425, .53), (.31, .625), (.15, .655), (0, .62)], 'plush_carrot', 3, 80, wob=lobes)
    with bone('head'):
        calyx(skin.rows, 5, .2, .09, 'plush_avocado', .02, .02, 0, 1.2, 8)
    with bone(rig.stem):
        sweep([(0, 0, .6, .07), (0, 0, .67, .052), (-.01, 0, .74, .042), (-.04, 0, .81, .042), (-.085, 0, .845, .046), (-.1, 0, .852, .03), (-.108, 0, .855, 0)], 'plush_avocado', 3, 12, wob=lambda a, r, t: r * (1 + .1 * cos(5 * a)))
        sweep([(.03, -.01, .65, .012), (.11, -.02, .72, .011), (.17, -.03, .7, .01), (.17, -.05, .65, .01), (.13, -.06, .655, .009), (.135, -.05, .7, .009), (.2, -.05, .72, .008), (.25, -.05, .69, 0)], 'plush_leaf', 4, 6)
    eyes(skin, rig, .125, .465, .03)
    smile(skin, rig, .395, .13, .032, .009)
    cheeks(skin, rig, .21, .4, .034)
    legs(rig, 'cord_brown', .056, (.088, .118, .088))
    sockets((0, 0, .67), (0, .42, .4))


@asset('croissant', **CAST)
def croissant():
    """弯弯的月牙，两只尖角垂在身边像胳膊"""
    rig = Rig(.28, .38, .48, (0, 0, .755), (.095, 0, .245), .09, (.24, .75))
    N, R, path = 7, .245, []
    for k in range(N):                              # 一层压一层：每一层里粗、收口细，往两头越来越小
        for f in (0, .06, .25, .55, .85, .97):
            t = ((k + f) / N) * 2 - 1
            if k == N - 1 and f == .97:
                continue
            c = abs((k + .5) / N * 2 - 1)
            g = f if t >= 0 else 1 - f
            env = R * (1 - .62 * c ** 1.7)
            edge = .86 if f in (0, .97) else .97 if f in (.06, .85) else 1.0
            if k == N // 2:
                r = env * (.93 if f in (0, .97) else 1)
            else:
                r = env * edge * (1.03 - .17 * g)
            path.append((t, r))
    path = [(-1, 0), (-.985, path[1][1] * .6)] + path[2:] + [(.985, path[-1][1] * .6), (1, 0)]
    pts = []
    for t, r in path:
        a = t * radians(118)
        pts.append((.36 * sin(a) * (1 + .05 * t * t), -.13 * t * t + .02, .36 + .165 * cos(a), r))
    with bone(rig.body):
        skin = sweep(pts, 'plush_croissant', 1, 26, up=(0, -1, 0))
    eyes(skin, rig, .082, .595)
    smile(skin, rig, .525, .11, .03)
    cheeks(skin, rig, .125, .515, .024)
    legs(rig, 'cord_cream', .048)
    with bone(rig.stem):                            # 头顶一块快化了的黄油
        with at(.01, -.01, .75, rz=25, ry=5, rx=6):
            box((-.075, -.075, -.01), (.075, .075, .042), 'plush_yellow', .016)
        with at(-.035, -.085, .735, rx=20, ry=-6):
            sphere(.034, 'plush_yellow', 12, 8, (1, 1.5, .4))
    sockets((.01, 0, .79), (0, .25, .5))
    resize(1.14)


@asset('onion', **CAST)
def onion():
    """多愁善感的洋葱，眼角老挂着一滴泪"""
    rig = Rig(.27, .42, .6, (0, 0, .9), (.105, 0, .2), .088, (.16, .8))
    with bone(rig.body):
        skin = plump([(0, .155), (.1, .158), (.235, .215), (.315, .34), (.326, .48), (.272, .62), (.17, .74), (.09, .84), (.058, .93), (.05, 1.0, .95, 0, .012), (.03, 1.035, .95, 0, .02), (0, 1.045, .95, 0, .022)], 'plush_lilac', 3, 32,
                     [(a, .009, .17, .93) for a in (0, 45, 90, 135, 180, 225, 270, 315)])
    for a in (22.5, 67.5, 112.5, 157.5, 202.5, 247.5, 292.5, 337.5):
        lo = .17 if a in (22.5, 337.5) else .2
        hi = .4 if a in (22.5, 337.5) else .86
        thread(skin, rig, [skin.polar(a, lo + (hi - lo) * i / 12) for i in range(13)], .005, 'plush_white')
    with bone(rig.stem):
        for a, h in ((70, .24), (190, .2), (310, .22)):
            x, y = sin(radians(a)), -cos(radians(a))
            sweep([(.018, 0, 1.01, .02), (.018 + x * .015, y * .015, 1.08, .019), (.018 + x * .04, y * .04, 1.03 + h * .75, .018), (.018 + x * .09, y * .09, 1.02 + h, .014), (.018 + x * .13, y * .13, .99 + h, 0)], 'plush_leaf', 3, 8)
    eyes(skin, rig, .115, .53)
    smile(skin, rig, .455, .085, .02)
    for k in (-1, 1):                               # 往上挑的眉头
        thread(skin, rig, [skin.front(k * (.085 + .05 * i / 5), .6 - .02 * (i / 5) ** 1.5) for i in range(6)], .0065, 'rubber_black')
    p, n = skin.front(.158, .478)
    with bone(rig.pin(p)), mat4(frame(p + n * .008, n)), at(rx=-90, s=.9):
        lathe([(0, -.026), (.012, -.023), (.019, -.01), (.014, .008), (.005, .024), (0, .032)], 'paint_sky', 12, 80)
    legs(rig, 'cord_aubergine', .046)
    sockets((.003, 0, .93), (0, .3, .46))


@asset('broccoli', **CAST)
def broccoli():
    """顶着一头蓬蓬卷发的西兰花"""
    rig = Rig(.28, .42, .58, (0, 0, .98), (.092, 0, .205), .088)
    with bone(rig.body):
        skin = plump([(0, .155), (.115, .16), (.18, .21), (.186, .33), (.172, .47), (.166, .6), (.185, .72), (.2, .8), (.1, .86), (0, .87)], 'plush_pea', 3, 34, [(180, .009, .17, .7)])
    def floret(x, y, z, r, k):
        with at(x, y, z, rz=k * 47, rx=k * 31):
            lathe([(r * sin(pi * i / 8), -r * cos(pi * i / 8)) for i in range(9)], 'plush_avocado', 14, 80,
                  wob=lambda a, rr, zz: rr * (1 + .1 * sin(4 * a + zz * 40 + k) * cos(zz / r * 4.2 + k)))
    with bone('head'):
        k = 0
        for n, R, z, r, o in ((8, .225, .82, .115, 22.5), (7, .175, .955, .12, 0), (4, .085, 1.055, .115, 30)):
            for i in range(n):
                a = radians(o + 360 * i / n)
                floret(R * sin(a), -R * cos(a), z + .014 * (i % 2), r * (1 + .06 * (i % 3 - 1)), k)
                k += 1
    with bone(rig.stem):
        floret(0, 0, 1.12, .085, 3)
        for a in (100, 215, 330):                   # 冒出来的小黄花
            x, y = sin(radians(a)) * .16, -cos(radians(a)) * .16
            with at(x, y, 1.115):
                sphere(.022, 'plush_yellow', 8, 6)
    with bone(rig.body):
        for k in (-1, 1):
            leaf([(k * .16, .03, .33, .02), (k * .225, .03, .39, .05), (k * .285, .03, .47, .055), (k * .33, .03, .5, .03), (k * .345, .03, .5, 0)], 'plush_leaf', .012, 3, .3, (-k * .4, -1, .3))
    eyes(skin, rig, .082, .565, .026)
    smile(skin, rig, .5, .105, .034, .008)
    legs(rig, 'cord_brown', .046)
    sockets((0, 0, 1.17), (0, .19, .45))


@asset('chili', **CAST)
def chili():
    """细长、火爆，尖尾巴往后一甩"""
    rig = Rig(.36, .54, .76, (0, 0, 1.21), (.075, .0, .245), .09)
    with bone(rig.body):
        skin = sweep([(.02, .0, 1.215, 0), (.02, 0, 1.208, .07), (.018, 0, 1.17, .125), (.01, -.005, 1.06, .158), (-.002, -.018, .88, .163), (-.008, -.026, .68, .157), (-.004, -.012, .5, .146), (0, .025, .36, .128), (0, .1, .262, .102), (0, .22, .215, .074), (.01, .35, .24, .048), (.02, .44, .33, .026), (.022, .465, .4, .012), (.022, .468, .42, 0)], 'plush_tomato', 3, 30, up=(0, -1, 0))
    mer = spline([(0, 1.215, 1, 0, .02), (.07, 1.208, 1, 0, .02), (.125, 1.17, 1, 0, .018), (.146, 1.11, 1, -.002, .014), (.155, 1.06, 1, -.005, .01), (.161, .97, 1, -.008, .005)], 4)[::-1]
    with bone('head'):
        calyx(mer, 6, .235, .17, 'plush_leaf', .018, .022, 0, 1.6, 8)
    with bone(rig.stem):
        sweep([(.02, 0, 1.2, .045), (.02, 0, 1.25, .03), (.012, 0, 1.31, .027), (-.015, 0, 1.37, .028), (-.06, 0, 1.4, .03), (-.085, 0, 1.4, .02), (-.095, 0, 1.4, 0)], 'plush_leaf', 3, 10)
    eyes(skin, rig, .082, .9, .026)
    smile(skin, rig, .83, .11, .022, .008, .008, -.012)
    for k in (-1, 1):                               # 立眉毛
        thread(skin, rig, [skin.front(k * (.045 + .065 * i / 5), .948 + .022 * i / 5) for i in range(6)], .0075, 'rubber_black')
    thread(skin, rig, [skin.ray((0, 4, .5 + .05 * i), (0, -1, 0)) for i in range(12)], .006, 'plush_tomato')
    legs(rig, 'cord_red', .044, (.07, .102, .082))
    sockets((.02, 0, 1.232), (0, .16, .75))


# ---------- 铜像 ----------
def crown(gold='metal_gold', gem=('crystal_pink', 'crystal_ice'), velvet='plush_aubergine'):
    """小皇冠，原点在头顶挂点；中间留半径 .06 的洞给茄子把"""
    n, m = 8, 6
    N, vs = n * m, []
    for i in range(N):
        a, u = tau * i / N, abs((i / m + .5) % 1 - .5) * 2
        h = .028 + .062 * (1 - u) ** 1.25
        for r, z in ((.117, -.036), (.128, -.038), (.129, .012), (.129 + h * .2, .012 + h), (.121 + h * .2, .012 + h), (.12, .012)):
            vs.append((r * sin(a), -r * cos(a), z))
    raw(vs, [(i * 6 + k, ((i + 1) % N) * 6 + k, ((i + 1) % N) * 6 + (k + 1) % 6, i * 6 + (k + 1) % 6) for i in range(N) for k in range(6)], gold, 40)
    lathe([(.06, .012), (.064, -.016), (.118, -.03), (.121, .0), (.108, .036), (.082, .046), (.064, .036), (.06, .012)], velvet, 24, 80)
    for z in (-.032, .01):
        with at(0, 0, z):
            torus(.129, .006, gold, 40, 6)
    for i in around(n, .144):
        with at(0, 0, .106):
            sphere(.0125, gold, 10, 6)
        with at(0, .013, -.011, rx=90):
            sphere(.0135, gem[i % 2], 8, 5, (1, 1, .55))


@asset('statue', group='cast', ao=1.0)
def statue():
    """大街尽头的铜像：戴皇冠的主角站在奶油石八角座上，总高 3.6"""
    aubergine()
    with at(.012, 0, 1.165, s=(.88, .88, .88)):
        crown('metal_gold', ('metal_copper', 'metal_copper'), 'metal_copper')
    swap = {'plush_aubergine': 'metal_brass', 'plush_olive': 'metal_copper', 'cord_tan': 'metal_copper', 'paint_black': 'metal_iron', 'rubber_black': 'metal_iron', 'thread_black': 'metal_iron', 'paint_white': 'metal_brass'}
    FM[:] = [swap.get(m, m) for m in FM]
    JOINTS.clear()
    SOCKETS.clear()
    VW[:] = [None] * len(V)
    k, base = 1.68, 1.5
    for v in V:
        v *= k
        v.z += base
    def oct(prof, mat):                             # 八角的一层，平面朝正前；prof 里的半径量到平面
        with at(rz=22.5):
            lathe([(r / cos(pi / 8), z) for r, z in prof], mat, 8, 20)
    oct([(0, 0), (1.17, 0), (1.2, .03), (1.2, .15), (1.17, .18), (0, .18)], 'trim_grey')
    oct([(0, .17), (.97, .17), (1.0, .2), (1.0, .3), (.96, .34), (.86, .37), (.82, .43), (0, .43)], 'trim_cream')
    oct([(.78, .42), (.78, 1.2)], 'trim_cream')
    oct([(0, 1.19), (.79, 1.19), (.82, 1.21), (.82, 1.25), (.9, 1.32), (.95, 1.35), (.95, 1.43), (.92, 1.46), (.78, 1.475), (0, 1.475)], 'trim_cream')
    oct([(0, 1.47), (.62, 1.47), (.64, 1.485), (.63, 1.503), (0, 1.503)], 'metal_copper')
    for _ in around(8, .78 / cos(pi / 8), 22.5):    # 角上的圆柱
        lathe([(.06, .42), (.075, .44), (.075, .48), (.05, .51), (.045, 1.1), (.07, 1.14), (.07, 1.2)], 'trim_cream', 10)
    for i in around(8, .78):
        if i:                                       # 每一面凸起的石板，斜面上嵌铜星
            box((-.225, -.022, -.26 + .81), (.225, .01, .26 + .81), 'trim_white', .014)
        if i % 2:
            with at(0, -.022, .81, rx=90):
                torus(.15, .018, 'metal_brass', 24, 8)
            with at(0, -.026, .81):
                star3(.115, 'metal_gold')
    with at(0, -.78, .81):                          # 铭牌
        box((-.27, -.03, -.2), (.27, .02, .2), 'metal_brass', .012)
        box((-.245, -.036, -.175), (.245, -.02, .175), 'metal_iron', .006)
        with at(0, 0, .015):
            text('茄子乐园', .108, 'metal_gold', .016, 0, -.04)
        with at(0, 0, -.115):
            text('欢迎光临', .07, 'metal_gold', .014, 0, -.04)
        for x in (-.256, .256):
            for z in (-.186, .186):
                with at(x, -.031, z):
                    sphere(.008, 'metal_gold', 6, 4)


if __name__ == '__main__':
    main()
