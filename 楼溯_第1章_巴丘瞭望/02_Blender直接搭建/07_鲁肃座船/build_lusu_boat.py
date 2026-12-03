# -*- coding: utf-8 -*-
"""
《楼·溯》第1章 · CH01-SHP-05 鲁肃座船（P0，手动建模）—— 建模并整合进总场景

形制依据：广州东汉陶船模型（三舱：前舱、中舱、尾部舵楼；两舷走道；船尾轴向舵；船头碇）、
长沙汉墓木船模型；橹见《释名·释船》；牙旗颜色为艺术设定。
无帆（第一幕/动画07均为摇橹），不出现明清式卷檐、雕花、彩画。

坐标（单体）：米；船长沿 +X（船头），左舷 +Y，水线 z=0。
用法（Blender 5.x Python 控制台）：
  exec(compile(open(r'<本文件>', encoding='utf-8').read(), 'lusu_boat', 'exec'), {'__name__': '__main__'})
"""
import math, os, shutil, time

REPO = "C:/Users/pjwly/3D Objects/qiaolou_本地克隆/楼溯_第1章_巴丘瞭望/"
MASTER = REPO + "01_总场景/楼溯_第1章_巴丘瞭望_总场景.blend"
OUT = REPO + "02_Blender直接搭建/07_鲁肃座船/"
AID = "CH01-SHP-05"
NAME = AID + "_鲁肃座船"
RENDER = False          # 渲染统一由 render_views.py 在后台进程里做

L_, B_ = 16.0, 4.0          # 船长、最大船宽
NS = 33                     # 船体站位数


# ------------------------------------------------------------------ 船形
def _t(x):
    return x/(L_/2)


def hw(x):                  # 舷顶半宽
    t = _t(x)
    if t >= 0:
        return 0.28 + (B_/2-0.28)*(1 - t**2.3)
    return 0.85 + (B_/2-0.85)*(1 - (-t)**3.0)


def zd(x):                  # 甲板面
    t = _t(x)
    return 0.45 + (0.24 if t > 0 else 0.30)*t*t


def zs(x):                  # 舷顶（舷墙高约 0.38）
    t = _t(x)
    return zd(x) + 0.38 + (0.18*t*t if t < 0 else 0.06*t*t)


def zb(x):                  # 船底
    t = _t(x)
    return -0.55 + (0.45 if t > 0 else 0.32)*abs(t)**3


def side(x, u):             # u: 0=舷顶 → 1=舭
    b = hw(x)
    return b*(1-0.25*u**3), zs(x) - (zs(x)-zb(x))*(u**1.15)


# ------------------------------------------------------------------ 几何
def vadd(a, b): return (a[0]+b[0], a[1]+b[1], a[2]+b[2])
def vsub(a, b): return (a[0]-b[0], a[1]-b[1], a[2]-b[2])
def vmul(a, k): return (a[0]*k, a[1]*k, a[2]*k)
def vlen(a): return math.sqrt(a[0]**2+a[1]**2+a[2]**2)
def vnorm(a):
    l = vlen(a) or 1.0
    return (a[0]/l, a[1]/l, a[2]/l)
def vcross(a, b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


BOXF = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]


def obox(c, ax, ay, az, hx, hy, hz):
    V = []
    for d in (-1, 1):
        for b in (-1, 1):
            for a in (-1, 1):
                V.append(vadd(c, vadd(vmul(ax, a*hx), vadd(vmul(ay, b*hy), vmul(az, d*hz)))))
    return V, list(BOXF)


def box(c, s):
    return obox(c, (1, 0, 0), (0, 1, 0), (0, 0, 1), s[0]/2, s[1]/2, s[2]/2)


def bar(p0, p1, w, h, up=(0, 0, 1)):
    """两点之间的方木（宽 w、高 h）。"""
    d = vsub(p1, p0); ax = vnorm(d)
    ay = vcross(up, ax)
    if vlen(ay) < 1e-6:
        ay = (0, 1, 0)
    ay = vnorm(ay); az = vnorm(vcross(ax, ay))
    return obox(vmul(vadd(p0, p1), 0.5), ax, ay, az, vlen(d)/2, w/2, h/2)


def tube(p0, p1, r, seg=8, r1=None):
    r1 = r if r1 is None else r1
    d = vsub(p1, p0); ax = vnorm(d)
    ref = (0, 0, 1) if abs(ax[2]) < 0.9 else (1, 0, 0)
    u = vnorm(vcross(ax, ref)); v = vcross(ax, u)
    V = []
    for p, rr in ((p0, r), (p1, r1)):
        for i in range(seg):
            a = 2*math.pi*i/seg
            V.append(vadd(p, vadd(vmul(u, rr*math.cos(a)), vmul(v, rr*math.sin(a)))))
    F = [(i, (i+1) % seg, seg+(i+1) % seg, seg+i) for i in range(seg)]
    F += [tuple(range(seg))[::-1], tuple(range(seg, 2*seg))]
    return V, F


def cylz(c, r, h, seg=10, r2=None):
    return tube(c, (c[0], c[1], c[2]+h), r, seg, r2)


def torus(c, R, r, seg=18, rs=6):
    V, F = [], []
    for i in range(seg):
        a = 2*math.pi*i/seg
        for j in range(rs):
            b = 2*math.pi*j/rs
            rr = R + r*math.cos(b)
            V.append((c[0]+rr*math.cos(a), c[1]+rr*math.sin(a), c[2]+r*math.sin(b)))
    for i in range(seg):
        for j in range(rs):
            a, b = i*rs+j, i*rs+(j+1) % rs
            c2, d = ((i+1) % seg)*rs+(j+1) % rs, ((i+1) % seg)*rs+j
            F.append((a, b, c2, d))
    return V, F


def prism_xz(pts, y0, y1):
    """XZ 平面多边形沿 Y 挤出。"""
    n = len(pts)
    V = [(x, y0, z) for x, z in pts] + [(x, y1, z) for x, z in pts]
    F = [tuple(range(n))[::-1], tuple(range(n, 2*n))]
    F += [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]
    return V, F


class G:
    def __init__(self):
        self.g = {}

    def add(self, mat, VF):
        V, F = VF
        gv, gf = self.g.setdefault(mat, ([], []))
        o = len(gv); gv.extend(V); gf.extend(tuple(i+o for i in f) for f in F)
        return self

    def nf(self):
        return sum(len(f) for _, f in self.g.values())


