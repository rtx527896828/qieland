"""建模工具箱：把零件攒进一张大网格，每个面带一个具名材质（assets/palette.json 里的名字），最后写成 .qmesh 给 tools/convert.ts。
坐标 Z 朝上、正面朝 -Y、单位米；转换后是引擎的 +Y 朝上、正面朝 +Z（x 不变）。贴图坐标不用管：转换时按米自动展开。

写一件资产：
    from kit import *
    @asset('lamp', group='street')                       # moving=True = 会动的件（贴图跟着模型走）；ao= 遮蔽距离（米）；edge= 太长的边切到几米
    def lamp():
        cyl(.12, 0, .3, 'stone_grey')                    # 半径、底高、顶高
        with at(0, 0, 3): sphere(.25, 'bulb_warm')       # at(x, y, z, rz=度, rx=度, ry=度, s=缩放) 可以嵌套
        light(0, 0, 3, '#ffd08a', 6)                      # 夜里的点光：位置、颜色、照多远
    main()
跑：node tools/blender/run.mjs <脚本.py> [id …]；看：node tools/shots/look.mjs <组/id> [组/id …]
会动的件各自是一件资产，原点放在转轴上；socket('名字', x, y, z) 记下挂点（座位、转轴），写进 models/index.json。"""
import bmesh, bpy, json, math, os, random, struct, sys, time
from contextlib import contextmanager
from math import cos, pi, radians, sin, sqrt, tau
from mathutils import Matrix, Vector, noise

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
PALETTE = json.load(open(os.path.join(ROOT, 'assets', 'palette.json'), encoding='utf8'))
V, F, FM, FS, VW = [], [], [], [], []      # 顶点、面、面的材质、面的平滑角、顶点的骨头权重
LIGHTS, SOCKETS, JOINTS, ASSETS = [], {}, [], {}
_m = [Matrix()]
_bone = [None]
_smooth = [None]


# ---------- 状态：位置、骨头、平滑 ----------
@contextmanager
def at(x=0, y=0, z=0, rz=0, rx=0, ry=0, s=1):
    sc = Matrix.Diagonal((s, s, s, 1)) if isinstance(s, (int, float)) else Matrix.Diagonal((*s, 1))
    _m.append(_m[-1] @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(radians(rz), 4, 'Z') @ Matrix.Rotation(radians(ry), 4, 'Y') @ Matrix.Rotation(radians(rx), 4, 'X') @ sc)
    yield
    _m.pop()


@contextmanager
def mat4(M):
    _m.append(_m[-1] @ M)
    yield
    _m.pop()


def around(n, r=0, start=0, sweep=360):
    """绕 Z 轴摆 n 份：for i in around(8, 3): …（正面 -Y 朝外）"""
    for i in range(n):
        a = start + sweep * i / (n if sweep == 360 else max(1, n - 1))
        with at(rz=a), at(0, -r, 0):
            yield i


@contextmanager
def bone(w):
    """里面的零件跟着哪根骨头：'hips'，或者一个函数 (Vector 世界坐标) → {骨头: 权重}"""
    _bone.append(w)
    yield
    _bone.pop()


def P(p):
    return _m[-1] @ Vector(p)


def raw(verts, faces, mat, smooth=35):
    """最底层：顶点（当前坐标系里）、面（下标）、材质名或逐面的材质表；smooth = 棱超过多少度算硬边"""
    assert (mat if isinstance(mat, str) else mat[0]) in PALETTE, f'没有材质 {mat}'
    b, w = len(V), _bone[-1]
    flip = _m[-1].determinant() < 0
    for p in verts:
        q = P(p)
        V.append(q)
        VW.append(w(q) if callable(w) else ({w: 1.0} if w else None))
    for i, f in enumerate(faces):
        f = [b + k for k in f]
        F.append(f[::-1] if flip else f)
        FM.append(mat if isinstance(mat, str) else mat[i])
        FS.append(smooth)


