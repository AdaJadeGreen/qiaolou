# -*- coding: utf-8 -*-
"""
《楼·溯》第1章 · 第一批A：陈设道具全套 + 灵船 + 囷（按《第1章 建模资产总表》编号）

  CH01-INT-01 低案、漆案        CH01-INT-02 席                 CH01-INT-03 凭几
  CH01-INT-04 屏风（三扇折屏、榻屏）                           CH01-INT-05 帷帐（斗帐；常色/素帷）
  CH01-INT-06 灯（陶豆形灯、铜行灯、连枝灯）                   CH01-INT-07 书写具（砚与研石、笔、书刀）
  CH01-INT-08 榻（可坐两人，带围屏）                           CH01-INT-09 酒具（酒樽、耳杯、勺、承盘）
  CH01-INT-10 衣笥与衣服        CH01-INT-11 奁、熏炉（博山炉）
  CH01-PRP-10 帛图（展开、半卷；平面带 UV，墨线由引擎驱动）    CH01-PRP-11 木签（7 枚 + 签筒）
  CH01-PRP-12 简牍（军报系红绳/军令/奏疏；卷起与展开，展开面带 UV）
  CH01-PRP-13 符节（竹杆三重旄）  CH01-PRP-14 兵符（虎符两半）  CH01-PRP-15 帛书（曹操来书，半展 + 封检）
  CH01-PRP-16 环首刀与可劈裂的奏案（完整、劈裂两态）           CH01-PRP-17 灵柩
  CH01-SHP-08 灵船（由 SHP-05 座船改：素帷、素幡、舱中灵柩）
  CH01-ARC-04 囷（新、旧、施工态）

形制依据：汉墓出土漆器、铜器、陶器与画像石；尺寸为推算（总表标 C 的照标）。所有网格带盒投影 UV。
"""
import math, os, time, random

REPO = "C:/Users/pjwly/3D Objects/qiaolou_本地克隆/楼溯_第1章_巴丘瞭望/"
BASE = REPO + "02_Blender直接搭建/"
LIB = BASE + "07_鲁肃座船/build_lusu_boat.py"
OUT = BASE + "13_上半_陈设道具_灵船_囷/"
RENDER = True

_ns = {"__name__": "lib"}
_here = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else ""
_lib = LIB if os.path.isfile(LIB) else os.path.join(_here, "build_lusu_boat.py")
exec(compile(open(_lib, encoding="utf-8").read(), "lib", "exec"), _ns)
G, box, bar, tube, cylz, torus, obox, prism_xz = (_ns[k] for k in ("G", "box", "bar", "tube", "cylz", "torus", "obox", "prism_xz"))
vadd, vsub, vmul, vnorm, vcross, vlen = (_ns[k] for k in ("vadd", "vsub", "vmul", "vnorm", "vcross", "vlen"))
zd = _ns["zd"]

COLORS = dict(_ns["COLORS"])
COLORS.update({
    "漆黑": (0.06, 0.05, 0.045), "漆朱": (0.52, 0.10, 0.07), "木": (0.50, 0.37, 0.23), "木深": (0.30, 0.21, 0.13),
    "席": (0.73, 0.64, 0.44), "席纹": (0.60, 0.51, 0.33), "锦缘": (0.36, 0.12, 0.10), "帛": (0.82, 0.75, 0.58),
    "墨": (0.08, 0.08, 0.09), "青线": (0.20, 0.35, 0.45), "竹": (0.62, 0.53, 0.32), "竹青": (0.45, 0.47, 0.28),
    "陶": (0.55, 0.38, 0.25), "灰陶": (0.42, 0.41, 0.39), "铜": (0.45, 0.33, 0.15), "铜锈": (0.30, 0.42, 0.36),
    "铁": (0.22, 0.22, 0.23), "石": (0.30, 0.30, 0.31), "红绳": (0.65, 0.10, 0.08), "绳": (0.58, 0.48, 0.32),
    "素帷": (0.88, 0.86, 0.80), "素幡": (0.90, 0.89, 0.85), "旄": (0.70, 0.20, 0.12), "帐色": (0.42, 0.16, 0.10),
    "衣青": (0.22, 0.30, 0.36), "衣绛": (0.45, 0.14, 0.11), "衣素": (0.80, 0.77, 0.69), "衣褐": (0.45, 0.36, 0.26),
    "火": (1.0, 0.65, 0.25), "夯土": (0.55, 0.45, 0.32), "泥壁": (0.62, 0.53, 0.40), "泥壁旧": (0.47, 0.41, 0.33),
    "茅": (0.66, 0.56, 0.34), "茅旧": (0.45, 0.40, 0.30), "脚手": (0.55, 0.45, 0.30),
})
UVMAT = {"帛", "简面"}           # 这些材质的面用平面 UV（贴文字/墨线）
COLORS["简面"] = (0.72, 0.62, 0.40)


def cyl_ring(g, mat, c, r0, r1, h, seg=16):
    g.add(mat, cylz(c, r0, h, seg, r1))


def bowl(g, mat, c, r, h, seg=14, th=0.006):
    """敞口碗形（外壁 + 内壁 + 口沿）。"""
    V, F = [], []
    rings = [(r*0.55, 0.0), (r*0.85, h*0.5), (r, h)]
    for k, (rr, z) in enumerate(rings):
        for i in range(seg):
            a = 2*math.pi*i/seg; V.append((c[0]+rr*math.cos(a), c[1]+rr*math.sin(a), c[2]+z))
    for k, (rr, z) in enumerate(rings[::-1]):
        rr2 = max(rr-th, 0.001)
        for i in range(seg):
            a = 2*math.pi*i/seg; V.append((c[0]+rr2*math.cos(a), c[1]+rr2*math.sin(a), c[2]+max(z, th)))
    n = len(V)//seg
    for k in range(n-1):
        for i in range(seg):
            F.append((k*seg+i, k*seg+(i+1) % seg, (k+1)*seg+(i+1) % seg, (k+1)*seg+i))
    F.append(tuple(range(seg))[::-1]); F.append(tuple(range((n-1)*seg, n*seg)))
    g.add(mat, (V, F))


# ================================================================== INT
def int01():
    P = {}
    g = G()                                   # 低案：素木
    g.add("木", box((0, 0, 0.30), (1.2, 0.5, 0.04)))
    for sx in (-0.55, 0.55):
        g.add("木深", box((sx, 0, 0.14), (0.05, 0.42, 0.28)))
        g.add("木深", box((sx, 0, 0.02), (0.08, 0.48, 0.04)))
    P["低案"] = g
    g = G()                                   # 漆案：黑漆、朱里、起沿、四蹄足
    L, W = 1.4, 0.62
    g.add("漆黑", box((0, 0, 0.30), (L, W, 0.035)))
    g.add("漆朱", box((0, 0, 0.318), (L-0.08, W-0.08, 0.004)))
    for (cx, cy, sx, sy) in ((0, W/2-0.015, L, 0.03), (0, -W/2+0.015, L, 0.03), (L/2-0.015, 0, 0.03, W), (-L/2+0.015, 0, 0.03, W)):
        g.add("漆黑", box((cx, cy, 0.33), (sx, sy, 0.03)))
    for x in (-L/2+0.07, L/2-0.07):
        for y in (-W/2+0.07, W/2-0.07):
            g.add("漆黑", tube((x, y, 0.29), (x, y, 0.05), 0.022, 8, 0.03))
            g.add("漆黑", box((x + (0.02 if x > 0 else -0.02), y, 0.025), (0.08, 0.05, 0.05)))
    for k in range(6):                        # 朱色卷云纹（简化为弧线）
        a = -0.5 + k*0.2
        g.add("漆朱", bar((a, -W/2+0.06, 0.322), (a+0.12, -W/2+0.1, 0.322), 0.012, 0.002))
    P["漆案"] = g
    return P