# ------------------------------------------------------------------ 各部件
XS = [-L_/2 + L_*i/(NS-1) for i in range(NS)]
US = [0.0, 0.12, 0.26, 0.40, 0.55, 0.70, 0.85, 1.0]


def build_hull():
    g = G()
    rings = []
    for x in XS:
        b = hw(x); z_b = zb(x)
        port = [side(x, u) for u in US] + [(0.4*b, z_b)]
        ring = [(x, y, z) for y, z in port] + [(x, 0.0, z_b)] + [(x, -y, z) for y, z in port[::-1]]
        rings.append(ring)
    n = len(rings[0])                         # 19
    V = [p for r in rings for p in r]
    for k in range(NS-1):
        for j in range(n-1):
            a, b, c, d = k*n+j, (k+1)*n+j, (k+1)*n+j+1, k*n+j+1
            zc = (V[a][2]+V[c][2])/2
            if zc < 0.02:
                mat = "水线"
            elif j < 7 or j > n-9:
                mat = "船壳" if (j if j < 9 else n-2-j) % 2 == 0 else "船壳2"
            else:
                mat = "水线"
            g.add(mat, ([V[a], V[b], V[c], V[d]], [(0, 1, 2, 3)]))
    for r in (rings[0], rings[-1][::-1]):         # 首尾封板
        g.add("船壳", (r, [tuple(range(n))]))
    # 舷墙内侧 + 舷顶压条
    for s in (1, -1):
        for k in range(NS-1):
            x0, x1 = XS[k], XS[k+1]
            i0, i1 = s*(hw(x0)-0.07), s*(hw(x1)-0.07)
            o0, o1 = s*hw(x0), s*hw(x1)
            g.add("船板浅", ([(x0, i0, zd(x0)-0.05), (x1, i1, zd(x1)-0.05), (x1, i1, zs(x1)), (x0, i0, zs(x0))], [(0, 1, 2, 3)]))
            g.add("黑漆", ([(x0, o0+0.02*s, zs(x0)+0.05), (x1, o1+0.02*s, zs(x1)+0.05), (x1, i1-0.02*s, zs(x1)+0.05), (x0, i0-0.02*s, zs(x0)+0.05)], [(0, 1, 2, 3)]))
            g.add("黑漆", ([(x0, o0+0.02*s, zs(x0)-0.02), (x1, o1+0.02*s, zs(x1)-0.02), (x1, o1+0.02*s, zs(x1)+0.05), (x0, o0+0.02*s, zs(x0)+0.05)], [(0, 1, 2, 3)]))
            g.add("黑漆", ([(x0, i0-0.02*s, zs(x0)+0.05), (x1, i1-0.02*s, zs(x1)+0.05), (x1, i1-0.02*s, zs(x1)-0.02), (x0, i0-0.02*s, zs(x0)-0.02)], [(0, 1, 2, 3)]))
    for x in (XS[0], XS[-1]):                      # 首尾舷墙内侧
        xi = x + (0.07 if x < 0 else -0.07)
        g.add("船板浅", ([(xi, -hw(x)+0.07, zd(x)-0.05), (xi, hw(x)-0.07, zd(x)-0.05), (xi, hw(x)-0.07, zs(x)), (xi, -hw(x)+0.07, zs(x))], [(0, 1, 2, 3)]))
    # 两道护舷木（腰板）
    for s in (1, -1):
        for u0, hh in ((0.06, 0.13), (0.42, 0.11)):
            ring = []
            for x in XS[1:-1]:
                y, z = side(x, u0)
                yi, yo = s*(y-0.01), s*(y+0.07)
                ring.append([(x, yi, z-hh/2), (x, yo, z-hh/2), (x, yo, z+hh/2), (x, yi, z+hh/2)])
            V2 = [p for r in ring for p in r]
            F2 = [(k*4+j, (k+1)*4+j, (k+1)*4+(j+1) % 4, k*4+(j+1) % 4) for k in range(len(ring)-1) for j in range(4)]
            g.add("黑漆", (V2, F2))
    # 梁担：横梁出头（广州陶船舷侧可见）
    for x in (-6.2, -4.4, -2.4, -0.4, 1.6, 3.6, 5.6):
        for s in (1, -1):
            b = hw(x)
            g.add("船板深", bar((x, s*(b-0.08), zs(x)-0.12), (x, s*(b+0.16), zs(x)-0.12), 0.13, 0.13))
    return g


def build_deck():
    g = G()
    # 甲板衬底（板缝下的暗面）
    for k in range(NS-1):
        x0, x1 = XS[k], XS[k+1]
        g.add("船板深", ([(x0, -hw(x0)+0.07, zd(x0)-0.05), (x1, -hw(x1)+0.07, zd(x1)-0.05),
                          (x1, hw(x1)-0.07, zd(x1)-0.05), (x0, hw(x0)-0.07, zd(x0)-0.05)], [(0, 1, 2, 3)]))
    # 纵向甲板条
    w, gap = 0.20, 0.018
    y = -B_/2 + 0.12
    while y < B_/2:
        y0, y1 = y, y + w
        segs, cur = [], []
        for x in XS + [None]:
            ok = x is not None and hw(x)-0.08 > max(abs(y0), abs(y1))
            if ok:
                cur.append(x)
            elif cur:
                segs.append(cur); cur = []
        for cur in segs:
            if len(cur) < 2:
                continue
            V, F = [], []
            for x in cur:
                z = zd(x)
                V += [(x, y0, z-0.05), (x, y0, z), (x, y1, z), (x, y1, z-0.05)]
            for k in range(len(cur)-1):
                a, b = 4*k, 4*(k+1)
                F += [(a+1, b+1, b+2, a+2), (a, b, b+1, a+1), (a+2, b+2, b+3, a+3)]
            F += [(0, 1, 2, 3), (b+3, b+2, b+1, b)]
            g.add("甲板", (V, F))
        y += w + gap
    # 船头小舱口盖
    g.add("船板浅", box((5.55, 0, zd(5.55)+0.03), (0.75, 0.95, 0.06)))
    for yy in (-0.3, 0.3):
        g.add("黑漆", box((5.55, yy, zd(5.55)+0.065), (0.7, 0.05, 0.02)))
    return g