# ---------- 零件 ----------
def box(lo, hi, mat, ch=.02):
    """两个对角点；ch = 倒角（米，0 = 不倒）。棱要倒角，光才有得抓"""
    lo, hi = [min(a, b) for a, b in zip(lo, hi)], [max(a, b) for a, b in zip(lo, hi)]
    ch = min([ch] + [(b - a) * .45 for a, b in zip(lo, hi)])
    if ch <= 0:
        x0, y0, z0, x1, y1, z1 = *lo, *hi
        raw([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)],
            [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat)
        return
    c, h = [(a + b) / 2 for a, b in zip(lo, hi)], [(b - a) / 2 for a, b in zip(lo, hi)]
    vs, idx = [], {}
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                s = (sx, sy, sz)
                for k in range(3):
                    idx[(s, k)] = len(vs)
                    vs.append([c[i] + s[i] * (h[i] if i == k else h[i] - ch) for i in range(3)])
    fs = []
    for k in range(3):
        a, b = (k + 1) % 3, (k + 2) % 3
        for sk in (-1, 1):
            q = []
            for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                s = [0, 0, 0]
                s[k], s[a], s[b] = sk, u, v
                q.append(idx[(tuple(s), k)])
            fs.append(q if sk > 0 else q[::-1])
        for u in (-1, 1):
            for v in (-1, 1):
                s0, s1 = [0, 0, 0], [0, 0, 0]
                s0[k], s1[k] = -1, 1
                s0[a] = s1[a] = u
                s0[b] = s1[b] = v
                s0, s1 = tuple(s0), tuple(s1)
                q = [idx[(s0, a)], idx[(s1, a)], idx[(s1, b)], idx[(s0, b)]]
                fs.append(q if u * v < 0 else q[::-1])
    for s in {k[0] for k in idx}:
        q = [idx[(s, 0)], idx[(s, 1)], idx[(s, 2)]]
        fs.append(q if s[0] * s[1] * s[2] > 0 else q[::-1])
    raw(vs, fs, mat, 50 if ch >= .05 else 20)


def cbox(w, d, h, mat, ch=.02, z=0):
    """底面居中在原点的盒子：宽 x、深 y、高 z"""
    box((-w / 2, -d / 2, z), (w / 2, d / 2, z + h), mat, ch)


def lathe(prof, mat, seg=24, smooth=35, sweep=360, wob=None):
    """旋转体：prof = [(半径, 高), …] 由下往上（外侧朝外）。半径 0 收成一点。wob(角度弧度, 半径, 高) → 半径 可以做瓣、棱"""
    full = sweep == 360
    n = seg if full else seg + 1
    vs, rings, fs = [], [], []
    for r, z in prof:
        k = 1 if r <= 1e-6 else n
        rings.append((len(vs), k))
        for i in range(k):
            a = radians(sweep) * i / seg
            rr = wob(a, r, z) if wob and k > 1 else r
            vs.append((rr * sin(a), -rr * cos(a), z))
    for (a, ka), (b, kb) in zip(rings, rings[1:]):
        for i in range(seg):
            j = (i + 1) % seg if full else i + 1
            if ka == 1 and kb == 1:
                continue
            if ka == 1:
                fs.append((a, b + j, b + i))
            elif kb == 1:
                fs.append((a + i, a + j, b))
            else:
                fs.append((a + i, a + j, b + j, b + i))
    raw(vs, fs, mat, smooth)


def cyl(r, z0, z1, mat, seg=20, r2=None, ch=.01, caps=True):
    """圆柱 / 圆台：底半径 r、顶半径 r2"""
    r2 = r if r2 is None else r2
    ch = min(ch, abs(z1 - z0) * .3, max(r, r2) * .4)
    pr = [(r - ch, z0), (r, z0 + ch), (r2, z1 - ch), (max(0, r2 - ch), z1)]
    lathe(([(0, z0)] if caps else []) + pr + ([(0, z1)] if caps else []), mat, seg)


def sphere(r, mat, seg=20, rings=12, sq=(1, 1, 1)):
    """球 / 椭球，圆心在原点；sq = 三个方向的倍数"""
    with at(s=sq):
        lathe([(r * sin(pi * i / rings), -r * cos(pi * i / rings)) for i in range(rings + 1)], mat, seg, 80)


