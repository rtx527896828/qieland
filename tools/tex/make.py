"""平铺贴图：四边无缝的底色（中性灰，平均线性亮度 0.5，颜色由材质表乘上去）、法线、遮蔽 / 粗糙度 / 金属度。
    python tools/tex/make.py [名字 …]     写 apps/web/public/tex/<名字>_{c,n,o}.webp
KEEP 里的留一部分原来的色差（草、土、石头、花），平均也调到 0.5 的中性灰。法线：红朝 u 增大、绿朝 v 增大（图片往下），和引擎一致。"""
import os, sys, numpy as np
from PIL import Image, ImageFilter
root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
src, dst = os.path.join(root, '.cache', 'tex'), os.path.join(root, 'apps', 'web', 'public', 'tex')
os.makedirs(dst, exist_ok=True)
N = 1024
rng = np.random.default_rng(7)
Y, X = np.mgrid[0:N, 0:N] / N
KEEP = {'grass': .55, 'soil': .5, 'sand': .5, 'gravel': .6, 'rock': .5, 'hedge': .3, 'blossom': .5}   # 原来的颜色留几成


def blur(a, r):                                    # 环绕的高斯模糊
    f = np.fft.rfft2(a)
    ky, kx = np.fft.fftfreq(N)[:, None], np.fft.rfftfreq(N)[None]
    return np.fft.irfft2(f * np.exp(-2 * (np.pi * r) ** 2 * (kx * kx + ky * ky)), s=(N, N))


