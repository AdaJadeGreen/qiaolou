# -*- coding: utf-8 -*-
"""
《楼·溯》第1章上半（孙权段，208—210）· Blender 手动建模四项

  CH01-ARC-01 柴桑幕府议事堂   汉代台基 + 五开间四阿顶堂；主座榻、屏风、斫案、群臣席位、帛图
  CH01-SHP-02 斗舰（改）        《通典》：女墙三尺、墙下掣棹孔、船内建棚与女墙齐、棚上再建女墙、无覆背、金鼓牙旗幡帜
  CH01-SHP-08 曹军连船船阵      《周瑜传》"操军方连船舰，首尾相接"（不用《三国演义》"连环计"）；12 艘低面数远景船
  CH01-SHP-01 孙权座舰·楼船（改）《释名》：上再重曰庐，在上曰飞庐，又在上曰爵室；平顶/单坡顶，不用卷檐

编号 ARC-01、SHP-08 为新编号（待并入资产表）。坐标：米，+Z 上；船头 +X；堂正面朝 -Y。
用法（Blender 控制台）：exec(compile(open(r'<本文件>',encoding='utf-8').read(),'sq','exec'),{'__name__':'__main__'})
"""
import math, os, time, random

REPO = "C:/Users/pjwly/3D Objects/qiaolou_本地克隆/楼溯_第1章_巴丘瞭望/"
BASE = REPO + "02_Blender直接搭建/"
LIB = BASE + "07_鲁肃座船/build_lusu_boat.py"
OVERVIEW = REPO + "01_总场景/楼溯_第1章_上半_孙权段_资产总览.blend"
RENDER = True

_ns = {"__name__": "lib"}
_here = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else ""
_lib = LIB if os.path.isfile(LIB) else os.path.join(_here, "build_lusu_boat.py")
exec(compile(open(_lib, encoding="utf-8").read(), "lib", "exec"), _ns)
G, box, bar, tube, cylz, torus, obox, prism_xz = (_ns[k] for k in ("G", "box", "bar", "tube", "cylz", "torus", "obox", "prism_xz"))
vadd, vsub, vmul, vnorm, vcross, vlen = (_ns[k] for k in ("vadd", "vsub", "vmul", "vnorm", "vcross", "vlen"))

COLORS = dict(_ns["COLORS"])
COLORS.update({
    "夯土": (0.55, 0.45, 0.32), "夯层": (0.42, 0.34, 0.24), "白壁": (0.82, 0.79, 0.72), "朱柱": (0.50, 0.12, 0.08),
    "瓦": (0.30, 0.31, 0.32), "瓦深": (0.22, 0.23, 0.24), "石础": (0.52, 0.51, 0.47), "地板": (0.50, 0.38, 0.25),
    "屏面": (0.48, 0.10, 0.07), "帛": (0.80, 0.72, 0.55), "墨": (0.10, 0.10, 0.12), "青线": (0.20, 0.35, 0.45),
    "曹黑": (0.09, 0.09, 0.10), "缝线": (0.20, 0.15, 0.10), "孔": (0.03, 0.025, 0.02), "布帆": (0.76, 0.70, 0.56),
    "鼓皮": (0.70, 0.60, 0.44), "铁": (0.22, 0.22, 0.23), "草绳": (0.45, 0.36, 0.22),
})


# ================================================================== 通用船体
class Hull:
    def __init__(s, L, B, fb=0.4, draft=0.7, bow_w=0.12, stern_w=0.7, deck0=0.55, rise_b=0.3, rise_s=0.25, ns=41, pb=1.9, ps=3.2):
        s.L, s.B, s.fb, s.draft, s.bw, s.sw, s.d0, s.rb, s.rs, s.ns, s.pb, s.ps = L, B, fb, draft, bow_w, stern_w, deck0, rise_b, rise_s, ns, pb, ps
        s.XS = [-L/2 + L*i/(ns-1) for i in range(ns)]

    def t(s, x): return x/(s.L/2)

    def hw(s, x):
        t = s.t(x)
        if t >= 0:
            return s.bw + (s.B/2-s.bw)*(1 - t**s.pb)
        return s.sw + (s.B/2-s.sw)*(1 - (-t)**s.ps)

    def zd(s, x):
        t = s.t(x); return s.d0 + (s.rb if t > 0 else s.rs)*t*t

    def zs(s, x): return s.zd(x) + s.fb

    def zb(s, x):
        t = s.t(x); return -s.draft + ((s.draft-0.15) if t > 0 else (s.draft-0.3))*abs(t)**3

    def side(s, x, u):
        b = s.hw(x)
        return b*(1-0.33*u**2.5), s.zs(x) - (s.zs(x)-s.zb(x))*(u**1.1)

    def build(s, g, mats=("船壳", "船壳2", "水线"), deck=True, deck_mat="甲板", wale=True, ox=0.0, oy=0.0, oz=0.0, low=False):
        US = [0.0, 0.3, 0.65, 1.0] if low else [0.0, 0.15, 0.32, 0.5, 0.68, 0.85, 1.0]
        XS = s.XS if not low else [s.XS[i] for i in range(0, s.ns, 3)] + ([s.XS[-1]] if (s.ns-1) % 3 else [])
        rings = []
        for x in XS:
            b = s.hw(x); z_b = s.zb(x)
            port = [s.side(x, u) for u in US] + [(0.35*b, z_b)]
            rings.append([(x+ox, y+oy, z+oz) for y, z in port] + [(x+ox, oy, z_b+oz)] + [(x+ox, -y+oy, z+oz) for y, z in port[::-1]])
        n = len(rings[0]); V = [p for r in rings for p in r]
        for k in range(len(XS)-1):
            for j in range(n-1):
                a, b_, c, d = k*n+j, (k+1)*n+j, (k+1)*n+j+1, k*n+j+1
                zc = (V[a][2]+V[c][2])/2 - oz
                jj = j if j < n//2 else n-2-j
                mat = mats[2] if zc < 0.03 else (mats[0] if jj % 2 == 0 else mats[1])
                g.add(mat, ([V[a], V[b_], V[c], V[d]], [(0, 1, 2, 3)]))
        for r in (rings[0], rings[-1][::-1]):
            g.add(mats[0], (r, [tuple(range(n))]))
        if deck:
            for k in range(len(XS)-1):
                a, b_ = XS[k], XS[k+1]
                g.add(deck_mat, ([(a+ox, -s.hw(a)+0.1+oy, s.zd(a)+oz), (b_+ox, -s.hw(b_)+0.1+oy, s.zd(b_)+oz),
                                  (b_+ox, s.hw(b_)-0.1+oy, s.zd(b_)+oz), (a+ox, s.hw(a)-0.1+oy, s.zd(a)+oz)], [(0, 1, 2, 3)]))
                for sg in (1, -1):
                    g.add("船板浅", ([(a+ox, sg*(s.hw(a)-0.1)+oy, s.zd(a)+oz), (b_+ox, sg*(s.hw(b_)-0.1)+oy, s.zd(b_)+oz),
                                    (b_+ox, sg*(s.hw(b_)-0.1)+oy, s.zs(b_)+oz), (a+ox, sg*(s.hw(a)-0.1)+oy, s.zs(a)+oz)], [(0, 1, 2, 3)]))
            if not low:
                yy = -s.B/2
                while yy < s.B/2:
                    for k in range(len(XS)-1):
                        a, b_ = XS[k], XS[k+1]
                        if s.hw(a)-0.12 > abs(yy) and s.hw(b_)-0.12 > abs(yy):
                            g.add("船板深", ([(a+ox, yy+oy, s.zd(a)+0.004+oz), (b_+ox, yy+oy, s.zd(b_)+0.004+oz),
                                            (b_+ox, yy+0.012+oy, s.zd(b_)+0.004+oz), (a+ox, yy+0.012+oy, s.zd(a)+0.004+oz)], [(0, 1, 2, 3)]))
                    yy += 0.24
        if wale:
            for sg in (1, -1):
                for u0, hh, w0 in ((0.0, 0.09, 0.10), (0.33, 0.14, 0.08)):
                    R = []
                    for x in XS[1:-1]:
                        y, z = s.side(x, u0)
                        R.append([(x+ox, sg*(y-0.01)+oy, z-hh/2+oz), (x+ox, sg*(y+w0)+oy, z-hh/2+oz), (x+ox, sg*(y+w0)+oy, z+hh/2+oz), (x+ox, sg*(y-0.01)+oy, z+hh/2+oz)])
                    V2 = [p for r in R for p in r]
                    F2 = [(k*4+j, (k+1)*4+j, (k+1)*4+(j+1) % 4, k*4+(j+1) % 4) for k in range(len(R)-1) for j in range(4)]
                    g.add("黑漆", (V2, F2))

    def rudder(s, g, scale=1.0, ox=0.0, oy=0.0):
        xs_ = -s.L/2 + ox; zt = s.zs(-s.L/2)
        g.add("船板深", tube((xs_-0.25*scale, oy, -s.draft*0.7), (xs_-0.12*scale, oy, zt+0.9*scale), 0.10*scale, 10))
        pts = [(xs_-0.18*scale, 0.35*scale), (xs_-1.1*scale, 0.35*scale), (xs_-1.6*scale, -0.15*scale), (xs_-1.45*scale, -s.draft*0.95), (xs_-0.25*scale, -s.draft*0.95)]
        g.add("船板深", prism_xz(pts, oy-0.05*scale, oy+0.05*scale))
        for z in (0.25, zt-0.05):
            g.add("黑漆", box((xs_-0.08, oy, z), (0.32*scale, 0.4*scale, 0.16)))
        g.add("船板深", tube((xs_-0.12*scale, oy, zt+0.75*scale), (xs_+1.5*scale, oy, zt+0.62*scale), 0.05*scale, 8))