def int02():
    P = {}
    for nm, (L, W) in (("长席", (1.8, 0.9)), ("坐席", (0.95, 0.9))):
        g = G()
        g.add("锦缘", box((0, 0, 0.007), (L, W, 0.014)))
        g.add("席", box((0, 0, 0.012), (L-0.08, W-0.08, 0.014)))
        x = -L/2+0.06
        while x < L/2-0.05:
            g.add("席纹", box((x, 0, 0.0195), (0.006, W-0.1, 0.002))); x += 0.035
        P[nm] = g
    g = G()                                   # 卷起的席
    g.add("席", tube((-0.9, 0, 0.09), (0.9, 0, 0.09), 0.09, 14))
    for e in (-0.9, 0.9):
        g.add("锦缘", tube((e, 0, 0.09), (e + (0.005 if e > 0 else -0.005), 0, 0.09), 0.092, 14))
    for x in (-0.5, 0.5):
        g.add("绳", torus((x, 0, 0.09), 0.093, 0.008, 14, 4)) if False else g.add("绳", tube((x, 0, 0.09), (x+0.02, 0, 0.09), 0.095, 14))
    P["卷席"] = g
    return P


def int03():
    g = G()
    pts = [(-0.5 + 1.0*i/10, 0.14*math.sin(math.pi*i/10)) for i in range(11)]
    for a, b in zip(pts, pts[1:]):
        g.add("漆黑", bar((a[0], a[1], 0.33), (b[0], b[1], 0.33), 0.065, 0.035))
    for i in (0, 5, 10):
        x, y = pts[i]
        g.add("漆黑", tube((x, y, 0.32), (x*1.05, y-0.03, 0.02), 0.016, 6, 0.02))
        g.add("漆黑", box((x*1.05, y-0.03, 0.01), (0.07, 0.05, 0.02)))
    return {"凭几": g}


def int04():
    P = {}
    g = G()                                   # 三扇折屏
    for i, (x, ang) in enumerate(((-1.25, 0.35), (0.0, 0.0), (1.25, -0.35))):
        cy = -abs(math.sin(ang))*0.22
        ax = (math.cos(ang), math.sin(ang), 0); ay = (-math.sin(ang), math.cos(ang), 0)
        g.add("漆黑", obox((x, cy, 0.85), ax, ay, (0, 0, 1), 0.62, 0.035, 0.85))
        g.add("漆朱", obox((x - ay[0]*0.04, cy - ay[1]*0.04, 0.88), ax, ay, (0, 0, 1), 0.52, 0.004, 0.68))
        for k in range(3):
            z = 0.45 + 0.35*k
            g.add("漆黑", obox((x - ay[0]*0.045, cy - ay[1]*0.045, z), ax, ay, (0, 0, 1), 0.5, 0.004, 0.012))
        g.add("铜", obox((x - ay[0]*0.045, cy - ay[1]*0.045, 1.6), ax, ay, (0, 0, 1), 0.08, 0.006, 0.05))
        for sx in (-0.55, 0.55):              # 屏座
            g.add("漆黑", obox((x + ax[0]*sx, cy + ax[1]*sx, 0.04), ax, ay, (0, 0, 1), 0.05, 0.16, 0.04))
    P["三扇折屏"] = g
    g = G()                                   # 榻屏（L 形，围在榻后与一侧）
    for (c, ax, L) in (((0, 0.55, 0.55), (1, 0, 0), 0.95), ((-0.92, 0.0, 0.55), (0, 1, 0), 0.6)):
        ay = vcross((0, 0, 1), ax)
        g.add("漆黑", obox(c, ax, ay, (0, 0, 1), L, 0.025, 0.3))
        g.add("漆朱", obox(vadd(c, vmul(ay, -0.027)), ax, ay, (0, 0, 1), L-0.06, 0.003, 0.24))
    P["榻屏"] = g
    return P


def int05():
    P = {}
    for nm, cm in (("斗帐_常色", "帐色"), ("斗帐_素帷", "素帷")):
        g = G()
        W, D, H = 2.4, 1.9, 2.3
        for x in (-W/2, W/2):
            for y in (-D/2, D/2):
                g.add("漆黑", cylz((x, y, 0), 0.03, H, 8))
                g.add("铜", cylz((x, y, 0), 0.06, 0.06, 8, 0.045))
        for (p0, p1) in (((-W/2, -D/2, H), (W/2, -D/2, H)), ((-W/2, D/2, H), (W/2, D/2, H)), ((-W/2, -D/2, H), (-W/2, D/2, H)), ((W/2, -D/2, H), (W/2, D/2, H))):
            g.add("漆黑", bar(p0, p1, 0.04, 0.04))
        g.add(cm, box((0, 0, H+0.02), (W+0.04, D+0.04, 0.02)))           # 帐顶
        # 三面垂帷（后、左、右），前面两幅束起
        for (cx, cy, sx, sy) in ((0, D/2+0.02, W, 0.012), (-W/2-0.02, 0, 0.012, D), (W/2+0.02, 0, 0.012, D)):
            n = 9
            for i in range(n):                                             # 褶：交错前后
                f = (i+0.5)/n - 0.5
                off = 0.025 if i % 2 else -0.025
                if sx > sy:
                    g.add(cm, box((cx + f*W, cy + off, H/2+0.05), (W/n+0.01, 0.012, H-0.1)))
                else:
                    g.add(cm, box((cx + off, cy + f*D, H/2+0.05), (0.012, D/n+0.01, H-0.1)))
        for sx in (-1, 1):
            g.add(cm, box((sx*(W/2-0.2), -D/2-0.02, H/2+0.2), (0.3, 0.03, H-0.5)))
            g.add(cm, tube((sx*(W/2-0.45), -D/2-0.03, H-0.1), (sx*0.1, -D/2-0.03, H-0.1), 0.06, 10))
            g.add("绳", box((sx*(W/2-0.2), -D/2-0.05, 1.0), (0.34, 0.02, 0.04)))
        g.add(cm, box((0, -D/2-0.02, H-0.08), (W, 0.02, 0.16)))           # 前沿短帷
        P[nm] = g
    g = G()                                   # 单幅垂帷（厅堂、灵船可挂）
    n = 12
    for i in range(n):
        off = 0.03 if i % 2 else -0.03
        g.add("素帷", box((-1.5 + 3.0*(i+0.5)/n, off, 1.4), (3.0/n+0.01, 0.012, 2.6)))
    g.add("漆黑", tube((-1.6, 0, 2.72), (1.6, 0, 2.72), 0.025, 8))
    P["垂帷_素"] = g
    return P