def wall_x(g, mat, x0, x1, y, z0, z1, t=0.05):          # 沿 X 的墙板
    if x1 - x0 > 0.01 and z1 - z0 > 0.01:
        g.add(mat, box(((x0+x1)/2, y, (z0+z1)/2), (x1-x0, t, z1-z0)))


def wall_y(g, mat, x, y0, y1, z0, z1, t=0.05):          # 沿 Y 的墙板
    if y1 - y0 > 0.01 and z1 - z0 > 0.01:
        g.add(mat, box((x, (y0+y1)/2, (z0+z1)/2), (t, y1-y0, z1-z0)))


def gable_roof(g, x0, x1, w, ze, rise, ov=0.35, oe=0.30, slat=0.3):
    zr = ze + rise
    slope = rise/w
    zeo = ze - ov*slope
    for s in (1, -1):
        A = (x0-oe, s*(w+ov), zeo); B = (x1+oe, s*(w+ov), zeo); C = (x1+oe, 0, zr); D = (x0-oe, 0, zr)
        th = 0.07
        V = [A, B, C, D] + [(p[0], p[1], p[2]-th) for p in (A, B, C, D)]
        F = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (3, 2, 6, 7), (0, 3, 7, 4)]
        g.add("篷席", (V, F))
        n = int((x1-x0+2*oe)/slat)
        for k in range(n+1):                      # 压席竹条
            xx = x0-oe + (x1-x0+2*oe)*k/max(n, 1)
            g.add("竹", bar((xx, s*(w+ov), zeo+0.03), (xx, 0, zr+0.03), 0.04, 0.035))
        g.add("黑漆", bar((x0-oe, s*(w+ov+0.02), zeo-0.02), (x1+oe, s*(w+ov+0.02), zeo-0.02), 0.07, 0.10))   # 檐口封檐板
    g.add("黑漆", bar((x0-oe-0.05, 0, zr+0.06), (x1+oe+0.05, 0, zr+0.06), 0.16, 0.13))                    # 脊
    for xe in (x0, x1):                            # 山面板
        V = [(xe, -w, ze), (xe, w, ze), (xe, 0, zr)]
        V = V + [(xe + (0.04 if xe == x1 else -0.04), p[1], p[2]) for p in V]
        g.add("船板浅", (V, [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]))


def arch_roof(g, x0, x1, w, ze, rise, oe=0.25, ribs=0.42):
    n = 14
    pro = [((w+0.18)*math.cos(math.pi*i/n), ze - 0.05 + rise*math.sin(math.pi*i/n)) for i in range(n+1)]
    xa, xb = x0-oe, x1+oe
    V, F = [], []
    for (y, z) in pro:
        V += [(xa, y, z), (xb, y, z), (xa, y*0.97, z-0.05), (xb, y*0.97, z-0.05)]
    for i in range(n):
        a, b = 4*i, 4*(i+1)
        F += [(a, a+1, b+1, b), (a+2, b+2, b+3, a+3), (a, b, b+2, a+2), (a+1, a+3, b+3, b+1)]
    F += [(0, 2, 3, 1), (4*n, 4*n+1, 4*n+3, 4*n+2)]
    g.add("篷席", (V, F))
    k = 0
    xx = xa + 0.08
    while xx < xb:
        for i in range(n):
            (ya, za), (yb, zb_) = pro[i], pro[i+1]
            g.add("竹", tube((xx, ya*1.01, za+0.02), (xx, yb*1.01, zb_+0.02), 0.025, 5))
        xx += ribs; k += 1


