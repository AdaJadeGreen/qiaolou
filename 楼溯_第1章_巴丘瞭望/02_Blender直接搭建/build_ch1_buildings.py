# -*- coding: utf-8 -*-
"""
《楼·溯》第1章 · 第一批B：建筑场景四处（按《第1章 建模资产总表》编号）

  CH01-ARC-08 柴桑军府：书斋、厅堂、廊庑（主院东西庑、书斋院南北庑，汉式围合庭院）（另含后堂、院墙与门、庭中枯树、江岸小码头）
             厅堂木构沿用 build_sunquan_set.build_hall（四阿顶、一斗三升），陈设改用第一批A的道具重排；
             状态件（默认隐藏）：奏案劈裂（Q3-03 之后）、素帷（200 年孙策丧期）。
             厅堂同时作吴郡府、京城厅堂复用。
  CH01-ARC-09 鲁家庄园（东城）：院墙、门楼、正堂、东西厢、院中两座囷（新、旧）、井
  CH01-ARC-10 鲁母居处：小院、门，一堂二内的宅；室内陈设（QH-05 布置好）、庭中赐物陈列（QH-04）两组独立件
  CH01-ARC-11 曹军北岸营寨：岸坡、木栅、营门、望楼、军帐、中军帐、黑旗、栈桥、首尾相接的船阵（铁索与跳板）
             燃烧态：火焰与烟单独成集合 CH01-ARC-11_火焰与烟（相机名含"燃烧态"时自动打开，换夜色世界）

形制：汉代夯土院墙（瓦檐压顶）、悬山 / 四阿屋顶、一斗二升；无三层楼、无盔顶。
每处一个 .blend、按建筑分组导出 FBX（物体带位置与朝向，可直接拼回场景），Workbench 后台渲染。
"""
import math, os, time, random

REPO = "C:/Users/pjwly/3D Objects/qiaolou_本地克隆/楼溯_第1章_巴丘瞭望/"
BASE = REPO + "02_Blender直接搭建/"
SQ = BASE + "build_sunquan_set.py"
PP = BASE + "build_ch1_props.py"
RENDER = True
ONLY = None            # 例如 {"ARC-11"} 只建一处

_here = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else ""


def _load(p, fb):
    ns = {"__name__": "lib"}
    p = p if os.path.isfile(p) else os.path.join(_here, fb)
    exec(compile(open(p, encoding="utf-8").read(), "lib", "exec"), ns)
    return ns


_sq = _load(SQ, "build_sunquan_set.py")
_pp = _load(PP, "build_ch1_props.py")
G, box, bar, tube, cylz, obox, prism_xz, torus = (_pp[k] for k in ("G", "box", "bar", "tube", "cylz", "obox", "prism_xz", "torus"))
vadd, vsub, vmul, vnorm, vcross, vlen = (_pp[k] for k in ("vadd", "vsub", "vmul", "vnorm", "vcross", "vlen"))

COLORS = dict(_sq["COLORS"]); COLORS.update(_pp["COLORS"])
COLORS.update({
    "夯土墙": (0.60, 0.50, 0.36), "墙帽": (0.28, 0.29, 0.30), "地坪": (0.56, 0.50, 0.40), "土路": (0.50, 0.42, 0.31),
    "草地": (0.42, 0.44, 0.28), "枯枝": (0.28, 0.22, 0.16), "树叶": (0.30, 0.40, 0.22), "水": (0.52, 0.58, 0.60),
    "帐布": (0.62, 0.57, 0.46), "帐布深": (0.40, 0.36, 0.28), "曹帐": (0.20, 0.20, 0.21),
    "火外": (1.0, 0.38, 0.06), "火内": (1.0, 0.82, 0.30), "烟": (0.42, 0.40, 0.39), "烟深": (0.20, 0.19, 0.19),
    "门板": (0.36, 0.25, 0.15), "井石": (0.48, 0.47, 0.44),
})
UVMAT = set(_pp["UVMAT"])


# ================================================================== 小工具
def xf(dst, src, dx=0.0, dy=0.0, dz=0.0, rz=0.0, s=1.0, remap=None):
    """把 src（G 或 {名: G}）旋转 rz 度、缩放 s、平移后并入 dst。"""
    if isinstance(src, dict):
        for v in src.values():
            xf(dst, v, dx, dy, dz, rz, s, remap)
        return dst
    c, sn = math.cos(math.radians(rz)), math.sin(math.radians(rz))
    for mat, (V, F) in src.g.items():
        V2 = [(dx + s*(x*c - y*sn), dy + s*(x*sn + y*c), dz + s*z) for (x, y, z) in V]
        dst.add((remap or {}).get(mat, mat), (V2, F))
    return dst


def rot(x, y, rz):
    c, s = math.cos(math.radians(rz)), math.sin(math.radians(rz))
    return x*c - y*s, x*s + y*c


def seg_box(g, mat, p0, p1, z0, z1, t):
    """水平线段上的直墙（p0→p1，厚 t，z0..z1）。"""
    d = (p1[0]-p0[0], p1[1]-p0[1]); L = math.hypot(*d)
    if L < 1e-4 or z1 - z0 < 1e-4:
        return
    ax = (d[0]/L, d[1]/L, 0); ay = (-ax[1], ax[0], 0)
    g.add(mat, obox(((p0[0]+p1[0])/2, (p0[1]+p1[1])/2, (z0+z1)/2), ax, ay, (0, 0, 1), L/2, t/2, (z1-z0)/2))


def wall_holes(g, mat, p0, p1, z0, z1, t, holes=(), bars=None):
    """带洞口的墙：holes=[(s0, s1, zb, zt, kind)]，s 沿 p0→p1 计米；kind='win' 时加直棂。"""
    d = (p1[0]-p0[0], p1[1]-p0[1]); L = math.hypot(*d); u = (d[0]/L, d[1]/L)
    P = lambda s: (p0[0]+u[0]*s, p0[1]+u[1]*s)
    s = 0.0
    for (a, b, zb, zt, kind) in sorted(holes):
        seg_box(g, mat, P(s), P(a), z0, z1, t)
        seg_box(g, mat, P(a), P(b), z0, zb, t)
        seg_box(g, mat, P(a), P(b), zt, z1, t)
        fr = "船板深"
        seg_box(g, fr, P(a), P(b), zt - 0.04, zt + 0.04, t + 0.04)              # 门楣 / 窗楣
        if zb > z0 + 0.01:
            seg_box(g, fr, P(a), P(b), zb - 0.04, zb + 0.04, t + 0.04)
        for e in (a, b):
            seg_box(g, fr, P(e - 0.05), P(e + 0.05), zb, zt, t + 0.04)
        if kind == "win":
            n = max(3, int((b - a)/0.11))
            for j in range(1, n):
                ss = a + (b - a)*j/n
                seg_box(g, fr, P(ss - 0.02), P(ss + 0.02), zb, zt, 0.05)
        s = b
    seg_box(g, mat, P(s), P(L), z0, z1, t)


def tri_gable(g, mat, x, y0, y1, z0, z1, t=0.16):
    """山尖（YZ 平面三角）沿 X 挤出 t。"""
    ym = (y0 + y1)/2
    V = []
    for xx in (x - t/2, x + t/2):
        V += [(xx, y0, z0), (xx, y1, z0), (xx, ym, z1)]
    g.add(mat, (V, [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]))


def slab(g, mat, pts, th):
    """任意四边形 / 三角形面片，向下加厚 th。"""
    n = len(pts)
    V = list(pts) + [(p[0], p[1], p[2]-th) for p in pts]
    F = [tuple(range(n)), tuple(range(n, 2*n))[::-1]] + [(i, n+i, n+(i+1) % n, (i+1) % n) for i in range(n)]
    g.add(mat, (V, F))


# ================================================================== 屋顶
def roof_gable(g, W, D, ze, rise, mat="瓦", over_x=0.7, over_y=0.9, ribs=True, ridge_mat="瓦深"):
    """悬山：脊沿 X，前后两坡，山面出际 over_x。"""
    ex, hy = W/2 + over_x, D/2
    k = rise/hy; ey = hy + over_y; zeave = ze - over_y*k; zr = ze + rise
    th = 0.32 if mat.startswith("茅") else 0.14
    for sg in (-1, 1):
        slab(g, mat, [(-ex, sg*ey, zeave), (ex, sg*ey, zeave), (ex, 0, zr), (-ex, 0, zr)][::(1 if sg < 0 else -1)], th)
    if ribs and not mat.startswith("茅"):
        n = int(2*ex/0.34)
        for i in range(n+1):
            x = -ex + 2*ex*i/n
            for sg in (-1, 1):
                g.add(mat, tube((x, sg*ey, zeave+0.05), (x, 0, zr+0.05), 0.07, 5))
                g.add(ridge_mat, tube((x, sg*(ey+0.005), zeave+0.05), (x, sg*(ey+0.03), zeave+0.05), 0.08, 6))
        g.add(ridge_mat, bar((-ex-0.1, 0, zr+0.12), (ex+0.1, 0, zr+0.12), 0.34, 0.32))
        for sx in (-1, 1):
            g.add(ridge_mat, box((sx*(ex+0.05), 0, zr+0.34), (0.34, 0.38, 0.42)))
            for sg in (-1, 1):                                                         # 垂脊（排山）
                g.add(ridge_mat, bar((sx*ex, sg*ey, zeave+0.12), (sx*ex, 0, zr+0.12), 0.2, 0.2))
    else:
        g.add(mat, tube((-ex, 0, zr+0.06), (ex, 0, zr+0.06), 0.22, 8))
        for i in range(int(2*ex/0.9)+1):                                               # 压脊横木
            x = -ex + 0.3 + 0.9*i
            if x < ex:
                g.add("木深", bar((x, -0.45, zr-0.05), (x, 0.45, zr-0.05), 0.06, 0.06))
    for sx in (-1, 1):                                                                 # 博风板
        for sg in (-1, 1):
            g.add("船板深", bar((sx*(ex+0.02), sg*ey, zeave-0.05), (sx*(ex+0.02), 0, zr-0.05), 0.05, 0.28))
    return zr