def int06():
    P = {}
    g = G()                                   # 陶豆形灯
    g.add("陶", cylz((0, 0, 0), 0.11, 0.03, 12, 0.09))
    g.add("陶", cylz((0, 0, 0.03), 0.03, 0.32, 10, 0.025))
    bowl(g, "陶", (0, 0, 0.35), 0.10, 0.05)
    g.add("火", cylz((0, 0.05, 0.38), 0.012, 0.04, 6, 0.0))
    P["陶豆形灯"] = g
    g = G()                                   # 铜行灯（带柄浅盘、三足）
    bowl(g, "铜", (0, 0, 0.05), 0.08, 0.025)
    g.add("铜", bar((0.07, 0, 0.065), (0.2, 0, 0.065), 0.03, 0.008))
    for k in range(3):
        a = 2*math.pi*k/3
        g.add("铜", tube((0.05*math.cos(a), 0.05*math.sin(a), 0.05), (0.06*math.cos(a), 0.06*math.sin(a), 0.0), 0.006, 5))
    g.add("火", cylz((0, 0.03, 0.06), 0.008, 0.03, 6, 0.0))
    P["铜行灯"] = g
    g = G()                                   # 连枝铜灯（九盏简化为三层六盏）
    g.add("铜", cylz((0, 0, 0), 0.20, 0.06, 12, 0.12))
    g.add("铜", cylz((0, 0, 0.06), 0.03, 1.30, 8, 0.02))
    for k in range(6):
        a = 2*math.pi*k/6 + (k % 2)*0.3
        lev = k // 2
        p = (0.30*math.cos(a), 0.30*math.sin(a), 0.70 + 0.2*lev)
        g.add("铜", tube((0, 0, 0.55+0.2*lev), p, 0.012, 5))
        bowl(g, "铜", p, 0.05, 0.03)
        g.add("火", cylz((p[0], p[1], p[2]+0.02), 0.008, 0.03, 6, 0.0))
    bowl(g, "铜", (0, 0, 1.36), 0.06, 0.035)
    P["连枝铜灯"] = g
    return P


def int07():
    P = {}
    g = G()                                   # 圆砚 + 研石 + 三足
    g.add("石", cylz((0, 0, 0.02), 0.09, 0.018, 20))
    g.add("墨", cylz((0, 0, 0.038), 0.075, 0.001, 20))
    g.add("石", box((0.0, 0.0, 0.05), (0.035, 0.035, 0.022)))
    g.add("石", cylz((0, 0, 0.061), 0.012, 0.015, 10))
    for k in range(3):
        a = 2*math.pi*k/3
        g.add("石", cylz((0.065*math.cos(a), 0.065*math.sin(a), 0), 0.015, 0.02, 6))
    P["砚与研石"] = g
    g = G()                                   # 笔：竹杆 + 毫
    g.add("竹", tube((0, 0, 0.012), (0.22, 0, 0.012), 0.005, 8))
    g.add("墨", tube((0.22, 0, 0.012), (0.25, 0, 0.012), 0.0055, 8, 0.0005))
    g.add("竹", tube((0, 0.03, 0.012), (0.22, 0.03, 0.012), 0.005, 8))
    g.add("帛", tube((0.22, 0.03, 0.012), (0.25, 0.03, 0.012), 0.0055, 8, 0.0005))
    P["笔"] = g
    g = G()                                   # 书刀：环首、窄长刀身
    g.add("铁", bar((0.03, 0, 0.004), (0.22, 0, 0.004), 0.016, 0.004))
    g.add("铁", torus((0.0, 0, 0.004), 0.018, 0.004, 10, 4))
    g.add("木深", bar((0.02, 0, 0.004), (0.08, 0, 0.004), 0.02, 0.012))
    P["书刀"] = g
    return P


def int08():
    g = G()
    L, W, H = 1.9, 1.25, 0.24
    g.add("漆黑", box((0, 0, H-0.03), (L, W, 0.06)))
    g.add("木深", box((0, 0, H/2-0.03), (L-0.2, W-0.2, H-0.06)))
    for x in (-L/2+0.08, L/2-0.08):
        for y in (-W/2+0.08, W/2-0.08):
            g.add("漆黑", box((x, y, (H-0.06)/2), (0.1, 0.1, H-0.06)))
    g.add("锦缘", box((0, 0, H+0.007), (L-0.06, W-0.06, 0.014)))
    g.add("席", box((0, 0, H+0.012), (L-0.14, W-0.14, 0.014)))
    for (c, ax, l) in (((0, W/2-0.04, H+0.33), (1, 0, 0), L/2-0.05), ((-L/2+0.04, 0.1, H+0.33), (0, 1, 0), W/2-0.15)):
        ay = vcross((0, 0, 1), ax)
        g.add("漆黑", obox(c, ax, ay, (0, 0, 1), l, 0.025, 0.32))
        g.add("漆朱", obox(vadd(c, vmul(ay, -0.027)), ax, ay, (0, 0, 1), l-0.05, 0.003, 0.26))
    return {"榻_二人": g}


def int09():
    P = {}
    g = G()                                   # 酒樽：筒形、三熊足、带盖、铺首衔环
    g.add("漆黑", cylz((0, 0, 0.05), 0.16, 0.24, 20))
    g.add("漆朱", cylz((0, 0, 0.29), 0.162, 0.006, 20))
    g.add("漆黑", cylz((0, 0, 0.295), 0.165, 0.025, 20, 0.12))
    g.add("铜", cylz((0, 0, 0.32), 0.025, 0.02, 8))
    for k in range(3):
        a = 2*math.pi*k/3
        g.add("铜", cylz((0.13*math.cos(a), 0.13*math.sin(a), 0), 0.035, 0.06, 8, 0.025))
    for sg in (1, -1):
        g.add("铜", torus((0, sg*0.168, 0.2), 0.03, 0.006, 10, 4))
    for z in (0.09, 0.26):
        g.add("漆朱", cylz((0, 0, z), 0.161, 0.008, 20))
    P["酒樽"] = g
    g = G()                                   # 耳杯四只 + 承盘
    g.add("漆黑", box((0, 0, 0.01), (0.56, 0.42, 0.02)))
    g.add("漆朱", box((0, 0, 0.021), (0.52, 0.38, 0.002)))
    for i, (x, y) in enumerate(((-0.13, -0.09), (0.13, -0.09), (-0.13, 0.09), (0.13, 0.09))):
        seg = 14; V = []; F = []
        for k, (sx, sy, z) in enumerate(((0.055, 0.032, 0.0), (0.075, 0.045, 0.035), (0.068, 0.04, 0.03), (0.045, 0.024, 0.008))):
            for j in range(seg):
                a = 2*math.pi*j/seg
                V.append((x + sx*math.cos(a), y + sy*math.sin(a), 0.022 + z))
        for k in range(3):
            for j in range(seg):
                F.append((k*seg+j, k*seg+(j+1) % seg, (k+1)*seg+(j+1) % seg, (k+1)*seg+j))
        F.append(tuple(range(seg))[::-1]); F.append(tuple(range(3*seg, 4*seg)))
        g.add("漆黑", (V, F))
        g.add("漆朱", (V[2*seg:], [tuple(range(seg))]))
        for sg in (1, -1):                    # 双耳
            g.add("漆黑", box((x, y + sg*0.05, 0.056), (0.06, 0.02, 0.006)))
    P["耳杯与承盘"] = g
    g = G()                                   # 勺
    bowl(g, "漆黑", (0, 0, 0.0), 0.04, 0.035)
    g.add("漆黑", tube((0.03, 0, 0.03), (0.32, 0, 0.12), 0.008, 6))
    P["勺"] = g
    return P


