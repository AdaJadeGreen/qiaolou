# -*- coding: utf-8 -*-
"""
《楼·溯》第1章 上半 · 第一幕「孙权案前」可交互道具（与 CH01-ARC-08 书斋同一坐标系）

每件道具单独成物体，原点在道具自身底部中心，位置与朝向已经摆在书斋大案上；
与 14_柴桑军府 的 FBX 一起导入 Unity（同一原点），即可原位对齐。

  Q1_帛图_半卷 / Q1_帛图_展开（展开态默认隐藏，由游戏切换）
  Q1_军报_01_江夏捷报（系红绳）… Q1_军报_07_许都（各带木封检与封泥）；
  Q1_军报_08_襄阳急报（黑绳，默认隐藏：摆完木签后由军吏送到案前）
  Q1_签筒；Q1_木签_曹 / 刘表 / 刘琦 / 刘备 / 孙（签首按势力配色，签面平面 UV 供写字）
  Q1_文具（砚与研石、笔、书刀）
  Q1_书笥；Q1_典籍_孙子 / 国语 / 太史公书 / 六韬 / 左传（卷起，带书衣与题签）；Q1_典籍_展开（通用展开态，默认隐藏）
"""
import math, os, time, random

REPO = "C:/Users/pjwly/3D Objects/qiaolou_本地克隆/楼溯_第1章_巴丘瞭望/"
BASE = REPO + "02_Blender直接搭建/"
OUT = BASE + "21_第一幕_孙权案前/"
BLD = BASE + "build_ch1_buildings.py"
ARC08 = BASE + "14_柴桑军府/CH01-ARC-08_柴桑军府.blend"
RENDER = True

_here = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else ""
_ns = {"__name__": "lib"}
_p = BLD if os.path.isfile(BLD) else os.path.join(_here, "build_ch1_buildings.py")
exec(compile(open(_p, encoding="utf-8").read(), "lib", "exec"), _ns)
G, box, bar, tube, cylz, obox, xf = (_ns[k] for k in ("G", "box", "bar", "tube", "cylz", "obox", "xf"))
_pp = _ns["_pp"]
COLORS = dict(_ns["COLORS"])
COLORS.update({
    "签_曹": (0.08, 0.08, 0.09), "签_孙": (0.55, 0.20, 0.12), "签_刘表": (0.70, 0.55, 0.25), "签_刘备": (0.25, 0.50, 0.42), "签_刘琦": (0.86, 0.76, 0.50), "黑绳": (0.06, 0.06, 0.06),
    "泥封": (0.46, 0.22, 0.13), "帙": (0.58, 0.48, 0.32), "书衣青": (0.30, 0.38, 0.36),
})
UVMAT = set(_ns["UVMAT"]) | {"简面", "帛"}

SX, SY, SR = 17.0, 6.0, -90.0          # 书斋在柴桑军府里的位置与朝向（与 build_ch1_buildings.arc08 一致）
ZF = 0.84                               # 书斋地面
TOP = ZF + 0.305                        # 大案面


def W(x, y, z, rz=0.0):
    """书斋局部 → 军府世界坐标；返回 (位置, 朝向角)。"""
    c, s = math.cos(math.radians(SR)), math.sin(math.radians(SR))
    return (SX + x*c - y*s, SY + x*s + y*c, z), SR + rz


def PR(fn, key=None):
    d = _pp[fn]()
    return d if key is None else d[key]


# ================================================================== 道具
def roll(n=22, L=0.23, r=0.035, cord="绳", slip="竹"):
    """卷起的简册，轴沿 X，原点在底部中心。"""
    g = G()
    for i in range(n):
        a = 2*math.pi*i/n
        rr = r*(0.6 + 0.4*(i % 3)/2)
        g.add(slip, box((0, rr*math.cos(a), r + rr*math.sin(a)), (L, 0.011, 0.011)))
    for x in (-L*0.3, L*0.3):
        g.add(cord, tube((x, 0, r), (x+0.012, 0, r), r+0.012, 12))
    return g, r


