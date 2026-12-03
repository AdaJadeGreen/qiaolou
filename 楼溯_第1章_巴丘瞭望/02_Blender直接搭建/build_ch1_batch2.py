# -*- coding: utf-8 -*-
"""
《楼·溯》第1章 · 第二批（下半新增与返工，按《第1章 建模资产总表》编号）

  18_望楼与台基/
    望楼三态（废墟 / 建立中 / 建成后）——返工谯楼三态：
        夯土台基 + 台上二层木楼（下层板壁、平坐挑出、上层敞开），四阿瓦顶、檐口平直，
        柱头一斗二升、平坐下插拱挑出；台顶鼓、烽火盆、牙旗。无三层、无盔顶、无翼角起翘。
        依据：东汉陶望楼、陶楼明器与画像石楼阁形象（推演）；与"阅军楼"的对应为传统说法。
    CH01-ARC-01 版筑台基（分层可加高）：6 层 × 0.5 m，每层单独成件，叠放即"台高"滑块；
        每层带夯层纹（0.1 m 一道）；配每层的夹板（版、楨、绳）、夯杵、土筐扁担、水瓮、土堆，即施工中态。
    CH01-ARC-02 望楼楼梯与护栏：台基木梯（背湖一侧 / 侧面 两个位置）、楼内梯、台顶护栏、平坐护栏。
  19_仓区与装卸/
    CH01-ARC-03 排水沟（直段、转角、出水口、过沟木板）——木板衬壁的明沟
    CH01-ARC-05 干栏仓（茅顶 / 瓦顶两种屋面；柱头防鼠板；独木梯）——依汉代干栏式陶仓明器
    CH01-ARC-06 装卸道（坡道段 6 m 升 1.2 m、平段、装卸台）——夯土垫木
    CH01-ARC-07 临时跳板（4 m、6 m）

另：把下半总场景里的旧谯楼三态换成新望楼三态（同位、同朝向；先备份总场景）。
"""
import math, os, time, random

REPO = "C:/Users/pjwly/3D Objects/qiaolou_本地克隆/楼溯_第1章_巴丘瞭望/"
BASE = REPO + "02_Blender直接搭建/"
MASTER = REPO + "01_总场景/楼溯_第1章_巴丘瞭望_总场景.blend"
BLD = BASE + "build_ch1_buildings.py"
RENDER = True
SWAP_MASTER = False          # 第一次运行已替换；重复运行请保持 False

_here = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else ""
_ns = {"__name__": "lib"}
_p = BLD if os.path.isfile(BLD) else os.path.join(_here, "build_ch1_buildings.py")
exec(compile(open(_p, encoding="utf-8").read(), "lib", "exec"), _ns)
for _k in ("G", "box", "bar", "tube", "cylz", "obox", "prism_xz", "torus", "vadd", "vsub", "vmul", "vnorm", "vcross",
           "xf", "seg_box", "wall_holes", "slab", "roof_gable", "roof_hip", "tri_gable", "tree"):
    globals()[_k] = _ns[_k]
_sq = _ns["_sq"]; _pp = _ns["_pp"]
COLORS = dict(_ns["COLORS"])
COLORS.update({"木板": (0.50, 0.38, 0.25), "草": (0.40, 0.45, 0.25), "土堆": (0.52, 0.42, 0.30), "水": (0.45, 0.52, 0.55),
               "焦木": (0.16, 0.13, 0.11), "碎瓦": (0.34, 0.34, 0.35)})
UVMAT = set(_ns["UVMAT"])

# ================================================================== 尺寸
NL, LH = 6, 0.5                     # 夯土 6 层，每层 0.5 m
A0, AT = 14.0, 11.0                 # 台底边长、台顶边长
ZT = NL*LH                          # 台顶高 3.0
def side(z): return A0 - (A0 - AT)*z/ZT


def frustum(g, mat, z0, z1, a0, a1, b0=None, b1=None, cx=0.0, cy=0.0):
    b0 = a0 if b0 is None else b0; b1 = a1 if b1 is None else b1
    V = []
    for (z, a, b) in ((z0, a0, b0), (z1, a1, b1)):
        V += [(cx-a/2, cy-b/2, z), (cx+a/2, cy-b/2, z), (cx+a/2, cy+b/2, z), (cx-a/2, cy+b/2, z)]
    F = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    g.add(mat, (V, F))


# ================================================================== ARC-01 版筑台基
def hangtu_layer(i):
    """第 i 层（0 起）：带夯层纹的台体一层。"""
    g = G()
    z0, z1 = i*LH, (i+1)*LH
    frustum(g, "夯土", z0, z1, side(z0), side(z1))
    for k in range(1, 5):
        z = z0 + k*0.1
        frustum(g, "夯层", z - 0.006, z + 0.006, side(z) + 0.012, side(z) + 0.012)
    frustum(g, "夯层", z1 - 0.012, z1, side(z1) + 0.016, side(z1) + 0.016)
    # 版缝：每层夹板拼接处留下的竖向印痕（错缝）
    a = side((z0+z1)/2)
    for sx in (-1, 1):
        for k, off in enumerate((-3.0, 1.5) if i % 2 else (-1.5, 3.0)):
            g.add("夯层", box((off, sx*(a/2+0.006), (z0+z1)/2), (0.03, 0.01, LH-0.04)))
            g.add("夯层", box((sx*(a/2+0.006), off, (z0+z1)/2), (0.01, 0.03, LH-0.04)))
    return g


def hangtu_top(rng, pits=True):
    """台顶夯实面：夯窝。"""
    g = G()
    a = side(ZT)
    if pits:
        for k in range(160):
            x, y = rng.uniform(-a/2+0.3, a/2-0.3), rng.uniform(-a/2+0.3, a/2-0.3)
            g.add("夯层", cylz((x, y, ZT), 0.07, 0.004, 7))
    return g


def formwork(i, rng):
    """第 i 层的夹板：四面横版（两块高）、外侧立楨、楨头绳拉；层内半满松土。"""
    g = G()
    z0 = i*LH; a = side(z0) + 0.12
    for sx in (-1, 1):
        for k in range(2):
            zc = z0 + 0.13 + k*0.26
            g.add("木板", box((0, sx*a/2, zc), (a + 0.3, 0.06, 0.25)))
            g.add("木板", box((sx*a/2, 0, zc), (0.06, a + 0.3, 0.25)))
    n = int(a/1.4)
    for j in range(n+1):
        t = -a/2 + a*j/n
        for sx in (-1, 1):
            for (x, y) in ((t, sx*(a/2+0.08)), (sx*(a/2+0.08), t)):
                g.add("木深", cylz((x, y, z0-0.25), 0.06, 0.95, 6))
    for sx in (-1, 1):                                                        # 对拉绳（示意，跨台面）
        for t in (-a/4, a/4):
            g.add("绳", tube((t, -a/2-0.08, z0+0.62), (t, a/2+0.08, z0+0.62), 0.012, 4))
            g.add("绳", tube((-a/2-0.08, t, z0+0.62), (a/2+0.08, t, z0+0.62), 0.012, 4))
    frustum(g, "土堆", z0, z0 + 0.22, a - 0.15, a - 0.2)                     # 已填未夯的松土
    for k in range(6):
        x, y = rng.uniform(-a/3, a/3), rng.uniform(-a/3, a/3)
        g.add("土堆", cylz((x, y, z0+0.22), rng.uniform(0.5, 0.9), rng.uniform(0.18, 0.32), 9, 0.12))
    return g