def crenel_wall(g, p0, p1, h, t=0.10, mer=0.45, gap=0.32, cr=0.30, mat="船板浅", cap="黑漆"):
    """女墙：底墙 h-cr，顶上垛口。p0/p1 为墙底两端 (x,y,z)。"""
    d = vsub(p1, p0); Lw = vlen(d)
    if Lw < 0.05:
        return
    g.add(mat, bar((p0[0], p0[1], p0[2]+(h-cr)/2), (p1[0], p1[1], p1[2]+(h-cr)/2), t, h-cr))
    g.add(cap, bar((p0[0], p0[1], p0[2]+h-cr+0.02), (p1[0], p1[1], p1[2]+h-cr+0.02), t+0.04, 0.04))
    n = max(1, int((Lw - mer)/(mer+gap)) + 1)
    used = n*mer + (n-1)*gap; off = (Lw - used)/2
    u = vnorm(d)
    for i in range(n):
        a = off + i*(mer+gap); b = a + mer
        q0 = vadd(p0, vmul(u, a)); q1 = vadd(p0, vmul(u, b))
        g.add(mat, bar((q0[0], q0[1], q0[2]+h-cr/2), (q1[0], q1[1], q1[2]+h-cr/2), t, cr))


def hull_parapet(g, H, h, x0, x1, inset=0.08, step=2, ports=False, oars=0):
    """沿船舷的女墙（两舷），可在墙根开掣棹孔并伸出桨。"""
    xs = [x for x in H.XS if x0 <= x <= x1]
    for sg in (1, -1):
        pts = [(x, sg*(H.hw(x)-inset), H.zs(x)) for x in xs]
        for k in range(0, len(pts)-1):
            crenel_wall(g, pts[k], pts[k+1], h, mer=0.42, gap=0.30)
        if ports or oars:
            n = oars if oars else int((x1-x0)/0.9)
            for i in range(n):
                x = x0 + 0.6 + (x1-x0-1.2)*i/max(1, n-1)
                y = sg*(H.hw(x)-inset+0.06); z = H.zs(x)+0.18
                g.add("孔", box((x, y, z), (0.20, 0.04, 0.15)))
                if oars:
                    tip = (x-0.8, sg*(H.hw(x)+2.6), -0.15)
                    g.add("船板浅", tube((x+0.25, sg*(H.hw(x)-0.9), z+0.35), tip, 0.04, 6, 0.035))
                    d = vnorm(vsub(tip, (x, y, z))); wv = (1, 0, 0); tv = vnorm(vcross(d, wv))
                    g.add("船板浅", obox(vadd(tip, vmul(d, -0.35)), d, wv, tv, 0.38, 0.09, 0.02))


def banner(g, x, y, z, h=4.0, w=1.0, l=1.6, mat="旗红", tail=True, sway=-1):
    g.add("黑漆", cylz((x, y, z), 0.05, h, 8, 0.035))
    g.add("铜", cylz((x, y, z+h-0.05), 0.045, 0.2, 6, 0.0))
    top, bot = z+h-0.25, z+h-0.25-l
    xe = x + sway*w
    pts = [(x, top), (xe, top), (xe, bot), (x+sway*w*0.66, bot+0.35), (x+sway*w*0.33, bot), (x, bot+0.4)] if tail else [(x, top), (xe, top), (xe, bot), (x, bot)]
    if sway > 0:
        pts = pts[::-1]
    g.add(mat, prism_xz(pts, y-0.01, y+0.01))


def drum(g, x, y, z, r=0.42, l=0.55):
    g.add("黑漆", tube((x, y-l/2, z+r+0.25), (x, y+l/2, z+r+0.25), r, 14))
    for sg in (1, -1):
        g.add("鼓皮", tube((x, sg*(l/2+0.005)+y, z+r+0.25), (x, sg*(l/2+0.01)+y, z+r+0.25), r*0.96, 14))
        g.add("船板深", bar((x-0.3, y+sg*(l/2+0.06), z), (x, y+sg*(l/2+0.06), z+r+0.3), 0.06, 0.06))
        g.add("船板深", bar((x+0.3, y+sg*(l/2+0.06), z), (x, y+sg*(l/2+0.06), z+r+0.3), 0.06, 0.06))
    for k in (-1, 1):
        g.add("船板浅", tube((x+0.25*k, y-0.35, z+r*2+0.2), (x+0.45*k, y-0.55, z+r*2+0.35), 0.02, 5))


