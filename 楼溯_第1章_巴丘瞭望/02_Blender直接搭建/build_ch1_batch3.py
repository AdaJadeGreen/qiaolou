# -*- coding: utf-8 -*-
"""
《楼·溯》第1章 · 第三批：旧套件返工与改名（按《第1章 建模资产总表》）

返工（新建，尺寸、原点、朝向与旧件一致，可在总场景里原位替换）：
  W01 夯土城墙直段（6 m 段，墙高 4.8，可见版筑夯层，夯土女墙带堞）     ← 原"城墙直段"（毛石面）
  W02 转角夯土墩                                                      ← 原"城墙转角石台"
  W03 城门段（夯土墙身，门道两壁排叉柱，木过梁，双扇木门）           ← 原"城门段"（毛石门洞）
  W04 登城土阶（夯土踏道，木踏口）                                    ← 原"登城石阶"
  P03 夯土墩（栅栏端头 / 转折）                                       ← 原"石柱墩"
  C01 中军帐（单檐帷幕大帐，木台基；内设主座、屏风、帛图案、两序低案席、灯）← 原"主帅指挥帐"（两重檐）
  C02 军帐（脊式长帐）+ 三步施工态：①立架 ②半覆帐布 ③完成                ← 原"营房长帐"
  C06 土灶（依汉代陶灶明器：两火眼、陶釜与甑、挡火墙、短烟囱）        ← 原"篝火灶"
  G01 夯土台地（夯层、原木边）                                         ← 原"石砌台地"
  G02 木阶（原木踏口的夯土踏步，7 级升 1.2 m；原点在顶沿中心）       ← 原"石阶"
  G03 挡土墙（木桩横板挡土 + 回填）                                    ← 原"挡土矮墙"
  G04 土路与垫木                                                        ← 原"石板路"
  D01 木桩护岸（排桩 + 衬板 + 拉杆锚桩 + 夯土回填；替换"石砌岸壁"）
  D02 木栈桥段（桩头改绳绑，去铁箍；另加 3 m 短段，可逐段延长）
  H01 木桩堤段（两排桩、编竹、柴捆护坡、夯土堤心；替换"石砌防波堤段"）
沿用（改名或原样，从旧套件追加后按新名称重新导出）：
  P01 木栅栏、P02 营门（原"栅栏门"）、P04 拒马（待核）、C04 军需敞棚、C05 旗杆、G05 马道坡道、
  D03 栈桥端头平台、D04 系船桩群、H02 端头烽火台（待核）、H03 水寨木栅、H04 水门（待核）、
  H05 修船滑道、H07 浅滩岸坡、H08 水面块
不再收入：C03 圆帐、H06 浮台（总表"待定（可能弃用）"；总场景里的旧实例保留不动）

输出：02_Blender直接搭建/20_营地水岸套件_汉式/（套件 .blend、fbx/、renders/），并在下半总场景里原位替换返工件。
"""
import math, os, time, random

REPO = "C:/Users/pjwly/3D Objects/qiaolou_本地克隆/楼溯_第1章_巴丘瞭望/"
BASE = REPO + "02_Blender直接搭建/"
MASTER = REPO + "01_总场景/楼溯_第1章_巴丘瞭望_总场景.blend"
OUT = BASE + "20_营地水岸套件_汉式/"
B2 = BASE + "build_ch1_batch2.py"
RENDER = True
SWAP_MASTER = True

OLD = {
    "wall": BASE + "02_城墙与栅栏/城墙与栅栏_套件.blend",
    "camp": BASE + "03_营地建筑/营地建筑_套件.blend",
    "ground": BASE + "04_地面建筑_台阶_码头/地面建筑与码头_套件.blend",
    "harbor": BASE + "05_水域与港口结构/水域与港口结构_套件.blend",
}
CARRY = [  # (旧文件键, 旧集合名, 编号, 新名称, 备注)
    ("wall", "套件_P01_木栅栏直段", "P01", "木栅栏", ""),
    ("wall", "套件_P02_栅栏门", "P02", "营门", "改名"),
    ("wall", "套件_P04_拒马", "P04", "拒马", "待核"),
    ("camp", "营地套件_C04_军需敞棚", "C04", "军需敞棚", ""),
    ("camp", "营地套件_C05_旗杆", "C05", "旗杆", ""),
    ("ground", "地码套件_G05_马道坡道", "G05", "马道坡道", ""),
    ("ground", "地码套件_D03_栈桥端头平台", "D03", "栈桥端头平台", ""),
    ("ground", "地码套件_D04_系船桩群", "D04", "系船桩群", ""),
    ("harbor", "港口套件_H02_防波堤端头烽火台", "H02", "端头烽火台", "待核"),
    ("harbor", "港口套件_H03_水寨木栅", "H03", "水寨木栅", ""),
    ("harbor", "港口套件_H04_水门", "H04", "水门", "待核"),
    ("harbor", "港口套件_H05_修船滑道", "H05", "修船滑道", ""),
    ("harbor", "港口套件_H07_浅滩岸坡", "H07", "浅滩岸坡", ""),
    ("harbor", "港口套件_H08_水面块", "H08", "水面块", ""),
]

_here = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else ""
_ns = {"__name__": "lib"}
_p = B2 if os.path.isfile(B2) else os.path.join(_here, "build_ch1_batch2.py")
exec(compile(open(_p, encoding="utf-8").read(), "lib", "exec"), _ns)
for _k in ("G", "box", "bar", "tube", "cylz", "obox", "prism_xz", "xf", "seg_box", "slab", "roof_hip", "frustum", "stair",
           "railing", "water_jar", "COLORS", "_pp", "_sq"):
    globals()[_k] = _ns[_k]
big_table = _ns["_ns"]["big_table"]
COLORS = dict(COLORS)
COLORS.update({"炭": (0.10, 0.09, 0.08), "柴": (0.40, 0.31, 0.20), "车辙": (0.42, 0.35, 0.26), "编竹": (0.55, 0.47, 0.30)})

H = 1.2                    # 台地顶 = 岸面 = 桥面
WALL_H, WALL_T0, WALL_T1, SEG_L = 4.8, 3.4, 2.8, 6.0


def PR(fn, key=None):
    d = _pp[fn]()
    return d if key is None else d[key]