def build_cabins():
    out = {}
    # ---------- 前舱：竹篷拱顶，两侧竹帘
    g = G(); x0, x1, w, h = 2.6, 4.6, 1.0, 1.92
    z0 = zd((x0+x1)/2)
    for xx in (x0, (x0+x1)/2, x1):
        for s in (1, -1):
            g.add("船板深", box((xx, s*w, z0+h/2-0.05), (0.12, 0.12, h+0.1)))
    for s in (1, -1):
        g.add("船板深", bar((x0, s*w, z0+0.04), (x1, s*w, z0+0.04), 0.14, 0.1))
        g.add("船板深", bar((x0, s*w, z0+h), (x1, s*w, z0+h), 0.13, 0.1))
        wall_x(g, "船板浅", x0, x1, s*w, z0, z0+0.72)
        g.add("黑漆", bar((x0, s*(w+0.02), z0+0.74), (x1, s*(w+0.02), z0+0.74), 0.06, 0.06))
        if s > 0:                                   # 左舷竹帘放下，右舷卷起
            wall_x(g, "竹帘", x0+0.06, x1-0.06, s*(w+0.04), z0+0.80, z0+h-0.04, 0.025)
            for k in range(1, 6):
                xx = x0 + (x1-x0)*k/6
                g.add("绳", box((xx, s*(w+0.06), z0+(0.8+h)/2), (0.015, 0.012, h-0.85)))
        else:
            g.add("竹帘", tube((x0+0.06, s*(w+0.05), z0+h-0.12), (x1-0.06, s*(w+0.05), z0+h-0.12), 0.07, 10))
            for xx in (x0+0.4, x1-0.4):
                g.add("绳", box((xx, s*(w+0.12), z0+h-0.12), (0.02, 0.02, 0.2)))
    g.add("船板深", bar((x1, -w, z0+h), (x1, w, z0+h), 0.13, 0.1))
    g.add("船板深", bar((x0, -w, z0+h), (x0, w, z0+h), 0.13, 0.1))
    g.add("竹帘", tube((x1+0.06, -0.55, z0+h-0.12), (x1+0.06, 0.55, z0+h-0.12), 0.07, 10))   # 门帘卷起
    arch_roof(g, x0, x1, w, z0+h, 0.48)
    out["前舱"] = g

    # ---------- 中舱（将军舱）：两坡篷顶，下部板壁，上部直棂窗与帷幕
    g = G(); x0, x1, w, h = -1.8, 2.4, 1.4, 2.0
    z0 = zd((x0+x1)/2)
    px = [x0 + (x1-x0)*k/4 for k in range(5)]
    for xx in px:
        for s in (1, -1):
            g.add("船板深", box((xx, s*w, z0+h/2-0.05), (0.14, 0.14, h+0.1)))
    for s in (1, -1):
        g.add("船板深", bar((x0, s*w, z0+0.05), (x1, s*w, z0+0.05), 0.15, 0.12))
        g.add("船板深", bar((x0, s*w, z0+h), (x1, s*w, z0+h), 0.15, 0.13))
        wall_x(g, "船板浅", x0, x1, s*w, z0, z0+0.88)
        g.add("黑漆", bar((x0, s*w, z0+0.90), (x1, s*w, z0+0.90), 0.09, 0.07))
        g.add("黑漆", bar((x0, s*w, z0+1.28), (x1, s*w, z0+1.28), 0.09, 0.06))
        xx = x0 + 0.08
        while xx < x1 - 0.05:                        # 直棂
            if min(abs(xx - p) for p in px) > 0.09:
                g.add("船板深", box((xx, s*w, z0+1.09), (0.035, 0.045, 0.36)))
            xx += 0.13
        for k in range(4):                           # 帷幕：每隔一间垂下
            xa, xb = px[k]+0.08, px[k+1]-0.08
            if (k + (s > 0)) % 2 == 0:
                wall_x(g, "帷幕", xa, xb, s*(w+0.045), z0+1.33, z0+h-0.06, 0.02)
            else:
                g.add("帷幕", tube((xa, s*(w+0.06), z0+h-0.14), (xb, s*(w+0.06), z0+h-0.14), 0.08, 10))
            g.add("黑漆", bar((xa, s*(w+0.05), z0+h-0.05), (xb, s*(w+0.05), z0+h-0.05), 0.03, 0.03))
    # 前端门（向船头）：门两侧板壁 + 帷幕束起
    d = 0.6
    for s in (1, -1):
        wall_y(g, "船板浅", x1, min(s*d, s*w), max(s*d, s*w), z0, z0+h-0.02)
        g.add("船板深", box((x1, s*d, z0+h/2), (0.14, 0.12, h)))
        g.add("帷幕", box((x1+0.07, s*(d+0.12), z0+h*0.55), (0.06, 0.22, h*0.85)))
        g.add("绳", box((x1+0.11, s*(d+0.12), z0+h*0.45), (0.03, 0.26, 0.04)))
    wall_y(g, "船板浅", x1, -d, d, z0+h-0.32, z0+h)
    # 后端门
    d = 0.45
    for s in (1, -1):
        wall_y(g, "船板浅", x0, min(s*d, s*w), max(s*d, s*w), z0, z0+h-0.02)
        g.add("船板深", box((x0, s*d, z0+h/2), (0.14, 0.12, h)))
    wall_y(g, "船板浅", x0, -d, d, z0+h-0.35, z0+h)
    for xe in (x0, x1):
        g.add("船板深", bar((xe, -w, z0+h), (xe, w, z0+h), 0.15, 0.13))
    gable_roof(g, x0, x1, w, z0+h, 0.62)
    out["中舱_将军舱"] = g

    # ---------- 舵楼：较高，板壁开方窗
    g = G(); x0, x1, w, h = -5.2, -2.2, 1.25, 2.3
    z0 = zd((x0+x1)/2)
    for xx in (x0, -3.7, x1):
        for s in (1, -1):
            g.add("船板深", box((xx, s*w, z0+h/2-0.05), (0.14, 0.14, h+0.1)))
    wz0, wz1 = z0+1.05, z0+1.55
    wins = [(-4.45, 0.55), (-2.95, 0.55)]
    for s in (1, -1):
        g.add("船板深", bar((x0, s*w, z0+0.05), (x1, s*w, z0+0.05), 0.15, 0.12))
        g.add("船板深", bar((x0, s*w, z0+h), (x1, s*w, z0+h), 0.15, 0.13))
        wall_x(g, "船板浅", x0, x1, s*w, z0, wz0)
        wall_x(g, "船板浅", x0, x1, s*w, wz1, z0+h)
        edges = [x0] + [v for c, ww in wins for v in (c-ww/2, c+ww/2)] + [x1]
        for k in range(0, len(edges), 2):
            wall_x(g, "船板浅", edges[k], edges[k+1], s*w, wz0, wz1)
        for c, ww in wins:
            for j in range(1, 5):
                g.add("船板深", box((c-ww/2+ww*j/5, s*w, (wz0+wz1)/2), (0.035, 0.05, wz1-wz0)))
            g.add("黑漆", box((c, s*(w+0.03), wz0-0.03), (ww+0.12, 0.04, 0.06)))
            g.add("黑漆", box((c, s*(w+0.03), wz1+0.03), (ww+0.12, 0.04, 0.06)))
        for xx in (x0+0.02, x1-0.02):
            g.add("黑漆", box((xx, s*(w+0.02), z0+h/2), (0.05, 0.05, h)))
    for xe, d in ((x0, 0.42), (x1, 0.42)):
        for s in (1, -1):
            wall_y(g, "船板浅", xe, min(s*d, s*w), max(s*d, s*w), z0, z0+h)
            g.add("船板深", box((xe, s*d, z0+h/2), (0.14, 0.12, h)))
        wall_y(g, "船板浅", xe, -d, d, z0+h-0.38, z0+h)
        g.add("船板深", bar((xe, -w, z0+h), (xe, w, z0+h), 0.15, 0.13))
        g.add("船板深", box((xe, 0, z0+0.06), (0.16, 2*d, 0.12)))          # 门槛
    gable_roof(g, x0, x1, w, z0+h, 0.66)
    out["舵楼"] = g
    return out