# ================================================================== 1 柴桑议事堂
def bundle_column(g, x, y, z0, h, R=0.2, mat="朱柱", band="船板深", n=10):
    """束竹柱：一圈细柱捆成一根，上中下三道箍。"""
    g.add(mat, cylz((x, y, z0), R*0.62, h, 10))
    for i in range(n):
        a = 2*math.pi*i/n
        g.add(mat, cylz((x + math.cos(a)*R*0.68, y + math.sin(a)*R*0.68, z0), R*0.33, h, 8))
    for f in (0.12, 0.5, 0.88):
        g.add(band, cylz((x, y, z0 + h*f - 0.03), R*1.04, 0.06, 14))


def build_hall():
    P = {}
    g = G()
    W, D, Ht = 19.0, 13.0, 1.0                      # 台基
    g.add("夯土", box((0, 0, Ht/2), (W, D, Ht)))
    k = 0.12
    while k < Ht - 0.05:                            # 夯层线
        for (cx, cy, sx, sy) in ((0, -D/2-0.005, W, 0.01), (0, D/2+0.005, W, 0.01), (-W/2-0.005, 0, 0.01, D), (W/2+0.005, 0, 0.01, D)):
            g.add("夯层", box((cx, cy, k), (sx, sy, 0.018)))
        k += 0.12
    for (cx, cy, sx, sy) in ((0, -D/2, W+0.1, 0.16), (0, D/2, W+0.1, 0.16), (-W/2, 0, 0.16, D), (W/2, 0, 0.16, D)):
        g.add("船板深", box((cx, cy, Ht-0.04), (sx, sy, 0.1)))
    for sx in (-4.5, 4.5):                          # 东西两阶
        n = 6
        for i in range(n):
            g.add("夯土", box((sx, -D/2 - 0.3*(n-i) + 0.15, (i+0.5)*Ht/n), (2.0, 0.3, Ht/n)))
            g.add("船板深", box((sx, -D/2 - 0.3*(n-i) + 0.02, (i+1)*Ht/n - 0.02), (2.0, 0.05, 0.04)))
        for sy in (-1, 1):
            g.add("夯土", box((sx + sy*1.1, -D/2 - 0.95, Ht/2), (0.2, 1.9, Ht)))
    P["台基与阶"] = g

    # ---- 木构
    g = G(); z0 = Ht; hc = 3.6
    cols_x = [-7.5, -4.5, -1.5, 1.5, 4.5, 7.5]; cols_y = [-4.5, -1.5, 1.5, 4.5]
    g.add("地板", box((0, 0, z0+0.02), (16.2, 9.8, 0.04)))
    y = -4.9
    while y < 4.9:
        g.add("船板深", box((0, y, z0+0.042), (16.2, 0.01, 0.004))); y += 0.3
    posts = [(x, y) for x in cols_x for y in (-4.5, 4.5)] + [(x, y) for x in (-7.5, 7.5) for y in (-1.5, 1.5)]
    for (x, y) in posts:
        g.add("石础", box((x, y, z0+0.05), (0.66, 0.66, 0.10)))                 # 方形础石（汉代多为方础）
        g.add("石础", box((x, y, z0+0.12), (0.48, 0.48, 0.04)))
        if y < -4 and abs(x) < 2:                                             # 当心间两楹：束竹柱（参孙机描述的扬子山宅院画像砖）
            bundle_column(g, x, y, z0+0.14, hc-0.14, 0.21)
        else:
            g.add("朱柱", cylz((x, y, z0+0.14), 0.19, hc-0.14, 12, 0.17))
        g.add("黑漆", box((x, y, z0+hc+0.10), (0.42, 0.42, 0.22)))             # 栌斗
        for ax in ((1, 0), (0, 1)):                                           # 一斗三升
            if (ax[0] and abs(y) > 4) or (ax[1] and abs(x) > 7):
                L_ = 1.3
                g.add("船板浅", box((x, y, z0+hc+0.30), (L_ if ax[0] else 0.16, 0.16 if ax[0] else L_, 0.18)))
                for d in (-0.55, 0.0, 0.55):
                    g.add("黑漆", box((x + d*ax[0], y + d*ax[1], z0+hc+0.47), (0.24, 0.24, 0.15)))
    for y in (-4.5, 4.5):                                                     # 额枋、檐檩
        g.add("朱柱", box((0, y, z0+hc-0.15), (15.4, 0.2, 0.28)))
        g.add("船板深", box((0, y*1.0, z0+hc+0.62), (17.0, 0.22, 0.22)))
    for x in (-7.5, 7.5):
        g.add("朱柱", box((x, 0, z0+hc-0.15), (0.2, 9.4, 0.28)))
        g.add("船板深", box((x, 0, z0+hc+0.62), (0.22, 10.0, 0.22)))
    for x in cols_x:                                                          # 梁
        g.add("船板深", box((x, 0, z0+hc+0.75), (0.24, 10.0, 0.32)))
    P["木构_柱与斗拱"] = g

    # ---- 墙与门窗、帷幕
    g = G()
    def wall_seg(x0, y0, x1, y1, zb, zt, mat="白壁"):
        g.add(mat, bar((x0, y0, (zb+zt)/2), (x1, y1, (zb+zt)/2), 0.16, zt-zb))
    for i in range(5):                                                        # 后墙
        a, b = cols_x[i]+0.19, cols_x[i+1]-0.19
        wall_seg(a, 4.5, b, 4.5, z0, z0+hc-0.3)
        g.add("船板深", box(((a+b)/2, 4.42, z0+0.5), (b-a, 0.04, 0.08)))
    for x in (-7.5, 7.5):                                                     # 山墙（中间开直棂窗）
        for (a, b) in ((-4.5, -1.5), (-1.5, 1.5), (1.5, 4.5)):
            a2, b2 = a+0.19, b-0.19
            if a == -1.5:
                wall_seg(x, a2, x, b2, z0, z0+1.2); wall_seg(x, a2, x, b2, z0+2.6, z0+hc-0.3)
                for j in range(1, 9):
                    yy = a2 + (b2-a2)*j/9
                    g.add("船板深", box((x, yy, z0+1.9), (0.08, 0.05, 1.4)))
                g.add("船板深", box((x, 0, z0+1.2), (0.2, b2-a2, 0.08))); g.add("船板深", box((x, 0, z0+2.6), (0.2, b2-a2, 0.08)))
            else:
                wall_seg(x, a2, x, b2, z0, z0+hc-0.3)
    for i in (0, 4):                                                          # 前檐两梢间：直棂窗 + 槛墙
        a, b = cols_x[i]+0.19, cols_x[i+1]-0.19
        wall_seg(a, -4.5, b, -4.5, z0, z0+0.9)
        wall_seg(a, -4.5, b, -4.5, z0+2.9, z0+hc-0.3)
        for j in range(1, 14):
            xx = a + (b-a)*j/14
            g.add("船板深", box((xx, -4.5, z0+1.9), (0.05, 0.08, 2.0)))
    for x in cols_x:                                                          # 前檐帷幕：卷起 + 两侧束带
        g.add("帷幕", box((x+0.0, -4.62, z0+hc-0.55), (0.5, 0.06, 0.7)))
    for i in (1, 2, 3):
        a, b = cols_x[i]+0.2, cols_x[i+1]-0.2
        g.add("帷幕", tube((a, -4.66, z0+hc-0.42), (b, -4.66, z0+hc-0.42), 0.13, 12))
        for xx in (a+0.25, b-0.25):
            g.add("帷幕", box((xx, -4.7, z0+(hc-0.4)/2+0.3), (0.32, 0.04, hc-1.2)))
            g.add("绳", box((xx, -4.74, z0+1.3), (0.36, 0.03, 0.05)))
    P["墙门窗_帷幕"] = g

    # ---- 四阿顶
    g = G()
    ze = z0 + hc + 0.75; ex, ey = 9.0, 6.1; rx = 4.6; zr = ze + 3.1
    A, B_, C, D_ = (-ex, -ey, ze), (ex, -ey, ze), (ex, ey, ze), (-ex, ey, ze)
    R0, R1 = (-rx, 0, zr), (rx, 0, zr)
    th = 0.16
    planes = [(A, B_, R1, R0), (C, D_, R0, R1), (B_, C, R1), (D_, A, R0)]
    for pl in planes:
        V = list(pl) + [(p[0], p[1], p[2]-th) for p in pl]
        n = len(pl)
        F = [tuple(range(n)), tuple(range(n, 2*n))[::-1]] + [(i, n+i, n+(i+1) % n, (i+1) % n) for i in range(n)]
        g.add("瓦深", (V, F))
    def lerp(a, b, t): return (a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t, a[2]+(b[2]-a[2])*t)
    for (eA, eB, rA, rB) in ((A, B_, R0, R1), (C, D_, R1, R0)):              # 前后坡筒瓦
        n = 52
        for i in range(n+1):
            t = i/n
            e = lerp(eA, eB, t)
            xr = max(-rx, min(rx, e[0]))
            r = (xr, 0, zr) if True else None
            # 两端落在垂脊上：按到垂脊的投影缩短
            top = (e[0] if abs(e[0]) <= rx else e[0], e[1]*(0 if abs(e[0]) <= rx else 1 - (ex-abs(e[0]))/(ex-rx)), zr - (0 if abs(e[0]) <= rx else (zr-ze)*(abs(e[0])-rx)/(ex-rx)))
            if abs(e[0]) > rx:
                f = (abs(e[0])-rx)/(ex-rx)
                top = (e[0], e[1]*f, ze + (zr-ze)*(1-f))
            g.add("瓦", tube((e[0], e[1]*1.0, e[2]+0.06), (top[0], top[1], top[2]+0.06), 0.075, 6))
            g.add("瓦深", tube((e[0], e[1]*1.005, e[2]+0.06), (e[0], e[1]*1.02, e[2]+0.06), 0.085, 8))   # 瓦当
    for (eA, eB, R) in ((B_, C, R1), (D_, A, R0)):                             # 两山坡筒瓦
        n = 30
        for i in range(1, n):
            t = i/n; e = lerp(eA, eB, t)
            f = 1 - abs(t-0.5)*2
            top = lerp(e, R, f*0.98)
            g.add("瓦", tube((e[0], e[1], e[2]+0.06), (top[0], top[1], top[2]+0.06), 0.075, 6))
    g.add("瓦深", bar((-rx-0.3, 0, zr+0.12), (rx+0.3, 0, zr+0.12), 0.38, 0.36))     # 正脊
    for sx in (-1, 1):
        g.add("瓦深", box((sx*(rx+0.35), 0, zr+0.38), (0.4, 0.42, 0.5)))           # 脊端（无鸱尾）
        for sy in (-1, 1):
            g.add("瓦深", bar((sx*rx, 0, zr+0.08), (sx*ex, sy*ey, ze+0.08), 0.26, 0.26))   # 垂脊
    P["四阿顶"] = g

    # ---- 陈设
    g = G(); zf = z0 + 0.04
    g.add("黑漆", box((0, 3.4, zf+0.13), (2.6, 1.7, 0.26)))                        # 榻
    g.add("席", box((0, 3.4, zf+0.27), (2.4, 1.5, 0.02)))
    for i, (x, ang) in enumerate(((-1.3, 0.35), (0.0, 0.0), (1.3, -0.35))):    # 三扇屏风
        cx, cy = x, 4.2 - abs(math.sin(ang))*0.25
        ax = (math.cos(ang), math.sin(ang), 0); ay = (-math.sin(ang), math.cos(ang), 0)
        g.add("黑漆", obox((cx, cy, zf+0.26+0.85), ax, ay, (0, 0, 1), 0.66, 0.04, 0.85))
        g.add("屏面", obox((cx - ay[0]*0.045, cy - ay[1]*0.045, zf+0.26+0.85), ax, ay, (0, 0, 1), 0.56, 0.005, 0.72))
        for j in (-1, 1):
            g.add("铜", obox((cx - ay[0]*0.05 + ax[0]*0.3*j, cy - ay[1]*0.05 + ax[1]*0.3*j, zf+0.26+1.1), ax, ay, (0, 0, 1), 0.08, 0.006, 0.08))
    # 主案（一角被斫去——孙权"拔刀斫前奏案"，裴注引《江表传》）
    ax_, ay_, az_ = 0, 2.55, zf + 0.36
    pts = [(-0.75, -0.3), (0.75, -0.3), (0.75, 0.15), (0.55, 0.3), (-0.75, 0.3)]
    V = [(ax_+x, ay_+y, az_) for x, y in pts] + [(ax_+x, ay_+y, az_+0.05) for x, y in pts]
    n = len(pts)
    g.add("黑漆", (V, [tuple(range(n))[::-1], tuple(range(n, 2*n))] + [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]))
    g.add("朱漆", box((ax_-0.05, ay_, az_+0.052), (1.3, 0.48, 0.004)))
    for sx in (-0.65, 0.65):
        for sy in (-0.22, 0.22):
            g.add("黑漆", box((ax_+sx, ay_+sy, zf+0.18), (0.05, 0.05, 0.36)))
    g.add("铁", bar((ax_-0.45, ay_-0.12, az_+0.07), (ax_+0.35, ay_-0.14, az_+0.07), 0.035, 0.008))   # 环首刀
    g.add("铁", torus((ax_-0.49, ay_-0.12, az_+0.07), 0.045, 0.01, 10, 4))
    g.add("黑漆", bar((ax_-0.42, ay_-0.12, az_+0.07), (ax_-0.25, ay_-0.125, az_+0.07), 0.045, 0.03))
    pts2 = [(0.0 + 0.14*math.sin(math.pi*i/8), 3.9 - 0.0 + 0*i, ) for i in range(9)]
    for i in range(8):                                                         # 凭几
        x0_ = -0.5 + 1.0*i/8; x1_ = -0.5 + 1.0*(i+1)/8
        y0_ = 3.75 - 0.12*math.sin(math.pi*i/8); y1_ = 3.75 - 0.12*math.sin(math.pi*(i+1)/8)
        g.add("黑漆", bar((x0_, y0_, zf+0.6), (x1_, y1_, zf+0.6), 0.06, 0.04))
    for x in (-0.5, 0.0, 0.5):
        g.add("黑漆", cylz((x, 3.75 - 0.12*math.sin(math.pi*(x+0.5)), zf+0.28), 0.015, 0.31, 6))
    # 帛图案（主座前）：帛图上画江、湖、汉水
    g.add("黑漆", box((0, 1.1, zf+0.15), (1.9, 1.3, 0.3)))
    g.add("帛", box((0, 1.1, zf+0.305), (1.7, 1.1, 0.01)))
    river = [(-0.8, 0.2), (-0.4, 0.05), (-0.05, 0.12), (0.3, -0.05), (0.8, -0.15)]
    for (a, b) in zip(river, river[1:]):
        g.add("青线", bar((a[0], 1.1+a[1], zf+0.312), (b[0], 1.1+b[1], zf+0.312), 0.025, 0.004))
    lake = [(-0.2, 0.08), (-0.35, -0.2), (-0.15, -0.4), (0.1, -0.3), (0.0, -0.05)]
    for (a, b) in zip(lake, lake[1:]):
        g.add("青线", bar((a[0], 1.1+a[1], zf+0.312), (b[0], 1.1+b[1], zf+0.312), 0.02, 0.004))
    for (mx, my) in ((-0.6, 0.15), (0.45, -0.1), (-0.2, -0.25)):
        g.add("墨", cylz((mx, 1.1+my, zf+0.31), 0.03, 0.006, 8))
    # 群臣席位：东西两列各 4
    for sx in (-1, 1):
        for i in range(4):
            y = 2.0 - i*1.55
            x = sx*5.3
            g.add("黑漆", box((x, y, zf+0.006), (1.15, 1.0, 0.012)))
            g.add("席", box((x, y, zf+0.014), (1.05, 0.9, 0.012)))
            g.add("黑漆", box((x - sx*0.75, y, zf+0.27), (0.42, 0.85, 0.035)))
            for dy in (-0.35, 0.35):
                g.add("黑漆", box((x - sx*0.75, y+dy, zf+0.13), (0.04, 0.04, 0.26)))
            g.add("竹", tube((x - sx*0.75, y-0.15, zf+0.31), (x - sx*0.75, y+0.15, zf+0.31), 0.035, 6))
    # 连枝铜灯（主座两侧）
    for sx in (-1.9, 1.9):
        g.add("铜", cylz((sx, 3.0, zf), 0.22, 0.06, 10, 0.12))
        g.add("铜", cylz((sx, 3.0, zf+0.06), 0.035, 1.35, 8))
        for k in range(3):
            a = 2*math.pi*k/3
            p = (sx + 0.32*math.cos(a), 3.0 + 0.32*math.sin(a), zf+0.95+0.12*k)
            g.add("铜", tube((sx, 3.0, zf+0.8+0.12*k), p, 0.015, 5))
            g.add("铜", cylz(p, 0.06, 0.05, 8, 0.09))
        g.add("铜", cylz((sx, 3.0, zf+1.41), 0.07, 0.06, 8, 0.11))
    # 兰锜：戟架（西侧墙下）
    g.add("黑漆", box((-7.0, 3.6, zf+0.55), (0.12, 1.6, 0.06)))
    g.add("黑漆", box((-7.0, 3.6, zf+1.5), (0.12, 1.6, 0.06)))
    for k in range(4):
        yy = 3.0 + 0.4*k
        g.add("船板深", cylz((-6.95, yy, zf+0.02), 0.022, 2.4, 6))
        g.add("铁", bar((-6.95, yy, zf+2.4), (-6.95, yy, zf+2.65), 0.035, 0.008))
        g.add("铁", bar((-6.95, yy, zf+2.3), (-6.95, yy+0.18, zf+2.33), 0.03, 0.008))
    P["陈设"] = g
    return P