def dispatch(red=False, cord=None):
    g, r = roll(cord=cord or ("红绳" if red else "绳"))
    g.add("木", box((0, 0, 2*r+0.012), (0.06, 0.035, 0.02)))                     # 封检
    for x in (-0.018, 0.0, 0.018):
        g.add("绳", box((x, 0, 2*r+0.023), (0.004, 0.037, 0.004)))
    g.add("泥封", box((0, 0, 2*r+0.026), (0.022, 0.022, 0.008)))                 # 封泥
    if red:
        g.add("红绳", tube((0.07, 0, 2*r+0.01), (0.12, 0.04, 0.004), 0.004, 4))
    return g


def token(mat):
    """木签：签身 0.2 高，签首三角，签首 0.04 着势力色，底座可立在帛图上；签面平面 UV。"""
    g = G()
    g.add("木深", box((0, 0, 0.004), (0.04, 0.03, 0.008)))
    g.add("木", box((0, 0, 0.105), (0.028, 0.006, 0.19)))
    g.add(mat, box((0, 0, 0.18), (0.029, 0.007, 0.04)))
    g.add(mat, ([(-0.0145, -0.0035, 0.2), (0.0145, -0.0035, 0.2), (0, -0.0035, 0.218), (-0.0145, 0.0035, 0.2), (0.0145, 0.0035, 0.2), (0, 0.0035, 0.218)],
                [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]))
    g.add("简面", box((0, -0.0036, 0.1), (0.022, 0.001, 0.12)))
    return g


def classic(cover):
    """典籍：较长的简册卷（一尺余），外裹书衣，挂题签。"""
    g, r = roll(n=30, L=0.25, r=0.042)
    g.add(cover, tube((-0.1, 0, r), (0.1, 0, r), r+0.006, 14))                    # 书衣（中段）
    g.add("绳", tube((0.13, 0, 2*r), (0.16, -0.03, r), 0.003, 4))
    g.add("木", box((0.165, -0.035, r-0.03), (0.022, 0.006, 0.06)))               # 题签
    g.add("简面", box((0.165, -0.0385, r-0.03), (0.016, 0.001, 0.05)))
    return g


def classic_open(n=10):
    g = G()
    _pp["slips_open"](g, n=n, L=0.25)
    return g


def shusi():
    """书笥：竹编书箱，盖子斜靠在一侧。"""
    g = G(); L, D, H = 0.62, 0.38, 0.28
    g.add("竹", box((0, 0, 0.01), (L, D, 0.02)))
    for (c, s) in (((0, -D/2, H/2), (L, 0.015, H)), ((0, D/2, H/2), (L, 0.015, H)), ((-L/2, 0, H/2), (0.015, D, H)), ((L/2, 0, H/2), (0.015, D, H))):
        g.add("竹", box(c, s))
    for k in range(1, 7):                                                         # 编纹
        z = k*H/7
        for y in (-D/2-0.009, D/2+0.009):
            g.add("竹青", box((0, y, z), (L, 0.003, 0.012)))
    for x in (-L/2+0.04, L/2-0.04):
        g.add("木深", box((x, 0, H+0.005), (0.03, D+0.02, 0.012)))
    ang = math.radians(72)                                                        # 盖子：斜靠在后侧
    lid = (0, D/2 + 0.05 + 0.14*math.cos(ang), 0.14*math.sin(ang))
    g.add("竹", obox(lid, (1, 0, 0), (0, math.cos(ang), math.sin(ang)), (0, -math.sin(ang), math.cos(ang)), L/2+0.01, 0.15, 0.008))
    return g