def cloud(r, seed=0):                              # 无缝的云状噪声，0..1
    a = blur(np.random.default_rng(seed).normal(size=(N, N)), r)
    return np.clip((a - a.mean()) / a.std() * .22 + .5, 0, 1)


ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def photo(name):
    im = np.asarray(Image.open(os.path.join(src, name + '.png')).convert('RGB').resize((N, N), Image.LANCZOS)).astype(np.float32) / 255
    low = np.stack([blur(im[..., c], N / 7) for c in range(3)], -1)
    im = im - low + low.mean((0, 1))
    t = np.abs(np.linspace(-1, 1, N, endpoint=False))
    w = np.clip((1 - np.maximum(t[:, None], t[None, :])) * 4, 0, 1)
    w = (w * w * (3 - 2 * w))[..., None]
    m = im.mean((0, 1))
    im = np.clip((im * w + np.roll(im, (N // 2, N // 2), (0, 1)) * (1 - w) - m) / np.sqrt(w ** 2 + (1 - w) ** 2) + m, 0, 1)
    lum = im @ np.array([.3, .59, .11])
    return im, (lum - blur(lum, 20)) * 1.0


def bricks(rows, cols, gap, seed, jitter=.12):
    """错缝的石块：返回 (离缝的远近 0..1, 每块的随机数)"""
    r = np.random.default_rng(seed)
    row = np.floor(Y * rows).astype(int)
    off = (row % 2) * .5 + r.uniform(-jitter, jitter, rows)[row]
    cx = X * cols + off
    ci = np.floor(cx).astype(int) % cols
    fx, fy = cx % 1, (Y * rows) % 1
    d = np.minimum(np.minimum(fx, 1 - fx) / cols, np.minimum(fy, 1 - fy) / rows)
    return ss(gap * .4, gap * 1.6, d), r.random((rows, cols))[row, ci]


def ashlar():
    e, k = bricks(6, 3, .004, 3)
    h = e * .5 + (cloud(2.5, 1) - .5) * .13 + (cloud(12, 2) - .5) * .2
    c = (.80 + (k - .5) * .16 + (cloud(20, 4) - .5) * .12) * (.72 + .28 * e)
    return c, h, .88 - .08 * k, 5


def cobble():                                      # 一块块圆角的铺石（泰森多边形）
    r, g = np.random.default_rng(11), 13
    gy, gx = np.mgrid[0:g, 0:g]
    px, py, kk = (gx + .5 * (gy % 2) + r.uniform(-.2, .2, (g, g)) + .25) / g, (gy + .5 + r.uniform(-.2, .2, (g, g))) / g, r.random((g, g))
    d1, d2, k = np.full((N, N), 9.), np.full((N, N), 9.), np.zeros((N, N))
    for i in range(g):
        for j in range(g):
            dx, dy = np.abs(X - px[i, j] % 1), np.abs(Y - py[i, j] % 1)
            d = np.hypot(np.minimum(dx, 1 - dx), np.minimum(dy, 1 - dy))
            near = d < d1
            d2 = np.where(near, d1, np.minimum(d2, d))
            k, d1 = np.where(near, kk[i, j], k), np.where(near, d, d1)
    e = ss(.002, .016, d2 - d1)
    h = e * .8 + (cloud(3, 5) - .5) * .12
    return (.78 + (k - .5) * .26 + (cloud(6, 6) - .5) * .1) * (.55 + .45 * e), h, .86 - .1 * e, 5


def scales():                                      # 鱼鳞瓦：一排压一排的圆头瓦
    rows, cols = 8, 8
    top, k, sh = np.full((N, N), -9.), np.zeros((N, N)), np.ones((N, N))
    rr = np.random.default_rng(5).random((rows, cols))
    for b in (1, 0):                               # 每个点最多被两排盖住：上一排的瓦头垂下来压住这一排
        row = np.floor(Y * rows).astype(int) - b
        fx = X * cols + (row % 2) * .5
        ci, u, v = np.floor(fx).astype(int) % cols, fx % 1 - .5, Y * rows - row      # v：0 = 瓦根，1.0–1.5 = 圆头
        inside = v < .95 + np.sqrt(np.clip(.25 - u * u, 0, None)) * 1.05
        edge = np.clip((.95 + np.sqrt(np.clip(.25 - u * u, 0, None)) * 1.05 - v), 0, 1)
        z = v * .5 - np.abs(u) ** 2 * .35 - .05 * (edge < .05)
        z = np.where(inside & (b == 1) | (b == 0), z + b * .02, -9)
        if b == 1:
            top, k, sh = np.where(inside, z, top), np.where(inside, rr[row % rows, ci], k), np.where(inside, ss(0, .12, edge), sh)
            done = inside.copy()
        else:
            shade = ss(0, .5, v - np.where(True, .45 - np.sqrt(np.clip(.25 - (np.abs(u) - .5) ** 2, 0, None)) * .9, 0))
            top, k, sh = np.where(done, top, z), np.where(done, k, rr[row % rows, ci]), np.where(done, sh, .55 + .45 * shade)
    return (.76 + (k - .5) * .26 + (cloud(8, 9) - .5) * .1) * (.62 + .38 * sh), top * .9 + (cloud(2.5, 3) - .5) * .05, .8 + 0 * X, 7


def planks():                                      # 竖着的木板（木纹沿 v）
    n = 8
    i = np.floor(X * n).astype(int)
    f = (X * n) % 1
    r = np.random.default_rng(2)
    k, off = r.random(n)[i], r.random(n)[i]
    e = ss(.012, .05, np.minimum(f, 1 - f))
    a = np.random.default_rng(8).normal(size=(N, N))
    fq = np.fft.rfft2(a)
    ky, kx = np.fft.fftfreq(N)[:, None], np.fft.rfftfreq(N)[None]
    g = np.fft.irfft2(fq * np.exp(-2 * np.pi ** 2 * ((kx * 1.4) ** 2 + (ky * 60) ** 2)), s=(N, N))
    g = g / g.std()
    end = ss(.0015, .006, np.abs((Y + off) % .5 - .25) * 1.0 * 0 + np.minimum((Y + off) % .5, .5 - (Y + off) % .5))
    return (.78 + (k - .5) * .2 + g * .035) * (.5 + .5 * e * end), e * end * .5 + g * .022, .8 + g * .03, 5


def grain():                                       # 一整根木料：细木纹沿 u，没有板缝（转换时 u 对着零件的长边）
    a = np.fft.rfft2(np.random.default_rng(18).normal(size=(N, N)))
    ky, kx = np.fft.fftfreq(N)[:, None], np.fft.rfftfreq(N)[None]
    def g(u, v):
        q = np.fft.irfft2(a * np.exp(-2 * np.pi ** 2 * ((kx * u) ** 2 + (ky * v) ** 2)), s=(N, N))
        return q / q.std()
    f, w = g(70, 1.6), g(130, 9)
    return .78 + f * .035 + w * .05, f * .03 + w * .03, .78 + f * .03, 4


def paint():                                       # 喷漆的面：几乎是平的，只有一点点橘皮和手摸出来的深浅
    return .94 + (cloud(30, 1) - .5) * .06, (cloud(9, 2) - .5) * .06, .9 + (cloud(14, 3) - .5) * .25, 1.2


def canvas():
    n = 96
    wx, wy = np.sin(np.pi * X * n) ** 2, np.sin(np.pi * Y * n) ** 2
    over = (np.floor(X * n) + np.floor(Y * n)) % 2
    h = np.where(over > 0, wx * .6 + wy * .4, wy * .6 + wx * .4)
    return .8 + (h - .5) * .16 + (cloud(20, 5) - .5) * .06, h * .2 + (cloud(40, 6) - .5) * .3, .95 + 0 * X, 3


def corduroy():                                    # 灯芯绒：竖条
    n = 14
    w = np.abs(np.sin(np.pi * X * n)) ** .7
    f = cloud(1.2, 4) - .5
    return (.58 + .36 * w) + f * .22, w * .7 + f * .1, .97 + 0 * X, 5


def crystal():
    im, h = photo('crystal')
    return im @ np.array([.3, .59, .11]) * 1.05, h, .5 + 0 * X, 1.2


LOOK = {'plaster': (.92, 2.2), 'plush': (1., 3.4), 'grass': (.95, 3), 'rock': (.9, 4), 'soil': (.95, 4), 'sand': (.95, 2.5), 'hedge': (.8, 4), 'blossom': (.9, 4), 'gravel': (.92, 3)}
FLAT = {'plush': .55, 'plaster': .6}               # 底色的反差留几成
PROC = dict(ashlar=ashlar, cobble=cobble, scales=scales, planks=planks, grain=grain, paint=paint, canvas=canvas, corduroy=corduroy, crystal=crystal)
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - .055)
for name in sys.argv[1:] or [*LOOK, *PROC]:
    if name in PROC:
        c, h, r, bump = PROC[name]()
        c = np.repeat(np.clip(c, 0, 1)[..., None], 3, -1)
    else:
        c, h = photo(name)
        r, bump = np.full((N, N), LOOK[name][0]), LOOK[name][1]
        if name in FLAT:
            c = c.mean((0, 1)) + (c - c.mean((0, 1))) * FLAT[name]
    L = lin(c)
    g = np.repeat((L @ np.array([.2126, .7152, .0722]))[..., None], 3, -1)
    g = g / g.mean()
    if name in KEEP:                               # 太黑的缝往上提一点：平均提到 0.5 以后反差会过头
        g = g ** .7
        g = g / g.mean() * (1 + (L / L.mean((0, 1)) / (g + 1e-3) - 1).clip(-.6, .6) * KEEP[name] * .5)
    L = g / g.mean((0, 1)) * .5
    k = bump * 4
    n = np.stack([-(np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k, -(np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k, np.ones_like(h)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    ao = np.clip(1 + (h - blur(h, 10)) * 1.2, .5, 1)
    o = np.stack([ao, np.clip(r, .05, 1), np.ones_like(ao)], -1)
    for kind, a, q in (('c', srgb(np.clip(L, 0, 1)), 88), ('n', n * .5 + .5, 90), ('o', o, 80)):
        Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(dst, f'{name}_{kind}.webp'), quality=q, method=4)
    print(name, 'mean', np.round(np.clip(L, 0, 1).mean((0, 1)), 3))