# ================================================================== 2 斗舰
def build_douqian():
    H = Hull(L=22.0, B=4.6, fb=0.38, draft=0.85, bow_w=0.30, stern_w=0.95, deck0=0.62, rise_b=0.35, rise_s=0.45, ns=45)
    P = {}
    g = G(); H.build(g); H.rudder(g, 1.1)
    xb = H.L/2
    g.add("船板深", bar((xb-1.2, 0, H.zb(xb-1.2)+0.1), (xb+0.3, 0, H.zs(xb)+0.4), 0.26, 0.26, up=(0, 1, 0)))
    P["船体"] = g
    g = G()
    hull_parapet(g, H, 0.72, -H.L/2+0.6, H.L/2-0.8, oars=11)                    # 女墙三尺（约 0.7 m），墙下掣棹孔
    for x in (-H.L/2+0.08, H.L/2-0.12):
        crenel_wall(g, (x, -(H.hw(x)-0.1), H.zs(x)), (x, H.hw(x)-0.1, H.zs(x)), 0.72)
    # 船内建棚，棚面与女墙顶齐；棚上再建女墙
    x0, x1 = -6.5, 6.0; zt = H.zs(0) + 0.72
    w = lambda x: H.hw(x) - 0.75
    for x in [x0 + (x1-x0)*i/6 for i in range(7)]:
        for sg in (1, -1):
            g.add("船板深", box((x, sg*w(x), (H.zd(x)+zt)/2), (0.16, 0.16, zt-H.zd(x))))
    xs = [x0 + (x1-x0)*i/24 for i in range(25)]
    for a, b in zip(xs, xs[1:]):
        g.add("甲板", ([(a, -w(a), zt), (b, -w(b), zt), (b, w(b), zt), (a, w(a), zt)], [(0, 1, 2, 3)]))
        g.add("船板深", ([(a, -w(a), zt-0.12), (b, -w(b), zt-0.12), (b, w(b), zt-0.12), (a, w(a), zt-0.12)], [(0, 3, 2, 1)]))
    for sg in (1, -1):
        g.add("船板深", ([(a, sg*w(a), zt-0.12) for a in (x0, x1)] + [(x1, sg*w(x1), zt), (x0, sg*w(x0), zt)], [(0, 1, 2, 3)]))
        for a, b in zip(xs, xs[1:]):
            crenel_wall(g, (a, sg*(w(a)-0.05), zt), (b, sg*(w(b)-0.05), zt), 0.9)
    for x in (x0, x1):
        crenel_wall(g, (x, -(w(x)-0.05), zt), (x, w(x)-0.05, zt), 0.9)
    for k in range(7):                                                         # 登棚木梯（棚尾）
        z = H.zd(x0-0.3) + (zt-H.zd(x0-0.3))*k/7
        g.add("船板浅", box((x0-0.35-0.18*(7-k), 0, z+0.06), (0.22, 0.9, 0.05)))
    for sg in (1, -1):
        g.add("船板深", bar((x0-0.35-0.18*7, sg*0.48, H.zd(x0-1.6)), (x0-0.2, sg*0.48, zt), 0.07, 0.10))
    P["女墙与棚"] = g
    g = G()
    drum(g, x1-1.1, 0.0, zt)                                                  # 金鼓
    g.add("黑漆", bar((x1-2.2, 0.9, zt), (x1-2.2, 0.9, zt+1.3), 0.06, 0.06))
    g.add("铜", tube((x1-2.2, 0.9, zt+1.1), (x1-2.2, 0.9, zt+0.75), 0.13, 10, 0.18))     # 钲
    for (x, y) in ((x1-0.2, w(x1)-0.15), (x1-0.2, -(w(x1)-0.15)), (x0+0.2, w(x0)-0.15), (x0+0.2, -(w(x0)-0.15))):
        banner(g, x, y, zt, h=4.2, w=0.7, l=1.9, mat="旗红", tail=False)          # 幡帜
    banner(g, -H.L/2+1.4, 0, H.zd(-H.L/2+1.4), h=7.5, w=1.6, l=2.6)            # 牙旗（尾）
    for k in range(3):                                                         # 盾牌倚女墙
        for sg in (1, -1):
            x = -3 + 3*k
            g.add("黑漆", obox((x, sg*(H.hw(x)-0.32), H.zs(x)+0.35), (1, 0, 0), (0, 1, 0), (0, 0, 1), 0.28, 0.03, 0.42))
            g.add("旗红", obox((x, sg*(H.hw(x)-0.35), H.zs(x)+0.35), (1, 0, 0), (0, 1, 0), (0, 0, 1), 0.2, 0.005, 0.33))
    P["金鼓旗帜_盾"] = g
    return P, H