def bands(g, z0, z1, L, t_at, step=0.12, mat="夯层", lx=None):
    """沿 X 长 L 的夯土体两面加夯层线；t_at(z) 给出该高度的总厚。"""
    z = z0 + step
    while z < z1 - 0.02:
        t = t_at(z)
        frustum(g, mat, z-0.006, z+0.006, L if lx is None else lx, L if lx is None else lx, t+0.014, t+0.014)
        z += step


def banfeng(g, L, z0, z1, t_at, ban=0.6):
    """版缝：每一版（高 0.6）留一道竖向接缝，上下错缝。"""
    z = z0; k = 0
    while z < z1 - 0.1:
        zt = min(z + ban, z1)
        for x in ((-L/4, L/4) if k % 2 else (0.0,)):
            for sg in (-1, 1):
                t = t_at((z+zt)/2)
                g.add("夯层", box((x, sg*(t/2+0.008), (z+zt)/2), (0.03, 0.012, zt-z-0.05)))
        z = zt; k += 1


def crenel_parapet(g, x0, x1, y, z, h=1.5, t=0.5, mer=0.9, gap=0.5, sill=0.8, axis="x"):
    """夯土女墙带堞：下段实墙 sill 高，上段垛与缺口相间，垛顶瓦帽。"""
    def B(c, s):
        if axis == "x":
            g.add("夯土", box(c, s))
        else:
            g.add("夯土", box((c[1], c[0], c[2]), (s[1], s[0], s[2])))
    def C(c, s):
        if axis == "x":
            g.add("墙帽", box(c, s))
        else:
            g.add("墙帽", box((c[1], c[0], c[2]), (s[1], s[0], s[2])))
    L = x1 - x0
    B(((x0+x1)/2, y, z+sill/2), (L, t, sill))
    n = max(1, int((L + gap)/(mer + gap)))
    used = n*mer + (n-1)*gap; off = x0 + (L-used)/2
    for i in range(n):
        a = off + i*(mer+gap)
        B((a+mer/2, y, z+sill+(h-sill)/2), (mer, t, h-sill))
        C((a+mer/2, y, z+h+0.05), (mer+0.1, t+0.14, 0.1))
    C(((x0+x1)/2, y, z+sill+0.03), (L, t+0.1, 0.06))


# ================================================================== 城墙（W）
def wall_t(z): return WALL_T0 - (WALL_T0-WALL_T1)*z/WALL_H


def W01():
    g = G()
    frustum(g, "夯土", 0, WALL_H, SEG_L, SEG_L, WALL_T0, WALL_T1)
    bands(g, 0, WALL_H, SEG_L, wall_t)
    banfeng(g, SEG_L, 0, WALL_H, wall_t)
    crenel_parapet(g, -SEG_L/2, SEG_L/2, -WALL_T1/2+0.25, WALL_H)
    g.add("夯土", box((0, WALL_T1/2-0.15, WALL_H+0.3), (SEG_L, 0.3, 0.6)))           # 内侧宇墙
    g.add("墙帽", box((0, WALL_T1/2-0.15, WALL_H+0.63), (SEG_L, 0.42, 0.06)))
    g.add("土路", box((0, 0.1, WALL_H+0.01), (SEG_L, WALL_T1-1.0, 0.02)))              # 墙顶马道
    return {"W01_夯土城墙直段": g}


def W02():
    g = G(); S0, S1, Hh = 4.6, 4.0, WALL_H + 1.6
    t_at = lambda z: S0 - (S0-S1)*z/Hh
    frustum(g, "夯土", 0, Hh, S0, S1, S0, S1)
    z = 0.12
    while z < Hh - 0.05:
        s = t_at(z); frustum(g, "夯层", z-0.006, z+0.006, s+0.014, s+0.014, s+0.014, s+0.014); z += 0.12
    for sg in (-1, 1):
        crenel_parapet(g, -S1/2, S1/2, sg*(S1/2-0.25), Hh, h=1.4)
        crenel_parapet(g, -S1/2+0.5, S1/2-0.5, sg*(S1/2-0.25), Hh, h=1.4, axis="y")
    for sg in (-1, 1):                                                               # 射孔（暗槽）
        for zz in (2.9, 4.7):
            g.add("孔", box((0, sg*(t_at(zz)/2+0.01), zz), (0.2, 0.04, 0.8)))
    return {"W02_转角夯土墩": g}


def W03():
    g = G(); GW, GH = 3.0, 3.6
    lw = SEG_L/2 - GW/2
    for sx in (-1, 1):
        xm = sx*(GW/2 + lw/2)
        frustum(g, "夯土", 0, WALL_H, lw, lw, WALL_T0, WALL_T1, cx=xm)
        z = 0.12
        while z < WALL_H - 0.02:
            t = wall_t(z); frustum(g, "夯层", z-0.006, z+0.006, lw, lw, t+0.014, t+0.014, cx=xm); z += 0.12
    g.add("夯土", box((0, 0, (GH+0.55+WALL_H)/2), (GW, WALL_T1-0.05, WALL_H-GH-0.55)))
    for sx in (-1, 1):                                                               # 排叉柱 + 地栿
        y = -WALL_T0/2 + 0.3
        while y < WALL_T0/2 - 0.2:
            g.add("木深", box((sx*(GW/2-0.12), y, GH/2), (0.24, 0.24, GH)))
            y += 0.55
        g.add("木深", box((sx*(GW/2-0.12), 0, 0.08), (0.28, WALL_T0-0.3, 0.16)))
        g.add("木深", box((sx*(GW/2-0.12), 0, GH+0.1), (0.3, WALL_T0-0.3, 0.2)))
    for yy in (-WALL_T0/2+0.4, 0, WALL_T0/2-0.4):                                     # 木过梁（平梁）
        g.add("木深", box((0, yy, GH+0.32), (GW+0.6, 0.3, 0.3)))
    for i in range(11):
        g.add("木", box((-GW/2+0.15+i*(GW-0.3)/10, 0, GH+0.52), (0.14, WALL_T0-0.5, 0.1)))
    for sx in (-1, 1):                                                               # 双扇木门半开
        hx, hy = sx*(GW/2-0.25), -WALL_T0/2+0.62
        ang = math.radians(90 + sx*62)
        d = (math.cos(ang), math.sin(ang), 0)
        lw2 = GW/2 - 0.25
        c = (hx + d[0]*lw2/2, hy + d[1]*lw2/2, GH/2 - 0.05)
        g.add("门板", obox(c, d, (-d[1], d[0], 0), (0, 0, 1), lw2/2, 0.06, GH/2 - 0.12))
        for zz in (0.6, 1.2, 1.8, 2.4, 3.0):
            for t in (0.25, 0.6, 0.95):
                p = (hx + d[0]*lw2*t - d[1]*0.07, hy + d[1]*lw2*t + d[0]*0.07, zz)
                g.add("铜", box(p, (0.06, 0.06, 0.06)))
    crenel_parapet(g, -SEG_L/2, SEG_L/2, -WALL_T1/2+0.25, WALL_H)
    g.add("夯土", box((0, WALL_T1/2-0.15, WALL_H+0.3), (SEG_L, 0.3, 0.6)))
    g.add("墙帽", box((0, WALL_T1/2-0.15, WALL_H+0.63), (SEG_L, 0.42, 0.06)))
    return {"W03_城门段": g}


