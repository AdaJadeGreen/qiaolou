# -*- coding: utf-8 -*-
"""
《楼·溯》第1章 · CH01-SHP-07 蒙冲（火船版）（P0，上半，Blender 手动建模进总场景）

形制依据（推演）：
- 《释名·释船》：外狭而长曰蒙冲，以冲突敌船。→ 船身窄长、船头尖。
- 《通典》卷160 引：以生牛皮蒙船覆背，两厢开掣棹孔，前后左右有弩窗矛穴。→ 牛皮覆背、两舷桨孔、弩窗矛穴。
- 《三国志·周瑜传》：取蒙冲斗舰数十艘，实以薪草，膏油灌其中，裹以帷幕，上建牙旗。→ 薪草、油瓮、帷幕、牙旗。
- 裴注引《江表传》：豫备走舸，各系大船后；中江举帆。→ 船尾系走舸，单桅布帆（帆形为推演，待历史顾问确认）。
火焰与烟做成独立集合，可单独开关（诈降态 / 点火态）。

坐标（单体）：米；船头 +X，左舷 +Y，水线 z=0。
"""
import math, os, shutil, time

REPO = "C:/Users/pjwly/3D Objects/qiaolou_本地克隆/楼溯_第1章_巴丘瞭望/"
MASTER = REPO + "01_总场景/楼溯_第1章_巴丘瞭望_总场景.blend"
LIB = REPO + "02_Blender直接搭建/07_鲁肃座船/build_lusu_boat.py"
OUT = REPO + "02_Blender直接搭建/08_蒙冲_火船版/"
AID = "CH01-SHP-07"
NAME = AID + "_蒙冲_火船版"
FIRE = AID + "_火焰与烟"
RENDER = True
PLACE = (-52.0, -88.0, 25.0)      # 总场景湖面位置 (x, y, 船头朝向角)

_ns = {"__name__": "lib"}
_here = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else ""
_lib = LIB if os.path.isfile(LIB) else os.path.join(_here, "build_lusu_boat.py")
exec(compile(open(_lib, encoding="utf-8").read(), "lib", "exec"), _ns)
G, box, bar, tube, cylz, torus, obox, prism_xz = (_ns[k] for k in ("G", "box", "bar", "tube", "cylz", "torus", "obox", "prism_xz"))
vadd, vsub, vmul, vnorm, vcross, vlen = (_ns[k] for k in ("vadd", "vsub", "vmul", "vnorm", "vcross", "vlen"))

L_, B_ = 20.0, 3.3
NS = 41


def _t(x):
    return x/(L_/2)


def hw(x):
    t = _t(x)
    if t >= 0:
        return 0.10 + (B_/2-0.10)*(1 - t**1.9)
    return 0.62 + (B_/2-0.62)*(1 - (-t)**3.2)


def zd(x):
    t = _t(x)
    return 0.55 + (0.30 if t > 0 else 0.20)*t*t


def zs(x):
    return zd(x) + 0.62


def zb(x):
    t = _t(x)
    return -0.70 + (0.55 if t > 0 else 0.35)*abs(t)**3


US = [0.0, 0.15, 0.32, 0.5, 0.68, 0.85, 1.0]


def side(x, u):
    b = hw(x)
    return b*(1-0.35*u**2.5), zs(x) - (zs(x)-zb(x))*(u**1.1)


XS = [-L_/2 + L_*i/(NS-1) for i in range(NS)]
RX0, RX1 = -7.2, 6.2          # 覆背前后
RIDGE = 1.95                  # 覆背脊高（距舷顶）
WALL = 0.95                   # 覆背侧壁高


def roof_prof(x, n=10):
    """覆背横剖面：舷顶内收的侧壁 + 拱顶，返回左舷→右舷的 (y, z)。"""
    b = hw(x) - 0.12; z0 = zs(x)
    w = b*0.88
    pts = [(b, z0), (w, z0 + WALL)]
    for i in range(1, n):
        a = math.pi/2*(1 - i/n)
        pts.append((w*math.sin(a + 0.0) if False else w*math.cos(math.pi/2*i/n), z0 + WALL + (RIDGE-WALL)*math.sin(math.pi/2*i/n)))
    pts.append((0.0, z0 + RIDGE))
    left = pts
    return left + [(-y, z) for y, z in left[::-1][1:]]