def roof_hip(g, W, D, ze, rise, mat="瓦", over=0.9, ribs=True, ridge_mat="瓦深"):
    """四阿：脊沿 X。"""
    ex, ey = W/2 + over, D/2 + over
    k = rise/(D/2); zeave = ze - over*k; zr = ze + rise
    rx = max(0.4, ex - ey)
    A, B, C, Dd = (-ex, -ey, zeave), (ex, -ey, zeave), (ex, ey, zeave), (-ex, ey, zeave)
    R0, R1 = (-rx, 0, zr), (rx, 0, zr)
    for pl in ((A, B, R1, R0), (C, Dd, R0, R1), (B, C, R1), (Dd, A, R0)):
        slab(g, mat, list(pl), 0.14)
    if ribs:
        n = int(2*ex/0.34)
        for i in range(n+1):
            x = -ex + 2*ex*i/n
            for sg in (-1, 1):
                if abs(x) <= rx:
                    top = (x, 0, zr)
                else:
                    f = (abs(x)-rx)/(ex-rx); top = (x, sg*ey*f, zeave + (zr-zeave)*(1-f))
                g.add(mat, tube((x, sg*ey, zeave+0.05), (top[0], top[1], top[2]+0.05), 0.07, 5))
                g.add(ridge_mat, tube((x, sg*(ey+0.005), zeave+0.05), (x, sg*(ey+0.03), zeave+0.05), 0.08, 6))
    g.add(ridge_mat, bar((-rx-0.25, 0, zr+0.1), (rx+0.25, 0, zr+0.1), 0.32, 0.3))
    for sx in (-1, 1):
        g.add(ridge_mat, box((sx*(rx+0.3), 0, zr+0.3), (0.34, 0.38, 0.4)))
        for sg in (-1, 1):
            g.add(ridge_mat, bar((sx*rx, 0, zr+0.08), (sx*ex, sg*ey, zeave+0.08), 0.22, 0.22))
    return zr


def fang_chu(g, x, y, z, s=0.48, mat="石础"):
    """方形础石：下大上小两层（汉代础石多为方形，不用后世的圆鼓础）。"""
    g.add(mat, box((x, y, z + 0.04), (s, s, 0.08)))
    g.add(mat, box((x, y, z + 0.095), (s*0.74, s*0.74, 0.03)))


# ================================================================== 汉式单体房屋
def han_house(W, D, H=3.2, base=0.6, roof="gable", roofmat="瓦", bays=3, front="door", wall="白壁", col="朱柱",
              partition=False, side_win=(False, False), rise=None, steps=True):
    """局部坐标：中心在原点，前檐朝 -Y。返回 {台基, 木构, 墙门窗, 屋顶}，地面高 = base。"""
    P = {}
    z0 = base
    g = G()                                                           # 台基
    g.add("夯土", box((0, 0, base/2), (W+1.2, D+1.2, base)))
    for (cx, cy, sx, sy) in ((0, -(D+1.2)/2, W+1.3, 0.14), (0, (D+1.2)/2, W+1.3, 0.14), (-(W+1.2)/2, 0, 0.14, D+1.2), ((W+1.2)/2, 0, 0.14, D+1.2)):
        g.add("船板深", box((cx, cy, base-0.04), (sx, sy, 0.08)))
    if steps and base > 0.15:
        n = max(2, int(round(base/0.16)))
        for i in range(n):
            g.add("夯土", box((0, -(D+1.2)/2 - 0.3*(n-i) + 0.15, (i+0.5)*base/n), (1.8, 0.3, base/n)))
    g.add("地板", box((0, 0, z0+0.02), (W, D, 0.04)))
    P["台基"] = g

    g = G()                                                           # 木构
    xs = [-W/2 + W*i/bays for i in range(bays+1)]
    hc = H
    posts = [(x, y) for x in xs for y in (-D/2, D/2)]
    if D > 5.5:                                                       # 山墙中柱（开窗一侧不设，免得窗洞落在柱上）
        posts += [(x, 0) for x, sw in ((-W/2, side_win[0]), (W/2, side_win[1])) if not sw]
    for (x, y) in posts:
        fang_chu(g, x, y, z0, 0.5)
        g.add(col, cylz((x, y, z0+0.11), 0.15, hc-0.11, 10, 0.135))
        g.add("黑漆", box((x, y, z0+hc+0.08), (0.34, 0.34, 0.16)))         # 栌斗
        if abs(y) > 0.1:                                                       # 一斗二升（前后檐）
            g.add("船板浅", box((x, y, z0+hc+0.24), (0.95, 0.13, 0.14)))
            for d in (-0.38, 0.38):
                g.add("黑漆", box((x+d, y, z0+hc+0.36), (0.2, 0.2, 0.12)))
    for y in (-D/2, D/2):
        g.add(col, box((0, y, z0+hc-0.12), (W, 0.16, 0.24)))
        g.add("船板深", box((0, y, z0+hc+0.5), (W+0.6, 0.18, 0.18)))
    for x in xs:
        g.add("船板深", box((x, 0, z0+hc+0.62), (0.2, D+0.4, 0.26)))
        if roof == "gable":                                                   # 叉手、蜀柱
            g.add("船板深", box((x, 0, z0+hc+0.62+(rise or D*0.3)*0.5), (0.14, 0.14, (rise or D*0.3))))
    P["木构"] = g

    g = G(); zt = z0 + hc - 0.24                                      # 墙门窗
    t = 0.2
    # 后墙
    wall_holes(g, wall, (-W/2, D/2), (W/2, D/2), z0, zt, t)
    # 山墙
    for sx, sw in ((-1, side_win[0]), (1, side_win[1])):
        holes = [(D/2 - 1.1, D/2 + 1.1, z0+1.0, z0+2.3, "win")] if sw else []
        wall_holes(g, wall, (sx*W/2, -D/2), (sx*W/2, D/2), z0, zt, t, holes)
    # 前檐
    bw = W/bays
    if front == "open":
        for i in range(bays):
            a, b = xs[i], xs[i+1]
            if i in (0, bays-1):
                wall_holes(g, wall, (a, -D/2), (b, -D/2), z0, zt, t, [(0.35, bw-0.35, z0+0.9, z0+2.3, "win")])
            else:
                g.add("帷幕", tube((a+0.2, -D/2-0.12, zt-0.2), (b-0.2, -D/2-0.12, zt-0.2), 0.11, 10))
    else:
        for i in range(bays):
            a, b = xs[i], xs[i+1]
            mid = i == bays//2
            if mid:
                dw = min(1.7, bw-0.6)
                wall_holes(g, wall, (a, -D/2), (b, -D/2), z0, zt, t, [((bw-dw)/2, (bw+dw)/2, z0, z0+2.25, "door")])
                for sg in (-1, 1):                                                    # 门扇（内开）
                    hx = (a+b)/2 + sg*dw/2
                    ang = math.radians(90 + sg*20)
                    ax = (-sg*math.cos(math.radians(70)), math.sin(math.radians(70)), 0)
                    cx, cy = hx + ax[0]*dw/4, -D/2 + ax[1]*dw/4
                    g.add("门板", obox((cx, cy, z0+1.1), ax, (-ax[1], ax[0], 0), (0, 0, 1), dw/4, 0.03, 1.1))
            else:
                wall_holes(g, wall, (a, -D/2), (b, -D/2), z0, zt, t, [(0.45, bw-0.45, z0+1.0, z0+2.2, "win")])
    if partition:                                                       # 一堂二内：后部隔墙 + 中间分隔
        yp = D/2 - D*0.42
        wall_holes(g, wall, (-W/2, yp), (W/2, yp), z0, zt, 0.14, [(W*0.25-0.5, W*0.25+0.5, z0, z0+2.1, "door"), (W*0.75-0.5, W*0.75+0.5, z0, z0+2.1, "door")])
        seg_box(g, wall, (0, yp), (0, D/2), z0, zt, 0.14)
    P["墙门窗"] = g

    g = G(); ze = z0 + hc + 0.62
    r = rise or D*0.3
    if roof == "gable":
        for sx in (-1, 1):
            tri_gable(g, wall, sx*W/2, -D/2-0.05, D/2+0.05, ze-0.2, ze+r-0.15)
        roof_gable(g, W, D, ze, r, roofmat)
    else:
        roof_hip(g, W, D, ze, r, roofmat)
    for x in (-W/2, W/2):                                                         # 山面封檐
        g.add(wall, box((x, 0, ze-0.25), (0.2, D, 0.5)))
    for y in (-D/2, D/2):
        g.add(wall, box((0, y, ze-0.25), (W, 0.2, 0.5)))
    P["屋顶"] = g
    return P