def int10():
    P = {}
    g = G()                                   # 衣笥：竹编长方笥（盖与身）
    L, W, H = 0.8, 0.45, 0.28
    g.add("竹", box((0, 0, H/2), (L, W, H)))
    g.add("竹青", box((0, 0, H+0.03), (L+0.03, W+0.03, 0.07)))
    x = -L/2
    while x < L/2:
        g.add("竹青", box((x, -W/2-0.002, H/2), (0.006, 0.004, H))); g.add("竹青", box((x, W/2+0.002, H/2), (0.006, 0.004, H)))
        x += 0.03
    g.add("绳", box((0, 0, H+0.07), (0.02, W+0.04, 0.01)))
    P["衣笥"] = g
    g = G()                                   # 叠好的衣服：袍、襦、帻（三摞）
    for i, (mat, w) in enumerate((("衣绛", 0.5), ("衣青", 0.48), ("衣素", 0.46), ("衣褐", 0.44))):
        g.add(mat, box((0, 0, 0.02 + 0.04*i), (w, 0.36 - 0.01*i, 0.04)))
        g.add(mat, tube((-w/2, -0.17+0.005*i, 0.02+0.04*i), (w/2, -0.17+0.005*i, 0.02+0.04*i), 0.02, 6))
    g.add("墨", box((0.0, 0.0, 0.2), (0.18, 0.16, 0.06)))      # 帻
    P["衣服一叠"] = g
    return P


def int11():
    P = {}
    g = G()                                   # 奁：圆形漆奁（身、盖、朱纹）
    g.add("漆黑", cylz((0, 0, 0), 0.12, 0.12, 24))
    g.add("漆黑", cylz((0, 0, 0.10), 0.125, 0.06, 24))
    g.add("漆朱", cylz((0, 0, 0.16), 0.11, 0.004, 24))
    for z in (0.03, 0.12):
        g.add("漆朱", cylz((0, 0, z), 0.127 if z > 0.1 else 0.122, 0.006, 24))
    g.add("铜", cylz((0, 0, 0.164), 0.02, 0.012, 10))
    P["奁"] = g
    g = G()                                   # 熏炉：博山炉（承盘、柄、炉身、山形盖）
    g.add("铜", cylz((0, 0, 0), 0.14, 0.02, 16, 0.12))
    g.add("铜", cylz((0, 0, 0.02), 0.025, 0.12, 10, 0.02))
    bowl(g, "铜", (0, 0, 0.14), 0.08, 0.05)
    rng = random.Random(3)
    V = [(0, 0, 0.30)]; seg = 12
    for k, (r, z) in enumerate(((0.082, 0.19), (0.06, 0.24))):
        for i in range(seg):
            a = 2*math.pi*i/seg
            rr = r*(1 + rng.uniform(-0.12, 0.12)); zz = z + rng.uniform(0, 0.025)*(k+1)
            V.append((rr*math.cos(a), rr*math.sin(a), zz))
    F = [(1+i, 1+(i+1) % seg, 1+seg+(i+1) % seg, 1+seg+i) for i in range(seg)] + [(1+seg+i, 1+seg+(i+1) % seg, 0) for i in range(seg)]
    g.add("铜", (V, F))
    for k in range(4):
        a = 2*math.pi*k/4 + 0.3
        g.add("墨", cylz((0.05*math.cos(a), 0.05*math.sin(a), 0.22), 0.006, 0.01, 5))
    P["熏炉_博山炉"] = g
    return P


# ================================================================== PRP
def prp10():
    P = {}
    g = G()                                   # 展开帛图：一片带 UV 的帛面 + 两端木轴
    L, W = 1.6, 1.1
    g.add("帛", ([(-L/2, -W/2, 0.004), (L/2, -W/2, 0.004), (L/2, W/2, 0.004), (-L/2, W/2, 0.004)], [(0, 1, 2, 3)]))
    for sx in (-1, 1):
        g.add("木深", tube((sx*(L/2+0.015), -W/2-0.04, 0.015), (sx*(L/2+0.015), W/2+0.04, 0.015), 0.015, 8))
    P["帛图_展开"] = g
    g = G()                                   # 半卷：一半展开，一半卷成轴
    g.add("帛", ([(-L/2, -W/2, 0.004), (0.1, -W/2, 0.004), (0.1, W/2, 0.004), (-L/2, W/2, 0.004)], [(0, 1, 2, 3)]))
    g.add("帛", tube((0.16, -W/2, 0.06), (0.16, W/2, 0.06), 0.06, 16))
    g.add("木深", tube((-L/2-0.015, -W/2-0.04, 0.015), (-L/2-0.015, W/2+0.04, 0.015), 0.015, 8))
    g.add("木深", tube((0.16, -W/2-0.05, 0.06), (0.16, W/2+0.05, 0.06), 0.016, 8))
    P["帛图_半卷"] = g
    return P


def prp11():
    P = {}
    names = ["曹", "刘表", "刘备", "孙", "鲁肃", "关羽", "吕蒙", "周瑜", "程普"]
    g = G()
    for i, nm in enumerate(names):
        x = -0.24 + 0.06*i
        g.add("木", box((x, 0, 0.065), (0.028, 0.006, 0.11)))
        g.add("木", ([(x-0.014, -0.003, 0.12), (x+0.014, -0.003, 0.12), (x, -0.003, 0.135)], [(0, 1, 2)]))
        g.add("木深", box((x, 0, 0.004), (0.04, 0.03, 0.008)))   # 小座，可立在帛图上
        g.add("简面", box((x, -0.0035, 0.07), (0.022, 0.001, 0.08)))
    P["木签_九枚"] = g
    g = G()                                   # 签筒
    g.add("竹", cylz((0, 0, 0), 0.06, 0.18, 14))
    g.add("竹青", cylz((0, 0, 0.17), 0.062, 0.012, 14))
    for i in range(5):
        a = 2*math.pi*i/5
        g.add("木", bar((0.025*math.cos(a), 0.025*math.sin(a), 0.05), (0.03*math.cos(a), 0.03*math.sin(a), 0.26), 0.022, 0.005))
    P["签筒"] = g
    return P