# 书斋局部坐标（单位米）。大案在 (3.0, 0.4)，长边沿局部 Y；案面高 TOP。
ITEMS = []      # (名字, G, 局部 x, y, z, rz, 默认隐藏)
def build_items():
    ITEMS.clear()
    ITEMS.append(("Q1_帛图_半卷", PR("prp10", "帛图_半卷"), 3.0, 0.4, TOP, 90, False))
    ITEMS.append(("Q1_帛图_展开", PR("prp10", "帛图_展开"), 3.0, 0.4, TOP, 90, True))
    stack = [(3.27, 1.12, 0.0), (3.39, 1.12, 0.0), (3.51, 1.12, 0.0), (3.33, 1.12, 0.072), (3.45, 1.12, 0.072), (3.39, 1.12, 0.144)]
    names = ["Q1_军报_06_丹阳", "Q1_军报_05_荆州", "Q1_军报_04_邺城", "Q1_军报_03_北方", "Q1_军报_02_刘琦守江夏", "Q1_军报_01_江夏捷报"]
    for nm, (x, y, dz) in zip(names, stack):
        ITEMS.append((nm, dispatch(red=nm.endswith("江夏捷报")), x, y, TOP + dz, 90, False))
    ITEMS.append(("Q1_军报_07_许都", dispatch(), 3.63, 1.12, TOP, 90, False))                  # 堆旁第四卷
    ITEMS.append(("Q1_军报_08_襄阳急报", dispatch(cord="黑绳"), 2.45, 0.95, TOP, 75, True))   # 急报：后到，默认隐藏
    ITEMS.append(("Q1_签筒", PR("prp11", "签筒"), 3.5, -0.3, TOP, 0, False))
    for i, (nm, mat) in enumerate((("曹", "签_曹"), ("刘表", "签_刘表"), ("刘琦", "签_刘琦"), ("刘备", "签_刘备"), ("孙", "签_孙"))):
        a = 2*math.pi/5*i + 0.4
        ITEMS.append(("Q1_木签_" + nm, token(mat), 3.5 + 0.022*math.cos(a), -0.3 + 0.022*math.sin(a), TOP + 0.02, 15*i, False))
    w = G(); w7 = PR("int07")
    xf(w, w7["砚与研石"], -0.45, 1.05 - 0.4, 0, 90); xf(w, w7["笔"], -0.4, -0.48 - 0.4 + 0.0, 0.005, 5); xf(w, w7["书刀"], 0.05, -0.5 - 0.4, 0.005, 0)
    ITEMS.append(("Q1_文具", w, 3.0, 0.4, TOP, 0, False))
    ITEMS.append(("Q1_书笥", shusi(), 1.75, -1.15, ZF, 90, False))
    covers = (("孙子", "帙"), ("国语", "书衣青"), ("太史公书", "帙"), ("六韬", "书衣青"), ("左传", "帙"))
    for i, (nm, cv) in enumerate(covers):                                         # 书笥里两层：下层 3 卷、上层 2 卷，卷轴横放
        x = (1.64 + 0.11*i) if i < 3 else (1.695 + 0.11*(i-3))
        ITEMS.append(("Q1_典籍_" + nm, classic(cv), x, -1.15, ZF + 0.02 + (0.08 if i >= 3 else 0.0), 90, False))
    ITEMS.append(("Q1_典籍_展开", classic_open(), 2.95, -0.05, TOP + 0.002, 90, True))
    return ITEMS