def rammer(g, x, y, z, lean=0.0, rz=0.0):
    """夯杵：长柄，下端粗木头。"""
    d = (math.sin(math.radians(lean))*math.cos(math.radians(rz)), math.sin(math.radians(lean))*math.sin(math.radians(rz)), math.cos(math.radians(lean)))
    p0 = (x, y, z); p1 = (x + d[0]*0.45, y + d[1]*0.45, z + d[2]*0.45); p2 = (x + d[0]*1.75, y + d[1]*1.75, z + d[2]*1.75)
    g.add("木深", tube(p0, p1, 0.11, 8, 0.09))
    g.add("木", tube(p1, p2, 0.03, 6))
    g.add("木", tube((p1[0]+0.0, p1[1], p1[2]+0.6), (p1[0]+d[1]*0.25, p1[1]-d[0]*0.25, p1[2]+0.6), 0.018, 5))


def basket_pole(g, x, y, z, rz=0.0):
    """土筐两只 + 扁担。"""
    c, s = math.cos(math.radians(rz)), math.sin(math.radians(rz))
    for k in (-1, 1):
        bx, by = x + c*0.75*k, y + s*0.75*k
        g.add("竹", cylz((bx, by, z), 0.22, 0.3, 10, 0.28))
        g.add("土堆", cylz((bx, by, z+0.3), 0.27, 0.06, 10, 0.12))
        for a in (0, 120, 240):
            ax, ay = bx + 0.26*math.cos(math.radians(a)), by + 0.26*math.sin(math.radians(a))
            g.add("绳", tube((ax, ay, z+0.3), (bx, by, z+0.85), 0.008, 3))
    g.add("竹", tube((x - c*0.95, y - s*0.95, z+0.85), (x + c*0.95, y + s*0.95, z+0.85), 0.025, 6))


def water_jar(g, x, y, z):
    g.add("陶", cylz((x, y, z), 0.2, 0.15, 12, 0.32))
    g.add("陶", cylz((x, y, z+0.15), 0.32, 0.35, 12, 0.22))
    g.add("陶", cylz((x, y, z+0.5), 0.22, 0.06, 12, 0.24))
    g.add("水", cylz((x, y, z+0.52), 0.2, 0.01, 12))


def arc01(rng):
    P = {}
    for i in range(NL):
        P["夯土层_%02d" % (i+1)] = (hangtu_layer(i), (0, 0, 0))
    P["台顶夯实面"] = (hangtu_top(rng), (0, 0, 0))
    for i in range(NL):
        P["夹板_第%02d层" % (i+1)] = (formwork(i, rng), (0, 0, 0))
    g = G()
    rammer(g, 0, 0, 0, 8, 30); rammer(g, 0.5, 0.3, 0, 12, 160); rammer(g, -0.4, 0.5, 0, 0, 0)
    P["夯杵_三支"] = (g, (0, 0, 0))
    g = G(); basket_pole(g, 0, 0, 0); P["土筐与扁担"] = (g, (0, 0, 0))
    g = G(); water_jar(g, 0, 0, 0); P["水瓮"] = (g, (0, 0, 0))
    g = G()
    for k in range(5):
        g.add("土堆", cylz((rng.uniform(-1, 1), rng.uniform(-1, 1), 0), rng.uniform(0.9, 1.5), rng.uniform(0.4, 0.8), 10, 0.15))
    P["取土堆"] = (g, (0, 0, 0))
    return P


# ================================================================== ARC-02 楼梯与护栏
def stair(g, p0, p1, w, rail=True, mat="木板", smat="船板深", rail_h=0.95):
    """p0（下）→p1（上）的木梯：两侧斜梁、踏板、可选扶栏。p0/p1 为梯中线端点（踏面高度）。"""
    dx, dy, dz = p1[0]-p0[0], p1[1]-p0[1], p1[2]-p0[2]
    run = math.hypot(dx, dy); u = (dx/run, dy/run); n = (-u[1], u[0])
    steps = max(3, int(round(dz/0.2)))
    for sg in (-1, 1):
        a = (p0[0]+n[0]*sg*w/2, p0[1]+n[1]*sg*w/2, p0[2]-0.12)
        b = (p1[0]+n[0]*sg*w/2, p1[1]+n[1]*sg*w/2, p1[2]-0.12)
        g.add(smat, bar(a, b, 0.07, 0.26))
        if rail:
            for (q, h) in ((a, rail_h+0.12), (b, rail_h+0.12)):
                g.add(smat, cylz((q[0], q[1], q[2]), 0.05, h, 6))
            g.add(smat, bar((a[0], a[1], a[2]+rail_h+0.12), (b[0], b[1], b[2]+rail_h+0.12), 0.07, 0.06))
            g.add(smat, bar((a[0], a[1], a[2]+rail_h*0.55), (b[0], b[1], b[2]+rail_h*0.55), 0.05, 0.05))
    td = run/steps
    for k in range(steps):
        t = (k+0.5)/steps
        c = (p0[0]+dx*t, p0[1]+dy*t, p0[2] + dz*(k+1)/steps - 0.025)
        g.add(mat, obox(c, (u[0], u[1], 0), (n[0], n[1], 0), (0, 0, 1), td/2+0.03, w/2-0.03, 0.025))


def railing(g, p0, p1, z, h=1.0, sp=1.6, bars=True, mat="船板深"):
    """汉式栏杆：望柱 + 寻杖 + 中枋 + 直棂。"""
    L = math.hypot(p1[0]-p0[0], p1[1]-p0[1])
    if L < 0.05:
        return
    n = max(1, int(round(L/sp)))
    for k in range(n+1):
        t = k/n
        g.add(mat, box((p0[0]+(p1[0]-p0[0])*t, p0[1]+(p1[1]-p0[1])*t, z+h/2), (0.12, 0.12, h+0.08)))
    seg_box(g, mat, p0, p1, z+h-0.07, z+h, 0.09)
    seg_box(g, mat, p0, p1, z+h*0.45-0.04, z+h*0.45+0.04, 0.07)
    seg_box(g, mat, p0, p1, z+0.04, z+0.12, 0.08)
    if bars:
        m = int(L/0.16)
        for k in range(1, m):
            t = k/m
            x, y = p0[0]+(p1[0]-p0[0])*t, p0[1]+(p1[1]-p0[1])*t
            g.add("木", box((x, y, z+h*0.45+0.02 + (h*0.55-0.1)/2 - 0.02), (0.035, 0.035, h*0.55-0.12)))


def base_stair(side_="背湖"):
    """台基木梯：地面 → 台顶，靠在台坡上，下设支柱。背湖 = +Y 一侧，侧面 = +X 一侧（局部坐标前檐 -Y 朝湖）。"""
    g = G()
    w = 1.6; top = AT/2 - 0.1; bot = top + 5.0
    stair(g, (0, bot, 0.0), (0, top, ZT), w)
    for t in (0.3, 0.6):                                                     # 斜梁下支柱
        y = bot + (top-bot)*t; z = ZT*t
        for sx in (-1, 1):
            g.add("船板深", cylz((sx*w/2, y, 0.0), 0.07, max(0.1, z-0.15), 6))
    g.add("土堆", box((0, bot+0.4, 0.04), (w+0.6, 1.0, 0.08)))              # 梯脚夯土垫
    if side_ == "侧面":
        h = G(); xf(h, g, 0, 0, 0, -90); return h
    return g