def slips_open(g, n=22, w=0.012, gap=0.0015, L=0.23, cords=True, mat_cord="绳"):
    W = n*(w+gap)
    g.add("简面", ([(-W/2, -L/2, 0.003), (W/2, -L/2, 0.003), (W/2, L/2, 0.003), (-W/2, L/2, 0.003)], [(0, 1, 2, 3)]))
    for i in range(n):
        x = -W/2 + (i+0.5)*(w+gap)
        g.add("竹", box((x, 0, 0.0014), (w, L, 0.0028)))
    if cords:
        for y in (-L*0.3, L*0.3):
            g.add(mat_cord, box((0, y, 0.0035), (W+0.01, 0.004, 0.002)))
    return W


def prp12():
    P = {}
    for nm, cord in (("简牍_军报_系红绳", "红绳"), ("简牍_军令", "绳"), ("简牍_奏疏", "绳")):
        g = G()                               # 卷起
        n = 22 if nm != "简牍_奏疏" else 34
        r = 0.035 if n == 22 else 0.045
        for i in range(n):
            a = 2*math.pi*i/n
            rr = r*(0.6 + 0.4*(i % 3)/2)
            g.add("竹", box((rr*math.cos(a), rr*math.sin(a), 0.115+r), (0.012, 0.012, 0.23)) if False else box((0, rr*math.cos(a), r + rr*math.sin(a)), (0.23, 0.011, 0.011)))
        for x in (-0.07, 0.07):
            g.add(cord, tube((x, 0, r), (x+0.012, 0, r), r+0.012, 12))
        if cord == "红绳":
            g.add(cord, tube((0.07, 0, 2*r+0.01), (0.12, 0.04, 0.004), 0.004, 4))
        P[nm + "_卷"] = g
        g = G()
        slips_open(g, n=n, mat_cord=cord)
        P[nm + "_展开"] = g
    return P


def prp13():
    g = G()                                   # 汉节：竹杆，上端三重旄
    g.add("竹", cylz((0, 0, 0), 0.018, 2.2, 8, 0.015))
    g.add("铜", cylz((0, 0, 0), 0.022, 0.06, 8))
    g.add("铜", cylz((0, 0, 2.2), 0.02, 0.05, 8, 0.0))
    for k, z in enumerate((2.05, 1.85, 1.65)):
        g.add("铜", cylz((0, 0, z), 0.03, 0.03, 8))
        for i in range(12):
            a = 2*math.pi*i/12
            g.add("旄", tube((0.02*math.cos(a), 0.02*math.sin(a), z), (0.07*math.cos(a), 0.07*math.sin(a), z-0.18), 0.012, 4, 0.004))
    return {"符节": g}


def prp14():
    P = {}
    for side, sg in (("左半", 1), ("右半", -1)):
        g = G()
        # 虎形侧影（简化轮廓）沿 Y 挤出半边厚度
        prof = [(-0.05, 0.0), (0.05, 0.0), (0.055, 0.012), (0.045, 0.03), (0.02, 0.032), (0.0, 0.03), (-0.03, 0.032), (-0.045, 0.045), (-0.055, 0.035), (-0.05, 0.02)]
        y0, y1 = (0.0, 0.012) if sg > 0 else (-0.012, 0.0)
        g.add("铜锈", prism_xz(prof, y0, y1))
        for k in range(4):                    # 错金铭文的位置（示意）
            g.add("铜", box((-0.03 + 0.018*k, y1 + 0.0005*sg if sg > 0 else y0 - 0.0005, 0.018), (0.008, 0.001, 0.012)))
        P["兵符_虎符_" + side] = g
    return P


def prp15():
    g = G()                                   # 帛书：半展开 + 木轴 + 封检
    L, W = 0.42, 0.30
    g.add("帛", ([(-L/2, -W/2, 0.003), (L/2, -W/2, 0.003), (L/2, W/2, 0.003), (-L/2, W/2, 0.003)], [(0, 1, 2, 3)]))
    g.add("帛", tube((L/2+0.02, -W/2, 0.025), (L/2+0.02, W/2, 0.025), 0.025, 14))
    g.add("木深", tube((L/2+0.02, -W/2-0.02, 0.025), (L/2+0.02, W/2+0.02, 0.025), 0.007, 8))
    g.add("木", box((0.0, 0.25, 0.012), (0.12, 0.05, 0.024)))            # 检
    g.add("红绳", box((0.0, 0.25, 0.026), (0.004, 0.06, 0.004)))
    g.add("陶", box((0.0, 0.25, 0.03), (0.03, 0.03, 0.01)))              # 封泥
    return {"帛书_曹操来书": g}


def prp16():
    P = {}
    L, W = 1.3, 0.5
    def legs(g):
        for sx in (-0.58, 0.58):
            for sy in (-0.2, 0.2):
                g.add("漆黑", box((sx, sy, 0.17), (0.05, 0.05, 0.34)))
    g = G()
    g.add("漆黑", box((0, 0, 0.36), (L, W, 0.045)))
    g.add("漆朱", box((0, 0, 0.383), (L-0.07, W-0.07, 0.003)))
    legs(g)
    P["奏案_完整"] = g
    g = G()                                   # 劈裂：主体缺一角（斜线），落下的一角单独成件
    cut = [(-L/2, -W/2), (L/2, -W/2), (L/2, 0.02), (0.38, W/2), (-L/2, W/2)]
    V = [(x, y, 0.3375) for x, y in cut] + [(x, y, 0.3825) for x, y in cut]; n = len(cut)
    g.add("漆黑", (V, [tuple(range(n))[::-1], tuple(range(n, 2*n))] + [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]))
    g.add("木", ([(L/2, 0.02, 0.3375), (0.38, W/2, 0.3375), (0.38, W/2, 0.3825), (L/2, 0.02, 0.3825)], [(0, 1, 2, 3)]))
    legs(g)
    P["奏案_劈裂_主体"] = g
    g = G()
    piece = [(L/2, 0.02), (L/2, W/2), (0.38, W/2)]
    V = [(x+0.15, y+0.12, 0.0) for x, y in piece] + [(x+0.15, y+0.12, 0.045) for x, y in piece]
    g.add("漆黑", (V, [(2, 1, 0), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)]))
    P["奏案_劈裂_落角"] = g
    g = G()                                   # 环首刀（带鞘、拔出两件）
    g.add("铁", bar((0.0, 0, 0.01), (0.95, 0, 0.01), 0.032, 0.008))
    g.add("铁", ([(0.95, -0.016, 0.006), (0.95, 0.016, 0.006), (1.0, -0.016, 0.006)], [(0, 1, 2)]))
    g.add("铁", torus((-0.18, 0, 0.01), 0.04, 0.008, 12, 4))
    g.add("木深", bar((-0.14, 0, 0.01), (0.0, 0, 0.01), 0.032, 0.026))
    g.add("绳", bar((-0.13, 0, 0.01), (-0.01, 0, 0.01), 0.034, 0.028))
    g.add("漆黑", bar((0.0, 0.12, 0.016), (1.0, 0.12, 0.016), 0.045, 0.022))   # 鞘
    g.add("铜", box((0.02, 0.12, 0.016), (0.04, 0.05, 0.026)))
    P["环首刀与鞘"] = g
    return P