def torus(R, r, mat, seg=32, sides=10, sweep=360):
    """圆环，躺在 XY 平面上"""
    full = sweep == 360
    n = seg if full else seg + 1
    vs = [((R + r * cos(tau * j / sides)) * sin(radians(sweep) * i / seg), -(R + r * cos(tau * j / sides)) * cos(radians(sweep) * i / seg), r * sin(tau * j / sides)) for i in range(n) for j in range(sides)]
    fs = [(i * sides + j, ((i + 1) % n) * sides + j, ((i + 1) % n) * sides + (j + 1) % sides, i * sides + (j + 1) % sides) for i in range(seg) for j in range(sides)]
    raw(vs, fs, mat, 80)


def tube(pts, r, mat, sides=8, closed=False, caps=True, smooth=60):
    """沿折线的管子；r 是数，或者 (0..1) → 半径 的函数"""
    pts = [Vector(p) for p in pts]
    n = len(pts)
    up, vs, fs = None, [], []
    for i, p in enumerate(pts):
        a = pts[(i - 1) % n] if closed or i > 0 else p
        b = pts[(i + 1) % n] if closed or i < n - 1 else p
        t = (b - a).normalized()
        if up is None:
            up = t.orthogonal().normalized()
        up = (up - t * up.dot(t)).normalized()
        side = t.cross(up)
        rr = r(i / max(1, n - 1)) if callable(r) else r
        vs += [p + (up * cos(tau * j / sides) + side * sin(tau * j / sides)) * rr for j in range(sides)]
    for i in range(n if closed else n - 1):
        for j in range(sides):
            a, b, c, d = i * sides + j, i * sides + (j + 1) % sides, ((i + 1) % n) * sides + (j + 1) % sides, ((i + 1) % n) * sides + j
            fs.append((a, b, c, d))
    if caps and not closed:
        fs += [tuple(range(sides))[::-1], tuple(range((n - 1) * sides, n * sides))]
    raw(vs, fs, mat, smooth)


def rod(a, b, r, mat, sides=8):
    tube([a, b], r, mat, sides, smooth=50)


def loft(loops, mat, caps=True, smooth=35, closed=True):
    """一串点数相同的截面（从下往上看逆时针）连成体"""
    n, k = len(loops[0]), len(loops)
    vs = [p for l in loops for p in l]
    fs = [(a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i) for a in range(k - 1) for i in range(n if closed else n - 1)]
    if caps:
        fs += [tuple(range(n))[::-1], tuple(range((k - 1) * n, k * n))]
    raw(vs, fs, mat, smooth)


def prism(poly, y0, y1, mat, ch=0):
    """立着的板：poly = [(x, z), …] 从正面看逆时针，往后从 y0 拉到 y1（y0 < y1，正面在 y0）。凹多边形也行"""
    if ch:
        return _prism_ch(poly, y0, y1, mat, ch)
    n = len(poly)
    raw([(x, y0, z) for x, z in poly] + [(x, y1, z) for x, z in poly], [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)], mat, 25)


def _prism_ch(poly, y0, y1, mat, c):
    n = len(poly)
    ins = []
    for i in range(n):
        a, p, b = (Vector(poly[(i + k) % n]) for k in (-1, 0, 1))
        d0, d1 = (p - a).normalized(), (b - p).normalized()
        n0, n1 = Vector((-d0.y, d0.x)), Vector((-d1.y, d1.x))
        m = (n0 + n1)
        m = m / max(.35, m.length_squared / 2) if m.length > 1e-6 else n0
        ins.append(p + m * c)
    rows = [[(x, y0, z) for x, z in ins], [(x, y0 + c, z) for x, z in poly], [(x, y1 - c, z) for x, z in poly], [(x, y1, z) for x, z in ins]]
    vs = [p for r in rows for p in r]
    fs = [tuple(range(n)), tuple(range(3 * n, 4 * n))[::-1]]
    fs += [(k * n + i, (k + 1) * n + i, (k + 1) * n + (i + 1) % n, k * n + (i + 1) % n) for k in range(3) for i in range(n)]
    raw(vs, fs, mat, 25)


def slab(poly, z0, z1, mat, ch=.02):
    """躺着的板：poly = [(x, y), …] 从上看逆时针"""
    n = len(poly)
    c = min(ch, abs(z1 - z0) * .4)
    cen = [sum(p[k] for p in poly) / n for k in (0, 1)]
    inn = [(x + (cen[0] - x) * min(.5, c / max(.01, math.hypot(x - cen[0], y - cen[1]))), y + (cen[1] - y) * min(.5, c / max(.01, math.hypot(x - cen[0], y - cen[1])))) for x, y in poly]
    loft([[(x, y, z0) for x, y in poly], [(x, y, z1 - c) for x, y in poly], [(x, y, z1) for x, y in inn]], mat)