def build_hull():
    g = G()
    rings = []
    for x in XS:
        b = hw(x); z_b = zb(x)
        port = [side(x, u) for u in US] + [(0.35*b, z_b)]
        rings.append([(x, y, z) for y, z in port] + [(x, 0.0, z_b)] + [(x, -y, z) for y, z in port[::-1]])
    n = len(rings[0]); V = [p for r in rings for p in r]
    for k in range(NS-1):
        for j in range(n-1):
            a, b, c, d = k*n+j, (k+1)*n+j, (k+1)*n+j+1, k*n+j+1
            zc = (V[a][2]+V[c][2])/2
            jj = j if j < n//2 else n-2-j
            mat = "水线" if zc < 0.03 else ("船壳" if jj % 2 == 0 else "船壳2")
            g.add(mat, ([V[a], V[b], V[c], V[d]], [(0, 1, 2, 3)]))
    for r in (rings[0], rings[-1][::-1]):
        g.add("船壳", (r, [tuple(range(n))]))
    for s in (1, -1):                                         # 舷顶压条 + 护舷木
        rail = []
        for x in XS:
            y, z = side(x, 0.0)
            rail.append([(x, s*(y-0.08), z), (x, s*(y+0.04), z), (x, s*(y+0.04), z+0.08), (x, s*(y-0.08), z+0.08)])
        for u0, hh in ((0.33, 0.14),):
            wl = []
            for x in XS[1:-1]:
                y, z = side(x, u0)
                wl.append([(x, s*(y-0.01), z-hh/2), (x, s*(y+0.08), z-hh/2), (x, s*(y+0.08), z+hh/2), (x, s*(y-0.01), z+hh/2)])
            rail_sets = [rail, wl]
        for R in rail_sets:
            V2 = [p for r in R for p in r]
            F2 = [(k*4+j, (k+1)*4+j, (k+1)*4+(j+1) % 4, k*4+(j+1) % 4) for k in range(len(R)-1) for j in range(4)]
            g.add("黑漆", (V2, F2))
        # 掣棹孔（两厢桨孔）：舷侧一排暗色方孔
        x = -8.4
        while x < 8.0:
            y, z = side(x, 0.16)
            g.add("孔", box((x, s*(y+0.005), z), (0.20, 0.06, 0.16)))
            g.add("黑漆", box((x, s*(y+0.02), z+0.11), (0.30, 0.05, 0.04)))
            x += 0.85
    # 船头加厚冲首（首柱 + 两道包板）
    xb = L_/2
    g.add("船板深", bar((xb-1.4, 0, zb(xb-1.4)+0.1), (xb+0.35, 0, zs(xb)+0.35), 0.24, 0.24, up=(0, 1, 0)))
    for s in (1, -1):
        for zz in (0.25, 0.75):
            g.add("黑漆", bar((xb-1.6, s*(hw(xb-1.6)+0.02), zz), (xb+0.05, s*0.13, zz+0.08), 0.06, 0.12))
    # 甲板（前后露天甲板）
    for x0, x1 in ((-L_/2 + 0.1, RX0 + 0.2), (RX1 - 0.2, L_/2 - 0.15)):
        xs_ = [x for x in XS if x0 <= x <= x1]
        for k in range(len(xs_)-1):
            a, b_ = xs_[k], xs_[k+1]
            g.add("甲板", ([(a, -hw(a)+0.1, zd(a)), (b_, -hw(b_)+0.1, zd(b_)), (b_, hw(b_)-0.1, zd(b_)), (a, hw(a)-0.1, zd(a))], [(0, 1, 2, 3)]))
        yy = -B_/2
        while yy < B_/2:
            for k in range(len(xs_)-1):
                a, b_ = xs_[k], xs_[k+1]
                if hw(a)-0.12 > abs(yy) and hw(b_)-0.12 > abs(yy):
                    g.add("船板深", ([(a, yy, zd(a)+0.004), (b_, yy, zd(b_)+0.004), (b_, yy+0.012, zd(b_)+0.004), (a, yy+0.012, zd(a)+0.004)], [(0, 1, 2, 3)]))
            yy += 0.22
        for s in (1, -1):                                     # 舷墙内侧
            for k in range(len(xs_)-1):
                a, b_ = xs_[k], xs_[k+1]
                g.add("船板浅", ([(a, s*(hw(a)-0.1), zd(a)), (b_, s*(hw(b_)-0.1), zd(b_)), (b_, s*(hw(b_)-0.1), zs(b_)), (a, s*(hw(a)-0.1), zs(a))], [(0, 1, 2, 3)]))
    return g