def coffin(g, ox=0.0, oy=0.0, oz=0.0, shroud=False):
    L, W, H = 2.25, 0.78, 0.72
    g.add("漆黑", box((ox, oy, oz+H/2), (L, W, H)))
    g.add("漆黑", box((ox, oy, oz+H+0.05), (L+0.08, W+0.08, 0.1)))
    for z in (oz+0.12, oz+H-0.1):
        g.add("漆朱", box((ox, oy, z), (L+0.004, W+0.004, 0.025)))
    for x in (ox-L/2+0.25, ox+L/2-0.25):
        g.add("漆朱", box((x, oy, oz+H/2), (0.025, W+0.004, H)))
    g.add("漆朱", box((ox+L/2+0.002, oy, oz+H/2), (0.004, W*0.6, H*0.6)))
    for x in (ox-0.7, ox+0.7):                                                     # 棺束
        g.add("绳", box((x, oy, oz+H/2+0.06), (0.04, W+0.1, H+0.14)))
    if shroud:                                                                     # 素色棺罩布
        g.add("素帷", box((ox, oy, oz+H+0.11), (L+0.1, W+0.1, 0.012)))
        for sg in (1, -1):
            g.add("素帷", box((ox, oy+sg*(W/2+0.055), oz+H-0.1), (L+0.1, 0.012, 0.42)))
    for x in (ox-0.8, ox+0.8):                                                     # 棺座（两条凳）
        g.add("木深", box((x, oy, oz-0.08), (0.16, W+0.2, 0.08)))
        for sy in (-1, 1):
            g.add("木深", box((x, oy+sy*(W/2), oz-0.22), (0.1, 0.08, 0.2)))


def prp17():
    P = {}
    g = G(); coffin(g, oz=0.30); P["灵柩"] = g
    g = G(); coffin(g, oz=0.30, shroud=True); P["灵柩_覆素"] = g
    return P


# ================================================================== SHP-08 灵船
def ling_boat():
    parts = {"船体": _ns["build_hull"](), "甲板": _ns["build_deck"]()}
    for k, v in _ns["build_cabins"]().items():
        parts["舱室_" + k] = v
    parts["舵与橹"] = _ns["build_rudder_oars"]()
    parts["船头_缆碇与杂物"] = _ns["build_bow"]()
    fl = _ns["build_flag"]()
    parts["素幡与竹篙"] = fl
    # 中舱：撤去案几，安放灵柩；四周挂素帷，柩前陶灯
    g = G()
    z0 = zd(0.3)
    coffin(g, ox=0.3, oy=0.0, oz=z0+0.30, shroud=True)
    for (lx, ly) in ((1.75, 0.55), (1.75, -0.55)):
        g.add("陶", cylz((lx, ly, z0+0.02), 0.11, 0.04, 10)); g.add("陶", cylz((lx, ly, z0+0.06), 0.03, 0.38, 8))
        g.add("陶", cylz((lx, ly, z0+0.44), 0.05, 0.06, 10, 0.12)); g.add("火", cylz((lx, ly, z0+0.5), 0.012, 0.04, 6, 0.0))
    g.add("锦缘", box((0.3, 0, z0+0.007), (3.6, 2.4, 0.014))); g.add("席", box((0.3, 0, z0+0.012), (3.5, 2.3, 0.014)))
    parts["舱内_灵柩"] = g
    # 船身外挂素帷（各舱檐下）与船尾素幡长条
    g = G()
    for (x0, x1, w, h) in ((2.6, 4.6, 1.0, 1.92), (-1.8, 2.4, 1.4, 2.0), (-5.2, -2.2, 1.25, 2.3)):
        zt = zd((x0+x1)/2) + h
        for sg in (1, -1):
            n = int((x1-x0)/0.35)
            for i in range(n):
                xx = x0 + (x1-x0)*(i+0.5)/n
                off = 0.02 if i % 2 else 0.0
                g.add("素帷", box((xx, sg*(w+0.12+off), zt-0.35), ((x1-x0)/n+0.005, 0.012, 0.6)))
    for k in range(3):                                                             # 素幡长条，挂在旗杆上
        g.add("素幡", prism_xz([(-5.06, 7.9-0.2*k+zd(-3.7)+2.3), (-5.06-0.25, 7.9-0.2*k+zd(-3.7)+2.3), (-5.06-0.35, 5.0-0.2*k+zd(-3.7)+2.3), (-5.06-0.1, 5.1-0.2*k+zd(-3.7)+2.3)], -0.01+0.03*k, 0.01+0.03*k))
    parts["素帷_外挂"] = g
    return parts


LING_MAP = {"帷幕": "素帷", "旗红": "素幡", "朱漆": "漆黑"}