def build_interior():
    g = G()
    x0, x1, w = -1.8, 2.4, 1.4
    z0 = zd(0.3)
    g.add("黑漆", box((0.3, 0, z0+0.008), (x1-x0-0.3, 2*w-0.25, 0.016)))   # 席边
    g.add("席", box((0.3, 0, z0+0.018), (x1-x0-0.45, 2*w-0.4, 0.016)))
    ax, az = -0.55, z0+0.30                                               # 漆案（朱面黑边）
    g.add("黑漆", box((ax, 0, az), (0.62, 1.15, 0.05)))
    g.add("朱漆", box((ax, 0, az+0.027), (0.54, 1.07, 0.008)))
    for sx in (-1, 1):
        for sy in (-1, 1):
            g.add("黑漆", box((ax+sx*0.24, sy*0.48, z0+0.15), (0.05, 0.05, 0.28)))
    for k in range(3):                                                    # 简牍卷
        g.add("竹", tube((ax-0.05+0.13*k-0.06, -0.2, az+0.07), (ax-0.05+0.13*k+0.06, -0.2, az+0.07), 0.04, 8))
    g.add("竹", box((ax+0.05, 0.25, az+0.04), (0.28, 0.2, 0.03)))         # 展开的简
    for k in range(9):
        g.add("黑漆", box((ax+0.05, 0.16+0.022*k, az+0.057), (0.24, 0.004, 0.002)))
    # 凭几（弧形三足）
    pts = [(-1.18 + 0.12*math.sin(math.pi*i/8), -0.45 + 0.9*i/8) for i in range(9)]
    for i in range(8):
        g.add("黑漆", bar((pts[i][0], pts[i][1], z0+0.33), (pts[i+1][0], pts[i+1][1], z0+0.33), 0.06, 0.04))
    for i in (0, 4, 8):
        g.add("黑漆", tube((pts[i][0], pts[i][1], z0+0.31), (pts[i][0]-0.04, pts[i][1], z0+0.02), 0.018, 6))
    # 豆形陶灯
    for (lx, ly) in ((-1.45, 1.1), (2.05, -1.1)):
        g.add("陶", cylz((lx, ly, z0+0.02), 0.11, 0.04, 10))
        g.add("陶", cylz((lx, ly, z0+0.06), 0.03, 0.38, 8))
        g.add("陶", cylz((lx, ly, z0+0.44), 0.05, 0.06, 10, 0.12))
    # 兵器架：环首刀与戟
    g.add("黑漆", box((1.9, 1.22, z0+0.5), (0.6, 0.06, 0.05)))
    g.add("黑漆", box((1.9, 1.22, z0+0.9), (0.6, 0.06, 0.05)))
    g.add("铁", bar((1.62, 1.18, z0+0.62), (2.2, 1.18, z0+0.62), 0.03, 0.006))
    g.add("铁", torus((1.57, 1.18, z0+0.62), 0.04, 0.008, 10, 4))
    g.add("船板深", tube((2.15, 1.15, z0+0.05), (2.15, 1.15, z0+1.85), 0.022, 6))
    g.add("铁", bar((2.15, 1.15, z0+1.85), (2.15, 1.15, z0+2.05), 0.03, 0.006))
    g.add("铁", bar((2.15, 1.15, z0+1.72), (2.32, 1.15, z0+1.74), 0.025, 0.006))
    return g


def build_rudder_oars():
    g = G()
    xs_ = -L_/2
    zt = zs(xs_)
    g.add("船板深", tube((xs_-0.22, 0, -0.45), (xs_-0.12, 0, zt+0.75), 0.09, 10))          # 舵杆
    g.add("船板深", prism_xz([(xs_-0.16, 0.30), (xs_-0.95, 0.30), (xs_-1.40, -0.12), (xs_-1.30, -0.62), (xs_-0.22, -0.62)], -0.045, 0.045))
    for z in (0.25, zt-0.05):                                                               # 舵承
        g.add("黑漆", box((xs_-0.08, 0, z), (0.30, 0.34, 0.14)))
    g.add("船板深", tube((xs_-0.12, 0, zt+0.62), (xs_+1.25, 0, zt+0.50), 0.045, 8))        # 舵柄
    for s in (1, -1):                                                                       # 橹
        xp = -6.7
        P = (xp, s*(hw(xp)-0.02), zs(xp)+0.07)
        H = (-5.75, s*(hw(-5.75)-0.75), zd(-5.75)+1.05)
        T = (-9.4, s*(hw(xp)+1.7), -0.35)
        B0 = vadd(P, vmul(vsub(T, P), 0.55))
        g.add("黑漆", box(P, (0.32, 0.20, 0.12)))
        g.add("铁", cylz((P[0], P[1], P[2]+0.05), 0.025, 0.12, 6))
        g.add("船板浅", tube(H, B0, 0.05, 8, 0.055))
        g.add("船板浅", tube((H[0]+0.0, H[1], H[2]), (H[0], H[1]-s*0.0, H[2]), 0.05, 6))
        d = vnorm(vsub(T, B0)); wv = vnorm(vcross(d, (0, 0, 1))); tv = vcross(d, wv)
        g.add("船板浅", obox(vmul(vadd(B0, T), 0.5), d, wv, tv, vlen(vsub(T, B0))/2, 0.13, 0.025))
        g.add("船板浅", bar(vsub(H, (0, s*0.18, 0)), vadd(H, (0, s*0.18, 0)), 0.05, 0.05))   # 橹把横柄
        g.add("绳", tube(H, (-5.95, s*(hw(-5.95)-0.95), zd(-5.95)+0.05), 0.015, 5))
    return g


def build_bow():
    g = G()
    for s in (1, -1):                                       # 系缆柱
        x, y = 6.9, s*0.5
        g.add("船板深", cylz((x, y, zd(x)-0.02), 0.10, 0.58, 10, 0.085))
        g.add("船板深", tube((x, y-0.2, zd(x)+0.40), (x, y+0.2, zd(x)+0.40), 0.035, 6))
    for k, R in enumerate((0.34, 0.30, 0.26, 0.31)):        # 盘缆
        g.add("绳", torus((6.05, -0.85, zd(6.05)+0.035+0.055*k), R, 0.032, 18, 6))
    # 碇（木杆石碇），挂在左舷船头外
    x = 7.2; y = hw(x)+0.13; ztop = zs(x)+0.25
    g.add("船板深", tube((x, y, ztop), (x+0.05, y, 0.05), 0.055, 8))
    g.add("船板深", tube((x-0.35, y, ztop-0.15), (x+0.35, y, ztop-0.15), 0.04, 6))
    g.add("石", box((x+0.04, y, 0.22), (0.38, 0.26, 0.24)))
    for sx in (1, -1):
        g.add("船板深", tube((x+0.05, y, 0.12), (x+0.05+sx*0.38, y, 0.32), 0.04, 6))
    for k in range(3):
        g.add("绳", torus((x+0.04, y, 0.14+0.08*k), 0.2, 0.018, 12, 4))
    cx = 6.9; cyb = 0.5
    pts = [(x, y, ztop), (x-0.1, y-0.05, zs(x)+0.12), (cx+0.05, cyb+0.1, zd(cx)+0.42)]
    for a, b in zip(pts, pts[1:]):
        g.add("绳", tube(a, b, 0.022, 5))
    # 船头竹筐、陶瓮
    g.add("竹", cylz((5.0, 1.0, zd(5.0)), 0.26, 0.42, 12, 0.32))
    for (px_, py_) in ((-7.25, 0.5), (-7.25, -0.5)):
        z = zd(px_)
        g.add("陶", cylz((px_, py_, z), 0.16, 0.08, 12, 0.26))
        g.add("陶", cylz((px_, py_, z+0.08), 0.26, 0.30, 12, 0.22))
        g.add("陶", cylz((px_, py_, z+0.38), 0.22, 0.14, 12, 0.10))
        g.add("黑漆", cylz((px_, py_, z+0.52), 0.11, 0.03, 10))
    return g