# ================================================================== 院墙、门、廊、树
def yard_wall(g, p0, p1, h=2.6, t=0.6, gaps=()):
    """夯土院墙 + 瓦檐压顶。gaps=[(s0,s1)] 沿 p0→p1 计米。"""
    d = (p1[0]-p0[0], p1[1]-p0[1]); L = math.hypot(*d); u = (d[0]/L, d[1]/L)
    P = lambda s: (p0[0]+u[0]*s, p0[1]+u[1]*s)
    cuts = [0.0]
    for (a, b) in sorted(gaps):
        cuts += [a, b]
    cuts.append(L)
    for i in range(0, len(cuts), 2):
        a, b = cuts[i], cuts[i+1]
        if b - a < 0.05:
            continue
        seg_box(g, "夯土墙", P(a), P(b), 0, h, t)
        for zz in [0.15 + 0.16*k for k in range(int(h/0.16))]:
            for sg in (-1, 1):
                q0 = (P(a)[0] - u[1]*sg*(t/2+0.004), P(a)[1] + u[0]*sg*(t/2+0.004))
                q1 = (P(b)[0] - u[1]*sg*(t/2+0.004), P(b)[1] + u[0]*sg*(t/2+0.004))
                seg_box(g, "夯层", q0, q1, zz, zz+0.015, 0.006)
        # 瓦檐压顶：两坡
        ax = (u[0], u[1], 0); ay = (-u[1], u[0], 0)
        c = ((P(a)[0]+P(b)[0])/2, (P(a)[1]+P(b)[1])/2)
        for sg in (-1, 1):
            tilt = math.radians(28)
            ayt = (ay[0]*sg*math.cos(tilt), ay[1]*sg*math.cos(tilt), -math.sin(tilt))
            azt = vcross(ax, ayt)
            if azt[2] < 0:
                azt = vmul(azt, -1)
            cc = (c[0] + ay[0]*sg*(t*0.42), c[1] + ay[1]*sg*(t*0.42), h + 0.12)
            g.add("墙帽", obox(cc, ax, ayt, azt, (b-a)/2 + 0.1, t*0.5, 0.05))
        g.add("瓦深", obox((c[0], c[1], h + 0.27), ax, ay, (0, 0, 1), (b-a)/2 + 0.12, 0.12, 0.08))


def gatehouse(W=4.6, D=3.0, H=3.2, roofmat="瓦", leaves_open=True):
    """门楼：两侧夯土垛 + 门框 + 悬山小顶，局部坐标门洞沿 X，外侧 -Y。"""
    g = G()
    for sx in (-1, 1):
        g.add("夯土墙", box((sx*(W/2+0.5), 0, H/2), (1.0, D*0.8, H)))
        g.add("朱柱", cylz((sx*(W/2-0.12), -D/2+0.3, 0), 0.16, H, 10))
        g.add("朱柱", cylz((sx*(W/2-0.12), D/2-0.3, 0), 0.16, H, 10))
    g.add("朱柱", box((0, -D/2+0.3, H-0.15), (W, 0.2, 0.3)))
    g.add("朱柱", box((0, D/2-0.3, H-0.15), (W, 0.2, 0.3)))
    g.add("船板深", box((0, 0, 0.06), (W-0.3, 0.3, 0.12)))                       # 门槛
    lw = (W-0.4)/2
    for sg in (-1, 1):
        if leaves_open:
            g.add("门板", box((sg*(W/2-0.25), 0.3+lw/2, 1.35), (0.07, lw, 2.6)))
        else:
            g.add("门板", box((sg*lw/2, 0, 1.35), (lw, 0.07, 2.6)))
        for k in range(4):                                                         # 门钉
            for j in range(3):
                if leaves_open:
                    g.add("铜", box((sg*(W/2-0.29), 0.3+0.25+j*0.6*lw/2, 0.6+k*0.55), (0.02, 0.05, 0.05)))
    zr = roof_gable(g, W+1.6, D, H+0.1, 1.0, roofmat, over_x=0.4, over_y=0.7)
    for sx in (-1, 1):
        tri_gable(g, "夯土墙", sx*(W/2+0.8), -D/2, D/2, H, H+1.0)
    return g


def corridor(g, a, b, w=2.4, h=2.7, base=0.3, step=3.0, roofmat="瓦"):
    """（旧）独立双排柱游廊——明清园林做法，汉式军府已不用，保留函数只为兼容旧脚本。"""
    wu(g, a, b, depth=w, h=h, base=base, step=step, roofmat=roofmat, open_left=True)


def wu(g, a, b, depth=3.2, h=2.7, base=0.35, step=3.0, roofmat="瓦", open_left=True, doors=(), wall="白壁"):
    """庑：围合庭院的廊屋。a→b 沿 X 或 Y；背面是实墙（院子的边界），向庭院一面敞开成柱廊。
    open_left：沿 a→b 前进方向，左手一侧向庭院敞开。doors=[(s0, s1)] 背墙门洞，s 从 a 起计米。
    前檐柱：方础、栌斗、一斗二升承檐檩；屋顶两坡悬山，两端山尖封白壁。"""
    dx, dy = b[0]-a[0], b[1]-a[1]
    L = math.hypot(dx, dy); rz = math.degrees(math.atan2(dy, dx))
    f = 1 if open_left else -1                       # 局部 +Y 为前进方向左手
    yf, yb = f*(depth/2 - 0.25), -f*(depth/2 - 0.2)  # 前檐柱列、背墙中线
    loc = G()
    loc.add("夯土", box((L/2, 0, base/2), (L+0.3, depth+0.5, base)))
    for (cy, sy) in ((f*(depth/2+0.25), 0.12),):       # 台明压边（前沿）
        loc.add("船板深", box((L/2, cy, base-0.03), (L+0.3, sy, 0.06)))
    loc.add("地板", box((L/2, 0, base+0.02), (L, depth, 0.04)))
    zt = base + h
    # 背墙（院界），带门洞
    holes = [(s0, s1, base, base+2.3, "door") for (s0, s1) in doors]
    wall_holes(loc, wall, (0, yb), (L, yb), base, zt+0.3, 0.3, holes)
    for (s0, s1) in doors:                                                     # 门框
        for sx in (s0, s1):
            loc.add("朱柱", box((sx, yb, base+1.15), (0.12, 0.34, 2.3)))
        loc.add("朱柱", box(((s0+s1)/2, yb, base+2.36), (s1-s0+0.24, 0.34, 0.12)))
    # 前檐柱列：方础 + 柱 + 栌斗 + 一斗二升
    n = max(1, int(round(L/step)))
    for i in range(n+1):
        x = L*i/n
        fang_chu(loc, x, yf, base, 0.42)
        loc.add("朱柱", cylz((x, yf, base+0.11), 0.12, h-0.11, 10, 0.11))
        loc.add("黑漆", box((x, yf, zt+0.07), (0.28, 0.28, 0.14)))                     # 栌斗
        loc.add("船板浅", box((x, yf, zt+0.2), (0.86, 0.12, 0.12)))                    # 拱（顺檐）
        for d in (-0.33, 0.33):
            loc.add("黑漆", box((x+d, yf, zt+0.31), (0.16, 0.16, 0.1)))                 # 二升
        loc.add("船板深", box((x, (yf+yb)/2, zt+0.42), (0.16, abs(yf-yb)+0.3, 0.2)))  # 梁：前檐柱 → 背墙
    loc.add("朱柱", box((L/2, yf, zt-0.1), (L, 0.14, 0.2)))                             # 阑额
    loc.add("船板深", box((L/2, yf, zt+0.42), (L+0.4, 0.16, 0.16)))                     # 檐檩
    loc.add("船板深", box((L/2, yb, zt+0.42), (L+0.4, 0.16, 0.16)))
    sub = G()
    zr = roof_gable(sub, L, depth, zt+0.55, 0.85, roofmat, over_x=0.3, over_y=0.55)
    for sx in (-1, 1):                                                         # 山尖封白壁
        tri_gable(sub, wall, sx*L/2, -depth/2, depth/2, zt+0.5, zr-0.12)
    xf(loc, sub, L/2, 0, 0, 0)
    xf(g, loc, a[0], a[1], 0, rz)