# ================================================================== ARC-04 囷
def qun(state="新"):
    g = G()
    R, H = 2.5, 3.0
    wall, roof = ("泥壁", "茅") if state == "新" else ("泥壁旧", "茅旧")
    seg = 28
    g.add("夯土", cylz((0, 0, 0), R+0.35, 0.45, seg, R+0.25))                   # 夯土台座
    if state == "施工":
        hh = 1.3
        V, F = [], []
        for k, z in enumerate((0.45, 0.45+hh)):
            for i in range(seg+1):
                a = 2*math.pi*i/seg*0.82
                V.append((R*math.cos(a), R*math.sin(a), z))
        for k, z in enumerate((0.45, 0.45+hh)):
            for i in range(seg+1):
                a = 2*math.pi*i/seg*0.82
                V.append(((R-0.18)*math.cos(a), (R-0.18)*math.sin(a), z))
        n = seg+1
        F += [(i, i+1, n+i+1, n+i) for i in range(seg)]
        F += [(2*n+i+1, 2*n+i, 3*n+i, 3*n+i+1) for i in range(seg)]
        F += [(n+i, n+i+1, 3*n+i+1, 3*n+i) for i in range(seg)]
        g.add(wall, (V, F))
        for i in range(24):                                                        # 立骨（编壁木骨露出）
            a = 2*math.pi*i/24
            g.add("木深", cylz(((R-0.09)*math.cos(a), (R-0.09)*math.sin(a), 0.45), 0.04, H, 6))
        for k in range(10):                                                        # 脚手架
            a = 2*math.pi*k/10
            g.add("脚手", cylz(((R+0.7)*math.cos(a), (R+0.7)*math.sin(a), 0.0), 0.05, 3.6, 6))
        for z in (1.2, 2.4):
            for k in range(10):
                a0, a1 = 2*math.pi*k/10, 2*math.pi*(k+1)/10
                g.add("脚手", bar(((R+0.7)*math.cos(a0), (R+0.7)*math.sin(a0), z), ((R+0.7)*math.cos(a1), (R+0.7)*math.sin(a1), z), 0.08, 0.08))
        for k in range(4):                                                         # 待用茅草捆
            g.add("茅", tube((R+1.6, -1.5+0.8*k, 0.15), (R+2.8, -1.5+0.8*k, 0.15), 0.16, 8))
        return g
    g.add(wall, cylz((0, 0, 0.45), R, H, seg, R*0.97))
    for z in (0.45+H*0.33, 0.45+H*0.66):                                         # 箍带（藤/竹）
        g.add("竹青" if state == "新" else "木深", cylz((0, 0, z), R*0.99+0.03, 0.08, seg))
    zt = 0.45 + H
    g.add(roof, cylz((0, 0, zt-0.15), R+0.6, 1.9, seg, 0.12))                    # 圆锥茅顶
    g.add(roof, cylz((0, 0, zt-0.25), R+0.62, 0.12, seg, R+0.6))
    g.add("木深", cylz((0, 0, zt+1.7), 0.15, 0.35, 8, 0.04))                     # 顶结
    for i in range(16):
        a = 2*math.pi*i/16
        g.add("绳", bar(((R+0.55)*math.cos(a), (R+0.55)*math.sin(a), zt-0.12), (0.2*math.cos(a), 0.2*math.sin(a), zt+1.72), 0.025, 0.02))
    g.add("木深", box((R+0.02, 0, zt-0.7), (0.08, 0.9, 0.8)))                     # 高处纳粮小门
    g.add("木", box((R+0.06, 0, zt-0.7), (0.02, 0.75, 0.65)))
    for k in range(8):                                                             # 靠梯
        z = 0.2 + 0.35*k
        g.add("木", box((R+0.35+0.12*(8-k)*0.3, 0, z), (0.06, 0.6, 0.04)))
    for sg in (1, -1):
        g.add("木深", bar((R+1.35, sg*0.28, 0.0), (R+0.25, sg*0.28, zt-0.3), 0.06, 0.06))
    if state == "旧":
        rng = random.Random(9)
        for k in range(7):                                                         # 补丁与雨痕
            a = rng.uniform(0, 2*math.pi); z = rng.uniform(0.8, zt-0.4)
            g.add("泥壁", obox((R*math.cos(a)*1.003, R*math.sin(a)*1.003, z), (-math.sin(a), math.cos(a), 0), (math.cos(a), math.sin(a), 0), (0, 0, 1), rng.uniform(0.15, 0.35), 0.01, rng.uniform(0.1, 0.3)))
    return g