def W04():
    g = G(); n, W = 16, 1.8
    rise, tread = WALL_H/n, 0.5; L = n*tread
    for i in range(n):
        x = -L/2 + i*tread + tread/2; h = (i+1)*rise
        g.add("夯土", box((x, W/2, h/2), (tread, W-0.05, h)))
        g.add("木深", tube((x - tread/2 + 0.06, 0.05, h - 0.06), (x - tread/2 + 0.06, W - 0.05, h - 0.06), 0.07, 6))   # 木踏口
        if i % 2 == 0:
            g.add("木深", cylz((x - tread/2 + 0.06, 0.1, h - 0.4), 0.04, 0.42, 5))
    g.add("夯土", prism_xz([(-L/2, 0), (L/2, 0), (L/2, WALL_H+0.5), (-L/2, 0.5)], W, W+0.3))     # 外侧护墙
    ang = math.atan2(WALL_H, L)
    g.add("墙帽", obox((0, W+0.15, WALL_H/2+0.53), (math.cos(ang), 0, math.sin(ang)), (0, 1, 0), (-math.sin(ang), 0, math.cos(ang)), math.hypot(L, WALL_H)/2, 0.24, 0.05))
    return {"W04_登城土阶": g}


def P03():
    g = G(); S0, S1, Hh = 1.6, 1.35, 4.6
    t_at = lambda z: S0 - (S0-S1)*z/Hh
    frustum(g, "夯土", 0, Hh, S0, S1, S0, S1)
    z = 0.12
    while z < Hh - 0.02:
        s = t_at(z); frustum(g, "夯层", z-0.006, z+0.006, s+0.014, s+0.014, s+0.014, s+0.014); z += 0.12
    g.add("墙帽", box((0, 0, Hh+0.05), (S1+0.3, S1+0.3, 0.1)))                       # 草泥瓦帽
    g.add("瓦深", box((0, 0, Hh+0.16), (S1-0.2, S1-0.2, 0.12)))
    for z in (0.7, 2.2):                                                              # 预埋横档木（接栅栏）
        for sx in (-1, 1):
            g.add("木深", box((sx*(t_at(z)/2+0.12), 0.2, z), (0.3, 0.14, 0.14)))
    return {"P03_夯土墩": g}


# ================================================================== 营地（C）
def guy(g, a, b):
    g.add("绳", tube(a, b, 0.012, 4))
    g.add("木深", tube((b[0], b[1], b[2]-0.25), (b[0], b[1], b[2]+0.18), 0.04, 5, 0.02))


def C01():
    P = {}
    DW, DD, DH = 9.4, 7.4, 0.38
    W, D, Hw, rise = 8.0, 6.0, 2.6, 1.9
    zf = DH + 0.02
    g = G()                                                                         # 木台基
    g.add("土路", box((0, 0, 0.05), (DW+0.3, DD+0.3, 0.1)))
    for k in range(int(DW/0.6)+1):
        x = -DW/2 + k*0.6
        g.add("船板深", box((x, 0, DH/2), (0.14, DD, DH-0.06)))
    for k in range(int(DD/0.24)):
        g.add("地板", box((0, -DD/2 + 0.12 + k*0.24, DH-0.02), (DW, 0.22, 0.05)))
    for k in range(3):
        g.add("船板深", box((0, -DD/2-0.3-k*0.3, (DH*(3-k)/3)/2), (2.6, 0.3, DH*(3-k)/3)))
    P["台基"] = g
    g = G()                                                                         # 帐柱与帐顶骨架
    posts = [(x, y) for x in (-W/2, -W/6, W/6, W/2) for y in (-D/2, D/2)] + [(x, 0) for x in (-W/2, W/2)]
    for (x, y) in posts:
        g.add("木深", cylz((x, y, zf), 0.08, Hw, 8))
    for x in (-1.0, 1.0):
        g.add("木深", cylz((x, 0, zf), 0.11, Hw + rise + 0.2, 8))
    g.add("木深", tube((-1.2, 0, zf+Hw+rise), (1.2, 0, zf+Hw+rise), 0.07, 6))
    P["帐柱"] = g
    g = G()                                                                         # 帷幕围帐（褶）、门帘、垂檐
    for (p0, p1) in (((-W/2, -D/2), (W/2, -D/2)), ((W/2, -D/2), (W/2, D/2)), ((W/2, D/2), (-W/2, D/2)), ((-W/2, D/2), (-W/2, -D/2))):
        L = math.hypot(p1[0]-p0[0], p1[1]-p0[1]); m = int(L/0.4)
        for i in range(m):
            f0, f1 = i/m, (i+1)/m
            q0 = (p0[0]+(p1[0]-p0[0])*f0, p0[1]+(p1[1]-p0[1])*f0)
            q1 = (p0[0]+(p1[0]-p0[0])*f1, p0[1]+(p1[1]-p0[1])*f1)
            nx, ny = (p1[1]-p0[1])/L, -(p1[0]-p0[0])/L
            off = 0.035 if i % 2 else -0.035
            if p0[1] == -D/2 and p1[1] == -D/2 and abs((q0[0]+q1[0])/2) < 1.25:
                continue
            seg_box(g, "帐布", (q0[0]+nx*off, q0[1]+ny*off), (q1[0]+nx*off, q1[1]+ny*off), zf, zf+Hw, 0.03)
    for sx in (-1, 1):
        g.add("帷幕", tube((sx*1.2, -D/2-0.1, zf+0.1), (sx*1.2, -D/2-0.1, zf+Hw-0.1), 0.14, 10, 0.1))
        g.add("绳", tube((sx*1.2-0.16, -D/2-0.12, zf+1.2), (sx*1.2+0.16, -D/2-0.12, zf+1.2), 0.02, 4))
    g.add("帷幕", box((0, -D/2-0.06, zf+Hw-0.2), (2.6, 0.04, 0.4)))
    for (cx, cy, sx, sy) in ((0, -D/2-0.55, W+1.1, 0.03), (0, D/2+0.55, W+1.1, 0.03), (-W/2-0.55, 0, 0.03, D+1.1), (W/2+0.55, 0, 0.03, D+1.1)):
        g.add("帷幕", box((cx, cy, zf+Hw-0.12), (sx, sy, 0.36)))                   # 单檐垂檐
    P["帷幕围帐"] = g
    g = G()
    roof_hip(g, W, D, zf+Hw, rise, "帐布", over=0.55, ribs=False, ridge_mat="帐布深")
    P["单檐帐顶"] = g
    g = G()                                                                         # 拉绳地桩、门旗
    for sx in (-1, 1):
        for sy in (-1, 1):
            guy(g, (sx*(W/2+0.4), sy*(D/2+0.4), zf+Hw-0.1), (sx*(DW/2+1.4), sy*(DD/2+1.4), 0.0))
        _sq["banner"](g, sx*3.4, -DD/2-2.8, 0.0, h=6.0, w=1.0, l=1.8, mat="旗红", tail=True)
    P["拉绳与门旗"] = g
    g = G()                                                                         # 帐内：议防陈设
    xf(g, PR("int04", "三扇折屏"), 0, 2.3, zf)
    xf(g, PR("int02", "长席"), 0, 1.5, zf)
    xf(g, PR("int03", "凭几"), 0, 1.75, zf)
    big_table(g, 0, 0.35, zf)
    xf(g, PR("prp10", "帛图_展开"), 0, 0.35, zf+0.305)
    xf(g, PR("prp12", "简牍_军令_卷"), 0.75, 1.1, zf)
    for sx in (-1, 1):
        for y in (0.6, -0.8, -2.1):
            xf(g, PR("int02", "坐席"), sx*2.9, y, zf)
            xf(g, PR("int01", "低案"), sx*2.15, y, zf, 90)
        xf(g, PR("int06", "铜行灯"), sx*1.3, 1.4, zf)
        xf(g, PR("int06", "陶豆形灯"), sx*3.6, 2.4, zf)
    P["帐内陈设"] = g
    return P