def build_flag():
    g = G()
    xr = -5.0
    zr = zd(-3.7) + 2.3 + 0.66
    g.add("黑漆", cylz((xr, 0, zr-0.2), 0.07, 5.4, 8, 0.045))
    g.add("铜", cylz((xr, 0, zr+5.2), 0.06, 0.25, 8, 0.0))
    g.add("黑漆", tube((xr, 0, zr+4.85), (xr-1.55, 0, zr+4.85), 0.025, 6))
    top, bot = zr+4.82, zr+2.35
    pts = [(xr-0.06, top), (xr-1.55, top), (xr-1.55, bot), (xr-1.12, bot+0.45), (xr-0.82, bot), (xr-0.06, bot+0.55)]
    g.add("旗红", prism_xz(pts, -0.012, 0.012))
    g.add("黑漆", prism_xz([(xr-0.06, top), (xr-1.55, top), (xr-1.55, top-0.18), (xr-0.06, top-0.18)], -0.016, 0.016))
    # 前舱篷顶上的两根竹篙
    for yy in (0.25, -0.15):
        g.add("竹", tube((2.75, yy, zd(3.6)+1.92+0.50), (4.95, yy, zd(3.6)+1.92+0.46), 0.035, 6))
    return g


def build_all():
    parts = {"船体": build_hull(), "甲板": build_deck()}
    for k, v in build_cabins().items():
        parts["舱室_" + k] = v
    parts["舱内陈设"] = build_interior()
    parts["舵与橹"] = build_rudder_oars()
    parts["船头_缆碇与杂物"] = build_bow()
    parts["牙旗与竹篙"] = build_flag()
    return parts


COLORS = {
    "船壳": (0.30, 0.20, 0.12), "船壳2": (0.35, 0.235, 0.135), "水线": (0.15, 0.12, 0.09), "船板浅": (0.52, 0.39, 0.25),
    "甲板": (0.57, 0.44, 0.29), "船板深": (0.25, 0.17, 0.10), "黑漆": (0.07, 0.06, 0.05), "朱漆": (0.52, 0.10, 0.07),
    "篷席": (0.62, 0.51, 0.32), "竹": (0.55, 0.46, 0.27), "竹帘": (0.70, 0.60, 0.40), "帷幕": (0.40, 0.07, 0.06),
    "席": (0.73, 0.64, 0.44), "绳": (0.58, 0.48, 0.32), "石": (0.46, 0.45, 0.41), "陶": (0.55, 0.38, 0.25),
    "旗红": (0.62, 0.10, 0.07), "铜": (0.45, 0.33, 0.15), "铁": (0.22, 0.22, 0.23),
}