# ================================================================== 3 曹军连船船阵
def cao_ship(g, ox, oy, rng):
    H = Hull(L=14.0, B=3.6, fb=0.45, draft=0.7, bow_w=0.25, stern_w=0.8, deck0=0.6, ns=25)
    H.build(g, mats=("曹黑", "船壳", "水线"), wale=False, ox=ox, oy=oy, low=True)
    for sg in (1, -1):                                                         # 低女墙（无垛口，远景）
        xs = [H.XS[i] for i in range(0, H.ns, 4)]
        for a, b in zip(xs, xs[1:]):
            g.add("船板深", bar((a+ox, sg*(H.hw(a)-0.05)+oy, H.zs(a)+0.3), (b+ox, sg*(H.hw(b)-0.05)+oy, H.zs(b)+0.3), 0.1, 0.6))
    cx = rng.uniform(-1.5, 0.5)
    g.add("船板浅", box((cx+ox, oy, H.zd(0)+1.0), (4.5, 2.2, 2.0)))           # 平顶舱
    g.add("曹黑", box((cx+ox, oy, H.zd(0)+2.05), (4.9, 2.6, 0.12)))
    g.add("船板深", cylz((cx+2.6+ox, oy, H.zd(0)), 0.11, 9.0, 6, 0.07))      # 桅（帆已收）
    g.add("布帆", tube((cx+2.6+ox, oy-1.8, H.zd(0)+3.2), (cx+2.6+ox, oy+1.8, H.zd(0)+3.2), 0.18, 6))
    banner(g, -H.L/2+1.0+ox, oy, H.zd(-H.L/2+1), h=5.0, w=0.8, l=1.6, mat="曹黑", tail=False)
    return H