def tree(g, x, y, h, rng, leaves=False):
    """树：主干 + 两级分枝；leaves=True 时加几团树冠。"""
    top = (x + rng.uniform(-0.3, 0.3), y + rng.uniform(-0.3, 0.3), h*0.55)
    g.add("枯枝", tube((x, y, 0), top, 0.22, 8, 0.14))
    tips = []
    for i in range(5):
        a = 2*math.pi*i/5 + rng.uniform(-0.3, 0.3)
        e = (top[0] + math.cos(a)*h*0.28, top[1] + math.sin(a)*h*0.28, top[2] + h*rng.uniform(0.22, 0.4))
        g.add("枯枝", tube(top, e, 0.11, 6, 0.05)); tips.append(e)
        for j in range(3):
            b = a + rng.uniform(-0.9, 0.9)
            e2 = (e[0] + math.cos(b)*h*0.14, e[1] + math.sin(b)*h*0.14, e[2] + h*rng.uniform(0.04, 0.16))
            g.add("枯枝", tube(e, e2, 0.045, 5, 0.012)); tips.append(e2)
    if leaves:
        for p in tips[::3]:
            r = h*0.17
            g.add("树叶", tube((p[0], p[1], p[2]-r*0.6), (p[0], p[1], p[2]+r*0.6), r, 8, r*0.55))


def well(g, x, y):
    g.add("井石", cylz((x, y, 0), 0.75, 0.6, 14, 0.75))
    g.add("孔", cylz((x, y, 0.6), 0.5, 0.005, 14))
    for sx in (-1, 1):
        g.add("木深", box((x+sx*0.95, y, 1.0), (0.12, 0.12, 2.0)))
    g.add("木深", tube((x-0.95, y, 1.75), (x+0.95, y, 1.75), 0.07, 8))
    g.add("绳", tube((x, y, 1.75), (x, y, 0.9), 0.012, 4))
    g.add("木", cylz((x, y, 0.65), 0.13, 0.25, 8, 0.15))


def ground(g, mat, x0, y0, x1, y1, z=0.0):
    g.add(mat, ([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2, 3)]))


def path_strip(g, pts, w=2.4, z=0.012, mat="土路"):
    for a, b in zip(pts, pts[1:]):
        seg_box(g, mat, a, b, z-0.01, z, w)


def big_table(g, x, y, z=0.0, rz=0.0):
    """放帛图用的大案（1.9×1.3，面高 0.30）。"""
    t = G()
    t.add("漆黑", box((0, 0, 0.28), (1.9, 1.3, 0.04)))
    t.add("漆朱", box((0, 0, 0.301), (1.8, 1.2, 0.003)))
    for sx in (-0.85, 0.85):
        for sy in (-0.55, 0.55):
            t.add("漆黑", box((sx, sy, 0.13), (0.06, 0.06, 0.26)))
    xf(g, t, x, y, z, rz)


# 道具库（第一批A）
def PR(fn, key=None):
    d = _pp[fn]()
    return d if key is None else d[key]


# ================================================================== ARC-08 柴桑军府
def arc08():
    rng = random.Random(800)
    O = []        # (物体名, G, (x,y,z), rz, 分组, 状态件?)
    hall = _sq["build_hall"]()
    HX, HY = 0.0, 18.0
    for k in ("台基与阶", "木构_柱与斗拱", "墙门窗_帷幕", "四阿顶"):
        O.append(("厅堂_" + k, hall[k], (HX, HY, 0), 0, "厅堂", False))
    zf = 1.04
    # ---- 厅堂陈设（主座、奏案、帛图案、群臣两序、连枝灯）
    g = G()
    xf(g, PR("int08", "榻_二人"), 0, 3.4, zf)
    xf(g, PR("int04", "三扇折屏"), 0, 4.15, zf)
    xf(g, PR("int03", "凭几"), 0, 3.1, zf+0.26, 180)
    big_table(g, 0, 1.0, zf)
    xf(g, PR("prp10", "帛图_展开"), 0, 1.0, zf+0.305)
    for sx in (-1, 1):
        for i in range(4):
            y = 2.0 - i*1.55; x = sx*5.2
            xf(g, PR("int02", "坐席"), x, y, zf)
            xf(g, PR("int01", "低案"), x - sx*0.85, y, zf, 90)
        xf(g, PR("int06", "连枝铜灯"), sx*1.9, 3.0, zf)
    O.append(("厅堂_陈设", g, (HX, HY, 0), 0, "厅堂", False))
    g = G(); xf(g, PR("prp16", "奏案_完整"), 0, 2.45, zf); xf(g, PR("prp15"), 0.3, 2.45, zf+0.385, 8)
    O.append(("厅堂_奏案_完整与曹操来书", g, (HX, HY, 0), 0, "厅堂", False))
    g = G(); p16 = PR("prp16")
    xf(g, p16["奏案_劈裂_主体"], 0, 2.45, zf); xf(g, p16["奏案_劈裂_落角"], 0, 2.45, zf); xf(g, p16["环首刀与鞘"], -0.4, 2.0, zf, 20)
    O.append(("厅堂_奏案_劈裂(Q3-03后)", g, (HX, HY, 0), 0, "厅堂", True))
    g = G(); sw = PR("int05", "垂帷_素")
    for x in (-6.0, -3.0, 0.0, 3.0, 6.0):
        xf(g, sw, x, -4.25, zf)
    xf(g, sw, 0, 3.95, zf+0.02, 0, 1.0)
    O.append(("厅堂_素帷(200年丧期)", g, (HX, HY, 0), 0, "厅堂", True))

    # ---- 后堂（QH-03 合榻对坐）
    BX, BY = 0.0, 35.0
    hb = han_house(10, 6.5, 3.2, base=0.6, roof="gable", bays=3, front="door")
    for k, v in hb.items():
        O.append(("后堂_" + k, v, (BX, BY, 0), 0, "后堂", False))
    g = G(); zf2 = 0.64
    xf(g, PR("int02", "长席"), 0, 0.6, zf2, 0, 1.4)
    xf(g, PR("int08", "榻_二人"), 0, 1.4, zf2)
    xf(g, PR("int04", "三扇折屏"), 0, 2.45, zf2)
    xf(g, PR("int01", "漆案"), 0, 0.35, zf2)
    ep = PR("int09")
    xf(g, ep["耳杯与承盘"], 0.2, 0.35, zf2+0.335)
    xf(g, ep["酒樽"], 1.15, 0.4, zf2); xf(g, ep["勺"], 1.15, 0.05, zf2, 30)
    xf(g, PR("int06", "陶豆形灯"), -1.2, 0.8, zf2)
    O.append(("后堂_陈设", g, (BX, BY, 0), 0, "后堂", False))

    # ---- 书斋（清晨：低案帛图半卷、红绳简牍、签筒；南窗望江）
    SX, SY, SR = 17.0, 6.0, -90
    hs = han_house(9, 6, 3.2, base=0.8, roof="hip", bays=3, front="door", side_win=(False, True), rise=1.9)
    for k, v in hs.items():
        O.append(("书斋_" + k, v, (SX, SY, 0), SR, "书斋", False))
    g = G(); zf3 = 0.84
    xf(g, PR("int02", "长席"), 2.3, 0.4, zf3, 90, 1.25)
    big_table(g, 3.0, 0.4, zf3, 90)
    # 帛图、军报、签筒与木签、文具、书笥与典籍：改由 build_ch1_q1_desk.py 单独成件（可交互），这里不再并入陈设
    xf(g, PR("int03", "凭几"), 1.75, 0.4, zf3, 90)
    xf(g, PR("int04", "三扇折屏"), 1.0, 0.4, zf3, -90)
    xf(g, PR("int06", "陶豆形灯"), 3.1, 1.55, zf3)
    xf(g, PR("int01", "漆案"), -2.3, 2.3, zf3)
    sj = PR("prp12")
    for i, k in enumerate(("简牍_奏疏_卷", "简牍_奏疏_卷", "简牍_军令_卷", "简牍_奏疏_卷")):
        xf(g, sj[k], -2.75 + 0.28*i, 2.3, zf3+0.335, 90)
    xf(g, PR("int02", "卷席"), -3.6, -2.2, zf3, 0)
    O.append(("书斋_陈设", g, (SX, SY, 0), SR, "书斋", False))

    # ---- 廊庑：围合庭院（汉代宅院画像砖：厢房、长廊环列作墙，院中以廊分隔）
    #   主院东西庑：府门内到厅堂阶前；东庑背墙开门，通书斋院
    #   书斋院（东跨院）：北庑、南庑，西以主院东庑背墙为界，东以院墙为界；南庑背墙开院门，出门往东南侧门到江岸
    g = G()
    wu(g, (-8.5, -14.0), (-8.5, 10.0), open_left=False)                       # 西庑，向东敞开
    wu(g, (8.5, -14.0), (8.5, 10.0), open_left=True, doors=[(17.1, 18.9)])    # 东庑，向西敞开；背墙门通书斋院
    O.append(("主院东西庑", g, (0, 0, 0), 0, "廊庑", False))
    g = G()
    wu(g, (10.1, 13.6), (22.0, 13.6), open_left=False)                         # 书斋院北庑，向南敞开
    wu(g, (22.0, -1.6), (10.1, -1.6), open_left=False, doors=[(5.6, 7.8)])     # 书斋院南庑，向北敞开；背墙院门
    path_strip(g, [(15.3, -3.3), (15.3, -9.0), (22.0, -9.0), (22.0, -16.0)], 2.2)   # 院门 → 东南侧门
    path_strip(g, [(22.0, -16.0), (22.0, -31.0)], 2.2, z=0.005)
    O.append(("书斋院南北庑", g, (0, 0, 0), 0, "廊庑", False))

    # ---- 院墙、门、庭树
    g = G()
    yard_wall(g, (-22, -16), (22, -16), gaps=[(19.0, 25.0)])
    yard_wall(g, (22, -16), (22, 44)); yard_wall(g, (22, 44), (-22, 44)); yard_wall(g, (-22, 44), (-22, -16))
    yard_wall(g, (-22, 27), (22, 27), h=2.4, t=0.45, gaps=[(19.5, 24.5)])                   # 前后院隔墙
    O.append(("院墙", g, (0, 0, 0), 0, "院墙与门", False))
    O.append(("府门", gatehouse(5.0, 3.2, 3.4), (0, -16, 0), 0, "院墙与门", False))
    O.append(("中门", gatehouse(4.0, 2.4, 3.0), (0, 27, 0), 0, "院墙与门", False))
    g = G(); tree(g, -3.5, 2.0, 7.0, rng); tree(g, -15, 36, 6.0, rng)
    O.append(("庭中枯树", g, (0, 0, 0), 0, "院墙与门", False))

    # ---- 地坪、江岸与小码头
    g = G()
    ground(g, "地坪", -22, -16, 22, 44, 0.0)
    path_strip(g, [(0, -16), (0, 9.0)], 3.0)
    path_strip(g, [(0, -16), (0, -31)], 3.0, z=0.005)
    ground(g, "草地", -60, -31, 60, -16, -0.002); ground(g, "草地", -60, -16, -22, 60, -0.002); ground(g, "草地", 22, -16, 60, 60, -0.002); ground(g, "草地", -22, 44, 22, 60, -0.002)
    slab(g, "土路", [(-60, -31, 0.0), (60, -31, 0.0), (60, -36, -1.2), (-60, -36, -1.2)], 0.3)
    for i in range(14):                                                               # 小码头（木栈）
        y = -31.5 - i*0.6
        g.add("船板浅", box((0, y, 0.05), (2.4, 0.55, 0.08)))
    for y in (-32.0, -35.0, -38.0):
        for sx in (-1.1, 1.1):
            g.add("船板深", cylz((sx, y, -2.0), 0.12, 2.3, 8))
    for k in range(2):
        g.add("船板深", cylz((1.6, -38.5 + k*0.8, -1.5), 0.1, 2.3, 8))
    O.append(("地坪与江岸小码头", g, (0, 0, 0), 0, "地坪与江岸", False))
    water = [(-60, -36), (60, -36), (60, -80), (-60, -80)]

    views = [("01_鸟瞰", (-42, -58, 48), (2, 12, 0), 30),
             ("02_书斋_内景_晨_望江", (17.4, 4.8, 2.15), (17.3, 1.5, 1.95), 22),
             ("03_书斋_外观", (24.0, -11.0, 5.0), (16.5, 5.0, 2.4), 28),
             ("04_书斋院_南庑与院门", (11.8, 11.5, 1.9), (16.0, -2.0, 1.6), 24),
             ("04b_主院_东庑柱廊", (-4.0, -12.0, 1.8), (8.0, 4.0, 2.4), 26),
             ("04c_厅堂_束竹楹", (0.0, 8.5, 2.2), (1.5, 13.5, 2.6), 28),
             ("05_厅堂_外观", (0.0, -13.0, 4.5), (0.0, 18.0, 3.6), 26),
             ("06_厅堂_内景_群臣两序", (0.0, 13.6, 2.6), (0.0, 21.0, 1.3), 22),
             ("07_厅堂_奏案与帛图", (2.4, 18.2, 2.6), (0.0, 20.0, 1.2), 28),
             ("08_后堂_合榻对坐", (1.2, 32.4, 2.2), (0.0, 36.0, 0.9), 24),
             ("09_府门与江岸码头", (16.0, -46.0, 7.0), (0.0, -18.0, 2.0), 28)]
    return dict(aid="CH01-ARC-08", name="柴桑军府", folder="14_柴桑军府", objs=O, views=views, water=water,
                sky=(0.72, 0.76, 0.80))