def build_cover():
    """生牛皮覆背：侧壁 + 拱顶，皮块缝线；弩窗、矛穴。"""
    g = G()
    xs_ = [RX0 + (RX1-RX0)*i/24 for i in range(25)]
    profs = [roof_prof(x) for x in xs_]
    n = len(profs[0])
    for k in range(len(xs_)-1):
        for j in range(n-1):
            p = [(xs_[k],) + profs[k][j], (xs_[k+1],) + profs[k+1][j], (xs_[k+1],) + profs[k+1][j+1], (xs_[k],) + profs[k][j+1]]
            mat = "牛皮" if ((k//3) + (j//2)) % 2 == 0 else "牛皮2"
            g.add(mat, (p, [(0, 1, 2, 3)]))
    for k in (0, len(xs_)-1):                                 # 前后山墙（木板）
        pr = profs[k]; x = xs_[k]
        g.add("船板浅", ([(x, y, z) for y, z in pr], [tuple(range(n))]))
    # 缝线：横向（每 3 段）+ 纵向（每 2 段）
    for k in range(0, len(xs_), 3):
        for j in range(n-1):
            a, b = profs[k][j], profs[k][j+1]
            g.add("缝线", tube((xs_[k], a[0]*1.01, a[1]+0.012), (xs_[k], b[0]*1.01, b[1]+0.012), 0.018, 4))
    for j in range(0, n, 2):
        for k in range(len(xs_)-1):
            a, b = profs[k][j], profs[k+1][j]
            g.add("缝线", tube((xs_[k], a[0]*1.01, a[1]+0.012), (xs_[k+1], b[0]*1.01, b[1]+0.012), 0.018, 4))
    # 压皮木条（脊、檐）
    for j in (1, n//2, n-2):
        pts = [(x,) + profs[i][j] for i, x in enumerate(xs_)]
        for a, b in zip(pts, pts[1:]):
            g.add("黑漆", bar((a[0], a[1], a[2]+0.04), (b[0], b[1], b[2]+0.04), 0.10, 0.08))
    # 弩窗（侧壁上部方窗）与矛穴（下部圆孔）
    for s in (1, -1):
        x = RX0 + 0.8
        while x < RX1 - 0.5:
            b = hw(x) - 0.12; z0 = zs(x); w = b*0.88
            ym = (b + w)/2; zm = z0 + WALL*0.62
            g.add("孔", obox((x, s*ym, zm), (1, 0, 0), vnorm((0, s*(WALL), b-w)), vnorm((0, -s*(b-w), WALL)), 0.16, 0.13, 0.03))
            g.add("黑漆", obox((x, s*(ym+0.01), zm+0.17), (1, 0, 0), (0, 1, 0), (0, 0, 1), 0.24, 0.04, 0.03))
            g.add("孔", tube((x+0.55, s*(b-0.02), z0+0.22), (x+0.55, s*(b+0.04), z0+0.22), 0.06, 6))
            x += 1.25
    # 覆背前后门洞
    for x, d in ((RX1, 1), (RX0, -1)):
        g.add("孔", box((x + d*0.02, 0, zs(x)+0.65), (0.04, 0.8, 1.2)))
    return g


def bundle(g, c, axis, L, r=0.24, sticks=7, mat="薪草", rng=None):
    """薪草捆：数根细枝 + 两道草绳。axis 为单位向量。"""
    ax = vnorm(axis)
    ref = (0, 0, 1) if abs(ax[2]) < 0.9 else (1, 0, 0)
    u = vnorm(vcross(ax, ref)); v = vcross(ax, u)
    for i in range(sticks):
        a = 2*math.pi*i/sticks + (rng.uniform(0, 0.5) if rng else 0)
        rr = r*0.55 if i else 0.0
        off = vadd(vmul(u, rr*math.cos(a)), vmul(v, rr*math.sin(a)))
        jl = rng.uniform(-0.15, 0.15) if rng else 0
        p0 = vadd(c, vadd(off, vmul(ax, -L/2 - jl))); p1 = vadd(c, vadd(off, vmul(ax, L/2 + jl)))
        g.add(mat, tube(p0, p1, r*0.42, 5, r*0.30))
    for f in (-0.28, 0.28):
        p = vadd(c, vmul(ax, L*f))
        rv = vnorm(ax)
        # 草绳环：用细管近似一圈
        pts = [vadd(p, vadd(vmul(u, r*0.98*math.cos(2*math.pi*i/8)), vmul(v, r*0.98*math.sin(2*math.pi*i/8)))) for i in range(9)]
        for a_, b_ in zip(pts, pts[1:]):
            g.add("草绳", tube(a_, b_, 0.03, 4))


def drape(x0, x1, y0, y1, z0, ztop, nx=10, ny=8, sag=0.25, hang=0.5):
    """盖在薪草堆上的帷幕：中间高、四边垂下，边缘下垂 hang。"""
    V, F = [], []
    for i in range(nx+1):
        for j in range(ny+1):
            u, v = i/nx, j/ny
            x = x0 + (x1-x0)*u; y = y0 + (y1-y0)*v
            e = min(u, 1-u, v, 1-v)*2                     # 0 边 → 1 中
            z = z0 + (ztop - z0)*math.sin(min(1.0, e*1.6)*math.pi/2) - sag*math.sin(u*math.pi*3)*0.15
            if e < 0.08:
                z -= hang*(1 - e/0.08)
            V.append((x, y, z))
    for i in range(nx):
        for j in range(ny):
            a = i*(ny+1)+j
            F.append((a, a+ny+1, a+ny+2, a+1))
    return V, F


def build_cargo():
    import random
    rng = random.Random(207)
    g = G()
    # 前甲板薪草堆（三层，交错）
    xa, xb = RX1 + 0.3, L_/2 - 1.6
    for layer in range(3):
        z = zd((xa+xb)/2) + 0.22 + layer*0.40
        x = xa + 0.4 + 0.2*layer
        while x < xb - 0.3 - 0.3*layer:
            w = hw(x) - 0.25 - 0.18*layer
            yy = -w
            while yy < w - 0.1:
                bundle(g, (x, yy + 0.24, z), (1, rng.uniform(-0.08, 0.08), 0), 1.1, rng=rng, mat="薪草" if rng.random() < 0.6 else "芦苇")
                yy += 0.50
            x += 1.15
    # 覆背顶上沿脊码放的薪草捆（顺船长方向）
    x = RX0 + 0.8
    while x < RX1 - 0.6:
        zr = zs(x) + RIDGE
        for s in (1, -1):
            bundle(g, (x, s*0.30, zr + 0.18), (1, 0, 0.0), 1.2, r=0.22, rng=rng, mat="芦苇" if s > 0 else "薪草")
        bundle(g, (x+0.6, 0, zr + 0.52), (1, 0, 0), 1.0, r=0.2, rng=rng)
        x += 1.3
    # 后甲板：油瓮（膏油）
    for (px, py) in ((-8.2, 0.55), (-8.2, -0.55), (-8.9, 0.0), (8.2, 0.35), (8.2, -0.35)):
        z = zd(px)
        g.add("陶", cylz((px, py, z), 0.15, 0.08, 10, 0.24))
        g.add("陶", cylz((px, py, z+0.08), 0.24, 0.30, 10, 0.20))
        g.add("陶", cylz((px, py, z+0.38), 0.20, 0.10, 10, 0.09))
        g.add("油渍", cylz((px, py, z+0.002), 0.34, 0.006, 10))
    # 帷幕：盖住前甲板薪草堆；覆背两侧垂挂数幅
    g.add("帷幕", drape(xa - 0.1, xb + 0.1, -(hw(xa)-0.05), hw(xa)-0.05, zs(xa) - 0.05, zd(xa) + 1.2, sag=0.3, hang=0.6))
    for s in (1, -1):
        for xc in (-5.6, -2.2, 1.4, 4.6):
            b = hw(xc) - 0.12; z0 = zs(xc); w = b*0.88
            top = (xc, s*w*0.6, z0 + RIDGE - 0.15)
            V = []
            for i in range(5):
                for j in range(4):
                    xx = xc - 0.8 + 1.6*j/3
                    f = i/4
                    yy = s*(w*0.6 + (b + 0.12 - w*0.6)*min(1, f*1.6))
                    zz = top[2] - (top[2] - (z0 - 0.35))*f + 0.06*math.sin(j*2.1 + i)
                    V.append((xx, yy, zz))
            F = [(i*4+j, (i+1)*4+j, (i+1)*4+j+1, i*4+j+1) for i in range(4) for j in range(3)]
            g.add("帷幕", (V, F))
            g.add("草绳", tube((xc-0.8, s*w*0.6, top[2]+0.03), (xc+0.8, s*w*0.6, top[2]+0.03), 0.03, 4))
    return g


def build_rig():
    g = G()
    xm = 1.0                                       # 单桅布帆（推演）
    zr = zs(xm) + RIDGE
    g.add("船板深", tube((xm, 0, zd(xm)), (xm, 0, zr + 9.5), 0.14, 10, 0.09))
    top = zr + 9.2
    g.add("船板深", tube((xm+0.25, -3.0, top), (xm+0.25, 3.0, top), 0.07, 8))            # 上桁
    g.add("船板深", tube((xm+0.25, -3.1, zr + 3.4), (xm+0.25, 3.1, zr + 3.4), 0.07, 8))  # 下桁
    V, F = [], []
    nz, ny = 7, 8
    for i in range(nz+1):                          # 帆面（鼓风，向 +X 鼓）
        for j in range(ny+1):
            v, u = i/nz, j/ny
            y = -2.95 + 5.9*u; z = zr + 3.45 + (top - 0.05 - zr - 3.45)*v
            bulge = 0.9*math.sin(math.pi*u)*math.sin(math.pi*min(1, v*1.1))
            V.append((xm + 0.32 + bulge, y, z))
    for i in range(nz):
        for j in range(ny):
            a = i*(ny+1)+j
            F.append((a, a+1, a+ny+2, a+ny+1))
    g.add("布帆", (V, F))
    for i in range(1, nz):                         # 帆缝
        for j in range(ny):
            a, b = V[i*(ny+1)+j], V[i*(ny+1)+j+1]
            g.add("缝线", tube((a[0]+0.01, a[1], a[2]), (b[0]+0.01, b[1], b[2]), 0.015, 4))
    for s in (1, -1):                              # 支索
        g.add("草绳", tube((xm, 0, top + 0.2), (xm - 4.0, s*(hw(xm-4.0)-0.05), zs(xm-4.0)), 0.02, 4))
        g.add("草绳", tube((xm+0.25, s*3.0, zr+3.4), (xm-3.0, s*(hw(xm-3)-0.05), zs(xm-3)), 0.015, 4))
    g.add("草绳", tube((xm, 0, top + 0.2), (L_/2 + 0.3, 0, zs(L_/2)+0.4), 0.02, 4))
    # 牙旗（艺术设定：赭红）
    xf = RX0 + 0.6; zf = zs(xf) + RIDGE
    g.add("黑漆", cylz((xf, 0, zf - 0.1), 0.07, 6.6, 8, 0.045))
    g.add("铜", cylz((xf, 0, zf + 6.45), 0.06, 0.3, 8, 0.0))
    t_, b_ = zf + 6.1, zf + 3.4
    g.add("旗红", prism_xz([(xf-0.06, t_), (xf-1.8, t_), (xf-1.8, b_), (xf-1.3, b_+0.5), (xf-0.95, b_), (xf-0.06, b_+0.6)], -0.012, 0.012))
    g.add("黑漆", tube((xf, 0, t_+0.02), (xf-1.8, 0, t_+0.02), 0.025, 6))
    # 尾部梢（舵桨）
    xs_ = -L_/2
    g.add("船板深", tube((xs_+1.2, 0.25, zs(xs_+1.2)+0.9), (xs_-2.2, 0.35, -0.45), 0.07, 8))
    d = vnorm(vsub((xs_-2.2, 0.35, -0.45), (xs_+1.2, 0.25, zs(xs_+1.2)+0.9)))
    g.add("船板深", obox(vadd((xs_-2.2, 0.35, -0.45), vmul(d, -0.6)), d, (0, 1, 0), vcross(d, (0, 1, 0)), 0.65, 0.04, 0.22))
    g.add("黑漆", box((xs_+0.15, 0.25, zs(xs_)+0.08), (0.35, 0.25, 0.16)))
    # 系走舸的缆桩
    g.add("船板深", cylz((xs_+0.6, -0.35, zd(xs_+0.6)), 0.09, 0.6, 8))
    return g


def build_skiff():
    """走舸：系在船尾的轻便小船（逃生用）。"""
    g = G()
    Ls, Bs = 6.2, 1.35
    ox = -L_/2 - 6.8; oy = -0.6
    xs_ = [-Ls/2 + Ls*i/12 for i in range(13)]
    def b(x):
        t = x/(Ls/2); return 0.12 + (Bs/2-0.12)*(1-abs(t)**2.2)
    rings = []
    for x in xs_:
        bb = b(x); zt = 0.42 + 0.12*(x/(Ls/2))**2
        rings.append([(ox+x, oy+bb, zt), (ox+x, oy+bb*0.8, -0.05), (ox+x, oy+0.0, -0.25), (ox+x, oy-bb*0.8, -0.05), (ox+x, oy-bb, zt)])
    V = [p for r in rings for p in r]
    F = [(k*5+j, (k+1)*5+j, (k+1)*5+j+1, k*5+j+1) for k in range(12) for j in range(4)]
    g.add("船壳2", (V, F))
    for x in (-1.8, -0.6, 0.6, 1.8):
        g.add("船板浅", box((ox+x, oy, 0.28), (0.22, 2*b(x)-0.1, 0.05)))
    for s in (1, -1):
        g.add("船板浅", tube((ox-2.4, oy+s*0.25, 0.40), (ox+2.6, oy+s*0.15, 0.36), 0.035, 6))
    g.add("草绳", tube((ox+Ls/2-0.2, oy, 0.5), (-L_/2+0.6, -0.35, zd(-L_/2+0.6)+0.5), 0.025, 4))
    return g


def build_fire():
    import random
    rng = random.Random(208)
    gf = G(); gs = G()

    def tongue(c, h, r, lean=(0.0, 0.0), mat="火外", seg=5):
        tip = (c[0]+lean[0]*h, c[1]+lean[1]*h, c[2]+h)
        mid = (c[0]+lean[0]*h*0.45 + rng.uniform(-0.1, 0.1), c[1]+lean[1]*h*0.45 + rng.uniform(-0.1, 0.1), c[2]+h*0.45)
        V = []
        for p, rr in ((c, r), (mid, r*0.7)):
            for i in range(seg):
                a = 2*math.pi*i/seg + rng.uniform(-0.2, 0.2)
                V.append((p[0]+rr*math.cos(a), p[1]+rr*math.sin(a), p[2]))
        V.append(tip)
        F = [(i, (i+1) % seg, seg+(i+1) % seg, seg+i) for i in range(seg)]
        F += [(seg+i, seg+(i+1) % seg, 2*seg) for i in range(seg)] + [tuple(range(seg))[::-1]]
        gf.add(mat, (V, F))

    lean = (-0.35, 0.12)                           # 东南风：火舌向船尾、偏左舷倒
    spots = []
    x = RX1 + 0.4
    while x < L_/2 - 1.4:                          # 前甲板薪草堆
        for yy in (-0.7, 0.0, 0.7):
            if abs(yy) < hw(x) - 0.3:
                spots.append((x + rng.uniform(-0.3, 0.3), yy + rng.uniform(-0.2, 0.2), zd(x) + 1.3, rng.uniform(2.2, 4.2)))
        x += 0.7
    x = RX0 + 0.5
    while x < RX1:                                 # 覆背顶
        spots.append((x + rng.uniform(-0.3, 0.3), rng.uniform(-0.4, 0.4), zs(x) + RIDGE + 0.4, rng.uniform(1.6, 3.4)))
        x += 0.8
    for x in (-8.2, -8.9):                         # 油瓮处
        spots.append((x, rng.uniform(-0.4, 0.4), zd(x) + 0.4, rng.uniform(1.5, 2.6)))
    for (x, y, z, h) in spots:
        tongue((x, y, z), h, rng.uniform(0.35, 0.6), lean)
        tongue((x + 0.1, y, z + 0.05), h*0.62, rng.uniform(0.2, 0.32), lean, "火内")
        for k in range(2):
            tongue((x + rng.uniform(-0.5, 0.5), y + rng.uniform(-0.4, 0.4), z - 0.1), h*rng.uniform(0.35, 0.6), 0.2, (lean[0]+rng.uniform(-0.2, 0.2), lean[1]), "火外")
    # 帆角着火
    for (y, z) in ((2.4, 0.0), (1.6, 0.6), (2.8, 1.4)):
        zr = zs(1.0) + RIDGE + 3.6
        tongue((1.6, y, zr + z), 1.4, 0.28, (-0.2, 0.0))
    # 烟：沿风向（船尾、左舷）拉长的一串烟团
    for k in range(16):
        f = k/15
        c = (4.0 - 22*f + rng.uniform(-1, 1), 0.5 + 8*f + rng.uniform(-1, 1), 6 + 14*f + rng.uniform(-1, 1))
        rx = 1.6 + 4.5*f
        V, F = _ns["G"]().add, None
        seg, rings = 9, 5
        Vb = [(c[0], c[1], c[2]-rx*0.55)]
        for j in range(1, rings):
            ph = -math.pi/2 + math.pi*j/rings
            for i in range(seg):
                th = 2*math.pi*i/seg; kk = 1 + rng.uniform(-0.18, 0.18)
                Vb.append((c[0]+rx*kk*math.cos(ph)*math.cos(th), c[1]+rx*kk*math.cos(ph)*math.sin(th), c[2]+rx*0.55*kk*math.sin(ph)))
        Vb.append((c[0], c[1], c[2]+rx*0.55))
        Fb = [(0, 1+(i+1) % seg, 1+i) for i in range(seg)]
        for j in range(rings-2):
            a, b = 1+j*seg, 1+(j+1)*seg
            Fb += [(a+i, a+(i+1) % seg, b+(i+1) % seg, b+i) for i in range(seg)]
        top = len(Vb)-1; a = 1+(rings-2)*seg
        Fb += [(a+i, a+(i+1) % seg, top) for i in range(seg)]
        gs.add("烟" if k > 3 else "烟深", (Vb, Fb))
    return gf, gs


def build_all():
    return {"船体": build_hull(), "牛皮覆背": build_cover(), "薪草_油瓮_帷幕": build_cargo(),
            "帆_牙旗_梢": build_rig(), "走舸": build_skiff()}


COLORS = dict(_ns["COLORS"])
COLORS.update({
    "帷幕": (0.30, 0.09, 0.06),
    "牛皮": (0.62, 0.49, 0.34), "牛皮2": (0.57, 0.44, 0.30), "缝线": (0.20, 0.15, 0.10), "孔": (0.03, 0.025, 0.02),
    "薪草": (0.50, 0.40, 0.24), "芦苇": (0.70, 0.62, 0.38), "草绳": (0.45, 0.36, 0.22), "油渍": (0.10, 0.08, 0.05),
    "布帆": (0.76, 0.70, 0.56), "火外": (1.0, 0.38, 0.06), "火内": (1.0, 0.82, 0.30), "烟": (0.30, 0.29, 0.29), "烟深": (0.12, 0.11, 0.11),
})


def run():
    import bpy, bmesh
    from mathutils import Vector

    T0 = time.time(); logl = []

    def LOG(s):
        logl.append("[%5.1fs] %s" % (time.time()-T0, s)); print(logl[-1])

    os.makedirs(OUT + "renders/", exist_ok=True)
    for f in os.listdir(OUT + "renders/"):
        if f.endswith(".png"):
            os.remove(OUT + "renders/" + f)
    bak = MASTER.replace(".blend", "_建蒙冲前备份.blend")
    if not os.path.isfile(bak):
        shutil.copy2(MASTER, bak); LOG("已备份总场景 → %s" % os.path.basename(bak))
    bpy.ops.wm.open_mainfile(filepath=MASTER, load_ui=False)
    sc = bpy.data.scenes.get("楼溯_第1章_巴丘瞭望_总场景") or bpy.data.scenes[0]
    win = bpy.context.window_manager.windows[0]; win.scene = sc

    for nm in [c.name for c in bpy.data.collections if c.name.startswith(AID) or c.name == "08_蒙冲_火船版"]:
        c = bpy.data.collections[nm]
        for o in list(c.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(c)
    for o in [o for o in bpy.data.objects if o.name.startswith(("CAM_10_蒙冲", "蒙冲_"))]:
        bpy.data.objects.remove(o, do_unlink=True)
    for nm in [s.name for s in bpy.data.scenes if s.name.startswith("蒙冲_单体")]:
        bpy.data.scenes.remove(bpy.data.scenes[nm])

    mats = {}
    for k, rgb in COLORS.items():
        nm = "蒙冲_" + k
        m = bpy.data.materials.get(nm) or bpy.data.materials.new(nm)
        m.diffuse_color = (*rgb, 1)
        try:
            m.use_nodes = True
            b = m.node_tree.nodes.get("Principled BSDF")
            b.inputs["Base Color"].default_value = (*rgb, 1)
            b.inputs["Roughness"].default_value = 0.9
            if k in ("火外", "火内"):
                b.inputs["Emission Color"].default_value = (*rgb, 1); b.inputs["Emission Strength"].default_value = 6.0 if k == "火内" else 3.5
            if k in ("烟", "烟深"):
                b.inputs["Alpha"].default_value = 0.55
        except Exception:
            pass
        mats[k] = m

    def mk(name, g, col):
        me = bpy.data.meshes.new(name); V, F, idx = [], [], []
        for mi, (mat, (gv, gf)) in enumerate(g.g.items()):
            o = len(V); V += gv; F += [tuple(i+o for i in f) for f in gf]; idx += [mi]*len(gf)
            me.materials.append(mats[mat])
        me.from_pydata(V, [], F); me.validate()
        for p, mi in zip(me.polygons, idx):
            p.material_index = mi
        bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new(name, me); col.objects.link(ob)
        LOG("%-18s %6d 面" % (name, len(me.polygons)))
        return ob

    col = bpy.data.collections.new(NAME)
    for pname, g in build_all().items():
        mk(AID + "_" + pname, g, col)
    fcol = bpy.data.collections.new(FIRE)
    gf, gs = build_fire()
    mk(AID + "_火焰", gf, fcol); mk(AID + "_烟", gs, fcol)
    src = bpy.data.collections.get("_源_Blender套件") or sc.collection
    src.children.link(col); src.children.link(fcol)

    # ---- 单体场景：诈降态 / 点火态
    s2 = bpy.data.scenes.new("蒙冲_单体")
    s2.collection.children.link(col); s2.collection.children.link(fcol)
    W2 = bpy.data.worlds.new("蒙冲_天空"); W2.color = (0.70, 0.76, 0.82); s2.world = W2
    W3 = bpy.data.worlds.new("蒙冲_天空_火夜"); W3.color = (0.16, 0.13, 0.14)
    wm = bpy.data.meshes.new("蒙冲_水面")
    wm.from_pydata([(-80, -80, -0.02), (80, -80, -0.02), (80, 80, -0.02), (-80, 80, -0.02)], [], [(0, 1, 2, 3)])
    wmat = bpy.data.materials.get("座船_水面") or bpy.data.materials.new("蒙冲_水面"); wmat.diffuse_color = (0.30, 0.45, 0.52, 1)
    wm.materials.append(wmat); s2.collection.objects.link(bpy.data.objects.new("蒙冲_水面(仅预览)", wm))
    s2.render.engine = "BLENDER_WORKBENCH"
    try:
        sh = s2.display.shading
        sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_cavity = True; sh.cavity_type = "BOTH"
        sh.show_object_outline = True; sh.show_shadows = True; sh.background_type = "WORLD"
        s2.display.shadow_focus = 0.1; s2.display.light_direction = (0.35, 0.45, 0.82); s2.display.render_aa = "16"
    except Exception as e:
        LOG("shading %r" % (e,))
    s2.render.resolution_x, s2.render.resolution_y = 1600, 900

    def cam(scene, nm, loc, tgt, lens=35, ortho=None, colx=None):
        old = bpy.data.objects.get("CAM_" + nm)
        if old:
            bpy.data.objects.remove(old, do_unlink=True)
        cd = bpy.data.cameras.new("CAM_" + nm); cd.lens = lens; cd.clip_start = 0.1; cd.clip_end = 4000
        if ortho:
            cd.type = "ORTHO"; cd.ortho_scale = ortho
        co = bpy.data.objects.new("CAM_" + nm, cd); co.name = "CAM_" + nm; (colx or scene.collection).objects.link(co); co.location = loc
        co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        return co

    views = [("蒙冲01_诈降态_船头四分之三", (22, 15, 8), (0, 0, 3.0), 35, None, False),
             ("蒙冲02_点火态_船头四分之三", (24, 17, 9), (-1, 0, 4.5), 32, None, True),
             ("蒙冲03_左舷侧视", (0, 50, 4.5), (0, 0, 4.5), 50, 30.0, False),
             ("蒙冲04_俯视", (0, 0, 50), (0, 0, 0), 50, 30.0, False),
             ("蒙冲05_船尾与走舸", (-26, -12, 7), (-11, 0, 1.5), 32, None, False),
             ("蒙冲06_覆背细部_弩窗与缝线", (2.5, 6.5, 3.6), (0, 1.0, 2.4), 30, None, False),
             ("蒙冲07_点火态_侧后", (-18, 26, 10), (0, 0, 5), 32, None, True)]
    win.scene = s2
    for nm, loc, tgt, lens, ortho, fire in views:
        co = cam(s2, nm, loc, tgt, lens, ortho)
        if nm.startswith("蒙冲01"):
            s2.camera = co
    s2.world = W2
    try:
        obs = list(col.objects) + list(fcol.objects)
        with bpy.context.temp_override(window=win, scene=s2, selected_objects=obs, active_object=obs[0]):
            bpy.ops.export_scene.fbx(filepath=OUT + NAME + ".fbx", use_selection=True, object_types={"MESH"},
                                     apply_unit_scale=True, axis_forward="-Z", axis_up="Y", mesh_smooth_type="FACE")
        LOG("FBX 已导出")
    except Exception as e:
        LOG("FBX 导出失败 %r" % (e,))
    W3.use_fake_user = True
    bpy.data.libraries.write(OUT + "蒙冲_火船版.blend", {s2, W2, W3}, fake_user=False, compress=True)
    LOG("单体 blend 已写出")

    # ---- 总场景：湖面上，船身 + 火焰两套实例（火焰可单独隐藏）
    win.scene = sc
    pc = bpy.data.collections.new("08_蒙冲_火船版")
    (bpy.data.collections.get("01_Blender直接搭建") or sc.collection).children.link(pc)
    x, y, rz = PLACE
    for nm, c in (("蒙冲_" + AID, col), ("蒙冲_" + AID + "_火焰与烟(可关)", fcol)):
        e = bpy.data.objects.new(nm, None); e.instance_type = "COLLECTION"; e.instance_collection = c
        e.location = (x, y, 0.0); e.rotation_euler = (0, 0, math.radians(rz)); e.empty_display_size = 2.5
        pc.objects.link(e)
    camcol = bpy.data.collections.get("04_相机") or sc.collection
    a = math.radians(rz)
    def w(px, py, pz):
        return (x + px*math.cos(a) - py*math.sin(a), y + px*math.sin(a) + py*math.cos(a), pz)
    c10 = cam(sc, "10_蒙冲_火船版_湖面", w(26, 20, 10), w(-1, 0, 4.5), 30, None, camcol)
    c0 = [o for o in camcol.objects if o.name.startswith("CAM_01")]
    if c0:
        sc.camera = c0[0]
    for co in [o for o in s2.objects if o.type == "CAMERA" or o.name.startswith("蒙冲_水面")]:
        bpy.data.objects.remove(co, do_unlink=True)
    bpy.data.scenes.remove(s2)
    for o in [o for o in bpy.data.objects if o.type == "CAMERA" and not o.users_scene]:
        bpy.data.objects.remove(o, do_unlink=True)
    for d in [d for d in bpy.data.cameras if d.users == 0]:
        bpy.data.cameras.remove(d)
    for o in [o for o in bpy.data.objects if o.type == "CAMERA" and o.name[-4:-3] == "." and o.name[-3:].isdigit()]:
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.wm.save_as_mainfile(filepath=MASTER, compress=True)
    LOG("总场景已保存")
    with open(REPO + "01_总场景/布局表.csv", "a", encoding="utf-8-sig") as fh:
        fh.write("08_蒙冲_火船版,蒙冲_%s,%s,%.2f,%.2f,0.00,%.0f\n" % (AID, NAME, x, y, rz))
    with open(OUT + "构建日志.txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(logl) + "\n")
    # ---- 渲染改在后台 Blender 进程里做（控制台里连续调用渲染会被合并成一次）
    if RENDER:
        import subprocess, glob
        for f in glob.glob(REPO + "01_总场景/renders/0[89]_鲁肃座船*.png") + glob.glob(REPO + "01_总场景/renders/10_蒙冲*.png"):
            os.remove(f)
        rv = REPO + "01_总场景/render_views.py"
        jobs = [(OUT + "蒙冲_火船版.blend", OUT + "renders", "ALL"),
                (REPO + "02_Blender直接搭建/07_鲁肃座船/鲁肃座船.blend", REPO + "02_Blender直接搭建/07_鲁肃座船/renders", "ALL"),
                (MASTER, REPO + "01_总场景/renders", "08_鲁肃座船,09_鲁肃座船,10_蒙冲")]
        for f, o, p in jobs:
            r = subprocess.run([bpy.app.binary_path, "-b", f, "--python", rv, "--", o, p], capture_output=True, text=True, encoding="utf-8", errors="replace")
            line = [l for l in r.stdout.splitlines() if l.startswith("RENDERED")]
            LOG("后台渲染 %s → %s" % (os.path.basename(f), line[0] if line else ("失败 " + r.stderr[-300:])))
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
        f, s = build_fire(); print("fire", f.nf(), "smoke", s.nf(), "total ship", tot)