def top_railing(gap_side="+Y", gap=1.8):
    """台顶周边护栏（留出上梯口）。"""
    g = G(); a = AT/2 - 0.15
    corners = [(-a, -a), (a, -a), (a, a), (-a, a)]
    for i in range(4):
        p0, p1 = corners[i], corners[(i+1) % 4]
        is_gap = (gap_side == "+Y" and i == 2) or (gap_side == "+X" and i == 1)
        if is_gap:
            mid = ((p0[0]+p1[0])/2, (p0[1]+p1[1])/2)
            u = ((p1[0]-p0[0])/(2*a), (p1[1]-p0[1])/(2*a))
            railing(g, p0, (mid[0]-u[0]*gap/2, mid[1]-u[1]*gap/2), ZT)
            railing(g, (mid[0]+u[0]*gap/2, mid[1]+u[1]*gap/2), p1, ZT)
        else:
            railing(g, p0, p1, ZT)
    return g


# ================================================================== 望楼（台上二层木楼）
ZF = ZT + 0.25                       # 下层地面
H1 = 3.2                             # 下层柱高
ZP = ZF + H1 + 0.55                  # 平坐面
H2 = 2.8                             # 上层柱高
PL = 4.5                             # 平坐半宽
POSTS1 = [(x, y) for x in (-3.5, -1.2, 1.2, 3.5) for y in (-3.5, 3.5)] + [(x, y) for x in (-3.5, 3.5) for y in (0.0,)]
POSTS2 = [(x, y) for x in (-2.5, 2.5) for y in (-2.5, 2.5)]
HATCH = (-0.1, 1.2, 2.15, 3.3)        # 平坐楼梯口 x0,x1,y0,y1


def bracket12(g, x, y, z, ax=(1, 0), arm=0.95):
    """一斗二升：栌斗 + 横拱 + 两散斗。"""
    g.add("黑漆", box((x, y, z+0.08), (0.34, 0.34, 0.16)))
    g.add("船板浅", obox((x, y, z+0.24), (ax[0], ax[1], 0), (-ax[1], ax[0], 0), (0, 0, 1), arm/2, 0.07, 0.07))
    for d in (-arm*0.4, arm*0.4):
        g.add("黑漆", box((x+ax[0]*d, y+ax[1]*d, z+0.37), (0.2, 0.2, 0.12)))


def tower_lower(g, full=True):
    """台上下层：地栿、地面、柱、额枋、板壁、门窗。"""
    g.add("船板深", box((0, 0, ZT+0.12), (7.6, 7.6, 0.24)))
    g.add("地板", box((0, 0, ZF-0.02), (7.4, 7.4, 0.04)))
    for (x, y) in POSTS1:
        g.add("石础", cylz((x, y, ZT), 0.26, 0.25, 8, 0.22))
        g.add("木深", cylz((x, y, ZF), 0.17, H1, 10, 0.15))
    for y in (-3.5, 3.5):
        g.add("船板深", box((0, y, ZF+H1-0.13), (7.4, 0.2, 0.26)))
    for x in (-3.5, 3.5):
        g.add("船板深", box((x, 0, ZF+H1-0.13), (0.2, 7.4, 0.26)))
    if not full:
        return
    zt = ZF + H1 - 0.26; t = 0.12
    # 前后：中间门洞，两侧板壁带直棂窗
    for y in (-3.5, 3.5):
        for (a, b) in ((-3.5, -1.2), (1.2, 3.5)):
            wall_holes(g, "木板", (a+0.17, y), (b-0.17, y), ZF, zt, t, [(0.45, 1.6, ZF+1.1, ZF+2.2, "win")])
        seg_box(g, "木板", (-1.03, y), (1.03, y), ZF+2.35, zt, t)
        g.add("船板深", box((0, y, ZF+2.3), (2.4, 0.2, 0.1)))
        for sg in (-1, 1):                                                         # 门扇（内开）
            inn = 1 if y < 0 else -1
            d = (-sg*math.cos(math.radians(70)), inn*math.sin(math.radians(70)), 0)
            g.add("门板", obox((sg*1.0 + d[0]*0.48, y + d[1]*0.48, ZF+1.15), d, (-d[1], d[0], 0), (0, 0, 1), 0.47, 0.03, 1.12))
    for x in (-3.5, 3.5):
        for (a, b) in ((-3.5, 0.0), (0.0, 3.5)):
            wall_holes(g, "木板", (x, a+0.17), (x, b-0.17), ZF, zt, t, [(0.9, 2.2, ZF+1.1, ZF+2.2, "win")])
    # 板壁横缝
    for zz in [ZF + 0.3*k for k in range(1, 10)]:
        for y in (-3.57, 3.57):
            for (a, b) in ((-3.33, -1.37), (1.37, 3.33)):
                if not (ZF+1.1 < zz < ZF+2.2):
                    seg_box(g, "船板深", (a, y), (b, y), zz-0.008, zz+0.008, 0.006)


def tower_pingzuo(g, full=True, rng=None):
    """平坐：插拱挑出 + 楞木 + 楼板（留梯口） + 护栏。"""
    zb = ZF + H1
    for (x, y) in POSTS1:
        nx = (1 if x > 3 else -1 if x < -3 else 0); ny = (1 if y > 3 else -1 if y < -3 else 0)
        for (ax, ay) in ((nx, 0), (0, ny)):
            if ax == 0 and ay == 0:
                continue
            g.add("船板浅", bar((x, y, zb+0.12), (x+ax*1.05, y+ay*1.05, zb+0.12), 0.16, 0.2))     # 插拱
            g.add("黑漆", box((x+ax*1.0, y+ay*1.0, zb+0.3), (0.24, 0.24, 0.14)))
        bracket12(g, x, y, zb, (1, 0) if abs(y) > 3 else (0, 1))
    for k in range(-4, 5):                                                         # 楞木
        g.add("船板深", box((k*1.0, 0, ZP-0.22), (0.14, 2*PL+0.2, 0.18)))
    if not full:
        if rng:
            for k in range(3):
                x = -PL + 1.2 + k*0.4
                g.add("木板", box((0, -PL + 1.0 + k*0.32, ZP-0.06), (2*PL, 0.3, 0.06)))
        return
    x0, x1, y0, y1 = HATCH
    for (a, b, c, d) in ((-PL, PL, -PL, y0), (-PL, PL, y1, PL), (-PL, x0, y0, y1), (x1, PL, y0, y1)):
        g.add("木板", box(((a+b)/2, (c+d)/2, ZP-0.06), (b-a, d-c, 0.12)))
    a = PL - 0.1
    corners = [(-a, -a), (a, -a), (a, a), (-a, a)]
    for i in range(4):
        railing(g, corners[i], corners[(i+1) % 4], ZP)
    railing(g, (x0, y0), (x1, y0), ZP, h=0.95, sp=1.3)                             # 梯口护栏
    railing(g, (x1, y0), (x1, y1), ZP, h=0.95, sp=1.1)


def tower_upper(g):
    for (x, y) in POSTS2:
        g.add("木深", cylz((x, y, ZP), 0.15, H2, 10, 0.13))
        bracket12(g, x, y, ZP+H2-0.05, (1, 0)); bracket12(g, x, y, ZP+H2-0.05, (0, 1))
    for y in (-2.5, 2.5):
        g.add("船板深", box((0, y, ZP+H2-0.12), (5.3, 0.18, 0.24)))
        g.add("船板深", box((0, y, ZP+H2+0.5), (6.2, 0.18, 0.18)))
    for x in (-2.5, 2.5):
        g.add("船板深", box((x, 0, ZP+H2-0.12), (0.18, 5.3, 0.24)))
        g.add("船板深", box((x, 0, ZP+H2+0.62), (0.2, 5.6, 0.24)))
    for (p0, p1) in (((-2.4, 2.5), (2.4, 2.5)), ((-2.5, -2.4), (-2.5, 2.4)), ((2.5, -2.4), (2.5, 2.4))):  # 三面矮栏（前面敞开望湖）
        railing(g, p0, p1, ZP, h=0.85, sp=1.6)
    roof_hip(g, 5.0, 5.0, ZP+H2+0.62, 1.9, "瓦", over=1.3)