# ================================================================== Blender
def run():
    import bpy, bmesh
    from mathutils import Vector, Matrix

    T0 = time.time(); logl = []

    def LOG(s):
        logl.append("[%5.1fs] %s" % (time.time()-T0, s)); print(logl[-1])

    os.makedirs(OUT + "renders/", exist_ok=True)
    bak = MASTER.replace(".blend", "_建船前备份.blend")
    if not os.path.isfile(bak):
        shutil.copy2(MASTER, bak); LOG("已备份总场景 → %s" % os.path.basename(bak))
    bpy.ops.wm.open_mainfile(filepath=MASTER, load_ui=False)
    sc = bpy.data.scenes["楼溯_第1章_巴丘瞭望_总场景"] if "楼溯_第1章_巴丘瞭望_总场景" in bpy.data.scenes else bpy.data.scenes[0]
    win = bpy.context.window_manager.windows[0]
    win.scene = sc

    # ---- 清理旧版本（可重复运行）
    for nm in [c.name for c in bpy.data.collections if c.name.startswith(AID) or c.name == "07_鲁肃座船"]:
        c = bpy.data.collections[nm]
        for o in list(c.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(c)
    for o in [o for o in bpy.data.objects if o.name.startswith(("CAM_08_鲁肃座船", "CAM_09_鲁肃座船", "鲁肃座船_"))]:
        bpy.data.objects.remove(o, do_unlink=True)
    for nm in [s.name for s in bpy.data.scenes if s.name.startswith("鲁肃座船_单体")]:
        bpy.data.scenes.remove(bpy.data.scenes[nm])

    mats = {}
    for k, rgb in COLORS.items():
        nm = "座船_" + k
        m = bpy.data.materials.get(nm) or bpy.data.materials.new(nm)
        m.diffuse_color = (*rgb, 1)
        try:
            m.use_nodes = True
            b = m.node_tree.nodes.get("Principled BSDF")
            b.inputs["Base Color"].default_value = (*rgb, 1)
            b.inputs["Roughness"].default_value = 0.35 if k in ("黑漆", "朱漆") else 0.85
            if k in ("铁", "铜"):
                b.inputs["Metallic"].default_value = 0.8
        except Exception:
            pass
        mats[k] = m

    # ---- 建船
    parts = build_all()
    col = bpy.data.collections.new(NAME)
    nf = 0
    for pname, g in parts.items():
        me = bpy.data.meshes.new(AID + "_" + pname); V, F, idx = [], [], []
        for mi, (mat, (gv, gf)) in enumerate(g.g.items()):
            o = len(V); V += gv; F += [tuple(i+o for i in f) for f in gf]; idx += [mi]*len(gf)
            me.materials.append(mats[mat])
        me.from_pydata(V, [], F); me.validate()
        for p, mi in zip(me.polygons, idx):
            p.material_index = mi; p.use_smooth = False
        bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new(AID + "_" + pname, me); col.objects.link(ob)
        nf += len(me.polygons)
        LOG("%-16s %6d 面" % (pname, len(me.polygons)))
    LOG("合计 %d 面" % nf)
    # 第一人称参照点（Unity 中作船头相机挂点）
    eye = bpy.data.objects.new(AID + "_船头视点", None)
    eye.empty_display_type = "SINGLE_ARROW"; eye.empty_display_size = 0.6
    eye.location = (5.6, 0.0, zd(5.6) + 1.58); eye.rotation_euler = (0, math.radians(90), 0)
    col.objects.link(eye)
    LOG("船头视点离水 %.2f m" % eye.location.z)

    src = bpy.data.collections.get("_源_Blender套件")
    (src or sc.collection).children.link(col)

    # ---- 单体场景：渲染 + 单体 blend + FBX
    s2 = bpy.data.scenes.new("鲁肃座船_单体")
    s2.collection.children.link(col)
    W2 = bpy.data.worlds.new("座船_天空"); W2.color = (0.72, 0.78, 0.84); s2.world = W2
    wm = bpy.data.meshes.new("座船_水面")
    wm.from_pydata([(-60, -60, -0.02), (60, -60, -0.02), (60, 60, -0.02), (-60, 60, -0.02)], [], [(0, 1, 2, 3)])
    wmat = bpy.data.materials.get("座船_水面") or bpy.data.materials.new("座船_水面"); wmat.diffuse_color = (0.30, 0.45, 0.52, 1)
    wm.materials.append(wmat)
    wobj = bpy.data.objects.new("座船_水面(仅预览)", wm); s2.collection.objects.link(wobj)

    def setup_render(s, rx, ry):
        s.render.engine = "BLENDER_WORKBENCH"
        try:
            sh = s.display.shading
            sh.light = "STUDIO"; sh.color_type = "MATERIAL"
            sh.show_cavity = True; sh.cavity_type = "BOTH"; sh.show_object_outline = True; sh.show_shadows = True
            s.display.shadow_focus = 0.1; s.display.light_direction = (0.35, 0.45, 0.82); s.display.render_aa = "16"
            sh.background_type = "WORLD"
        except Exception as e:
            LOG("shading %r" % (e,))
        s.render.resolution_x, s.render.resolution_y = rx, ry
        s.render.film_transparent = False

    setup_render(s2, 1600, 900)

    def cam(scene, nm, loc, tgt, lens=35, ortho=None, colx=None):
        old = bpy.data.objects.get("CAM_" + nm)
        if old:
            bpy.data.objects.remove(old, do_unlink=True)
        cd = bpy.data.cameras.new("CAM_" + nm); cd.lens = lens; cd.clip_start = 0.05; cd.clip_end = 4000
        if ortho:
            cd.type = "ORTHO"; cd.ortho_scale = ortho
        co = bpy.data.objects.new("CAM_" + nm, cd); co.name = "CAM_" + nm; (colx or scene.collection).objects.link(co); co.location = loc
        co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        return co

    ez = zd(5.6) + 1.58
    views = [("01_船头四分之三", (17.0, 13.0, 7.5), (0, 0, 1.2), 35, None),
             ("02_船尾四分之三", (-16.0, -12.0, 6.5), (-1.0, 0, 1.0), 35, None),
             ("03_左舷侧视", (0, 40, 1.6), (0, 0, 1.6), 50, 21.0),
             ("04_俯视", (0, 0, 40), (0, 0, 0), 50, 21.0),
             ("05_船头第一人称", (5.6, 0.0, ez), (14.0, 0.0, ez-2.6), 24, None),
             ("06_甲板回望将军舱", (7.6, -0.9, ez), (0.5, 0.2, 1.6), 24, None),
             ("07_将军舱内", (2.3, -0.35, zd(2.3)+1.5), (-1.2, 0.2, 0.6), 22, None),
             ("08_舵与橹", (-11.0, 5.5, 2.6), (-7.4, 0, 0.6), 30, None)]
    s2_cams = [(nm, cam(s2, nm, loc, tgt, lens, ortho)) for nm, loc, tgt, lens, ortho in views]
    win.scene = s2
    if RENDER:
        for nm, co in s2_cams:
            s2.camera = co; s2.render.filepath = OUT + "renders/%s.png" % nm
            bpy.ops.render.render(write_still=True)
        LOG("单体渲染 %d 张" % len(s2_cams))
    # FBX（只导网格与视点）
    try:
        for o in s2.objects:
            o.select_set(False)
        with bpy.context.temp_override(window=win, scene=s2, selected_objects=list(col.objects), active_object=col.objects[0]):
            bpy.ops.export_scene.fbx(filepath=OUT + NAME + ".fbx", use_selection=True, object_types={"MESH", "EMPTY"},
                                     apply_unit_scale=True, axis_forward="-Z", axis_up="Y", mesh_smooth_type="FACE")
        LOG("FBX 已导出")
    except Exception as e:
        LOG("FBX 导出失败 %r" % (e,))
    # 单体 blend
    s2.camera = s2_cams[0][1]
    bpy.data.libraries.write(OUT + "鲁肃座船.blend", {s2}, fake_user=False, compress=True)
    LOG("单体 blend 已写出")

    # ---- 放进总场景：码头栈桥西侧，船头朝岸
    win.scene = sc
    dg = bpy.context.evaluated_depsgraph_get()
    lo = Vector((1e9, 1e9, 1e9)); hi = -lo
    for oi in dg.object_instances:
        par = oi.parent
        if oi.is_instance and par is not None and par.name.split(".")[0] in ("D02", "D03") and oi.object.type == "MESH":
            for v in oi.object.bound_box:
                w_ = oi.matrix_world @ Vector(v)
                lo = Vector(map(min, lo, w_)); hi = Vector(map(max, hi, w_))
    if lo.x > 1e8:
        lo, hi = Vector((32.0, -45.0, 0.0)), Vector((37.0, -30.0, 1.2))
    LOG("栈桥包围盒 x %.1f~%.1f  y %.1f~%.1f  顶 %.2f" % (lo.x, hi.x, lo.y, hi.y, hi.z))
    cx = lo.x - (B_/2 + 0.45); cy = min(-42.5, (lo.y + hi.y)/2)
    pc = bpy.data.collections.new("07_鲁肃座船")
    parent = bpy.data.collections.get("01_Blender直接搭建") or sc.collection
    parent.children.link(pc)
    e = bpy.data.objects.new("鲁肃座船_" + AID, None)
    e.instance_type = "COLLECTION"; e.instance_collection = col
    e.location = (cx, cy, 0.0); e.rotation_euler = (0, 0, math.radians(90)); e.empty_display_size = 2.0
    pc.objects.link(e)
    LOG("座船位置 (%.2f, %.2f) 船头朝 +Y" % (cx, cy))

    def to_w(p):                       # 单体坐标 → 世界（绕 Z 转 90°）
        return Vector((cx - p[1], cy + p[0], p[2]))

    # 让开与座船重叠的 Tripo 占位船
    moved = 0
    for o in list(sc.objects):
        if o.name.startswith("CH01-SHP-0") and o.name.endswith(tuple(["_占位"] + ["_占位.%03d" % i for i in range(1, 60)])):
            if abs(o.location.x - cx) < B_/2 + 3.0 and abs(o.location.y - cy) < L_/2 + 3.0:
                o.location.x = cx - 9.0 - 3.0*moved; moved += 1
    LOG("让开占位船 %d 艘" % moved)
    # 跳板：右舷中部 → 栈桥
    try:
        a = to_w((0.9, -(hw(0.9)-0.1), zd(0.9)+0.02)); b = Vector((lo.x + 0.9, a.y, hi.z if hi.z < 3 else 1.2))
        gp = G().add("船板浅", bar(tuple(a), tuple(b), 0.55, 0.06))
        for k in range(1, 6):
            p = a.lerp(b, k/6)
            gp.add("船板深", bar((p.x, p.y-0.27, p.z+0.035), (p.x, p.y+0.27, p.z+0.035), 0.04, 0.03))
        me = bpy.data.meshes.new("鲁肃座船_跳板"); V, F, idx = [], [], []
        for mi, (mat, (gv, gf)) in enumerate(gp.g.items()):
            o_ = len(V); V += gv; F += [tuple(i+o_ for i in f) for f in gf]; idx += [mi]*len(gf); me.materials.append(mats[mat])
        me.from_pydata(V, [], F); me.validate()
        for p_, mi in zip(me.polygons, idx):
            p_.material_index = mi
        pc.objects.link(bpy.data.objects.new("鲁肃座船_跳板", me))
        LOG("跳板 %.2f → %.2f m" % (a.z, b.z))
    except Exception as ex:
        LOG("跳板跳过 %r" % (ex,))
    # 船上人物参照：两名摇橹船员、船头一名
    fig = next((c for c in bpy.data.collections if c.name.endswith("人物参照")), None)
    if fig:
        for nm, p, rz in (("艄公_左橹", (-5.95, 0.95, zd(-5.95)), 0), ("艄公_右橹", (-5.95, -0.95, zd(-5.95)), 0),
                          ("跳板旁水手", (1.7, -1.55, zd(1.7)), 200)):
            f = bpy.data.objects.new("鲁肃座船_" + nm, None); f.instance_type = "COLLECTION"; f.instance_collection = fig
            f.location = to_w(p); f.rotation_euler = (0, 0, math.radians(90 + rz)); pc.objects.link(f)
    # 相机
    camcol = bpy.data.collections.get("04_相机") or sc.collection
    c8 = cam(sc, "08_鲁肃座船_码头", tuple(to_w((-7.0, -13.0, 7.5))), tuple(to_w((0.5, 0, 1.4))), 30, None, camcol)
    eyew = to_w((5.6, 0.0, ez)); tg = to_w((20.0, 0.0, ez - 1.2))
    c9 = cam(sc, "09_鲁肃座船_船头第一人称", tuple(eyew), tuple(tg), 22, None, camcol)
    if RENDER:
        rdir = REPO + "01_总场景/renders/"
        for co in (c8, c9):
            sc.camera = co; sc.render.filepath = rdir + co.name[4:] + ".png"
            bpy.ops.render.render(write_still=True)
        LOG("总场景渲染 2 张")
    cams0 = [o for o in camcol.objects if o.name.startswith("CAM_01")]
    if cams0:
        sc.camera = cams0[0]

    # ---- 保存总场景（单体场景不留在总场景里）
    for co in [o for o in s2.objects if o.type == "CAMERA"] + [wobj]:
        bpy.data.objects.remove(co, do_unlink=True)
    bpy.data.scenes.remove(s2)
    for o in [o for o in bpy.data.objects if o.type == "CAMERA" and not o.users_scene]:
        bpy.data.objects.remove(o, do_unlink=True)
    for d in [d for d in bpy.data.cameras if d.users == 0]:
        bpy.data.cameras.remove(d)
    bpy.ops.wm.save_as_mainfile(filepath=MASTER, compress=True)
    LOG("总场景已保存")
    with open(REPO + "01_总场景/布局表.csv", "a", encoding="utf-8-sig") as fh:
        fh.write("07_鲁肃座船,鲁肃座船_%s,%s,%.2f,%.2f,0.00,90\n" % (AID, NAME, cx, cy))
    with open(OUT + "构建日志.txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(logl) + "\nOK\n")


if __name__ == "__main__":
    try:
        import bpy  # noqa
        HAVE = True
    except ImportError:
        HAVE = False
    if HAVE:
        try:
            run()
        except Exception:
            import traceback
            tb = traceback.format_exc(); print(tb)
            os.makedirs(OUT, exist_ok=True)
            with open(OUT + "构建日志.txt", "w", encoding="utf-8") as fh:
                fh.write("FAILED\n" + tb)
            raise
    else:
        P = build_all(); tot = 0
        for k, g in P.items():
            print(k, g.nf()); tot += g.nf()
        print("total", tot, "eye", zd(7.0)+1.58, "hw", [round(hw(x), 2) for x in (-8, -5.2, -2.2, 2.4, 4.6, 7.2, 8)])