def build_caofleet():
    rng = random.Random(208)
    g = G(); ropes = G()
    rows, cols = 3, 4
    Ls, gap, lane = 14.0, 1.2, 5.5
    for r in range(rows):
        for c in range(cols):
            ox = (c - (cols-1)/2)*(Ls+gap) + rng.uniform(-0.3, 0.3)
            oy = (r - (rows-1)/2)*lane + rng.uniform(-0.2, 0.2)
            H = cao_ship(g, ox, oy, rng)
            if c < cols-1:                                                     # 首尾相接：铁索与跳板
                xa, xb = ox + Ls/2 - 0.2, ox + Ls/2 + gap + 0.2
                for sg in (0.6, -0.6):
                    ropes.add("铁", tube((xa, oy+sg, H.zs(Ls/2)), (xb, oy+sg, H.zs(-Ls/2)), 0.04, 5))
                ropes.add("船板浅", box(((xa+xb)/2, oy, H.zs(Ls/2)-0.05), (gap+0.8, 0.9, 0.06)))
            if r < rows-1:                                                     # 并排舷间横索
                ropes.add("草绳", tube((ox, oy+1.6, H.zs(0)), (ox, oy+lane-1.6, H.zs(0)), 0.03, 4))
    single = G(); cao_ship(single, 0, 0, random.Random(1))
    return {"船阵": g, "连船铁索与跳板": ropes}, single