def drum_and_beacon(g):
    _sq["drum"](g, -3.6, -3.4, ZP)
    g.add("铁", cylz((3.6, -3.6, ZP), 0.08, 0.7, 6))                               # 烽火盆：三足铁盆
    for a in (0, 120, 240):
        g.add("铁", tube((3.6, -3.6, ZP+0.65), (3.6+0.35*math.cos(math.radians(a)), -3.6+0.35*math.sin(math.radians(a)), ZP), 0.025, 4))
    g.add("铁", cylz((3.6, -3.6, ZP+0.7), 0.22, 0.25, 12, 0.42))
    g.add("焦木", cylz((3.6, -3.6, ZP+0.9), 0.35, 0.06, 10))
    _sq["banner"](g, 4.2, 4.2, ZP, h=6.0, w=1.2, l=2.0, mat="旗红", tail=True)


def inner_stair(g):
    """楼内梯：下层地面 → 平坐梯口（沿后壁）。"""
    x0, x1, y0, y1 = HATCH
    stair(g, (-2.6, (y0+y1)/2, ZF), (x1-0.05, (y0+y1)/2, ZP), 1.0, rail=True, rail_h=0.9)


def tower_built(rng):
    P = {}
    g = G()
    for i in range(NL):
        xf(g, hangtu_layer(i))
    xf(g, hangtu_top(rng))
    P["台基"] = g
    g = G(); tower_lower(g); P["下层"] = g
    g = G(); tower_pingzuo(g); P["平坐"] = g
    g = G(); tower_upper(g); P["上层与四阿顶"] = g
    g = G(); xf(g, base_stair("背湖")); inner_stair(g); xf(g, top_railing("+Y")); P["梯与护栏"] = g
    g = G(); drum_and_beacon(g); P["台顶鼓_烽火盆_牙旗"] = g
    return P