# ================================================================== Blender
def run():
    import bpy, bmesh, subprocess
    from mathutils import Vector
    T0 = time.time(); logl = []

    def LOG(s):
        logl.append("[%5.1fs] %s" % (time.time()-T0, s)); print(logl[-1])

    bpy.ops.wm.read_homefile(use_empty=True)
    win = bpy.context.window_manager.windows[0]
    sc = bpy.context.scene; sc.name = "第1章_第一幕_孙权案前"
    mats = {}
    for k, rgb in COLORS.items():
        m = bpy.data.materials.new("CH01_" + k); m.diffuse_color = (*rgb, 1); mats[k] = m

    def mk(name, g, col, loc, rz, hidden):
        me = bpy.data.meshes.new(name); V, F, idx, planar = [], [], [], []
        for mi, (mat, (gv, gf)) in enumerate(g.g.items()):
            o = len(V); V += gv; F += [tuple(i+o for i in f) for f in gf]; idx += [mi]*len(gf)
            me.materials.append(mats[mat]); planar.append(mat in UVMAT)
        me.from_pydata(V, [], F); me.validate()
        for p, mi in zip(me.polygons, idx):
            p.material_index = mi
        bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        uv = bm.loops.layers.uv.new("UVMap")
        pv = [v.co for f in bm.faces if planar[f.material_index] for l in f.loops for v in [l.vert]]
        if pv:
            x0, x1 = min(c.x for c in pv), max(c.x for c in pv); y0, y1 = min(c.y for c in pv), max(c.y for c in pv)
            z0, z1 = min(c.z for c in pv), max(c.z for c in pv)
        for f in bm.faces:
            n = f.normal; ax = max(range(3), key=lambda i: abs(n[i]))
            for l in f.loops:
                c = l.vert.co
                if planar[f.material_index]:
                    if ax == 2:
                        l[uv].uv = ((c.x-x0)/max(x1-x0, 1e-6), (c.y-y0)/max(y1-y0, 1e-6))
                    elif ax == 1:
                        l[uv].uv = ((c.x-x0)/max(x1-x0, 1e-6), (c.z-z0)/max(z1-z0, 1e-6))
                    else:
                        l[uv].uv = ((c.y-y0)/max(y1-y0, 1e-6), (c.z-z0)/max(z1-z0, 1e-6))
                else:
                    l[uv].uv = (c.y*4, c.z*4) if ax == 0 else ((c.x*4, c.z*4) if ax == 1 else (c.x*4, c.y*4))
        bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new(name, me); col.objects.link(ob)
        ob.location = loc; ob.rotation_euler = (0, 0, math.radians(rz))
        if hidden:
            ob.hide_render = True
        return ob, len(me.polygons)

    os.makedirs(OUT + "fbx/", exist_ok=True); os.makedirs(OUT + "renders/", exist_ok=True)
    col = bpy.data.collections.new("CH01-Q1_孙权案前_可交互"); sc.collection.children.link(col)
    obs = []; nf = 0
    for (nm, g, x, y, z, rz, hidden) in build_items():
        loc, r = W(x, y, z, rz)
        ob, n = mk(nm, g, col, loc, r, hidden); obs.append(ob); nf += n
    LOG("可交互道具 %d 件，%d 面" % (len(obs), nf))
    with bpy.context.temp_override(window=win, scene=sc, view_layer=sc.view_layers[0], selected_objects=obs, active_object=obs[0]):
        bpy.ops.export_scene.fbx(filepath=OUT + "fbx/CH01-Q1_孙权案前_可交互.fbx", use_selection=True, object_types={"MESH"},
                                 apply_unit_scale=True, axis_forward="-Z", axis_up="Y", mesh_smooth_type="FACE", bake_space_transform=False)
    # 预览：追加书斋（只读，不导出）
    if os.path.isfile(ARC08):
        with bpy.data.libraries.load(ARC08, link=False) as (df, dt):
            dt.objects = [n for n in df.objects if n.startswith("CH01-ARC-08_书斋_")]
        pc = bpy.data.collections.new("预览_书斋(不导出)"); sc.collection.children.link(pc)
        for o in dt.objects:
            if o is not None:
                pc.objects.link(o)
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading
    sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_cavity = True; sh.cavity_type = "BOTH"
    sh.show_object_outline = True; sh.show_shadows = True; sh.background_type = "WORLD"
    sc.display.shadow_focus = 0.1; sc.display.light_direction = (0.35, 0.45, 0.82); sc.display.render_aa = "16"
    sc.render.resolution_x, sc.render.resolution_y = 1600, 900
    wd = bpy.data.worlds.new("案前_晨"); wd.color = (0.72, 0.76, 0.80); sc.world = wd

    def cam(nm, lx, ly, lz, tx, ty, tz, lens):
        p, _ = W(lx, ly, lz); t, _ = W(tx, ty, tz)
        cd = bpy.data.cameras.new("CAM_" + nm); cd.lens = lens; cd.clip_start = 0.02
        co = bpy.data.objects.new("CAM_" + nm, cd); sc.collection.objects.link(co); co.location = p
        co.rotation_euler = (Vector(t) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
    cam("案前01_坐席视角", 2.05, 0.4, ZF+1.05, 3.2, 0.4, TOP, 26)
    cam("案前02_案面俯视", 3.0, 0.4, TOP+1.6, 3.0, 0.42, TOP, 30)
    cam("案前03_军报与签筒", 2.6, 0.2, TOP+0.45, 3.45, 0.5, TOP+0.05, 30)
    cam("案前04_书笥与典籍", 1.75, -0.35, ZF+0.9, 1.75, -1.15, ZF+0.15, 30)
    path = OUT + "第1章_第一幕_孙权案前.blend"
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
    if RENDER:
        r = subprocess.run([bpy.app.binary_path, "-b", path, "--python", REPO + "01_总场景/render_views.py", "--", OUT + "renders", "ALL"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        line = [l for l in r.stdout.splitlines() if l.startswith("RENDERED")]
        LOG("渲染 → %s" % (line[0][:60] if line else ("失败 " + r.stderr[-300:])))
    with open(OUT + "构建日志.txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(logl) + "\nOK\n")


if __name__ == "__main__":
    run()