# ================================================================== ARC-09 鲁家庄园
def arc09():
    rng = random.Random(900)
    O = []
    hz = han_house(15, 8, 3.4, base=0.7, roof="gable", bays=5, front="door", rise=2.4)
    for k, v in hz.items():
        O.append(("正堂_" + k, v, (0, 8.5, 0), 0, "正堂", False))
    for nm, x, rz in (("东厢", 14.0, -90), ("西厢", -14.0, 90)):
        hx = han_house(10, 5, 2.8, base=0.3, roof="gable", roofmat="茅", bays=3, front="door", wall="泥壁", col="木深", rise=1.6)
        for k, v in hx.items():
            O.append((nm + "_" + k, v, (x, -2.0, 0), rz, nm, False))
    qn, qo = _pp["qun"]("新"), _pp["qun"]("旧")
    O.append(("囷_新(东)", qn, (7.0, -10.0, 0), 0, "囷", False))
    O.append(("囷_旧(西)", qo, (-7.0, -10.0, 0), 0, "囷", False))
    g = G()
    yard_wall(g, (-22, -17), (22, -17), h=2.4, gaps=[(19.4, 24.6)])
    yard_wall(g, (22, -17), (22, 17), h=2.4); yard_wall(g, (22, 17), (-22, 17), h=2.4); yard_wall(g, (-22, 17), (-22, -17), h=2.4)
    O.append(("院墙", g, (0, 0, 0), 0, "院墙与门", False))
    O.append(("门楼", gatehouse(4.4, 3.0, 3.2), (0, -17, 0), 0, "院墙与门", False))
    g = G(); well(g, 4.0, 1.0); tree(g, -17.5, 11.0, 7.5, rng, True); tree(g, 18.0, 12.0, 6.5, rng, True)
    for k in range(3):                                                    # 院角柴垛
        g.add("茅旧", box((-18.5, -13.5 + k*1.1, 0.5), (2.2, 0.9, 1.0)))
    O.append(("井与树、柴垛", g, (0, 0, 0), 0, "院墙与门", False))
    g = G()
    ground(g, "地坪", -22, -17, 22, 17, 0.0)
    path_strip(g, [(0, -17), (0, 3.4)], 2.6)
    path_strip(g, [(0, -10.0), (4.2, -10.0)], 1.6); path_strip(g, [(0, -10.0), (-4.2, -10.0)], 1.6)
    ground(g, "草地", -70, -50, 70, -17, -0.002); ground(g, "草地", -70, -17, -22, 50, -0.002); ground(g, "草地", 22, -17, 70, 50, -0.002); ground(g, "草地", -22, 17, 22, 50, -0.002)
    path_strip(g, [(0, -17), (0, -50)], 3.0, z=0.004)
    O.append(("地坪", g, (0, 0, 0), 0, "地坪", False))
    views = [("01_鸟瞰", (-30, -44, 34), (0, -1, 0), 30),
             ("02_入门所见_两座囷", (0.0, -14.6, 1.7), (0.0, -4.0, 2.2), 22),
             ("03_囷特写_新", (1.2, -13.8, 2.0), (7.0, -10.0, 2.2), 30),
             ("04_正堂", (-3.0, -6.0, 2.6), (0.0, 8.5, 3.0), 26)]
    return dict(aid="CH01-ARC-09", name="鲁家庄园", folder="15_鲁家庄园", objs=O, views=views, water=None,
                sky=(0.74, 0.78, 0.82))