def tower_building(rng):
    P = {}
    g = G()
    for i in range(NL):
        xf(g, hangtu_layer(i))
    xf(g, hangtu_top(rng))
    P["台基"] = g
    g = G(); tower_lower(g, full=False); tower_pingzuo(g, full=False, rng=rng); P["木构骨架"] = g
    g = G()                                                                    # 竹木脚手架（绑扎节点）
    s = 4.6
    for x in [-s + 1.15*k for k in range(9)]:
        for y in (-s, s):
            for (px, py) in ((x, y), (y, x)):
                g.add("竹", cylz((px, py, ZT), 0.05, 7.2, 6))
    for z in (ZT+1.8, ZT+3.6, ZT+5.4):
        for sg in (-1, 1):
            g.add("竹", tube((-s-0.3, sg*s, z), (s+0.3, sg*s, z), 0.04, 5))
            g.add("竹", tube((sg*s, -s-0.3, z), (sg*s, s+0.3, z), 0.04, 5))
            g.add("木板", box((0, sg*(s-0.3), z+0.05), (2*s, 0.5, 0.05)))
        for k in range(8):
            x = -s + 1.15*k + 0.57
            g.add("绳", tube((x-0.05, -s, z), (x+0.05, -s, z), 0.06, 6))
    for sg in (-1, 1):                                                         # 斜撑
        g.add("竹", tube((-s, sg*s, ZT), (s, sg*s, ZT+5.4), 0.04, 5))
    P["脚手架"] = g
    g = G()                                                                    # 吊架：三脚架 + 滑轮 + 吊着的梁
    top = (-1.0, -6.2, ZT+7.0)
    for a in (200, 320, 80):
        g.add("木", tube((top[0]+2.2*math.cos(math.radians(a)), top[1]+2.2*math.sin(math.radians(a)) - 0.0, ZT), top, 0.07, 6))
    g.add("木深", tube((top[0], top[1]-0.1, top[2]-0.3), (top[0], top[1]+0.1, top[2]-0.3), 0.18, 10))
    g.add("绳", tube((top[0], top[1], top[2]-0.3), (top[0], top[1], ZT+3.2), 0.02, 4))
    g.add("船板深", box((top[0], top[1], ZT+3.1), (4.0, 0.22, 0.26)))
    P["吊架"] = g
    g = G()                                                                    # 台顶材料堆、梯子
    for k in range(5):
        g.add("木", tube((-3.0, 3.6+k*0.0, ZT+0.15+k*0.0), (2.5, 3.6, ZT+0.15), 0.12, 7)) if False else None
    for k in range(6):
        y = -5.0 + (k % 3)*0.26; z = ZT + 0.13 + (k//3)*0.24
        g.add("木", tube((-4.8, y, z), (0.5, y, z), 0.12, 7))
    for k in range(4):
        g.add("木板", box((3.5, -5.0, ZT+0.04+k*0.07), (3.0, 0.4, 0.06)))
    for k in range(3):                                                         # 瓦堆
        g.add("瓦", box((-4.7 + k*0.6, 4.9, ZT+0.3), (0.5, 0.5, 0.6)))
    for sg in (-1, 1):                                                         # 靠台竹梯
        g.add("竹", tube((sg*0.35+6.0, -8.6, 0), (sg*0.35+5.0, -5.4, ZT+0.8), 0.04, 5))
    for k in range(14):
        t = (k+0.5)/14
        p = (6.0 + (5.0-6.0)*t, -8.6 + 3.2*t, (ZT+0.8)*t)
        g.add("竹", tube((p[0]-0.35, p[1], p[2]), (p[0]+0.35, p[1], p[2]), 0.025, 4))
    rammer(g, 2.0, 7.8, 0, 10, 90); basket_pole(g, -3.0, 8.0, 0, 20); water_jar(g, 4.5, 2.0, ZT)
    P["材料与工具"] = g
    g = G(); xf(g, base_stair("背湖")); P["台基木梯"] = g
    return P


def tower_ruin(rng):
    """废墟：台体被雨水冲刷成土丘（夯层断续可见）、残柱、倒梁、塌落的屋面残片、碎瓦、草。"""
    P = {}
    g = G()
    nseg, rings = 32, 9
    V, F = [], []
    for j in range(rings):
        z = ZT*0.78*j/(rings-1)
        a = side(z)*0.5*(1.06 - 0.12*j/(rings-1))
        for i in range(nseg):
            th = 2*math.pi*i/nseg
            c, s = math.cos(th), math.sin(th)
            r = a / max(abs(c), abs(s))**0.75 * (1 if j < rings-1 else 0.9)
            r *= 1 + rng.uniform(-0.06, 0.04) + (0.08 if j == 0 else 0)
            if 0.35 < th < 1.2 and j > 2:                                        # 一角冲塌
                r *= 0.82
            V.append((r*c, r*s, z + (rng.uniform(-0.06, 0.06) if 0 < j < rings-1 else 0)))
    for j in range(rings-1):
        for i in range(nseg):
            a_, b_ = j*nseg + i, j*nseg + (i+1) % nseg
            F.append((a_, b_, b_+nseg, a_+nseg))
    F.append(tuple(range((rings-1)*nseg, rings*nseg)))
    F.append(tuple(range(nseg))[::-1])
    g.add("夯土", (V, F))
    for k in range(1, 15):                                                       # 断续夯层
        z = k*0.15
        if z > ZT*0.72:
            break
        jf = z/(ZT*0.78)*(rings-1)
        for i in range(nseg):
            if rng.random() < 0.45:
                continue
            j0 = int(jf)
            p = V[j0*nseg + i]; q = V[j0*nseg + (i+1) % nseg]
            g.add("夯层", bar((p[0]*1.01, p[1]*1.01, z), (q[0]*1.01, q[1]*1.01, z), 0.02, 0.015))
    P["台基残丘"] = g
    g = G()
    ztop = ZT*0.78
    for (x, y, h, lean) in ((-3.5, -3.5, 1.4, 4), (3.5, -3.5, 0.6, 0), (-3.5, 3.5, 2.3, 9), (1.2, 3.5, 0.9, 0), (3.5, 0.0, 0.4, 0)):
        tx, ty = x*0.85, y*0.85
        top = (tx + math.sin(math.radians(lean))*h, ty, ztop + h)
        g.add("焦木", tube((tx, ty, ztop-0.1), top, 0.16, 8, 0.12))
        g.add("石础", cylz((tx, ty, ztop-0.12), 0.25, 0.12, 8, 0.2))
    g.add("焦木", bar((-3.0, 3.0, ztop+2.1), (2.5, -1.5, ztop+0.05), 0.2, 0.26))      # 斜倒的额枋
    g.add("船板深", bar((-4.5, -6.6, 0.4), (1.5, -7.4, 0.15), 0.18, 0.2))            # 坠到台下的梁
    P["残柱与倒梁"] = g
    g = G()                                                                      # 屋面残片：一角瓦面斜插在台脚
    pts = [(-3.0, -8.2, 0.1), (1.0, -8.8, 0.2), (0.6, -7.2, 1.9), (-3.4, -6.7, 1.7)]
    slab(g, "瓦深", pts, 0.12)
    for k in range(10):
        t = k/9
        a = (pts[0][0] + (pts[1][0]-pts[0][0])*t, pts[0][1] + (pts[1][1]-pts[0][1])*t, pts[0][2] + (pts[1][2]-pts[0][2])*t)
        b = (pts[3][0] + (pts[2][0]-pts[3][0])*t, pts[3][1] + (pts[2][1]-pts[3][1])*t, pts[3][2] + (pts[2][2]-pts[3][2])*t)
        g.add("瓦", tube((a[0], a[1], a[2]+0.06), (b[0], b[1], b[2]+0.06), 0.07, 5))
    for k in range(90):                                                          # 碎瓦
        r = rng.uniform(5.5, 9.0); th = rng.uniform(0, 2*math.pi)
        x, y = r*math.cos(th), r*math.sin(th)
        g.add("碎瓦", obox((x, y, 0.03), (math.cos(th), math.sin(th), 0), (-math.sin(th), math.cos(th), 0), (0, 0, 1), rng.uniform(0.08, 0.18), rng.uniform(0.06, 0.12), 0.025))
    for k in range(40):
        x, y = rng.uniform(-3.5, 3.5), rng.uniform(-3.5, 3.5)
        g.add("碎瓦", box((x, y, ztop+0.02), (rng.uniform(0.1, 0.25), rng.uniform(0.08, 0.15), 0.04)))
    P["屋面残片与碎瓦"] = g
    g = G()                                                                      # 草丛
    for k in range(70):
        r = rng.uniform(0, 8.5); th = rng.uniform(0, 2*math.pi)
        x, y = r*math.cos(th), r*math.sin(th)
        z = ztop if r < 3.8 else max(0.0, ztop*(1 - (r-3.8)/3.6))
        for j in range(5):
            a = rng.uniform(0, 2*math.pi)
            g.add("草", tube((x, y, z-0.05), (x+0.25*math.cos(a), y+0.25*math.sin(a), z+rng.uniform(0.3, 0.7)), 0.03, 3, 0.004))
    tree(g, 6.5, 5.5, 4.5, rng, True)
    P["草与杂树"] = g
    return P


# ================================================================== 19 仓区与装卸
def arc03():
    P = {}
    def ditch(L, lining=True):
        g = G()
        tw, bw, dp, lip = 1.0, 0.5, 0.5, 0.5
        for sg in (-1, 1):
            g.add("地坪", box((0, sg*(tw/2+lip/2), -0.05), (L, lip, 0.1)))                     # 沟沿地面（可拼）
            slab(g, "土路", [(-L/2, sg*tw/2, 0.0), (L/2, sg*tw/2, 0.0), (L/2, sg*bw/2, -dp), (-L/2, sg*bw/2, -dp)][::(1 if sg > 0 else -1)], 0.08)
        g.add("土路", box((0, 0, -dp-0.04), (L, bw, 0.08)))
        g.add("水", box((0, 0, -dp+0.06), (L, bw+0.08, 0.01)))
        if lining:
            n = int(L/1.0)
            for sg in (-1, 1):
                for k in range(3):                                                             # 衬板
                    z = -dp + 0.1 + k*0.16
                    off = bw/2 + (tw-bw)/2*(z+dp)/dp
                    g.add("木板", box((0, sg*(off+0.02), z), (L, 0.04, 0.15)))
                for k in range(n+1):
                    x = -L/2 + L*k/n
                    g.add("木深", cylz((x, sg*(bw/2+0.08), -dp-0.1), 0.05, dp+0.18, 6))
            for k in range(n):
                x = -L/2 + L*(k+0.5)/n
                g.add("木深", box((x, 0, -dp+0.02), (0.1, bw+0.1, 0.06)))                      # 底撑
        return g
    P["直段_4m"] = (ditch(4.0), (0, 0, 0))
    g = G(); xf(g, ditch(2.0), 0, -0.5, 0, 90); xf(g, ditch(2.5), 1.25 - 0.0, 0.75, 0, 0)
    P["转角"] = (g, (0, 0, 0))
    g = ditch(2.0)                                                               # 出水口：沟尾接木槽伸出坡外
    g.add("木板", box((1.9, 0, -0.42), (1.8, 0.56, 0.05)))
    for sg in (-1, 1):
        g.add("木板", box((1.9, sg*0.27, -0.32), (1.8, 0.04, 0.2)))
    g.add("水", box((2.4, 0, -0.38), (0.8, 0.48, 0.01)))
    for x in (1.4, 2.5):
        g.add("木深", cylz((x, 0, -1.4), 0.05, 1.0, 6))
    P["出水口"] = (g, (0, 0, 0))
    g = G()                                                                      # 过沟木板
    for k in range(4):
        g.add("木板", box((0, 0.0, 0.03), (0.0, 0.0, 0.0))) if False else None
        g.add("木板", box((-0.45 + k*0.3, 0, 0.04), (0.28, 2.0, 0.06)))
    for sg in (-1, 1):
        g.add("木深", box((0, sg*0.85, 0.0), (1.4, 0.12, 0.08)))
    P["过沟木板"] = (g, (0, 0, 0))
    return P


def granary(roofmat="茅"):
    """干栏仓：6 × 4.5 m，柱上防鼠板，木板仓壁，悬山顶，正面开门。"""
    P = {}
    W, D, Hs, Hw = 6.0, 4.5, 1.6, 2.4
    xs = [-W/2 + W*k/3 for k in range(4)]; ys = [-D/2 + D*k/2 for k in range(3)]
    g = G()
    for x in xs:
        for y in ys:
            g.add("石础", cylz((x, y, 0), 0.24, 0.15, 8, 0.2))
            g.add("木深", cylz((x, y, 0.15), 0.13, Hs-0.15, 8))
            g.add("陶", cylz((x, y, Hs-0.45), 0.38, 0.08, 12, 0.1))                    # 防鼠板（倒盘）
    for y in ys:
        g.add("船板深", box((0, y, Hs-0.12), (W+0.4, 0.22, 0.24)))
    for k in range(13):
        g.add("船板深", box((-W/2 + W*k/12, 0, Hs+0.05), (0.12, D+0.2, 0.12)))
    g.add("地板", box((0, 0, Hs+0.14), (W+0.3, D+0.3, 0.06)))
    P["下架与防鼠板"] = g
    g = G(); z0 = Hs + 0.17; z1 = z0 + Hw
    for x in xs:
        for y in (-D/2, D/2):
            g.add("木深", box((x, y, (z0+z1)/2), (0.16, 0.16, Hw)))
    for x in (-W/2, W/2):
        g.add("木深", box((x, 0, (z0+z1)/2), (0.16, 0.16, Hw)))
    wall_holes(g, "木板", (-W/2, -D/2), (W/2, -D/2), z0, z1, 0.08, [(W/2-0.65, W/2+0.65, z0, z0+1.85, "door"), (0.5, 1.3, z1-0.6, z1-0.25, "win"), (W-1.3, W-0.5, z1-0.6, z1-0.25, "win")])
    wall_holes(g, "木板", (-W/2, D/2), (W/2, D/2), z0, z1, 0.08)
    for x in (-W/2, W/2):
        wall_holes(g, "木板", (x, -D/2), (x, D/2), z0, z1, 0.08)
    for zz in [z0 + 0.25*k for k in range(1, 10)]:                                  # 横板缝
        for y in (-D/2-0.045, D/2+0.045):
            if y < 0 and zz < z0+1.85:
                seg_box(g, "船板深", (-W/2, y), (-0.7, y), zz-0.008, zz+0.008, 0.006)
                seg_box(g, "船板深", (0.7, y), (W/2, y), zz-0.008, zz+0.008, 0.006)
            else:
                seg_box(g, "船板深", (-W/2, y), (W/2, y), zz-0.008, zz+0.008, 0.006)
    g.add("门板", box((-0.62, -D/2-0.25, z0+0.92), (0.05, 0.5, 1.8)))               # 门扇（外开半掩）
    g.add("门板", box((0.32, -D/2-0.05, z0+0.92), (0.6, 0.05, 1.8)))
    P["仓体"] = g
    g = G()
    for x in (-W/2, W/2):
        tri_gable(g, "木板", x, -D/2-0.05, D/2+0.05, z1-0.05, z1+1.45)
    for x in (-W/2 + W*k/3 for k in range(4)):
        g.add("船板深", box((x, 0, z1+0.08), (0.18, D+0.4, 0.18)))
    roof_gable(g, W, D, z1+0.15, 1.5, roofmat, over_x=0.6, over_y=0.8)
    P["屋顶_" + ("茅草" if roofmat.startswith("茅") else "瓦")] = g
    g = G()                                                                      # 独木梯：一根原木砍出踏窝
    p0, p1 = (0.0, -D/2-1.5, 0.0), (0.0, -D/2-0.2, Hs+0.2)
    g.add("木", tube(p0, p1, 0.14, 8))
    for k in range(6):
        t = (k+0.5)/6
        c = (p0[0], p0[1] + (p1[1]-p0[1])*t, p0[2] + (p1[2]-p0[2])*t)
        g.add("木深", box((c[0], c[1]-0.06, c[2]+0.08), (0.24, 0.1, 0.05)))
    P["独木梯"] = g
    return P


def arc05():
    P = {}
    for k, v in granary("茅").items():
        P[k] = (v, (0, 0, 0))
    g2 = granary("瓦")
    P["屋顶_瓦(替换件)"] = (g2["屋顶_瓦"], (0, 0, 0))
    return P


def arc06():
    P = {}
    def ramp(L, rise, w=3.2):
        g = G()
        slab(g, "土路", [(-w/2, 0, 0.0), (w/2, 0, 0.0), (w/2, L, rise), (-w/2, L, rise)], 0.15)
        for sg in (-1, 1):                                                         # 侧边：夯土护坡
            V = [(sg*w/2, 0, 0), (sg*w/2, L, 0), (sg*w/2, L, rise), (sg*(w/2+0.6), L, 0), (sg*(w/2+0.6), 0, 0)]
            slab(g, "夯土", [(sg*w/2, 0, 0.0), (sg*w/2, L, rise), (sg*(w/2+0.9), L, 0.0)][::(1 if sg > 0 else -1)], 0.05)
            g.add("木深", bar((sg*(w/2-0.1), 0, 0.08), (sg*(w/2-0.1), L, rise+0.08), 0.18, 0.18))     # 边木
            for k in range(int(L/1.2)+1):
                y = k*1.2; z = rise*y/L
                g.add("木深", cylz((sg*(w/2+0.08), y, z-0.3), 0.06, 0.55, 6))
        n = int(L/0.45)
        for k in range(n):
            y = (k+0.5)*L/n; z = rise*y/L
            kk = math.hypot(1, rise/L)
            g.add("船板深", obox((0, y, z+0.03), (1, 0, 0), (0, 1/kk, rise/L/kk), (0, -rise/L/kk, 1/kk), w/2-0.15, 0.08, 0.05))   # 垫木
        return g
    P["坡道段_6m升1.2m"] = (ramp(6.0, 1.2), (0, 0, 0))
    P["平段_6m"] = (ramp(6.0, 0.0001), (0, 0, 0))
    g = G()                                                                      # 装卸台：木平台高 1.6，接干栏仓门
    W, D, H = 3.0, 2.4, 1.6
    for x in (-W/2+0.1, W/2-0.1):
        for y in (-D/2+0.1, D/2-0.1):
            g.add("木深", cylz((x, y, 0), 0.11, H-0.12, 8))
    for y in (-D/2+0.1, 0, D/2-0.1):
        g.add("船板深", box((0, y, H-0.18), (W, 0.16, 0.16)))
    for k in range(10):
        g.add("木板", box((-W/2 + (k+0.5)*W/10, 0, H-0.04), (W/10-0.02, D, 0.06)))
    stair(g, (0, -D/2-2.2, 0.0), (0, -D/2, H), 1.2, rail=False)
    for sg in (-1, 1):                                                         # 滑板：两块斜木，滚卸粮袋
        g.add("木板", bar((W/2-0.1, sg*0.35, H-0.02), (W/2+2.2, sg*0.35, 0.05), 0.3, 0.05))
    P["装卸台_高1.6"] = (g, (0, 0, 0))
    return P


def arc07():
    P = {}
    def plank(L):
        g = G()
        for sg in (-1, 1):
            g.add("木板", box((0, sg*0.14, 0.03), (L, 0.27, 0.06)))
        n = int(L/0.35)
        for k in range(1, n):
            g.add("船板深", box((-L/2 + L*k/n, 0, 0.075), (0.05, 0.5, 0.03)))      # 防滑横档
        for sx in (-1, 1):
            g.add("船板深", box((sx*(L/2-0.15), 0, -0.04), (0.12, 0.62, 0.08)))   # 端头垫木
            g.add("绳", tube((sx*(L/2-0.3), -0.3, 0.02), (sx*(L/2-0.3), 0.3, 0.02), 0.02, 4))
        return g
    P["跳板_4m"] = (plank(4.0), (0, 0, 0))
    P["跳板_6m"] = (plank(6.0), (0, 0, 0))
    return P


# ================================================================== Blender
def run():
    import bpy, bmesh, subprocess, shutil
    from mathutils import Vector
    T0 = time.time(); logl = []

    def LOG(s):
        logl.append("[%5.1fs] %s" % (time.time()-T0, s)); print(logl[-1])

    rng = random.Random(215)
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
        except Exception:
            pass
        mats[k] = m

    def mk(name, g, col, loc=(0, 0, 0), rz=0.0):
        me = bpy.data.meshes.new(name); V, F, idx = [], [], []
        for mi, (mat, (gv, gf)) in enumerate(g.g.items()):
            o = len(V); V += gv; F += [tuple(i+o for i in f) for f in gf]; idx += [mi]*len(gf)
            me.materials.append(mats[mat])
        me.from_pydata(V, [], F); me.validate()
        for p, mi in zip(me.polygons, idx):
            p.material_index = mi
        bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        uv = bm.loops.layers.uv.new("UVMap")
        for f in bm.faces:
            n = f.normal; ax = max(range(3), key=lambda i: abs(n[i]))
            for l in f.loops:
                c = l.vert.co
                l[uv].uv = (c.y, c.z) if ax == 0 else ((c.x, c.z) if ax == 1 else (c.x, c.y))
        bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new(name, me); ob.location = loc; ob.rotation_euler = (0, 0, math.radians(rz))
        col.objects.link(ob)
        return ob, len(me.polygons)

    def cam(scene, nm, loc, tgt, lens=35):
        cd = bpy.data.cameras.new("CAM_" + nm); cd.lens = lens; cd.clip_start = 0.05; cd.clip_end = 2000
        co = bpy.data.objects.new("CAM_" + nm, cd); co.name = "CAM_" + nm
        scene.collection.objects.link(co); co.location = loc
        co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()

    def new_scene(name, sky=(0.74, 0.77, 0.80)):
        sc = bpy.data.scenes.new(name); win.scene = sc
        sc.render.engine = "BLENDER_WORKBENCH"
        sh = sc.display.shading
        sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_cavity = True; sh.cavity_type = "BOTH"
        sh.show_object_outline = True; sh.show_shadows = True; sh.background_type = "WORLD"
        sc.display.shadow_focus = 0.1; sc.display.light_direction = (0.35, 0.45, 0.82); sc.display.render_aa = "16"
        sc.render.resolution_x, sc.render.resolution_y = 1600, 900
        w = bpy.data.worlds.new(name + "_天空"); w.color = sky; sc.world = w
        fl = bpy.data.meshes.new(name + "_地面")
        fl.from_pydata([(-200, -200, -0.003), (200, -200, -0.003), (200, 200, -0.003), (-200, 200, -0.003)], [], [(0, 1, 2, 3)])
        fm = bpy.data.materials.new(name + "_地面"); fm.diffuse_color = (*COLORS["草地"], 1); fl.materials.append(fm)
        sc.collection.objects.link(bpy.data.objects.new(name + "_地面(仅预览)", fl))
        return sc, w

    def export(path, obs, sc):
        try:
            with bpy.context.temp_override(window=win, scene=sc, view_layer=sc.view_layers[0], selected_objects=obs, active_object=obs[0]):
                bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={"MESH"}, apply_unit_scale=True,
                                         axis_forward="-Z", axis_up="Y", mesh_smooth_type="FACE", bake_space_transform=False)
        except Exception as e:
            LOG("FBX 失败 %s %r" % (os.path.basename(path), e))

    jobs = []; summary = []

    # ---------------- 18 望楼与台基
    OUT = BASE + "18_望楼与台基/"
    for d in ("", "fbx/", "renders/"):
        os.makedirs(OUT + d, exist_ok=True)
    for d in ("fbx/", "renders/"):
        for f in os.listdir(OUT + d):
            try: os.remove(OUT + d + f)
            except Exception: pass
    sc, wd = new_scene("第1章_望楼与台基")
    states = (("望楼_建成后", tower_built(rng), (0, 0)), ("望楼_建立中", tower_building(rng), (32, 0)), ("望楼_废墟", tower_ruin(rng), (64, 0)))
    tower_cols = []
    for nm, parts, (ox, oy) in states:
        col = bpy.data.collections.new(nm); sc.collection.children.link(col); tower_cols.append(col)
        obs = []; nf = 0
        for pn, g in parts.items():
            ob, n = mk(nm + "_" + pn, g, col, (ox, oy, 0)); obs.append(ob); nf += n
        col.instance_offset = (ox, oy, 0)
        export(OUT + "fbx/" + nm + ".fbx", obs, sc)
        LOG("%s：%d 件，%d 面" % (nm, len(parts), nf)); summary.append("%s %d 面" % (nm, nf))
    # ARC-01：六层并排展示（左：逐层累加；右：施工中 = 4 层 + 第 5 层夹板）
    col = bpy.data.collections.new("CH01-ARC-01_版筑台基"); sc.collection.children.link(col)
    A1 = arc01(rng); obs = []; nf = 0
    lay = {"夯土层": (0, -34), "台顶": (0, -34), "夹板": (24, -34)}
    for pn, (g, _) in A1.items():
        if pn.startswith("夯土层") or pn.startswith("台顶"):
            loc = (0, -34, 0)
        elif pn.startswith("夹板"):
            loc = (24, -34, 0)
        else:
            loc = {"夯杵_三支": (32.5, -38, 0), "土筐与扁担": (31.5, -31, 0), "水瓮": (33, -34, 0), "取土堆": (36, -28, 0)}[pn]
        ob, n = mk("CH01-ARC-01_" + pn, g, col, loc); obs.append(ob); nf += n
        if pn.startswith("夹板") and pn != "夹板_第05层":
            ob.hide_render = True; ob.hide_viewport = True
    g = G()                                                                    # 施工中演示：前 4 层（展示用，不导出）
    for i in range(4):
        xf(g, hangtu_layer(i))
    demo, _ = mk("ARC-01演示_施工中_前四层", g, sc.collection, (24, -34, 0))
    export(OUT + "fbx/CH01-ARC-01_版筑台基.fbx", obs, sc)
    LOG("CH01-ARC-01：%d 件，%d 面" % (len(A1), nf)); summary.append("CH01-ARC-01 %d 面" % nf)
    # ARC-02
    col = bpy.data.collections.new("CH01-ARC-02_望楼楼梯与护栏"); sc.collection.children.link(col)
    obs = []; nf = 0
    A2 = {"台基木梯_背湖": base_stair("背湖"), "台基木梯_侧面": base_stair("侧面"), "台顶护栏_背湖留口": top_railing("+Y"),
          "台顶护栏_侧面留口": top_railing("+X")}
    g = G(); inner_stair(g); A2["楼内梯"] = g
    g = G(); a = PL - 0.1
    for i, (p0, p1) in enumerate((((-a, -a), (a, -a)), ((a, -a), (a, a)), ((a, a), (-a, a)), ((-a, a), (-a, -a)))):
        railing(g, p0, p1, ZP)
    A2["平坐护栏"] = g
    g = G(); railing(g, (-1.5, 0), (1.5, 0), 0.0); A2["护栏_3m单元"] = g
    for i, (pn, g) in enumerate(A2.items()):
        loc = (-30 + (i % 4)*14, 26 + (i//4)*16, 0)
        ob, n = mk("CH01-ARC-02_" + pn, g, col, loc); obs.append(ob); nf += n
    export(OUT + "fbx/CH01-ARC-02_望楼楼梯与护栏.fbx", obs, sc)
    LOG("CH01-ARC-02：%d 件，%d 面" % (len(A2), nf)); summary.append("CH01-ARC-02 %d 面" % nf)
    views = [("望楼01_建成后_正面四分之三", (-17, -24, 11), (0, 0, 6.5), 30),
             ("望楼02_建成后_背面与台基木梯", (16, 26, 8), (0, 2, 4.5), 30),
             ("望楼03_建成后_平坐望湖", (-1.5, 1.2, ZP+1.6), (-2, -30, ZP-2.5), 26),
             ("望楼04_建成后_台顶下层门前", (1.6, -5.2, ZT+1.65), (0, -3.0, ZT+1.6), 26),
             ("望楼05_建立中", (32-18, -24, 12), (32, 0, 5.0), 30),
             ("望楼06_废墟", (64-14, -18, 7), (64, 0, 1.6), 30),
             ("台基01_六层与施工中", (12, -52, 9), (12, -34, 1.5), 30),
             ("台基02_夹板夯杵近景", (30, -42, 3.2), (24, -36, 1.6), 30),
             ("楼梯护栏01", (-12, 0, 14), (-9, 34, 1.5), 30)]
    for v in views:
        cam(sc, *v)
    sc.camera = [o for o in sc.objects if o.type == "CAMERA"][0]
    path18 = OUT + "第1章_望楼与台基.blend"
    bpy.data.libraries.write(path18, {sc, wd}, fake_user=False, compress=True)
    jobs.append((path18, OUT + "renders"))

    # ---------------- 19 仓区与装卸
    OUT2 = BASE + "19_仓区与装卸/"
    for d in ("", "fbx/", "renders/"):
        os.makedirs(OUT2 + d, exist_ok=True)
    for d in ("fbx/", "renders/"):
        for f in os.listdir(OUT2 + d):
            try: os.remove(OUT2 + d + f)
            except Exception: pass
    sc2, wd2 = new_scene("第1章_仓区与装卸")
    groups = (("CH01-ARC-03", "排水沟", arc03(), (0, 0), 3.5),
              ("CH01-ARC-05", "干栏仓", arc05(), (0, 14), 0.0),
              ("CH01-ARC-06", "装卸道", arc06(), (18, 6), 5.0),
              ("CH01-ARC-07", "临时跳板", arc07(), (18, -6), 0.0))
    for aid, name, parts, (ox, oy), step in groups:
        col = bpy.data.collections.new(aid + "_" + name); sc2.collection.children.link(col)
        obs = []; nf = 0
        for i, (pn, (g, _)) in enumerate(parts.items()):
            if aid == "CH01-ARC-05":
                loc = (ox, oy, 0)
            elif aid == "CH01-ARC-07":
                loc = (ox, oy + i*1.5, 0.3)
            else:
                loc = (ox + i*step*1.6, oy, 0.62 if aid == "CH01-ARC-03" else 0)   # 排水沟抬高展示（预览地面会盖住沟身）
            ob, n = mk(aid + "_" + pn, g, col, loc); obs.append(ob); nf += n
            if "替换件" in pn:
                ob.hide_render = True; ob.hide_viewport = True
        export(OUT2 + "fbx/" + aid + "_" + name + ".fbx", obs, sc2)
        LOG("%s %s：%d 件，%d 面" % (aid, name, len(parts), nf)); summary.append("%s %s %d 面" % (aid, name, nf))
    # 组合演示：装卸台接干栏仓门，坡道接平段（不导出）
    g = G()
    for k, v in granary("瓦").items():
        if k != "独木梯":
            xf(g, v)
    for pn, (gg, _) in arc06().items():
        if pn.startswith("装卸台"):
            xf(g, gg, 0, -2.25 - 1.2 - 0.05, 0, 0)
    mk("组合演示_瓦顶干栏仓接装卸台", g, sc2.collection, (9.0, 14, 0))
    views = [("仓区01_总览", (-10, -18, 14), (10, 6, 0.5), 30),
             ("仓区02_干栏仓_茅顶", (-6, 4, 3.0), (0, 14, 2.6), 30),
             ("仓区03_干栏仓_瓦顶与装卸台", (16, 4, 3.4), (9, 14, 2.4), 30),
             ("仓区04_排水沟", (4, -6, 3.0), (6, 0, -0.3), 30),
             ("仓区05_装卸道", (12, -4, 5), (26, 8, 0.5), 30),
             ("仓区06_临时跳板", (14, -9, 2.2), (18, -5.5, 0.2), 30)]
    for v in views:
        cam(sc2, *v)
    sc2.camera = [o for o in sc2.objects if o.type == "CAMERA"][0]
    path19 = OUT2 + "第1章_仓区与装卸.blend"
    bpy.data.libraries.write(path19, {sc2, wd2}, fake_user=False, compress=True)
    jobs.append((path19, OUT2 + "renders"))
    bpy.ops.wm.save_as_mainfile(filepath=REPO + "01_总场景/楼溯_第1章_第二批_合集.blend", compress=True)

    if RENDER:
        rv = REPO + "01_总场景/render_views.py"
        for (path, rd) in jobs:
            r = subprocess.run([bpy.app.binary_path, "-b", path, "--python", rv, "--", rd, "ALL"], capture_output=True, text=True, encoding="utf-8", errors="replace")
            line = [l for l in r.stdout.splitlines() if l.startswith("RENDERED")]
            LOG("渲染 %s → %s" % (os.path.basename(path), line[0][:40] if line else ("失败 " + r.stderr[-300:])))

    # ---------------- 总场景：旧谯楼三态 → 新望楼三态
    if SWAP_MASTER and os.path.isfile(MASTER):
        bak = MASTER.replace(".blend", "_换望楼前备份.blend")
        if not os.path.isfile(bak):
            shutil.copy2(MASTER, bak); LOG("已备份总场景 → %s" % os.path.basename(bak))
        bpy.ops.wm.open_mainfile(filepath=MASTER, load_ui=False)
        msc = bpy.data.scenes["楼溯_第1章_巴丘瞭望_总场景"] if "楼溯_第1章_巴丘瞭望_总场景" in bpy.data.scenes else bpy.data.scenes[0]
        with bpy.data.libraries.load(path18, link=False) as (df, dt):
            dt.collections = [n for n in ("望楼_建成后", "望楼_建立中", "望楼_废墟") if n in df.collections]
        src_parent = None
        for c in bpy.data.collections:
            if "谯楼_建成后" in [ch.name for ch in c.children]:
                src_parent = c
        newc = {}
        for c in dt.collections:
            if c is None:
                continue
            for o in c.objects:                    # 新集合物体以 (ox,oy,0) 为原点偏移；instance_offset 已随集合保存
                pass
            (src_parent or msc.collection).children.link(c)
            newc[c.name.split("_")[1]] = c
        n = 0
        for o in msc.objects:
            if o.instance_type == "COLLECTION" and o.instance_collection and o.instance_collection.name.startswith("谯楼_"):
                st = o.instance_collection.name.split("_")[1]
                if st in newc:
                    o.instance_collection = newc[st]; o.name = "望楼_" + st; n += 1
        for nm in ("谯楼_建成后", "谯楼_建立中", "谯楼_废墟"):
            c = bpy.data.collections.get(nm)
            if c and src_parent and c.name in [ch.name for ch in src_parent.children]:
                src_parent.children.unlink(c)
        bpy.ops.outliner.orphans_purge(do_recursive=True) if False else None
        bpy.ops.wm.save_as_mainfile(filepath=MASTER, compress=True)
        LOG("总场景：替换望楼实例 %d 个" % n)
        if RENDER:
            r = subprocess.run([bpy.app.binary_path, "-b", MASTER, "--python", REPO + "01_总场景/render_views.py", "--", REPO + "01_总场景/renders", "01,02,03,04"],
                               capture_output=True, text=True, encoding="utf-8", errors="replace")
            line = [l for l in r.stdout.splitlines() if l.startswith("RENDERED")]
            LOG("总场景渲染 → %s" % (line[0][:80] if line else ("失败 " + r.stderr[-300:])))
    with open(BASE + "第二批_构建日志.txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(logl) + "\n" + "\n".join(summary) + "\nOK\n")


if __name__ == "__main__":
    run()