def arc(cx, cz, r, a0, a1, n=12, rz=None):
    """平面上一段弧的点（度，0 = 右，90 = 上）；rz 给了就是椭圆"""
    return [(cx + r * cos(radians(a0 + (a1 - a0) * i / n)), cz + (rz or r) * sin(radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def arch_wall(w, h, ow, oh, y0, y1, mat, n=12, pointed=0, ch=0):
    """带一个拱门洞的墙：宽 w 高 h，门洞宽 ow、总高 oh（拱顶到地），pointed > 0 尖拱。底边在 z = 0、x 居中"""
    r = ow / 2
    top = [(x, z + (pointed * (1 - abs(x) / r) if r else 0)) for x, z in arc(0, oh - r - pointed, r, 0, 180, n)]
    L, R = top[:len(top) // 2 + 1], top[len(top) // 2:]
    prism([(r, 0), (w / 2, 0), (w / 2, h), (0, h)] + L[::-1], y0, y1, mat, ch)
    prism([(-r, 0)] + R[::-1] + [(0, h), (-w / 2, h), (-w / 2, 0)], y0, y1, mat, ch)


def arch_trim(ow, oh, t, y0, y1, mat, n=16, pointed=0, foot=0):
    """拱门、拱窗外面那圈线脚：洞宽 ow、洞高 oh，线脚宽 t"""
    r = ow / 2
    def path(rr, up):
        return [(rr, foot)] + [(x, z + pointed * (1 - abs(x) / rr)) for x, z in arc(0, oh - r - pointed, rr, 0, 180, n)] + [(-rr, foot)]
    a, b = path(r, 0), path(r + t, t)
    for i in range(len(a) - 1):
        prism([a[i], b[i], b[i + 1], a[i + 1]], y0, y1, mat)


def dome(r, h, mat, rib=None, ribs=12, seg=48, bulge=.14, z=0, finial=None, puff=0):
    """洋葱顶：底半径 r、高 h，肚子比底外鼓 bulge；rib = 棱的材质；puff = 瓣与瓣之间往里收多少；finial = 尖顶饰的材质"""
    ts = [0, .04, .1, .18, .27, .37, .47, .57, .66, .74, .81, .87, .92, .96, 1]
    def rad(t):
        body = (1 + bulge * sin(min(1, t / .62) * pi)) * (1 - max(0, (t - .3) / .7) ** 1.7)
        return max(.03, body)
    prof = [(r * rad(t), z + h * t) for t in ts]
    wob = (lambda a, rr, zz: rr * (1 - puff * (1 - abs(sin(a * ribs / 2))) )) if puff else None
    lathe(prof, mat, seg, 60, wob=wob)
    if rib:
        for _ in around(ribs):
            tube([(0, -(rr * (1 - puff) if puff else rr) - r * .004, zz) for rr, zz in prof[:-1]], lambda t: r * (.022 - .012 * t), rib, 6)
    if finial:
        with at(0, 0, z + h * .985):
            spire(r * .16, r * .85, finial)


def spire(r, h, mat, star=True):
    """尖顶饰：几个葫芦肚串上去，顶上一颗八角星"""
    lathe([(r * 1.1, 0), (r * 1.25, h * .05), (r * .5, h * .12), (r * .45, h * .16), (r, h * .24), (r * 1.05, h * .3), (r * .35, h * .4), (r * .3, h * .46), (r * .55, h * .53), (r * .2, h * .6), (r * .12, h * .78), (0, h * .8)], mat, 14, 60)
    if star:
        with at(0, 0, h * .9):
            star3(h * .14, mat)


def star3(r, mat, n=8, k=.42, t=.3):
    """立着的星：n 个角，厚 t × r"""
    pts = [((r if i % 2 == 0 else r * k) * sin(pi * i / n), (r if i % 2 == 0 else r * k) * cos(pi * i / n)) for i in range(2 * n)]
    vs = [(x, 0, z) for x, z in pts] + [(0, -r * t, 0), (0, r * t, 0)]
    m = 2 * n
    raw(vs, [((i + 1) % m, i, m) for i in range(m)] + [(i, (i + 1) % m, m + 1) for i in range(m)], mat, 10)


def text(s, size, mat, depth=.06, bevel=.012, y=0):
    """立体字，正面朝 -Y，底边居中在原点。汉字用系统里的微软雅黑粗体"""
    f = next((p for p in ('C:/Windows/Fonts/msyhbd.ttc', 'C:/Windows/Fonts/arialbd.ttf') if os.path.exists(p)), None)
    cu = bpy.data.curves.new('t', 'FONT')
    cu.body, cu.size, cu.extrude, cu.bevel_depth, cu.resolution_u, cu.align_x = s, size, depth / 2, bevel, 3, 'CENTER'
    if f:
        cu.font = bpy.data.fonts.load(f, check_existing=True)
    o = bpy.data.objects.new('t', cu)
    bpy.context.scene.collection.objects.link(o)
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    raw([(v.co.x, y - v.co.z, v.co.y) for v in me.vertices], [tuple(p.vertices) for p in me.polygons], mat, 30)


def bulbs(pts, r, mat, step=None):
    """沿一串点放小灯泡；给了 step 就先把折线按米等分"""
    if step:
        pts = resample(pts, step)
    for p in pts:
        with at(*p):
            sphere(r, mat, 8, 6)


def resample(pts, step):
    pts = [Vector(p) for p in pts]
    L = [0]
    for a, b in zip(pts, pts[1:]):
        L.append(L[-1] + (b - a).length)
    n = max(1, round(L[-1] / step))
    out, k = [], 0
    for i in range(n + 1):
        d = L[-1] * i / n
        while k < len(pts) - 2 and L[k + 1] < d:
            k += 1
        t = (d - L[k]) / max(1e-9, L[k + 1] - L[k])
        out.append(pts[k].lerp(pts[k + 1], min(1, t)))
    return out


def catmull(pts, per=8, closed=False):
    """过这些点的光滑曲线"""
    pts = [Vector(p) for p in pts]
    n, out = len(pts), []
    for i in range(n if closed else n - 1):
        g = (lambda k: pts[k % n]) if closed else (lambda k: pts[max(0, min(n - 1, k))])
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        for j in range(per):
            t = j / per
            out.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out if closed else out + [pts[-1]]


def blob(balls, mat, res=.08, smooth=80, sub=0):
    """几团球揉成一体（元球）：balls = [(x, y, z, 半径)] 或 [(x, y, z, 半径, (sx, sy, sz))]；res = 网格粗细（米）。做角色身子、云、奶油"""
    mb = bpy.data.metaballs.new('b')
    mb.resolution = mb.render_resolution = res
    mb.threshold = .6
    for b in balls:
        e = mb.elements.new(type='ELLIPSOID' if len(b) > 4 else 'BALL')
        e.co, e.radius = b[:3], b[3] * 1.45
        if len(b) > 4:
            e.size_x, e.size_y, e.size_z = b[4]
    o = bpy.data.objects.new('b', mb)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    raw([v.co[:] for v in me.vertices], [tuple(p.vertices) for p in me.polygons], mat, smooth)
    bpy.data.objects.remove(o)


def body(rings, mat, seg=28, sub=1, smooth=80, front=None):
    """光滑的身子：rings = [(z, 半宽 x, 半厚 y[, 往前挪 y0[, 往右挪 x0]]), …] 由下往上；头尾自动收圆。sub = 细分几次"""
    vs, fs = [], []
    n = len(rings)
    for r in rings:
        z, rx, ry = r[:3]
        y0, x0 = (r[3] if len(r) > 3 else 0), (r[4] if len(r) > 4 else 0)
        vs += [(x0 + rx * sin(tau * i / seg), y0 - ry * cos(tau * i / seg), z) for i in range(seg)]
    fs = [(a * seg + i, a * seg + (i + 1) % seg, (a + 1) * seg + (i + 1) % seg, (a + 1) * seg + i) for a in range(n - 1) for i in range(seg)]
    fs += [tuple(range(seg))[::-1], tuple(range((n - 1) * seg, n * seg))]
    raw(vs, fs, mat, smooth)


def joint(name, parent, x, y, z):
    """登记一根骨头（静止位置，建模坐标）"""
    JOINTS.append(dict(name=name, parent=parent, p=[x, z, -y]))


def light(x, y, z, color='#ffd08a', radius=7, power=1):
    p = P((x, y, z))
    LIGHTS.append(dict(p=[round(p.x, 3), round(p.z, 3), round(-p.y, 3)], color=color, radius=radius, power=power))


def socket(name, x=0, y=0, z=0):
    p = P((x, y, z))
    f = (_m[-1].to_3x3() @ Vector((0, -1, 0))).normalized()
    SOCKETS[name] = dict(p=[round(p.x, 4), round(p.z, 4), round(-p.y, 4)], yaw=round(math.atan2(f.x, -f.y), 4))


# ---------- 登记和导出 ----------
def asset(name, group='misc', moving=False, ao=1.0, edge=3.0, ground=True, **kw):
    def deco(fn):
        ASSETS[name] = dict(fn=fn, group=group, moving=moving, ao=ao, edge=edge, ground=ground, **kw)
        return fn
    return deco


def write(path, a):
    me = bpy.data.meshes.new('all')
    me.from_pydata(V, [], F)
    mats = sorted(set(FM))
    idx = {m: i for i, m in enumerate(mats)}
    for m in mats:
        me.materials.append(bpy.data.materials.new(m))
    me.polygons.foreach_set('material_index', [idx[m] for m in FM])
    bm = bmesh.new()
    bm.from_mesh(me)
    sm = bm.faces.layers.int.new('sm')
    bm.faces.ensure_lookup_table()
    for i, f in enumerate(bm.faces):
        f[sm] = FS[i]
        f.smooth = True
    for e in bm.edges:
        lf = e.link_faces
        e.smooth = len(lf) == 2 and lf[0].normal.angle(lf[1].normal, 0) < radians(min(lf[0][sm], lf[1][sm]))
    bmesh.ops.triangulate(bm, faces=bm.faces, quad_method='SHORT_EDGE')
    bm.to_mesh(me)
    bm.free()
    me.calc_loop_triangles()
    n = len(me.loops)
    pos, nor, wj, ww = [], [], [], []
    names = [j['name'] for j in JOINTS]
    cn = me.corner_normals
    for l in me.loops:
        c, q = me.vertices[l.vertex_index].co, cn[l.index].vector
        pos += (c.x, c.z, -c.y)
        nor += (q.x, q.z, -q.y)
        if names:
            w = sorted((VW[l.vertex_index] or {names[0]: 1}).items(), key=lambda k: -k[1])[:4]
            s = sum(k[1] for k in w) or 1
            w += [(names[0], 0)] * (4 - len(w))
            wj += [names.index(k[0]) for k in w]
            ww += [k[1] / s for k in w]
    tm = [p.material_index for p in me.polygons]
    head = json.dumps(dict(corners=n, materials=mats, joints=JOINTS, lights=LIGHTS, sockets=SOCKETS, skinned=bool(names), **{k: v for k, v in a.items() if k != 'fn'})).encode()
    with open(path, 'wb') as f:
        f.write(struct.pack('<I', len(head)) + head)
        f.write(struct.pack(f'<{3 * n}f', *pos) + struct.pack(f'<{3 * n}f', *nor) + struct.pack(f'<{len(tm)}I', *tm))
        if names:
            f.write(struct.pack(f'<{4 * n}I', *wj) + struct.pack(f'<{4 * n}f', *ww))
    return len(tm)


def main():
    arg = sys.argv[sys.argv.index('--') + 1:]
    if arg[0] == '--list':
        print('ASSETS ' + json.dumps({k: v['group'] for k, v in ASSETS.items()}))
        return
    out = arg[0]
    for name in arg[1:]:
        for l in (V, F, FM, FS, VW, LIGHTS, JOINTS):
            l.clear()
        SOCKETS.clear()
        random.seed(name)
        t = time.time()
        ASSETS[name]['fn']()
        n = write(os.path.join(out, name + '.qmesh'), ASSETS[name])
        xs = [[v[k] for v in V] for k in range(3)]
        print('DONE %s %d 三角  %.2f × %.2f × %.2f 米（宽 深 高） 底 %.2f  %.1fs' % (name, n, *(max(x) - min(x) for x in xs), min(xs[2]), time.time() - t))