def C02_parts(stage):
    """stage: 1 立架；2 半覆帐布；3 完成。脊沿 X，长 8、深 4.4，檐高 1.75，脊高 3.35，正面朝 -Y。"""
    L, D, ze, zr, ov = 8.0, 4.4, 1.75, 3.35, 0.35
    g = G()
    n = 6
    for k in range(n+1):
        x = -L/2 + L*k/n
        for sy in (-1, 1):
            g.add("木深", cylz((x, sy*D/2, -0.2), 0.065, ze+0.25, 7))
            g.add("木", tube((x, sy*D/2, ze), (x, 0, zr), 0.045, 5))                 # 椽杆
        if k in (0, n//2, n):
            g.add("木深", cylz((x, 0, -0.2), 0.08, zr+0.3, 7))
    g.add("木深", tube((-L/2-0.3, 0, zr+0.04), (L/2+0.3, 0, zr+0.04), 0.07, 7))
    for sy in (-1, 1):
        g.add("木深", tube((-L/2-0.1, sy*D/2, ze), (L/2+0.1, sy*D/2, ze), 0.05, 6))
    parts = {"骨架": g}
    if stage < 3:
        b = G()                                                                     # 地上卷起的帐布、木桩、绳卷
        b.add("帐布", tube((-2.5, -D/2-1.4, 0.3), (1.5, -D/2-1.4, 0.3), 0.3, 10))
        b.add("帐布深", tube((-2.5, -D/2-1.4, 0.3), (-2.52, -D/2-1.4, 0.3), 0.31, 10))
        for k in range(8):
            b.add("木深", tube((2.3+k*0.1, -D/2-1.6, 0.05), (2.3+k*0.1, -D/2-0.9, 0.08), 0.035, 4))
        b.add("绳", cylz((3.6, -D/2-1.3, 0), 0.25, 0.12, 10, 0.18))
        parts["地上帐布与木桩"] = b
    if stage >= 2:
        c = G()
        sides = (1,) if stage == 2 else (-1, 1)
        for sy in sides:                                                             # 帐顶两坡（施工态只覆后坡）
            ye = sy*(D/2+ov); k_ = (zr-ze)/(D/2)
            slab(c, "帐布", [(-L/2-0.25, ye, ze - ov*k_), (L/2+0.25, ye, ze - ov*k_), (L/2+0.25, 0, zr+0.08), (-L/2-0.25, 0, zr+0.08)][::(1 if sy < 0 else -1)], 0.03)
        if stage == 3:
            for sx in (-1, 1):                                                       # 山面
                c.add("帐布", ([(sx*L/2, -D/2, 0.0), (sx*L/2, D/2, 0.0), (sx*L/2, D/2, ze), (sx*L/2, 0, zr), (sx*L/2, -D/2, ze)], [(0, 1, 2, 3, 4), (4, 3, 2, 1, 0)]))
            seg_box(c, "帐布", (-L/2, D/2+0.02), (L/2, D/2+0.02), 0.0, ze, 0.03)       # 后墙
            for (a, b_) in ((-L/2, -1.6), (1.6, L/2)):                                 # 前墙两段，中间卷帘敞开
                seg_box(c, "帐布", (a, -D/2-0.02), (b_, -D/2-0.02), 0.0, ze, 0.03)
            c.add("帐布深", tube((-1.6, -D/2-0.1, ze-0.15), (1.6, -D/2-0.1, ze-0.15), 0.12, 10))
            for sx in (-1, 1):
                for sy in (-1, 1):
                    guy(c, (sx*(L/2+0.2), sy*(D/2+ov), ze-0.05), (sx*(L/2+1.0), sy*(D/2+1.4), 0.0))
        parts["帐布"] = c
    if stage == 3:
        d = G()
        for x in (-2.6, -0.9, 0.9, 2.6):
            xf(d, PR("int02", "长席"), x, 0.6, 0.0, 90, 1.0)
        parts["帐内草席"] = d
    return parts


def C06():
    g = G()
    W, D, Hh = 1.4, 0.8, 0.55
    g.add("夯土", box((0, 0, Hh/2), (W, D, Hh)))                                    # 灶体（泥筑）
    g.add("泥壁", box((0, 0, Hh+0.015), (W+0.04, D+0.04, 0.03)))
    g.add("夯土", box((0, -D/2-0.03, Hh+0.12), (W+0.1, 0.08, 0.3)))                # 挡火墙
    g.add("炭", box((0, -D/2-0.005, 0.2), (0.38, 0.02, 0.28)))                      # 灶门
    g.add("炭", box((0, -D/2-0.25, 0.02), (0.6, 0.4, 0.04)))                        # 灰烬
    for (x, r) in ((-0.32, 0.22), (0.35, 0.2)):                                      # 两火眼 + 陶釜
        g.add("炭", cylz((x, 0.05, Hh+0.03), r, 0.005, 14))
        g.add("灰陶", cylz((x, 0.05, Hh+0.0), r*0.75, 0.12, 14, r*1.05))
        g.add("灰陶", cylz((x, 0.05, Hh+0.12), r*1.05, 0.06, 14, r*0.9))
    g.add("灰陶", cylz((-0.32, 0.05, Hh+0.18), 0.17, 0.22, 14, 0.22))               # 甑
    g.add("灰陶", cylz((-0.32, 0.05, Hh+0.4), 0.235, 0.04, 14, 0.22))
    g.add("木", cylz((-0.32, 0.05, Hh+0.44), 0.2, 0.03, 14))                        # 甑盖
    g.add("夯土", cylz((0.55, D/2-0.1, Hh), 0.1, 0.55, 8, 0.07))                    # 烟囱
    for k in range(5):                                                               # 柴
        g.add("柴", tube((0.9+k*0.07, -0.6, 0.06+(k % 2)*0.1), (1.6+k*0.05, 0.2, 0.06+(k % 2)*0.1), 0.045, 5))
    water_jar(g, -1.1, 0.4, 0.0)
    return {"C06_土灶": g}


# ================================================================== 地面（G）
def G01():
    g = G(); W = 8.0
    frustum(g, "夯土", 0, H, W, W-0.2, W, W-0.2)
    z = 0.12
    while z < H - 0.02:
        s = W - 0.2*z/H; frustum(g, "夯层", z-0.006, z+0.006, s+0.014, s+0.014, s+0.014, s+0.014); z += 0.12
    a = (W-0.2)/2 - 0.12
    for (p0, p1) in (((-a, -a), (a, -a)), ((a, -a), (a, a)), ((a, a), (-a, a)), ((-a, a), (-a, -a))):
        g.add("木深", tube((p0[0], p0[1], H+0.06), (p1[0], p1[1], H+0.06), 0.12, 7))
    g.add("土路", box((0, 0, H+0.005), (W-0.6, W-0.6, 0.01)))
    return {"G01_夯土台地": g}


def G02():
    g = G(); Wd, rise, tread, n = 3.0, 0.15, 0.36, 7
    run = n*tread
    for i in range(1, n+1):
        y1 = -(n+1-i)*tread + tread; y0 = y1 - tread
        top = i*rise
        g.add("夯土", box((0, (y0+y1)/2, top/2), (Wd, tread, top)))
        g.add("木深", tube((-Wd/2, y0+0.07, top-0.05), (Wd/2, y0+0.07, top-0.05), 0.075, 7))
        for sx in (-1, 1):
            g.add("木深", cylz((sx*(Wd/2-0.2), y0-0.02, top-0.3), 0.035, 0.32, 5))
    for sx in (-1, 1):
        g.add("夯土", ([(sx*(Wd/2), 0, 0), (sx*(Wd/2), 0, H), (sx*(Wd/2), -run, 0), (sx*(Wd/2+0.6), 0, 0)],
                       [(0, 1, 2), (2, 1, 0), (0, 3, 1), (1, 3, 0), (1, 3, 2), (2, 3, 1), (0, 2, 3), (3, 2, 0)]))
    return {"G02_木阶": g}


def G03():
    g = G(); L, Hh = 6.0, 1.0
    x = -L/2 + 0.15
    while x < L/2:
        g.add("木深", cylz((x, -0.2, -0.3), 0.08, Hh+0.38, 6, 0.06)); x += 0.3
    for k in range(5):
        g.add("木板", box((0, -0.08, 0.1+k*0.19), (L, 0.06, 0.18)))
    slab(g, "夯土", [(-L/2, -0.04, Hh), (L/2, -0.04, Hh), (L/2, 0.7, Hh), (-L/2, 0.7, Hh)], Hh)
    for x in (-2.4, -0.8, 0.8, 2.4):                                                   # 拉杆与锚桩
        g.add("木深", tube((x, -0.2, Hh-0.25), (x, 0.65, Hh-0.25), 0.04, 5))
        g.add("木深", cylz((x, 0.65, Hh-0.6), 0.06, 0.55, 6))
    return {"G03_挡土墙": g}


def G04():
    g = G(); L, Wd = 6.0, 2.4
    g.add("土路", box((0, 0, 0.02), (L, Wd, 0.04)))
    for sy in (-0.55, 0.55):                                                          # 车辙
        g.add("车辙", box((0, sy, 0.041), (L, 0.16, 0.004)))
    rng = random.Random(4)
    for k in range(5):                                                                # 垫木（泥洼处）
        x = -2.3 + k*0.42 + rng.uniform(-0.04, 0.04)
        g.add("木深", obox((x, 0, 0.05), (math.cos(0.04), math.sin(0.04), 0), (-math.sin(0.04), math.cos(0.04), 0), (0, 0, 1), 0.08, Wd/2-0.1, 0.04))
    for sy in (-1, 1):
        g.add("草", box((0, sy*(Wd/2+0.1), 0.015), (L, 0.25, 0.03)))
    return {"G04_土路与垫木": g}


# ================================================================== 码头（D）与堤（H）——原点 z=0 为水面
def lashing(g, x, y, z, r):
    g.add("绳", tube((x, y, z-0.06), (x, y, z+0.06), r+0.02, 8))


def D01():
    g = G(); L, T, zb = 6.0, 2.0, -1.6
    x = -L/2 + 0.17
    while x < L/2:
        g.add("木深", cylz((x, -0.02, zb), 0.13, H + 0.2 - zb, 8, 0.12)); x += 0.34
    for z in (0.3, H-0.15):                                                           # 横向围檩
        g.add("木深", tube((-L/2, -0.2, z), (L/2, -0.2, z), 0.09, 7))
    for k in range(int((H + 1.0)/0.2)):
        g.add("木板", box((0, 0.16, -1.0 + 0.1 + k*0.2), (L, 0.05, 0.18)))
    g.add("夯土", box((0, T/2+0.1, (zb+H)/2), (L, T-0.2, H - zb)))
    g.add("土路", box((0, T/2+0.1, H+0.005), (L, T-0.2, 0.01)))
    for x in (-2.0, 0.0, 2.0):                                                         # 拉杆锚桩
        g.add("木深", tube((x, -0.2, H-0.3), (x, T-0.1, H-0.3), 0.05, 5))
        g.add("木深", cylz((x, T-0.1, H-1.2), 0.1, 1.15, 7))
    for x in (-1.6, 1.6):                                                              # 系船木桩
        g.add("木深", cylz((x, 0.55, H), 0.14, 0.7, 8, 0.12))
        lashing(g, x, 0.55, H+0.45, 0.13)
    for x in (-2.6, -0.6):
        g.add("木深", tube((x, -0.3, -0.6), (x, -0.3, H-0.05), 0.11, 7))                # 护舷木
    stair(g, (1.5, -1.2, -0.3), (1.5, -0.35, H-0.05), 0.9, rail=False)               # 下水木阶（贴桩）
    return {"D01_木桩护岸": g}


def D02(Lg=6.0):
    g = G(); Wd, zb = 3.0, -2.2
    xs = (-1.3, 1.3)
    ys = [-1.0 - 2.0*k for k in range(int(Lg/2))]
    for x in xs:
        for y in ys:
            g.add("木深", cylz((x, y, zb), 0.17, H - 0.25 - zb, 10, 0.15))
            lashing(g, x, y, H-0.3, 0.17)
    for y in ys:
        g.add("木深", box((0, y, H-0.32), (Wd+0.4, 0.24, 0.24)))
        g.add("木", tube((xs[0], y, -0.3), (xs[1], y, H-0.45), 0.06, 6))
        g.add("木", tube((xs[1], y, -0.3), (xs[0], y, H-0.45), 0.06, 6))
    for x in (-1.3, -0.45, 0.45, 1.3):
        g.add("木深", box((x, -Lg/2, H-0.15), (0.18, Lg, 0.2)))
    y = 0.0; rng = random.Random(int(Lg*10))
    while y > -Lg + 0.05:
        w = 0.24*rng.uniform(0.85, 1.1)
        g.add("木" if rng.random() > 0.2 else "木深", box((0, y - w/2, H-0.04), (Wd+0.2, w-0.025, 0.07))); y -= w
    for sx in (-1, 1):
        n = int(Lg/1.5) + 1
        for i in range(n):
            yy = -0.15 - (Lg-0.3)*i/(n-1)
            g.add("木深", cylz((sx*(Wd/2+0.02), yy, H-0.2), 0.07, 1.25, 7))
        for zz in (H+0.95, H+0.5):
            g.add("木", tube((sx*(Wd/2+0.02), -0.1, zz), (sx*(Wd/2+0.02), -Lg+0.1, zz), 0.05, 6))
    return {"D02_木栈桥段" + ("" if Lg == 6.0 else "_%gm短段" % Lg): g}


def H01():
    g = G(); L, cw, zb = 6.0, 1.5, -2.0
    k = 1.5; bw = cw + (H - zb)*k
    g.add("夯土", prism_xz([(-L/2, zb), (L/2, zb), (L/2, H), (-L/2, H)], -cw, cw))
    for sy in (-1, 1):
        x = -L/2 + 0.15
        while x < L/2:
            g.add("木深", cylz((x, sy*cw, zb), 0.12, H + 0.25 - zb, 7, 0.1)); x += 0.5
        for j in range(int((H - zb + 0.1)/0.16)):                                    # 编竹
            z = zb + 0.1 + j*0.16
            g.add("编竹", box((0, sy*(cw + (0.06 if j % 2 else -0.06)), z), (L, 0.05, 0.12)))
        rows = int((H - 0.1 - zb)/0.32)
        for r in range(rows):                                                          # 柴捆护坡
            z = H - 0.3 - r*0.32
            y = sy*(cw + 0.25 + (H - 0.3 - z)*k)
            g.add("柴", tube((-L/2, y, z), (L/2, y, z), 0.17, 7))
            for xx in (-2.2, 0.0, 2.2):
                lashing(g, xx, y, z, 0.17) if False else g.add("绳", tube((xx, y, z-0.2), (xx, y, z+0.2), 0.19, 8))
    g.add("土路", box((0, 0, H+0.005), (L, 2*cw-0.2, 0.01)))
    return {"H01_木桩堤段": g}


REWORK = [  # (编号, 名称, 构建函数, 显示位置)
    ("W01", "夯土城墙直段", W01), ("W02", "转角夯土墩", W02), ("W03", "城门段", W03), ("W04", "登城土阶", W04),
    ("P03", "夯土墩", P03),
    ("C01", "中军帐", C01), ("C02", "军帐", lambda: C02_parts(3)), ("C02s1", "军帐_施工1_立架", lambda: C02_parts(1)),
    ("C02s2", "军帐_施工2_半覆", lambda: C02_parts(2)), ("C06", "土灶", C06),
    ("G01", "夯土台地", G01), ("G02", "木阶", G02), ("G03", "挡土墙", G03), ("G04", "土路与垫木", G04),
    ("D01", "木桩护岸", D01), ("D02", "木栈桥段", D02), ("D02s", "木栈桥段_3m短段", lambda: D02(3.0)), ("H01", "木桩堤段", H01),
]
SWAP = {"W01": "W01", "W02": "W02", "W03": "W03", "W04": "W04", "P03": "P03", "C01": "C01", "C02": "C02", "C06": "C06",
        "G01": "G01", "G02": "G02", "G03": "G03", "G04": "G04", "D01": "D01", "D02": "D02", "H01": "H01"}


# ================================================================== Blender
def run():
    import bpy, bmesh, subprocess, shutil, re
    from mathutils import Vector
    T0 = time.time(); logl = []

    def LOG(s):
        logl.append("[%5.1fs] %s" % (time.time()-T0, s)); print(logl[-1])

    bpy.ops.wm.read_homefile(use_empty=True)
    win = bpy.context.window_manager.windows[0]
    mats = {}
    for k, rgb in COLORS.items():
        m = bpy.data.materials.new("CH01_" + k); m.diffuse_color = (*rgb, 1)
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
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        uv = bm.loops.layers.uv.new("UVMap")
        for f in bm.faces:
            n = f.normal; ax = max(range(3), key=lambda i: abs(n[i]))
            for l in f.loops:
                c = l.vert.co
                l[uv].uv = (c.y, c.z) if ax == 0 else ((c.x, c.z) if ax == 1 else (c.x, c.y))
        bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new(name, me); col.objects.link(ob)
        return ob, len(me.polygons)

    def cam(scene, nm, loc, tgt, lens=35):
        cd = bpy.data.cameras.new("CAM_" + nm); cd.lens = lens; cd.clip_start = 0.05; cd.clip_end = 2000
        co = bpy.data.objects.new("CAM_" + nm, cd); co.name = "CAM_" + nm
        scene.collection.objects.link(co); co.location = loc
        co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()

    def export(path, obs, sc):
        try:
            with bpy.context.temp_override(window=win, scene=sc, view_layer=sc.view_layers[0], selected_objects=obs, active_object=obs[0]):
                bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={"MESH"}, apply_unit_scale=True,
                                         use_mesh_modifiers=True, axis_forward="-Z", axis_up="Y", mesh_smooth_type="FACE")
        except Exception as e:
            LOG("FBX 失败 %s %r" % (os.path.basename(path), e))

    for d in ("", "fbx/", "renders/"):
        os.makedirs(OUT + d, exist_ok=True)
    for d in ("fbx/", "renders/"):
        for f in os.listdir(OUT + d):
            try: os.remove(OUT + d + f)
            except Exception: pass

    sc = bpy.data.scenes.new("第1章_营地水岸套件_汉式"); win.scene = sc
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading
    sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_cavity = True; sh.cavity_type = "BOTH"
    sh.show_object_outline = True; sh.show_shadows = True; sh.background_type = "WORLD"
    sc.display.shadow_focus = 0.1; sc.display.light_direction = (0.35, 0.45, 0.82); sc.display.render_aa = "16"
    sc.render.resolution_x, sc.render.resolution_y = 1600, 900
    wd = bpy.data.worlds.new("汉式套件_天空"); wd.color = (0.74, 0.77, 0.80); sc.world = wd
    src = bpy.data.collections.new("_源_汉式套件"); sc.collection.children.link(src)
    kit = {}; summary = []
    # ---- 返工件
    for pid, name, fn in REWORK:
        code = pid[:3]
        col = bpy.data.collections.new("汉式套件_%s_%s" % (code, name)); src.children.link(col)
        obs = []; nf = 0
        for pn, g in fn().items():
            ob, n = mk("%s_%s_%s" % (code, name, pn), g, col); obs.append(ob); nf += n
        export(OUT + "fbx/%s_%s.fbx" % (code, name), obs, sc)
        kit[pid] = col
        LOG("返工 %s %s：%d 件，%d 面" % (code, name, len(obs), nf)); summary.append("%s %s %d 面（返工）" % (code, name, nf))
    # ---- 沿用件（从旧套件追加、改名、导出）
    for key, oldname, pid, name, note in CARRY:
        path = OLD[key]
        if not os.path.isfile(path):
            LOG("缺少 %s" % path); continue
        with bpy.data.libraries.load(path, link=False) as (df, dt):
            dt.collections = [oldname] if oldname in df.collections else []
        if not dt.collections or dt.collections[0] is None:
            LOG("旧套件里找不到 %s" % oldname); continue
        c = dt.collections[0]; c.name = "汉式套件_%s_%s" % (pid, name); src.children.link(c)
        obs = [o for o in c.all_objects if o.type == "MESH"]
        if obs:
            export(OUT + "fbx/%s_%s.fbx" % (pid, name), obs, sc)
        kit[pid] = c
        LOG("沿用 %s %s%s：%d 件" % (pid, name, ("（%s）" % note) if note else "", len(obs)))
        summary.append("%s %s（沿用%s）" % (pid, name, ("，" + note) if note else ""))
    # ---- 展示：集合实例排成四排
    show = bpy.data.collections.new("套件展示"); sc.collection.children.link(show)
    rows = {"W": (0, 0), "P": (0, 0), "C": (0, 22), "G": (0, 44), "D": (0, 64), "H": (0, 64)}
    xcur = {"W": -40.0, "C": -40.0, "G": -40.0, "D": -40.0}
    order = ["W01", "W02", "W03", "W04", "P01", "P02", "P03", "P04",
             "C01", "C02s1", "C02s2", "C02", "C04", "C05", "C06",
             "G01", "G02", "G03", "G04", "G05",
             "D01", "D02", "D02s", "D03", "D04", "H01", "H02", "H03", "H04", "H05", "H07"]
    width = {"W01": 7, "W02": 6, "W03": 7, "W04": 9, "P01": 5, "P02": 5, "P03": 3, "P04": 4, "C01": 16, "C02s1": 11, "C02s2": 11, "C02": 11,
             "C04": 8, "C05": 4, "C06": 4, "G01": 10, "G02": 5, "G03": 8, "G04": 8, "G05": 6, "D01": 8, "D02": 5, "D02s": 5, "D03": 9,
             "D04": 3, "H01": 14, "H02": 14, "H03": 8, "H04": 13, "H05": 10, "H07": 8}
    spot = {}
    for pid in order:
        if pid not in kit:
            continue
        r = {"W": "W", "P": "W", "C": "C", "G": "G", "D": "D", "H": "D"}[pid[0]]
        w = width.get(pid, 8)
        x = xcur[r] + w/2
        e = bpy.data.objects.new("展示_" + pid, None); e.instance_type = "COLLECTION"; e.instance_collection = kit[pid]
        e.location = (x, rows[pid[0]][1], 0); show.objects.link(e)
        spot[pid] = (x, rows[pid[0]][1])
        xcur[r] += w + 1.5
    if "H08" in kit:
        e = bpy.data.objects.new("展示_H08_水面", None); e.instance_type = "COLLECTION"; e.instance_collection = kit["H08"]
        e.location = (spot.get("D02", (0, 64))[0] + 30, 64, 0); e.scale = (5, 1.4, 1); show.objects.link(e)
    for lc in sc.view_layers[0].layer_collection.children:
        if lc.name == src.name:
            lc.exclude = True
    gm = bpy.data.meshes.new("地面"); gm.from_pydata([(-60, -15, -0.003), (130, -15, -0.003), (130, 56, -0.003), (-60, 56, -0.003)], [], [(0, 1, 2, 3)])
    gmm = bpy.data.materials.new("地面"); gmm.diffuse_color = (*COLORS["草地"], 1); gm.materials.append(gmm)
    sc.collection.objects.link(bpy.data.objects.new("地面(仅预览，码头排除外)", gm))

    def S(pid, dx=0, dy=0): x, y = spot.get(pid, (0, 0)); return (x+dx, y+dy)
    views = [("汉式01_城墙与栅栏排", (S("W03")[0], -22, 12), (S("W04")[0]-4, 0, 2.5), 30),
             ("汉式02_城门段近景", (S("W03")[0]+3, -8, 3.0), (S("W03")[0], 0, 2.6), 28),
             ("汉式03_营地排", (S("C02")[0], 4, 14), (S("C02")[0]-6, 22, 1.5), 30),
             ("汉式04_中军帐_帐内", (S("C01")[0]+0.0, 22-2.6, 1.9), (S("C01")[0], 22+1.2, 0.8), 22),
             ("汉式05_军帐三步施工态", (S("C02s2")[0], 22-14, 6), (S("C02s2")[0], 22, 1.4), 32),
             ("汉式06_土灶", (S("C06")[0]+1.4, 22-2.2, 1.6), (S("C06")[0], 22, 0.5), 30),
             ("汉式07_地面排", (S("G03")[0], 44-16, 9), (S("G03")[0], 44, 0.5), 30),
             ("汉式08_码头与堤", (S("D02")[0]+6, 64-24, 10), (S("D02")[0]+4, 64, 0.5), 30),
             ("汉式09_木桩护岸近景", (S("D01")[0]+3, 64-5, 2.2), (S("D01")[0], 64, 0.6), 28)]
    for v in views:
        cam(sc, *v)
    sc.camera = [o for o in sc.objects if o.type == "CAMERA"][0]
    path = OUT + "第1章_营地水岸套件_汉式.blend"
    bpy.data.libraries.write(path, {sc, wd}, fake_user=False, compress=True)
    LOG("已写出 %s" % os.path.basename(path))
    if RENDER:
        r = subprocess.run([bpy.app.binary_path, "-b", path, "--python", REPO + "01_总场景/render_views.py", "--", OUT + "renders", "ALL"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        line = [l for l in r.stdout.splitlines() if l.startswith("RENDERED")]
        LOG("渲染套件 → %s" % (line[0][:40] if line else ("失败 " + r.stderr[-300:])))

    # ---- 总场景：返工件原位替换
    if SWAP_MASTER and os.path.isfile(MASTER):
        bak = MASTER.replace(".blend", "_换汉式套件前备份.blend")
        if not os.path.isfile(bak):
            shutil.copy2(MASTER, bak); LOG("已备份总场景 → %s" % os.path.basename(bak))
        bpy.ops.wm.open_mainfile(filepath=MASTER, load_ui=False)
        msc = bpy.data.scenes["楼溯_第1章_巴丘瞭望_总场景"] if "楼溯_第1章_巴丘瞭望_总场景" in bpy.data.scenes else bpy.data.scenes[0]
        if any(c.name.startswith("汉式套件_") for c in bpy.data.collections):
            LOG("总场景里已有汉式套件，跳过替换（避免重复）")
        else:
            want = ["汉式套件_%s_%s" % (pid[:3], name) for pid, name, _ in REWORK if pid in SWAP]
            with bpy.data.libraries.load(path, link=False) as (df, dt):
                dt.collections = [n for n in want if n in df.collections]
            src_parent = next((c for c in bpy.data.collections if c.name == "_源_Blender套件"), msc.collection)
            newc = {}
            for c in dt.collections:
                if c is None:
                    continue
                src_parent.children.link(c)
                newc[c.name.split("_")[1]] = c
            pat = re.compile(r"套件_([A-Z]\d\d)_")
            n = 0; old_used = set()
            for o in msc.objects:
                ic = o.instance_collection if o.instance_type == "COLLECTION" else None
                if ic is None or ic.name.startswith("汉式套件_"):
                    continue
                m = pat.search(ic.name)
                if m and m.group(1) in newc:
                    old_used.add(ic.name); o.instance_collection = newc[m.group(1)]; n += 1
            for nm in old_used:
                c = bpy.data.collections.get(nm)
                for parent in [p for p in bpy.data.collections if c and c.name in [ch.name for ch in p.children]]:
                    parent.children.unlink(c)
            c = bpy.data.collections.get("套件_P02_栅栏门")
            if c:
                c.name = "套件_P02_营门"
            bpy.ops.wm.save_as_mainfile(filepath=MASTER, compress=True)
            LOG("总场景：替换返工件实例 %d 个（%s）" % (n, "、".join(sorted(m for m in newc))))
            if RENDER:
                r = subprocess.run([bpy.app.binary_path, "-b", MASTER, "--python", REPO + "01_总场景/render_views.py", "--", REPO + "01_总场景/renders", "01,02,05,06"],
                                   capture_output=True, text=True, encoding="utf-8", errors="replace")
                line = [l for l in r.stdout.splitlines() if l.startswith("RENDERED")]
                LOG("总场景渲染 → %s" % (line[0][:80] if line else ("失败 " + r.stderr[-300:])))
    with open(OUT + "构建日志.txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(logl) + "\n" + "\n".join(summary) + "\nOK\n")


if __name__ == "__main__":
    run()