# ================================================================== 4 孙权座舰·楼船
def build_louchuan():
    H = Hull(L=27.0, B=6.4, fb=0.45, draft=1.0, bow_w=0.4, stern_w=1.4, deck0=0.75, rise_b=0.4, rise_s=0.6, ns=49, pb=2.1, ps=3.4)
    P = {}
    g = G(); H.build(g); H.rudder(g, 1.5)
    P["船体"] = g
    g = G()
    hull_parapet(g, H, 0.7, -H.L/2+0.6, H.L/2-0.9, oars=14)
    for x in (H.L/2-0.12,):
        crenel_wall(g, (x, -(H.hw(x)-0.1), H.zs(x)), (x, H.hw(x)-0.1, H.zs(x)), 0.7)
    tiers = [("庐", -8.5, 8.0, 2.05, 2.5), ("飞庐", -6.0, 4.5, 1.55, 2.3), ("爵室", -2.6, 0.2, 1.05, 2.1)]
    zb_ = H.zd(0)
    for i, (nm, x0, x1, w, h) in enumerate(tiers):
        zt = zb_ + h
        # 墙体：板壁 + 弩窗
        for sg in (1, -1):
            g.add("船板浅", box(((x0+x1)/2, sg*w, zb_+h/2), (x1-x0, 0.12, h)))
            x = x0 + 0.8
            while x < x1 - 0.5:
                g.add("孔", box((x, sg*(w+0.065), zb_+h*0.62), (0.34, 0.02, 0.18)))
                g.add("黑漆", box((x, sg*(w+0.07), zb_+h*0.62+0.14), (0.5, 0.03, 0.05)))
                x += 1.3
            for x in [x0 + (x1-x0)*k/max(1, int((x1-x0)/2.2)) for k in range(int((x1-x0)/2.2)+1)]:
                g.add("船板深", box((x, sg*(w+0.03), zb_+h/2), (0.16, 0.12, h)))
        for xe in (x0, x1):
            d = 0.5
            g.add("船板浅", box((xe, -(w+d)/2, zb_+h/2), (0.12, w-d, h)))
            g.add("船板浅", box((xe, (w+d)/2, zb_+h/2), (0.12, w-d, h)))
            g.add("船板浅", box((xe, 0, zt-0.3), (0.12, 2*d, 0.6)))
            g.add("孔", box((xe, 0, zb_+(h-0.6)/2), (0.06, 2*d-0.02, h-0.6)))
        # 平顶 + 檐口
        g.add("船板深", box(((x0+x1)/2, 0, zt+0.06), (x1-x0+0.5, 2*w+0.5, 0.12)))
        g.add("黑漆", box(((x0+x1)/2, 0, zt-0.02), (x1-x0+0.56, 2*w+0.56, 0.06)))
        if i < len(tiers)-1:                                                   # 顶上女墙
            for (p0, p1) in (((x0-0.15, -w-0.15, zt+0.12), (x1+0.15, -w-0.15, zt+0.12)), ((x0-0.15, w+0.15, zt+0.12), (x1+0.15, w+0.15, zt+0.12)),
                             ((x0-0.15, -w-0.15, zt+0.12), (x0-0.15, w+0.15, zt+0.12)), ((x1+0.15, -w-0.15, zt+0.12), (x1+0.15, w+0.15, zt+0.12))):
                crenel_wall(g, p0, p1, 0.85)
            # 外梯：上一层的尾部
            nx0 = tiers[i+1][1]
            for k in range(9):
                z = zt + 0.12 - (h*(9-k)/9)
                g.add("船板浅", box((x0-0.5-0.22*(9-k), w*0.55, zb_ + h*k/9 + 0.08), (0.24, 0.8, 0.05)))
            for sg in (0.15, 0.95):
                g.add("船板深", bar((x0-0.5-0.22*9, w*0.55*sg+(w*0.55-0.4)*(1-sg), zb_), (x0-0.3, w*0.55*sg+(w*0.55-0.4)*(1-sg), zt), 0.07, 0.1))
            zb_ = zt + 0.12
        else:
            # 爵室：单坡顶（前低后高）
            zr0, zr1 = zt + 0.1, zt + 0.75
            V = [(x0-0.4, -w-0.4, zr1), (x1+0.4, -w-0.4, zr0), (x1+0.4, w+0.4, zr0), (x0-0.4, w+0.4, zr1)]
            V2 = V + [(p[0], p[1], p[2]-0.1) for p in V]
            g.add("篷席", (V2, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]))
            for k in range(12):
                yy = -w-0.4 + (2*w+0.8)*k/11
                g.add("竹", bar((x0-0.4, yy, zr1+0.03), (x1+0.4, yy, zr0+0.03), 0.04, 0.03))
            top_z = zr1
    P["庐_飞庐_爵室"] = g
    g = G()
    banner(g, -2.2, 0, top_z - 0.1, h=8.5, w=2.2, l=3.4)                         # 帅旗（牙旗）
    for (x, y) in ((7.6, 1.8), (7.6, -1.8), (-8.2, 1.8), (-8.2, -1.8)):
        banner(g, x, y, H.zd(0)+2.5+0.12, h=4.5, w=0.8, l=2.0, tail=False)
    drum(g, 3.6, 0, H.zd(0)+2.5+0.12+2.3+0.12)
    xb = H.L/2 - 1.2                                                            # 船头碇与系缆柱
    for sg in (1, -1):
        g.add("船板深", cylz((xb-0.6, sg*0.7, H.zd(xb-0.6)), 0.14, 0.7, 10, 0.12))
    for k, R in enumerate((0.45, 0.4, 0.35)):
        g.add("绳", torus((xb-2.0, -1.0, H.zd(xb-2)+0.04+0.06*k), R, 0.04, 18, 6))
    x = H.L/2 - 2.4; y = H.hw(x) + 0.16
    g.add("船板深", tube((x, y, H.zs(x)+0.3), (x+0.05, y, 0.1), 0.07, 8))
    g.add("石", box((x+0.04, y, 0.3), (0.5, 0.34, 0.3)))
    P["牙旗金鼓_碇缆"] = g
    return P, H