# ================================================================== ARC-10 鲁母居处
def arc10():
    rng = random.Random(1000)
    O = []
    HX, HY = 0.0, 3.0
    W, D = 9.0, 7.0
    hh = han_house(W, D, 3.2, base=0.5, roof="gable", bays=3, front="door", partition=True, rise=2.0)
    for k, v in hh.items():
        O.append(("宅_" + k, v, (HX, HY, 0), 0, "宅", False))
    zf = 0.54
    yp = D/2 - D*0.42                                       # 隔墙 y（局部）
    g = G()                                                 # 堂：主座、屏风、漆案、灯、熏炉
    xf(g, PR("int02", "长席"), 0, yp-0.9, zf)
    xf(g, PR("int04", "三扇折屏"), 0, yp-0.25, zf)
    xf(g, PR("int01", "漆案"), 0, yp-1.75, zf)
    xf(g, PR("int06", "铜行灯"), 1.3, yp-1.5, zf); xf(g, PR("int06", "陶豆形灯"), -1.4, yp-1.1, zf)
    xf(g, PR("int11", "熏炉_博山炉"), -1.3, yp-2.4, zf)
    for sx in (-1, 1):
        xf(g, PR("int02", "坐席"), sx*2.6, -1.6, zf)
    # 东内：斗帐 + 榻；西内：衣笥、奁
    xr = W/4
    xf(g, PR("int05", "斗帐_常色"), xr, yp + (D/2-yp)/2 + 0.05, zf, 0, 0.95)
    xf(g, PR("int08", "榻_二人"), xr, yp + (D/2-yp)/2 + 0.1, zf, 0, 0.9)
    i10 = PR("int10")
    xf(g, i10["衣笥"], -xr-0.8, D/2-0.6, zf); xf(g, i10["衣服一叠"], -xr+0.4, D/2-0.6, zf)
    xf(g, PR("int11", "奁"), -xr+1.2, D/2-0.7, zf)
    xf(g, PR("int02", "坐席"), -xr, yp+0.9, zf)
    O.append(("室内陈设(QH-05布置好)", g, (HX, HY, 0), 0, "宅", False))
    g = G()                                                 # QH-04 庭中陈列赐物
    for i in range(3):
        xf(g, PR("int02", "长席"), -2.6 + 2.6*i, 0, 0.0, 0)
    xf(g, i10["衣笥"], -3.4, 0.0, 0.02); xf(g, i10["衣服一叠"], -2.2, 0.05, 0.02)
    xf(g, PR("int04", "三扇折屏"), 0.0, 1.0, 0.0, 0, 0.8)
    xf(g, PR("int01", "漆案"), 0.0, -0.05, 0.02)
    i11 = PR("int11"); xf(g, i11["奁"], -0.35, -0.05, 0.36); xf(g, i11["熏炉_博山炉"], 0.4, -0.05, 0.36)
    xf(g, PR("int06", "陶豆形灯"), 2.2, 0.15, 0.02); xf(g, PR("int06", "铜行灯"), 2.9, -0.1, 0.02)
    xf(g, PR("int02", "卷席"), 2.6, -0.45, 0.02, 90)
    g.add("帐色", tube((-1.2, -0.7, 0.12), (1.2, -0.7, 0.12), 0.1, 10))           # 卷起的帏帐
    g.add("漆黑", tube((-1.3, -0.95, 0.04), (1.3, -0.95, 0.04), 0.025, 6))
    O.append(("庭中赐物(QH-04)", g, (0, -4.6, 0), 0, "庭中赐物", False))
    g = G()
    yard_wall(g, (-11, -9), (11, -9), h=2.3, t=0.5, gaps=[(9.0, 13.0)])
    yard_wall(g, (11, -9), (11, 9), h=2.3, t=0.5); yard_wall(g, (11, 9), (-11, 9), h=2.3, t=0.5); yard_wall(g, (-11, 9), (-11, -9), h=2.3, t=0.5)
    tree(g, -8.5, -6.0, 5.5, rng, True)
    O.append(("院墙与树", g, (0, 0, 0), 0, "院墙与门", False))
    O.append(("门", gatehouse(3.4, 2.4, 2.8), (0, -9, 0), 0, "院墙与门", False))
    g = G()
    ground(g, "地坪", -11, -9, 11, 9, 0.0)
    path_strip(g, [(0, -9), (0, -0.9)], 2.0)
    ground(g, "草地", -40, -40, 40, -9, -0.002); ground(g, "草地", -40, -9, -11, 30, -0.002); ground(g, "草地", 11, -9, 40, 30, -0.002); ground(g, "草地", -11, 9, 11, 30, -0.002)
    path_strip(g, [(0, -9), (0, -40)], 3.2, z=0.004)
    O.append(("地坪", g, (0, 0, 0), 0, "地坪", False))
    views = [("01_鸟瞰", (-18, -26, 20), (0, 0, 0), 30),
             ("02_车到门前", (0.0, -17.0, 1.8), (0.0, 2.0, 2.2), 26),
             ("03_庭中赐物", (2.4, -7.4, 2.8), (-0.3, -4.4, 0.2), 24),
             ("04_堂内_屏风灯", (0.0, HY-3.0, 1.9), (0.0, HY+yp-0.6, 0.9), 22),
             ("05_内室_斗帐", (0.55, HY+yp+0.35, 1.9), (xr, HY+yp+1.6, 0.9), 22)]
    return dict(aid="CH01-ARC-10", name="鲁母居处", folder="16_鲁母居处", objs=O, views=views, water=None,
                sky=(0.74, 0.77, 0.80))


# ================================================================== ARC-11 曹军北岸营寨
def stockade(g, p0, p1, sp=0.7, h=3.2, gaps=()):
    d = (p1[0]-p0[0], p1[1]-p0[1]); L = math.hypot(*d); u = (d[0]/L, d[1]/L)
    s = 0.0
    while s <= L:
        if not any(a <= s <= b for a, b in gaps):
            x, y = p0[0]+u[0]*s, p0[1]+u[1]*s
            g.add("船板深", cylz((x, y, 0), 0.13, h, 6))
            g.add("船板深", cylz((x, y, h), 0.13, 0.35, 6, 0.0))
        s += sp
    cuts = [0.0] + [v for ab in sorted(gaps) for v in ab] + [L]
    for i in range(0, len(cuts), 2):
        a, b = cuts[i], cuts[i+1]
        if b - a > 0.3:
            for z in (0.9, h-0.5):
                seg_box(g, "船板浅", (p0[0]+u[0]*a - u[1]*0.16, p0[1]+u[1]*a + u[0]*0.16), (p0[0]+u[0]*b - u[1]*0.16, p0[1]+u[1]*b + u[0]*0.16), z-0.08, z+0.08, 0.1)


def watchtower(g, x, y, h=6.0, s=2.6, flag=True):
    for sx in (-1, 1):
        for sy in (-1, 1):
            g.add("船板深", tube((x+sx*(s/2+0.4), y+sy*(s/2+0.4), 0), (x+sx*s/2, y+sy*s/2, h+1.3), 0.13, 6, 0.11))
    for z in (h*0.33, h*0.66):
        for (a, b) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
            k = 1 + 0.4*(1 - z/(h+1.3))*2/s
            g.add("船板浅", bar((x+a[0]*s/2*k, y+a[1]*s/2*k, z), (x+b[0]*s/2*k, y+b[1]*s/2*k, z), 0.09, 0.09))
    g.add("船板浅", box((x, y, h), (s+0.4, s+0.4, 0.12)))
    for (a, b) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
        seg_box(g, "船板深", (x+a[0]*(s/2+0.15), y+a[1]*(s/2+0.15)), (x+b[0]*(s/2+0.15), y+b[1]*(s/2+0.15)), h+0.06, h+1.0, 0.07)
    ap = (x, y, h+2.3)
    for (a, b) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
        g.add("茅旧", ([(x+a[0]*(s/2+0.5), y+a[1]*(s/2+0.5), h+1.3), (x+b[0]*(s/2+0.5), y+b[1]*(s/2+0.5), h+1.3), ap], [(0, 1, 2), (2, 1, 0)]))
    if flag:
        _sq["banner"](g, x+s/2, y, h+0.1, h=4.2, w=0.9, l=1.5, mat="曹黑", tail=False)


def ridge_tent(g, x, y, rz, w=4.0, l=6.0, h=2.6, mat="帐布"):
    t = G()
    t.add(mat, prism_xz([(-w/2, 0), (w/2, 0), (0, h)], -l/2, l/2))
    t.add("帐布深", ([(-0.6, -l/2-0.01, 0), (0.6, -l/2-0.01, 0), (0, -l/2-0.01, h*0.75)], [(0, 1, 2), (2, 1, 0)]))
    for yy in (-l/2-0.1, l/2+0.1):
        t.add("船板深", cylz((0, yy, 0), 0.05, h+0.35, 6))
    t.add("船板深", tube((0, -l/2-0.1, h+0.05), (0, l/2+0.1, h+0.05), 0.04, 5))
    for sx in (-1, 1):
        for yy in (-l/2+0.3, l/2-0.3):
            t.add("绳", tube((sx*w*0.3, yy, h*0.4), (sx*(w/2+0.8), yy, 0), 0.015, 3))
    xf(g, t, x, y, 0, rz + 90)


def command_tent(g, x, y, W=12.0, D=9.0, H=3.2):
    t = G()
    t.add("船板浅", box((0, 0, 0.15), (W+1.0, D+1.0, 0.3)))
    n = 18
    for (p0, p1) in (((-W/2, -D/2), (W/2, -D/2)), ((W/2, -D/2), (W/2, D/2)), ((W/2, D/2), (-W/2, D/2)), ((-W/2, D/2), (-W/2, -D/2))):
        L = math.hypot(p1[0]-p0[0], p1[1]-p0[1]); m = int(L/0.6)
        for i in range(m):
            f0, f1 = i/m, (i+1)/m
            off = 0.04 if i % 2 else -0.04
            q0 = (p0[0]+(p1[0]-p0[0])*f0, p0[1]+(p1[1]-p0[1])*f0)
            q1 = (p0[0]+(p1[0]-p0[0])*f1, p0[1]+(p1[1]-p0[1])*f1)
            front_gap = p0[1] == -D/2 and p1[1] == -D/2 and abs((q0[0]+q1[0])/2) < 1.4
            if not front_gap:
                seg_box(t, "帐布", (q0[0], q0[1]+off), (q1[0], q1[1]+off), 0.3, H, 0.03)
    for sx in (-1, 1):
        for sy in (-1, 1):
            t.add("船板深", cylz((sx*W/2, sy*D/2, 0.3), 0.1, H, 8))
    t.add("曹帐", tube((-1.5, -D/2-0.06, H-0.3), (1.5, -D/2-0.06, H-0.3), 0.14, 10))
    roof_hip(t, W, D, H+0.3, 2.2, "曹帐", over=0.6, ribs=False, ridge_mat="曹帐")
    t.add("船板深", cylz((0, 0, 0.3), 0.14, H+2.6, 8))
    xf(g, t, x, y, 0)