def build_all():
    A = []
    A.append(("CH01-INT-01", "低案与漆案", int01()))
    A.append(("CH01-INT-02", "席", int02()))
    A.append(("CH01-INT-03", "凭几", int03()))
    A.append(("CH01-INT-04", "屏风", int04()))
    A.append(("CH01-INT-05", "帷帐", int05()))
    A.append(("CH01-INT-06", "灯", int06()))
    A.append(("CH01-INT-07", "书写具", int07()))
    A.append(("CH01-INT-08", "榻", int08()))
    A.append(("CH01-INT-09", "酒具", int09()))
    A.append(("CH01-INT-10", "衣笥与衣服", int10()))
    A.append(("CH01-INT-11", "奁与熏炉", int11()))
    A.append(("CH01-PRP-10", "帛图", prp10()))
    A.append(("CH01-PRP-11", "木签", prp11()))
    A.append(("CH01-PRP-12", "简牍", prp12()))
    A.append(("CH01-PRP-13", "符节", prp13()))
    A.append(("CH01-PRP-14", "兵符", prp14()))
    A.append(("CH01-PRP-15", "帛书_曹操来书", prp15()))
    A.append(("CH01-PRP-16", "环首刀与奏案", prp16()))
    A.append(("CH01-PRP-17", "灵柩", prp17()))
    A.append(("CH01-ARC-04", "囷", {"新": qun("新"), "旧": qun("旧"), "施工态": qun("施工")}))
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
    os.makedirs(OUT + "fbx/", exist_ok=True); os.makedirs(OUT + "renders/", exist_ok=True)
    for d in ("fbx/", "renders/"):
        for f in os.listdir(OUT + d):
            os.remove(OUT + d + f)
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
            if k == "火":
                b.inputs["Emission Color"].default_value = (*rgb, 1); b.inputs["Emission Strength"].default_value = 5.0
        except Exception:
            pass
        mats[k] = m

    def mk(name, g, col, remap=None, loc=(0, 0, 0)):
        me = bpy.data.meshes.new(name); V, F, idx = [], [], []
        groups = {}
        for mat, (gv, gf) in g.g.items():
            mat2 = (remap or {}).get(mat, mat)
            gv0, gf0 = groups.setdefault(mat2, ([], []))
            o = len(gv0); gv0.extend(gv); gf0.extend(tuple(i+o for i in f) for f in gf)
        uvplane = []
        for mi, (mat, (gv, gf)) in enumerate(groups.items()):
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
                if planar:                                                     # 帛面/简面：整片 0–1 平铺，便于贴字与墨线
                    l[uv].uv = ((c.x - x0)/max(x1-x0, 1e-6), (c.y - y0)/max(y1-y0, 1e-6))
                elif ax == 0:
                    l[uv].uv = (c.y, c.z)
                elif ax == 1:
                    l[uv].uv = (c.x, c.z)
                else:
                    l[uv].uv = (c.x, c.y)
        bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new(name, me); ob.location = loc; col.objects.link(ob)
        return ob, len(me.polygons)

    def cam(scene, nm, loc, tgt, lens=50, ortho=None):
        cd = bpy.data.cameras.new("CAM_" + nm); cd.lens = lens; cd.clip_start = 0.01; cd.clip_end = 2000
        if ortho:
            cd.type = "ORTHO"; cd.ortho_scale = ortho
        co = bpy.data.objects.new("CAM_" + nm, cd); co.name = "CAM_" + nm
        scene.collection.objects.link(co); co.location = loc
        co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        return co

    sc = bpy.context.scene; sc.name = "第1章_陈设道具_灵船_囷"
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading
    sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_cavity = True; sh.cavity_type = "BOTH"
    sh.show_object_outline = True; sh.show_shadows = True; sh.background_type = "WORLD"
    sc.display.shadow_focus = 0.1; sc.display.light_direction = (0.35, 0.45, 0.82); sc.display.render_aa = "16"
    sc.render.resolution_x, sc.render.resolution_y = 1600, 900
    w = bpy.data.worlds.new("陈设_背景"); w.color = (0.78, 0.76, 0.72); sc.world = w
    fl = bpy.data.meshes.new("地面")
    fl.from_pydata([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [], [(0, 1, 2, 3)])
    fm = bpy.data.materials.new("地面"); fm.diffuse_color = (0.55, 0.50, 0.44, 1); fl.materials.append(fm)
    sc.collection.objects.link(bpy.data.objects.new("地面(仅预览)", fl))

    # ---- 陈设与道具：按资产排成网格，每件一个集合、一个 FBX
    root = bpy.data.collections.new("陈设与道具"); sc.collection.children.link(root)
    A = build_all()
    spots = {}
    gx = 0
    rowy = {"INT": 0.0, "PRP": 5.0, "ARC": 16.0}
    xcur = {"INT": -10.0, "PRP": -10.0, "ARC": -9.0}
    for aid, name, parts in A:
        kind = aid.split("-")[1]
        col = bpy.data.collections.new(aid + "_" + name); root.children.link(col)
        x0 = xcur[kind]; obs = []; nf = 0; xi = x0
        for pn, g in parts.items():
            ob, n = mk(aid + "_" + pn, g, col, loc=(xi, rowy[kind], 0)); obs.append(ob); nf += n
            xs = [v.co.x for v in ob.data.vertices] or [0]
            wdt = (max(xs) - min(xs)) if xs else 0.5
            ob.location.x = xi - min(xs)
            xi += wdt + (0.25 if kind != "ARC" else 2.0)
        spots[aid] = (x0, xi, rowy[kind])
        xcur[kind] = xi + (0.6 if kind != "ARC" else 2.0)
        if kind == "INT" and xcur[kind] > 10:
            rowy["INT"] += 2.6; xcur["INT"] = -10.0
        if kind == "PRP" and xcur[kind] > 10:
            rowy["PRP"] += 2.6; xcur["PRP"] = -10.0
        try:
            with bpy.context.temp_override(window=win, scene=sc, selected_objects=obs, active_object=obs[0]):
                bpy.ops.export_scene.fbx(filepath=OUT + "fbx/" + aid + "_" + name + ".fbx", use_selection=True, object_types={"MESH"},
                                         apply_unit_scale=True, axis_forward="-Z", axis_up="Y", mesh_smooth_type="FACE", bake_space_transform=False)
        except Exception as e:
            LOG("FBX 失败 %s %r" % (aid, e))
        LOG("%s %s：%d 件，%d 面" % (aid, name, len(parts), nf))

    # ---- 灵船
    lcol = bpy.data.collections.new("CH01-SHP-08_灵船"); sc.collection.children.link(lcol)
    obs = []; nf = 0
    for pn, g in ling_boat().items():
        ob, n = mk("CH01-SHP-08_" + pn, g, lcol, remap=LING_MAP, loc=(0, -14, 0)); obs.append(ob); nf += n
    with bpy.context.temp_override(window=win, scene=sc, selected_objects=obs, active_object=obs[0]):
        for o in obs:
            o.location = (0, 0, 0)
        bpy.ops.export_scene.fbx(filepath=OUT + "fbx/CH01-SHP-08_灵船.fbx", use_selection=True, object_types={"MESH"},
                                 apply_unit_scale=True, axis_forward="-Z", axis_up="Y", mesh_smooth_type="FACE")
        for o in obs:
            o.location = (0, -14, 0)
    LOG("CH01-SHP-08 灵船：%d 面" % nf)
    wm = bpy.data.meshes.new("灵船_水面")
    wm.from_pydata([(-14, -22, 0.002), (14, -22, 0.002), (14, -6, 0.002), (-14, -6, 0.002)], [], [(0, 1, 2, 3)])
    wmm = bpy.data.materials.new("灵船_水面"); wmm.diffuse_color = (0.55, 0.60, 0.62, 1); wm.materials.append(wmm)
    sc.collection.objects.link(bpy.data.objects.new("灵船_水面(仅预览)", wm))

    # ---- 相机
    def ctr(aid, dz=0.3):
        x0, x1, y = spots[aid]; return ((x0+x1)/2, y, dz)
    views = [("01_陈设总览", (0, -9, 9), (0, 2.5, 0), 28, None),
             ("02_道具总览", (0, -2.5, 8), (0, 6.5, 0), 28, None),
             ("03_囷_新旧施工", (ctr("CH01-ARC-04")[0], 2.0, 9), (ctr("CH01-ARC-04")[0], 16, 2.0), 30, None),
             ("04_灵船", (-12, -26, 7), (0, -14, 1.5), 32, None),
             ("05_灵船_舱内灵柩", (3.4, -14.15, 1.9), (-0.6, -14.0, 0.9), 26, None),
             ("06_斗帐与榻", (ctr("CH01-INT-05")[0]+1.0, ctr("CH01-INT-05")[1]-5.0, 2.6), (ctr("CH01-INT-05")[0]+1.0, ctr("CH01-INT-05")[1], 1.0), 30, None),
             ("07_酒具奁炉灯", (ctr("CH01-INT-09")[0]+0.8, ctr("CH01-INT-09")[1]-2.2, 1.2), (ctr("CH01-INT-09")[0]+0.8, ctr("CH01-INT-09")[1], 0.15), 35, None),
             ("08_简牍木签符节虎符", (ctr("CH01-PRP-12")[0], ctr("CH01-PRP-12")[1]-1.6, 1.3), (ctr("CH01-PRP-12")[0], ctr("CH01-PRP-12")[1], 0.0), 30, None),
             ("09_奏案劈裂与环首刀", (ctr("CH01-PRP-16")[0], ctr("CH01-PRP-16")[1]-2.6, 1.8), (ctr("CH01-PRP-16")[0], ctr("CH01-PRP-16")[1], 0.3), 32, None),
             ("10_陈设特写_榻屏风灯", (ctr("CH01-INT-06")[0], ctr("CH01-INT-06")[1]-3.0, 1.8), (ctr("CH01-INT-06")[0], ctr("CH01-INT-06")[1], 0.5), 30, None),
             ("11_帛图木签兵符帛书", (ctr("CH01-PRP-11")[0]+1.0, ctr("CH01-PRP-11")[1]-2.4, 1.6), (ctr("CH01-PRP-11")[0]+1.0, ctr("CH01-PRP-11")[1], 0.0), 32, None)]
    for v in views:
        cam(sc, *v)
    sc.camera = [o for o in sc.objects if o.type == "CAMERA"][0]
    path = OUT + "第1章_陈设道具_灵船_囷.blend"
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
    LOG("已保存 %s" % os.path.basename(path))
    if RENDER:
        rv = REPO + "01_总场景/render_views.py"
        r = subprocess.run([bpy.app.binary_path, "-b", path, "--python", rv, "--", OUT + "renders", "ALL"], capture_output=True, text=True, encoding="utf-8", errors="replace")
        line = [l for l in r.stdout.splitlines() if l.startswith("RENDERED")]
        LOG("渲染 → %s" % (line[0][:60] if line else ("失败 " + r.stderr[-300:])))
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
        tot = 0
        for aid, nm, P in build_all():
            n = sum(g.nf() for g in P.values()); tot += n; print(aid, nm, n)
            for g in P.values():
                for m in g.g:
                    assert m in COLORS, m
        lb = ling_boat(); n = sum(g.nf() for g in lb.values()); print("SHP-08", n)
        for g in lb.values():
            for m in g.g:
                assert LING_MAP.get(m, m) in COLORS, m
        print("total", tot + n)