# ================================================================== Blender 部分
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
        m = bpy.data.materials.new("孙权段_" + k); m.diffuse_color = (*rgb, 1)
        try:
            m.use_nodes = True
            b = m.node_tree.nodes.get("Principled BSDF")
            b.inputs["Base Color"].default_value = (*rgb, 1)
            b.inputs["Roughness"].default_value = 0.35 if k in ("黑漆", "朱漆", "朱柱", "屏面") else 0.85
            if k in ("铁", "铜"):
                b.inputs["Metallic"].default_value = 0.8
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
        return ob, len(me.polygons)

    def cam(scene, nm, loc, tgt, lens=35, ortho=None):
        cd = bpy.data.cameras.new("CAM_" + nm); cd.lens = lens; cd.clip_start = 0.05; cd.clip_end = 5000
        if ortho:
            cd.type = "ORTHO"; cd.ortho_scale = ortho
        co = bpy.data.objects.new("CAM_" + nm, cd); co.name = "CAM_" + nm
        scene.collection.objects.link(co); co.location = loc
        co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        return co

    def setup(s, world_rgb=(0.70, 0.76, 0.82), water=True):
        s.render.engine = "BLENDER_WORKBENCH"
        sh = s.display.shading
        sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_cavity = True; sh.cavity_type = "BOTH"
        sh.show_object_outline = True; sh.show_shadows = True; sh.background_type = "WORLD"
        s.display.shadow_focus = 0.1; s.display.light_direction = (0.35, 0.45, 0.82); s.display.render_aa = "16"
        s.render.resolution_x, s.render.resolution_y = 1600, 900
        w = bpy.data.worlds.new(s.name + "_天空"); w.color = world_rgb; s.world = w
        if water:
            wm = bpy.data.meshes.new(s.name + "_水面")
            wm.from_pydata([(-300, -300, -0.02), (300, -300, -0.02), (300, 300, -0.02), (-300, 300, -0.02)], [], [(0, 1, 2, 3)])
            wmat = bpy.data.materials.get("孙权段_水面") or bpy.data.materials.new("孙权段_水面"); wmat.diffuse_color = (0.30, 0.45, 0.52, 1)
            wm.materials.append(wmat); s.collection.objects.link(bpy.data.objects.new(s.name + "_水面(仅预览)", wm))

    jobs = []

    def asset(aid, name, folder, parts, views, water=True, extra=None):
        out = BASE + folder + "/"
        os.makedirs(out + "renders/", exist_ok=True)
        for f in os.listdir(out + "renders/"):
            if f.endswith(".png") or f.endswith(".txt"):
                os.remove(out + "renders/" + f)
        col = bpy.data.collections.new(aid + "_" + name)
        nf = 0; obs = []
        for pn, g in parts.items():
            ob, n = mk(aid + "_" + pn, g, col); nf += n; obs.append(ob)
        if extra:
            ecol = bpy.data.collections.new(aid + "_" + extra[0])
            ob, n = mk(aid + "_" + extra[0], extra[1], ecol); obs.append(ob)
            ob.location = extra[2]
            col.children.link(ecol)
        s = bpy.data.scenes.new(name + "_单体")
        s.collection.children.link(col)
        setup(s, water=water)
        for v in views:
            cam(s, name + "_" + v[0], *v[1:])
        s.camera = [o for o in s.objects if o.type == "CAMERA"][0]
        win.scene = s
        try:
            with bpy.context.temp_override(window=win, scene=s, selected_objects=obs, active_object=obs[0]):
                bpy.ops.export_scene.fbx(filepath=out + aid + "_" + name + ".fbx", use_selection=True, object_types={"MESH"},
                                         apply_unit_scale=True, axis_forward="-Z", axis_up="Y", mesh_smooth_type="FACE")
        except Exception as e:
            LOG("FBX 失败 %s %r" % (aid, e))
        bpy.data.libraries.write(out + name + ".blend", {s}, fake_user=False, compress=True)
        jobs.append((out + name + ".blend", out + "renders"))
        LOG("%s %s：%d 面，已写出 blend + FBX" % (aid, name, nf))
        return col

    # ---- 1 议事堂
    hall = asset("CH01-ARC-01", "柴桑幕府议事堂", "09_柴桑幕府议事堂", build_hall(), [
        ("01_正面四分之三", (16, -26, 11), (0, 0, 3.2), 32, None),
        ("02_侧后", (-22, 18, 12), (0, 0, 3.0), 32, None),
        ("03_正立面", (0, -60, 4.5), (0, 0, 4.5), 50, 24.0),
        ("04_堂内_群臣视角", (-5.0, -3.6, 2.6), (0.0, 3.2, 1.2), 22, None),
        ("05_堂内_主座视角", (0.0, 3.3, 2.15), (0.0, -6.0, 1.4), 22, None),
        ("06_斫案与帛图", (1.5, 0.0, 2.3), (0.0, 2.2, 1.3), 30, None),
        ("07_俯视", (0, 0, 60), (0, 0, 0), 50, 24.0)], water=False)
    # ---- 2 斗舰
    P, H = build_douqian()
    dq = asset("CH01-SHP-02", "斗舰", "10_斗舰", P, [
        ("01_船头四分之三", (22, 16, 9), (0, 0, 2.0), 35, None),
        ("02_船尾四分之三", (-20, -15, 8), (-2, 0, 2.0), 35, None),
        ("03_左舷侧视", (0, 50, 3.5), (0, 0, 3.5), 50, 26.0),
        ("04_俯视", (0, 0, 50), (0, 0, 0), 50, 26.0),
        ("05_棚上女墙与金鼓", (-4.5, -0.6, 3.6), (5.5, 0.3, 2.6), 24, None)])
    # ---- 3 曹军船阵
    P, single = build_caofleet()
    cf = asset("CH01-SHP-08", "曹军连船船阵", "11_曹军连船船阵", P, [
        ("01_远景_江面", (60, -55, 14), (0, 0, 2), 35, None),
        ("02_近看_首尾相接", (14, -16, 6), (7.6, -5.5, 1.5), 30, None),
        ("03_俯视", (0, 0, 90), (0, 0, 0), 50, 70.0)], extra=("单船", single, (0, 40, 0)))
    # ---- 4 楼船
    P, H4 = build_louchuan()
    lc = asset("CH01-SHP-01", "孙权座舰_楼船", "12_孙权座舰_楼船", P, [
        ("01_船头四分之三", (28, 20, 12), (0, 0, 4.0), 35, None),
        ("02_船尾四分之三", (-26, -20, 10), (-2, 0, 3.5), 35, None),
        ("03_左舷侧视", (0, 60, 5.5), (0, 0, 5.5), 50, 32.0),
        ("04_俯视", (0, 0, 60), (0, 0, 0), 50, 32.0),
        ("05_飞庐顶女墙与爵室", (5.0, -1.6, 7.4), (-3.0, 0.4, 6.4), 24, None)])

    # ---- 上半资产总览（江面）
    sc = bpy.data.scenes.new("楼溯_第1章_上半_孙权段_资产总览")
    setup(sc)
    oc = bpy.data.collections.new("上半_孙权段_资产"); sc.collection.children.link(oc)
    def inst(nm, col, loc, rz):
        e = bpy.data.objects.new(nm, None); e.instance_type = "COLLECTION"; e.instance_collection = col
        e.location = loc; e.rotation_euler = (0, 0, math.radians(rz)); oc.objects.link(e)
    land = bpy.data.meshes.new("岸")
    land.from_pydata([(-60, 30, 0.0), (60, 30, 0.0), (60, 90, 0.0), (-60, 90, 0.0)], [], [(0, 1, 2, 3)])
    lm = bpy.data.materials.new("孙权段_岸"); lm.diffuse_color = (0.40, 0.45, 0.30, 1); land.materials.append(lm)
    oc.objects.link(bpy.data.objects.new("岸(仅预览)", land))
    inst("柴桑幕府议事堂", hall, (0, 55, 0), 0)
    inst("孙权座舰_楼船", lc, (0, 15, 0), 0)
    for i, (x, y, rz) in enumerate(((-30, 5, 10), (-34, -8, 5), (-26, -20, 0))):
        inst("斗舰_%d" % (i+1), dq, (x, y, 0), rz)
    inst("曹军连船船阵", cf, (60, -70, 0), 180)
    # 蒙冲火船版（若存在则从其单体文件追加）
    ls = BASE + "07_鲁肃座船/鲁肃座船.blend"
    if os.path.isfile(ls):
        with bpy.data.libraries.load(ls) as (src, dst):
            dst.collections = [c for c in src.collections if c.startswith("CH01-SHP-05")]
        for c in dst.collections:
            if c:
                inst("鲁肃座船(上下共用)", c, (18, 22, 0), 180)
    mc = BASE + "08_蒙冲_火船版/蒙冲_火船版.blend"
    if os.path.isfile(mc):
        with bpy.data.libraries.load(mc) as (src, dst):
            dst.collections = [c for c in src.collections if c.startswith("CH01-SHP-07")]
        for c in dst.collections:
            if c and c.name.endswith("火船版"):
                inst("蒙冲_火船版", c, (25, -45, 0), -30)
            elif c and c.name.endswith("火焰与烟"):
                inst("蒙冲_火焰与烟(可关)", c, (25, -45, 0), -30)
    for v in (("01_总览", (-120, -150, 80), (15, -25, 0), 35, None), ("02_俯视", (0, -10, 200), (0, -10, 0), 50, 190.0)):
        cam(sc, *v)
    sc.camera = [o for o in sc.objects if o.type == "CAMERA"][0]
    win.scene = sc
    for s in [s for s in bpy.data.scenes if s.name not in (sc.name,)]:
        if s.name.endswith("_单体") or s.name == "Scene":
            bpy.data.scenes.remove(s)
    for o in [o for o in bpy.data.objects if o.type == "CAMERA" and not o.users_scene]:
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.wm.save_as_mainfile(filepath=OVERVIEW, compress=True)
    jobs.append((OVERVIEW, REPO + "01_总场景/renders_上半"))
    LOG("上半资产总览已保存")

    if RENDER:
        rv = REPO + "01_总场景/render_views.py"
        for f, o in jobs:
            r = subprocess.run([bpy.app.binary_path, "-b", f, "--python", rv, "--", o, "ALL"], capture_output=True, text=True, encoding="utf-8", errors="replace")
            line = [l for l in r.stdout.splitlines() if l.startswith("RENDERED")]
            LOG("渲染 %s → %s" % (os.path.basename(f), line[0][:80] if line else ("失败 " + r.stderr[-300:])))
    with open(REPO + "01_总场景/上半_孙权段_构建日志.txt", "w", encoding="utf-8") as fh:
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
            with open(REPO + "01_总场景/上半_孙权段_构建日志.txt", "w", encoding="utf-8") as fh:
                fh.write("FAILED\n" + tb)
            raise
    else:
        tot = 0
        for nm, P in (("hall", build_hall()), ("dq", build_douqian()[0]), ("cf", build_caofleet()[0]), ("lc", build_louchuan()[0])):
            n = sum(g.nf() for g in P.values()); tot += n; print(nm, n, {k: g.nf() for k, g in P.items()})
        print("total", tot)