def arc11():
    rng = random.Random(1100)
    O = []
    Z = 1.5                                                     # 营地地面高
    # ---- 岸坡与地面
    g = G()
    slab(g, "地坪", [(-110, 0, Z), (110, 0, Z), (110, 110, Z), (-110, 110, Z)], 0.4)
    slab(g, "土路", [(-110, -9, -0.6), (110, -9, -0.6), (110, 0, Z), (-110, 0, Z)], 0.3)
    for k in range(40):                                                   # 岸边芦苇丛（远景簇）
        x = rng.uniform(-105, 105); y = rng.uniform(-6, -1)
        if abs(x) < 52 and abs(x) > 42:
            continue
        zz = -0.6 + (y+9)/9*(Z+0.6)
        for j in range(6):
            a = rng.uniform(0, 2*math.pi)
            g.add("茅", tube((x+0.2*math.cos(a), y+0.2*math.sin(a), zz-0.1), (x+0.6*math.cos(a), y+0.6*math.sin(a), zz+1.4+rng.uniform(0, 0.5)), 0.03, 3, 0.005))
    path_strip(g, [(0, 5), (0, 60)], 5.0, z=Z+0.012)
    path_strip(g, [(-62, 30), (62, 30)], 4.0, z=Z+0.011)
    O.append(("岸坡与营地地面", g, (0, 0, 0), 0, "地面", False))
    # ---- 木栅、营门、望楼
    g = G()
    stockade(g, (-70, 6), (70, 6), gaps=[(66.5, 73.5), (42.5, 47.5), (92.5, 97.5)])
    stockade(g, (70, 6), (70, 76)); stockade(g, (70, 76), (-70, 76), gaps=[(67.5, 72.5)]); stockade(g, (-70, 76), (-70, 6))
    O.append(("木栅", g, (0, 0, Z), 0, "木栅营门望楼", False))
    g = G()
    for (x, y) in ((-70, 6), (70, 6), (70, 76), (-70, 76), (-5.5, 6), (5.5, 6), (-30, 6), (30, 6)):
        watchtower(g, x, y, h=6.5 if abs(x) < 10 else 6.0, flag=True)
    for sx in (-1, 1):                                                    # 营门：门柱、横楣
        g.add("船板深", box((sx*3.4, 6, 2.6), (0.4, 0.4, 5.2)))
    g.add("船板深", box((0, 6, 5.0), (7.4, 0.4, 0.4)))
    for x in (-25, 25):
        g.add("船板深", box((x-2.6, 6, 2.0), (0.3, 0.3, 4.0))); g.add("船板深", box((x+2.6, 6, 2.0), (0.3, 0.3, 4.0)))
    O.append(("营门与望楼", g, (0, 0, Z), 0, "木栅营门望楼", False))
    # ---- 军帐、中军帐、旗
    g = G(); tents = []
    for row, y in enumerate((16, 25, 36, 45, 56, 66)):
        for x in range(-62, 63, 9):
            if abs(x) < 12 and 38 < y < 60:
                continue
            if abs(x) < 4:
                continue
            xx, yy = x + rng.uniform(-0.6, 0.6), y + rng.uniform(-0.6, 0.6)
            ridge_tent(g, xx, yy, rng.uniform(-4, 4)); tents.append((xx, yy))
    O.append(("军帐群", g, (0, 0, Z), 0, "军帐", False))
    g = G(); command_tent(g, 0, 50)
    _sq["banner"](g, 0, 43.0, 0.3, h=9.0, w=1.6, l=2.6, mat="曹黑", tail=True)
    _sq["drum"](g, -4.0, 43.5, 0.3)
    for x in range(-64, 65, 16):
        _sq["banner"](g, x+3.0, 7.0, 0.0, h=5.5, w=1.0, l=1.6, mat="曹黑", tail=False)
    O.append(("中军帐与旗鼓", g, (0, 0, Z), 0, "军帐", False))
    # ---- 栈桥与船阵（首尾相接）
    g = G()
    for px in (-46.0, 46.0):
        y = 5.5; k = 0
        while y > -27:
            g.add("船板浅", box((px, y, Z+0.05), (3.0, 0.55, 0.1)))
            if k % 6 == 0:
                for sx in (-1.4, 1.4):
                    g.add("船板深", cylz((px+sx, y, -2.5), 0.14, Z+2.5, 8))
            y -= 0.62; k += 1
    O.append(("栈桥", g, (0, 0, 0), 0, "栈桥与船阵", False))
    gs = G(); gr = G(); ships = []
    Ls, gap = 14.0, 1.4
    for r, oy in enumerate((-12.0, -18.5, -25.0)):
        for c in range(5):
            ox = (c - 2)*(Ls+gap) + rng.uniform(-0.3, 0.3)
            H = _sq["cao_ship"](gs, ox, oy, rng); ships.append((ox, oy, H))
            if c < 4:
                xa, xb = ox + Ls/2 - 0.2, ox + Ls/2 + gap + 0.2
                for sg in (0.6, -0.6):
                    gr.add("铁", tube((xa, oy+sg, H.zs(Ls/2)), (xb, oy+sg, H.zs(-Ls/2)), 0.04, 5))
                gr.add("船板浅", box(((xa+xb)/2, oy, H.zs(Ls/2)-0.05), (gap+0.8, 0.9, 0.06)))
            if r < 2:
                gr.add("草绳", tube((ox, oy+1.6, H.zs(0)), (ox, oy-6.5+1.6, H.zs(0)), 0.03, 4))
    for c in range(5):                                                    # 首行系岸缆
        ox = (c-2)*(Ls+gap)
        gr.add("草绳", tube((ox, -10.4, 1.0), (ox, -3.0, 0.5), 0.035, 4))
    O.append(("船阵_十五艘", gs, (0, 0, 0), 0, "栈桥与船阵", False))
    O.append(("船阵_铁索与跳板", gr, (0, 0, 0), 0, "栈桥与船阵", False))

    # ---- 燃烧态：火焰与烟（独立集合）
    gf, gm = G(), G()
    lean = (-0.32, 0.30)                                                  # 东南风 → 火与烟往西北倒

    def tongue(c, h, r, mat="火外", seg=5):
        tip = (c[0]+lean[0]*h, c[1]+lean[1]*h, c[2]+h)
        mid = (c[0]+lean[0]*h*0.45 + rng.uniform(-0.15, 0.15), c[1]+lean[1]*h*0.45 + rng.uniform(-0.15, 0.15), c[2]+h*0.45)
        V = []
        for p, rr in ((c, r), (mid, r*0.7)):
            for i in range(seg):
                a = 2*math.pi*i/seg + rng.uniform(-0.2, 0.2)
                V.append((p[0]+rr*math.cos(a), p[1]+rr*math.sin(a), p[2]))
        V.append(tip)
        F = [(i, (i+1) % seg, seg+(i+1) % seg, seg+i) for i in range(seg)]
        F += [(seg+i, seg+(i+1) % seg, 2*seg) for i in range(seg)] + [tuple(range(seg))[::-1]]
        gf.add(mat, (V, F))

    def blaze(x, y, z, h, r):
        tongue((x, y, z), h, r); tongue((x+0.1, y, z+0.05), h*0.6, r*0.55, "火内")
        for k in range(2):
            tongue((x+rng.uniform(-r, r), y+rng.uniform(-r, r), z-0.1), h*rng.uniform(0.35, 0.6), r*0.5)

    def puff(c, rx, mat):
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
        gm.add(mat, (Vb, Fb))

    for (ox, oy, H) in ships:
        for k in range(5):
            x = ox + rng.uniform(-5.5, 5.5)
            blaze(x, oy + rng.uniform(-1, 1), H.zd(x - ox) + 0.3, rng.uniform(3.0, 6.5), rng.uniform(0.5, 0.9))
        for k in range(9):                                                 # 连续烟柱：自火头起，往西北升散
            f = k/8
            puff((ox + rng.uniform(-3, 3) - 26*f*f, oy + 24*f*f, 5 + 22*f), 1.4 + 4.0*f, "烟深" if k < 3 else "烟")
    for x in range(-68, 69, 3):                                           # 南面木栅着火
        if rng.random() < 0.7:
            blaze(x + rng.uniform(-1, 1), 6.0, Z + 0.2, rng.uniform(2.5, 5.0), 0.6)
    for (x, y) in tents:                                                  # 近岸两排军帐着火
        if y < 30 and rng.random() < 0.8:
            blaze(x, y, Z + 0.3, rng.uniform(3.0, 5.5), 1.0)
            for k in range(5):
                f = k/4
                puff((x - 10*f*f + rng.uniform(-1, 1), y + 9*f*f, Z + 4 + 12*f), 1.2 + 2.6*f, "烟深" if k < 2 else "烟")
    for (x, y) in ((-70, 6), (-30, 6), (-5.5, 6), (5.5, 6), (30, 6), (70, 6)):
        blaze(x, y, Z + 6.2, 4.0, 1.2)
    O.append(("火焰", gf, (0, 0, 0), 0, "火焰与烟", "fire"))
    O.append(("烟", gm, (0, 0, 0), 0, "火焰与烟", "fire"))

    water = [(-300, -6.0), (300, -6.0), (300, -320), (-300, -320)]
    views = [("01_鸟瞰", (-95, -105, 70), (0, 30, 0), 30),
             ("02_隔江远望_南岸所见", (10, -300, 14), (0, 30, 6), 55),
             ("03_营门与望楼", (16, -4.5, 3.2), (0, 14, 4.5), 26),
             ("04_船阵首尾相接", (58, -42, 12), (0, -18, 2), 30),
             ("05_营内_中军帐", (0.0, 33.0, 3.0), (0, 50, 3.0), 28),
             ("06_燃烧态_隔江远望", (10, -300, 14), (0, 30, 6), 55),
             ("07_燃烧态_鸟瞰", (-95, -105, 70), (0, 30, 0), 30),
             ("08_燃烧态_船阵", (58, -42, 12), (0, -18, 2), 30)]
    return dict(aid="CH01-ARC-11", name="曹军北岸营寨", folder="17_曹军北岸营寨", objs=O, views=views, water=water,
                sky=(0.70, 0.73, 0.76), night=(0.16, 0.13, 0.14))


def build_all():
    A = []
    for k, fn in (("ARC-08", arc08), ("ARC-09", arc09), ("ARC-10", arc10), ("ARC-11", arc11)):
        if ONLY is None or k in ONLY:
            A.append(fn())
    return A


# ================================================================== Blender
def run():
    import bpy, bmesh, subprocess
    from mathutils import Vector
    T0 = time.time(); logl = []

    def LOG(s):
        logl.append("[%5.1fs] %s" % (time.time()-T0, s)); print(logl[-1])

    bpy.ops.wm.read_homefile(use_empty=True)
    win = bpy.context.window_manager.windows[0]
    mats = {}
    for k, rgb in COLORS.items():
        m = bpy.data.materials.new("CH01_" + k); m.diffuse_color = (*rgb, 1)
        try:
            m.use_nodes = True
            b = m.node_tree.nodes.get("Principled BSDF")
            b.inputs["Base Color"].default_value = (*rgb, 1)
            b.inputs["Roughness"].default_value = 0.3 if k.startswith("漆") else 0.85
            if k in ("铁", "铜", "铜锈"):
                b.inputs["Metallic"].default_value = 0.7
            if k in ("火外", "火内", "火"):
                b.inputs["Emission Color"].default_value = (*rgb, 1); b.inputs["Emission Strength"].default_value = 6.0 if k == "火内" else 3.5
            if k in ("烟", "烟深"):
                b.inputs["Alpha"].default_value = 0.8
        except Exception:
            pass
        mats[k] = m

    def mk(name, g, col, loc=(0, 0, 0), rz=0.0):
        me = bpy.data.meshes.new(name); V, F, idx = [], [], []
        uvplane = []
        for mi, (mat, (gv, gf)) in enumerate(g.g.items()):
            o = len(V); V += gv; F += [tuple(i+o for i in f) for f in gf]; idx += [mi]*len(gf)
            me.materials.append(mats[mat]); uvplane.append(mat in UVMAT)
        me.from_pydata(V, [], F); me.validate()
        for p, mi in zip(me.polygons, idx):
            p.material_index = mi
        bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        uv = bm.loops.layers.uv.new("UVMap")
        if bm.verts:
            xs = [v.co.x for v in bm.verts]; ys = [v.co.y for v in bm.verts]
            x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        for f in bm.faces:
            n = f.normal; ax = max(range(3), key=lambda i: abs(n[i]))
            planar = f.material_index < len(uvplane) and uvplane[f.material_index]
            for l in f.loops:
                c = l.vert.co
                if planar:
                    l[uv].uv = ((c.x - x0)/max(x1-x0, 1e-6), (c.y - y0)/max(y1-y0, 1e-6))
                elif ax == 0:
                    l[uv].uv = (c.y, c.z)
                elif ax == 1:
                    l[uv].uv = (c.x, c.z)
                else:
                    l[uv].uv = (c.x, c.y)
        bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new(name, me); ob.location = loc; ob.rotation_euler = (0, 0, math.radians(rz))
        col.objects.link(ob)
        return ob, len(me.polygons)

    def cam(scene, nm, loc, tgt, lens=35):
        cd = bpy.data.cameras.new("CAM_" + nm); cd.lens = lens; cd.clip_start = 0.05; cd.clip_end = 3000
        co = bpy.data.objects.new("CAM_" + nm, cd); co.name = "CAM_" + nm
        scene.collection.objects.link(co); co.location = loc
        co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        return co

    jobs = []
    summary = []
    for A in build_all():
        aid, name = A["aid"], A["name"]
        OUT = BASE + A["folder"] + "/"
        os.makedirs(OUT + "fbx/", exist_ok=True); os.makedirs(OUT + "renders/", exist_ok=True)
        for d in ("fbx/", "renders/"):
            for f in os.listdir(OUT + d):
                try:
                    os.remove(OUT + d + f)
                except Exception:
                    pass
        sc = bpy.data.scenes.new(aid + "_" + name)
        win.scene = sc
        sc.render.engine = "BLENDER_WORKBENCH"
        sh = sc.display.shading
        sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_cavity = True; sh.cavity_type = "BOTH"
        sh.show_object_outline = True; sh.show_shadows = True; sh.background_type = "WORLD"
        sc.display.shadow_focus = 0.1; sc.display.light_direction = (0.35, 0.45, 0.82); sc.display.render_aa = "16"
        sc.render.resolution_x, sc.render.resolution_y = 1600, 900
        wd = bpy.data.worlds.new(name + "_天空"); wd.color = A["sky"]; sc.world = wd
        worlds = {sc, wd}
        if A.get("night"):
            wn = bpy.data.worlds.new(name + "_火夜"); wn.color = A["night"]; worlds.add(wn)
        root = bpy.data.collections.new(aid + "_" + name); sc.collection.children.link(root)
        alt = bpy.data.collections.new(aid + "_状态件(默认隐藏)"); sc.collection.children.link(alt)
        fire = None
        groups = {}; nf_tot = 0
        for (on, g, loc, rz, grp, flag) in A["objs"]:
            if flag == "fire":
                if fire is None:
                    fire = bpy.data.collections.new(aid + "_火焰与烟"); sc.collection.children.link(fire)
                col = fire
            elif flag:
                col = alt
            else:
                col = root
            ob, n = mk(aid + "_" + on, g, col, loc, rz); nf_tot += n
            groups.setdefault(grp, []).append(ob)
            LOG("  %s %s：%d 面" % (aid, on, n))
        for lc in sc.view_layers[0].layer_collection.children:
            if lc.name == alt.name:
                lc.exclude = True
            if fire is not None and lc.name == fire.name:
                lc.exclude = True
        if A.get("water"):
            wm = bpy.data.meshes.new(name + "_水面")
            wm.from_pydata([(x, y, 0.0) for x, y in A["water"]], [], [(0, 1, 2, 3)])
            wmm = bpy.data.materials.new(name + "_水面"); wmm.diffuse_color = (*COLORS["水"], 1); wm.materials.append(wmm)
            sc.collection.objects.link(bpy.data.objects.new(name + "_水面(仅预览)", wm))
        # FBX：按建筑分组导出（状态件、火焰各自成文件）
        for grp, obs in groups.items():
            try:
                with bpy.context.temp_override(window=win, scene=sc, view_layer=sc.view_layers[0], selected_objects=obs, active_object=obs[0]):
                    bpy.ops.export_scene.fbx(filepath=OUT + "fbx/" + aid + "_" + name + "_" + grp + ".fbx", use_selection=True, object_types={"MESH"},
                                             apply_unit_scale=True, axis_forward="-Z", axis_up="Y", mesh_smooth_type="FACE", bake_space_transform=False)
            except Exception as e:
                LOG("FBX 失败 %s %s %r" % (aid, grp, e))
        for v in A["views"]:
            cam(sc, name + "_" + v[0], *v[1:])
        sc.camera = [o for o in sc.objects if o.type == "CAMERA"][0]
        path = OUT + aid + "_" + name + ".blend"
        bpy.data.libraries.write(path, worlds, fake_user=False, compress=True)
        LOG("%s %s：%d 个物体，%d 面，FBX %d 组 → %s" % (aid, name, len(A["objs"]), nf_tot, len(groups), os.path.basename(path)))
        summary.append("%s %s：%d 面" % (aid, name, nf_tot))
        jobs.append((path, OUT + "renders"))
    bpy.ops.wm.save_as_mainfile(filepath=REPO + "01_总场景/楼溯_第1章_上半_建筑四处_合集.blend", compress=True)
    if RENDER:
        rv = REPO + "01_总场景/render_views.py"
        for (path, rd) in jobs:
            r = subprocess.run([bpy.app.binary_path, "-b", path, "--python", rv, "--", rd, "ALL"], capture_output=True, text=True, encoding="utf-8", errors="replace")
            line = [l for l in r.stdout.splitlines() if l.startswith("RENDERED")]
            LOG("渲染 %s → %s" % (os.path.basename(path), line[0][:40] if line else ("失败 " + r.stderr[-300:])))
    with open(BASE + "第一批B_构建日志.txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(logl) + "\n" + "\n".join(summary) + "\nOK\n")


if __name__ == "__main__":
    run()
