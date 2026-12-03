# -*- coding: utf-8 -*-
"""《楼·溯》G01 船只 —— Tripo 船模修复（Blender 5.x）
B0 traditional_junk_boat : 删除错误的帆/索具/桅/锚钩，按中式硬帆（竹篾撑条帆）逻辑重建双桅帆装
B1 wooden_boat (1)       : 删除船体两侧外表面多余的线条（缠绕绳/藤条）
B2 wooden_boat           : 清空船舱内杂物（含与船体粘连的），重建舱底板、坐板、桅杆索具、盘绳、双桨
B3 chinese_houseboat     : 圆窗镂空（两侧）
输出：修复/<名称>_修复.blend / .fbx + renders/（含“红色=删除”预览）
"""
import bpy, bmesh, os, math, json
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

D = "C:/Users/pjwly/3D Objects/qiaolou_本地克隆/楼溯_第1章_巴丘瞭望/03_Tripo生成/模型/G01_船只/"
SRC = D + "原始FBX/"
OUT = D + "修复/"
RD = OUT + "renders/"
os.makedirs(RD, exist_ok=True)
LOG = []
ONLY = globals().get("ONLY")


def L(s):
    LOG.append(str(s)); print(s)


COL = {"删除预览": (0.95, 0.08, 0.06), "帆布": (0.66, 0.50, 0.30), "撑条": (0.22, 0.15, 0.09), "桅杆": (0.33, 0.22, 0.13),
       "缆绳": (0.55, 0.47, 0.34), "旗": (0.62, 0.10, 0.07), "舱板": (0.45, 0.32, 0.19), "坐板": (0.38, 0.26, 0.15),
       "桨": (0.50, 0.37, 0.22), "原模": (0.72, 0.70, 0.66)}


def mats():
    out = {}
    for k, c in COL.items():
        m = bpy.data.materials.get("船修_" + k) or bpy.data.materials.new("船修_" + k)
        m.diffuse_color = (*c, 1)
        try:
            m.use_nodes = True
            b = m.node_tree.nodes.get("Principled BSDF"); b.inputs["Base Color"].default_value = (*c, 1)
            b.inputs["Roughness"].default_value = 0.85
        except Exception:
            pass
        out[k] = m
    return out


# ---------------------------------------------------------------- 几何工具
class G:
    """按材质分组累积几何"""
    def __init__(self):
        self.g = {}

    def add(self, mat, V, F):
        gv, gf = self.g.setdefault(mat, ([], []))
        o = len(gv); gv.extend(V); gf.extend([tuple(i + o for i in f) for f in F])


def tube(p0, p1, r, seg=8, r1=None):
    p0, p1 = Vector(p0), Vector(p1)
    r1 = r if r1 is None else r1
    d = p1 - p0; L_ = d.length
    if L_ < 1e-6:
        return [], []
    q = d.normalized().to_track_quat("Z", "Y")
    V = []
    for k, (pp, rr) in enumerate(((p0, r), (p1, r1))):
        for i in range(seg):
            a = 2*math.pi*i/seg
            V.append(pp + q @ Vector((rr*math.cos(a), rr*math.sin(a), 0)))
    F = [(i, (i+1) % seg, seg + (i+1) % seg, seg + i) for i in range(seg)]
    F += [tuple(range(seg))[::-1], tuple(range(seg, 2*seg))]
    return V, F


def polyline_tube(pts, r, seg=6):
    """沿折线的连续管"""
    pts = [Vector(p) for p in pts]
    V, F = [], []
    n = len(pts)
    for k, p in enumerate(pts):
        t = (pts[min(k+1, n-1)] - pts[max(k-1, 0)]).normalized()
        q = t.to_track_quat("Z", "Y")
        for i in range(seg):
            a = 2*math.pi*i/seg
            V.append(p + q @ Vector((r*math.cos(a), r*math.sin(a), 0)))
    for k in range(n-1):
        a, b = k*seg, (k+1)*seg
        F += [(a+i, a+(i+1) % seg, b+(i+1) % seg, b+i) for i in range(seg)]
    F += [tuple(range(seg))[::-1], tuple(range((n-1)*seg, n*seg))]
    return V, F


def box(c, s, rot=None):
    cx, cy, cz = c; sx, sy, sz = s[0]/2, s[1]/2, s[2]/2
    V = [Vector((a*sx, b*sy, d*sz)) for d in (-1, 1) for b in (-1, 1) for a in (-1, 1)]
    if rot is not None:
        V = [rot @ v for v in V]
    V = [v + Vector(c) for v in V]
    F = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    return V, F


def grid_surface(rows, thick=0.0):
    """rows: 列表的列表（每行同样点数）→ 网格面；thick>0 时做双面实体"""
    R, C = len(rows), len(rows[0])
    V = [Vector(p) for row in rows for p in row]
    F = [(r*C + c, r*C + c + 1, (r+1)*C + c + 1, (r+1)*C + c) for r in range(R-1) for c in range(C-1)]
    if thick > 0:
        n = len(V)
        nrm = Vector((0, 1, 0))
        V2 = [v + nrm*thick for v in V]
        V += V2
        F += [tuple(i + n for i in f[::-1]) for f in F]
        # 封边
        ring = [r*C for r in range(R)] + [(R-1)*C + c for c in range(1, C)] + [r*C + C-1 for r in range(R-2, -1, -1)] + [c for c in range(C-2, 0, -1)]
        for k in range(len(ring)):
            a, b = ring[k], ring[(k+1) % len(ring)]
            F.append((a, b, b+n, a+n))
    return V, F


def add_obj(name, g, M, col):
    me = bpy.data.meshes.new(name); V, F, idx = [], [], []
    keys = list(g.g.keys())
    for mi, k in enumerate(keys):
        gv, gf = g.g[k]; o = len(V)
        V += [tuple(v) for v in gv]; F += [tuple(i + o for i in f) for f in gf]; idx += [mi]*len(gf)
        me.materials.append(M[k])
    me.from_pydata(V, [], F); me.validate()
    for p, mi in zip(me.polygons, idx):
        p.material_index = mi
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); col.objects.link(ob)
    return ob


# ---------------------------------------------------------------- 导入与部件
def import_boat(fname, col):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=SRC + fname)
    new = [o for o in bpy.data.objects if o not in before]
    ob = [o for o in new if o.type == "MESH"][0]
    for o in new:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        if o.type == "MESH":
            col.objects.link(o)
        else:
            bpy.data.objects.remove(o)
    ob.data.transform(ob.matrix_world); ob.matrix_world = Matrix.Identity(4)
    return ob


def components(bm):
    bm.verts.ensure_lookup_table()
    comp = [-1]*len(bm.verts); n = 0
    for v in bm.verts:
        if comp[v.index] >= 0:
            continue
        st = [v]; comp[v.index] = n
        while st:
            x = st.pop()
            for e in x.link_edges:
                y = e.other_vert(x)
                if comp[y.index] < 0:
                    comp[y.index] = n; st.append(y)
        n += 1
    info = []
    for ci in range(n):
        info.append({"lo": Vector((1e9,)*3), "hi": Vector((-1e9,)*3), "nv": 0, "verts": []})
    for v in bm.verts:
        I = info[comp[v.index]]; I["nv"] += 1; I["verts"].append(v)
        I["lo"] = Vector(map(min, I["lo"], v.co)); I["hi"] = Vector(map(max, I["hi"], v.co))
    return comp, info


def bvh_of_faces(faces):
    vs, fs, m = [], [], {}
    for f in faces:
        idx = []
        for v in f.verts:
            if v.index not in m:
                m[v.index] = len(vs); vs.append(v.co.copy())
            idx.append(m[v.index])
        fs.append(idx)
    return BVHTree.FromPolygons(vs, fs)


def ray_hits(bvh, o, d, maxd=10.0):
    """沿射线返回所有命中 (dist, normal)"""
    out = []; o = Vector(o); d = Vector(d).normalized(); t = 0.0
    for _ in range(12):
        loc, nrm, idx, dist = bvh.ray_cast(o + d*(t + 1e-4), d, maxd - t)
        if loc is None:
            break
        t = t + 1e-4 + dist
        out.append((t, nrm))
    return out


# ---------------------------------------------------------------- 预览渲染
def setup_render(sc):
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading
    sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_cavity = True; sh.cavity_type = "BOTH"
    sh.show_object_outline = True
    sc.render.film_transparent = True
    sc.render.resolution_x, sc.render.resolution_y = 1400, 950
    cam = bpy.data.objects.get("CAM") or bpy.data.objects.new("CAM", bpy.data.cameras.new("CAM"))
    if cam.name not in sc.collection.objects:
        sc.collection.objects.link(cam)
    sc.camera = cam; cam.data.lens = 50
    return cam


def shoot(sc, cam, col, tag, views):
    vl = sc.view_layers[0]
    for c in sc.collection.children:
        vl.layer_collection.children[c.name].exclude = (c is not col)
    lo = Vector((1e9,)*3); hi = -lo
    for o in col.objects:
        if o.type != "MESH":
            continue
        for v in o.bound_box:
            w = o.matrix_world @ Vector(v); lo = Vector(map(min, lo, w)); hi = Vector(map(max, hi, w))
    c = (lo + hi)/2; R = (hi - lo).length/2
    for vn, dv, k in views:
        dvv = Vector(dv).normalized()
        cam.location = c + dvv*R*k
        cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = RD + "%s_%s.png" % (tag, vn)
        bpy.ops.render.render(write_still=True)
    for cc in sc.collection.children:
        vl.layer_collection.children[cc.name].exclude = False


def mark_and_delete(ob, del_faces, M, sc, cam, col, tag, views):
    """先把要删的面标红渲染预览，再真正删除"""
    me = ob.data
    if "船修_删除预览" not in [m.name for m in me.materials if m]:
        me.materials.append(M["删除预览"])
    red = [m.name for m in me.materials].index("船修_删除预览")
    keep_idx = {p.index: p.material_index for p in me.polygons}
    for p in me.polygons:
        if p.index in del_faces:
            p.material_index = red
    shoot(sc, cam, col, tag + "_0删除预览", views)
    for p in me.polygons:
        p.material_index = keep_idx[p.index]
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.faces[i] for i in del_faces], context="FACES")
    loose = [v for v in bm.verts if not v.link_faces]
    bmesh.ops.delete(bm, geom=loose, context="VERTS")
    bm.to_mesh(me); bm.free()
    me.materials.pop(index=red)


def orphan_faces(bm, dels):
    """删除 dels 后：船体被切开产生的小碎片 + 悬空不接触任何东西的小部件"""
    keep = [f for f in bm.faces if f.index not in dels]
    # 在保留面上重新求连通
    adj = {}
    for f in keep:
        for e in f.edges:
            for g2 in e.link_faces:
                if g2.index != f.index and g2.index not in dels:
                    adj.setdefault(f.index, set()).add(g2.index)
    lab = {}; groups = []
    for f in keep:
        if f.index in lab:
            continue
        st = [f.index]; lab[f.index] = len(groups); grp = []
        while st:
            x = st.pop(); grp.append(x)
            for y in adj.get(x, ()):
                if y not in lab:
                    lab[y] = len(groups); st.append(y)
        groups.append(grp)
    groups.sort(key=len, reverse=True)
    bm.faces.ensure_lookup_table()
    allf = [bm.faces[i] for g_ in groups for i in g_]
    owner = [gi for gi, g_ in enumerate(groups) for _ in g_]
    bvh = bvh_of_faces(allf)
    par = list(range(len(groups)))
    def fd(a):
        while par[a] != a:
            par[a] = par[par[a]]; a = par[a]
        return a
    for gi, grp in enumerate(groups):
        if gi == 0:
            continue
        vs = list({v for i in grp for v in bm.faces[i].verts})
        for v in vs[::max(1, len(vs)//80)]:
            for loc, nrm, idx, d in bvh.find_nearest_range(v.co, 0.004):
                o2 = owner[idx]
                if o2 != gi:
                    par[fd(gi)] = fd(o2)
    out = set()
    main_root = fd(0)
    for gi, grp in enumerate(groups):
        if gi and fd(gi) != main_root and len(grp) <= 600:
            out |= set(grp)
    return out


def faces_of_comps(bm, comp, cids):
    s = set(cids)
    return {f.index for f in bm.faces if comp[f.verts[0].index] in s}


# ================================================================ B0 中式硬帆船
def fix_junk(ob, M, sc, cam, col, views):
    me = ob.data
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    comp, info = components(bm)
    hull = max(range(len(info)), key=lambda i: info[i]["nv"])
    # 桅位（原主桅 = 最高的细长竖杆；前桅 = 船首 1/3 内最高细杆）
    def mast_candidates():
        out = []
        for i, I in enumerate(info):
            s = I["hi"] - I["lo"]
            if i != hull and s.z > 0.2 and s.x < 0.06 and s.y < 0.06:
                out.append(i)
        return out
    mc = mast_candidates()
    L("B0 桅杆候选 %s" % [(i, tuple(round(a, 3) for a in (info[i]["lo"]+info[i]["hi"])/2), round(info[i]["hi"].z, 3)) for i in mc])
    del_c = []
    for i, I in enumerate(info):
        if i == hull:
            continue
        s = I["hi"] - I["lo"]
        thin_line = max(s) > 0.08 and sorted(s)[1] < 0.014
        rig = I["hi"].z > 0.30
        anchor = I["lo"].x < -0.39 and I["lo"].z < 0.12          # 船首外挂的锚/钩
        hook_pole = I["lo"].x > 0.30 and s.z > 0.3                # 船尾斜靠的钩竿
        boom = I["lo"].z > 0.235 and s.x > 0.1 and s.z < 0.04     # 帆脚桁
        if rig or thin_line or anchor or hook_pole or boom:
            del_c.append(i)
    dels = faces_of_comps(bm, comp, del_c)
    # 与船体粘连的三角帆：船体分量中 z>0.275 且在桅帆区的面
    zc = 0.275
    for f in bm.faces:
        if comp[f.verts[0].index] == hull:
            c = f.calc_center_median()
            if c.z > zc and -0.36 < c.x < 0.40:
                dels.add(f.index)
    # 残留的帆片：甲板以上、桅帆区、近中线的竖直薄片
    for f in bm.faces:
        if comp[f.verts[0].index] == hull and f.index not in dels:
            c = f.calc_center_median()
            if c.z > 0.212 and -0.08 < c.x < 0.36 and abs(c.y) < 0.09 and abs(f.normal.z) < 0.6:
                dels.add(f.index)
    dels |= orphan_faces(bm, dels)
    L("B0 删除部件 %d 个 / 面 %d" % (len(del_c), len(dels)))
    bm.free()
    mark_and_delete(ob, dels, M, sc, cam, col, "B0", views)

    # 甲板高度
    bm = bmesh.new(); bm.from_mesh(ob.data); bm.faces.ensure_lookup_table()
    bvh = bvh_of_faces(bm.faces)
    def deck_z(x, y):
        loc, n, i, d = bvh.ray_cast(Vector((x, y, 1.0)), Vector((0, 0, -1)))
        return loc.z if loc else 0.17
    bm.free()

    g = G()
    # 桅位：主桅取原主桅中心，前桅取船首侧
    main = (0.223, 0.018); fore = (-0.287, 0.012)
    for i in mc:
        cxy = (info[i]["lo"] + info[i]["hi"])/2
        if info[i]["hi"].z > 0.7:
            main = (cxy.x, cxy.y)
    masts = [("主", main, 0.80, 0.0, dict(z0=0.27, z1=0.75, fwd=0.075, aft=0.285, n=7)),
             ("前", fore, 0.62, -7.0, dict(z0=0.28, z1=0.575, fwd=0.05, aft=0.19, n=5))]
    sail_side = 0.014       # 帆挂在桅杆右舷侧
    stern = Vector((0.43, 0.0, deck_z(0.43, 0.0) + 0.02))
    for nm, (mx, my), top, rake, sp in masts:
        base = Vector((mx, my, deck_z(mx, my) - 0.01))
        rk = math.radians(rake)
        def mast_at(z):    # 前倾（绕 y 轴，桅顶向船首 -x）
            return Vector((mx + (z - base.z)*math.tan(rk), my, z))
        tp = mast_at(top)
        g.add("桅杆", *tube(base, tp, 0.0105 if nm == "主" else 0.0085, 10, 0.0055))
        g.add("桅杆", *tube(mast_at(top - 0.02), mast_at(top + 0.008), 0.009, 8))       # 桅顶冠
        # 硬帆：n 道撑条 + 帆桁（顶）+ 帆脚桁（底），撑条间帆布外鼓
        z0, z1, fwd, aft, n = sp["z0"], sp["z1"], sp["fwd"], sp["aft"], sp["n"]
        bats = []
        for k in range(n + 2):       # 0=帆脚桁, n+1=帆桁
            t = k/(n + 1)
            z = z0 + (z1 - z0)*t
            mp = mast_at(z)
            xf = mp.x - fwd*(0.85 + 0.15*t)                       # 前缘略向上前伸
            xa = mp.x + aft*(1.0 + 0.10*math.sin(math.pi*t) - 0.18*t)   # 后缘外凸、上部收窄
            if k == n + 1:            # 帆桁前端上扬
                zf, za = z + 0.035, z - 0.004
            else:
                zf, za = z + 0.010*t, z - 0.012*(1 - t)          # 下部撑条后端略下垂成扇形
            yb = my + sail_side
            bats.append((Vector((xf, yb, zf)), Vector((xa, yb, za))))
        # 帆布：每两撑条之间一块，沿弦向 8 段、竖向 4 段，向外鼓
        for k in range(n + 1):
            a0, a1 = bats[k]; b0, b1 = bats[k + 1]
            rows = []
            for j in range(5):
                v = j/4
                row = []
                for i in range(9):
                    u = i/8
                    p = (a0.lerp(a1, u)).lerp(b0.lerp(b1, u), v)
                    bulge = 0.010*math.sin(math.pi*u)*math.sin(math.pi*v)
                    row.append(p + Vector((0, bulge, 0)))
                rows.append(row)
            g.add("帆布", *grid_surface(rows, thick=0.0012))
        for k, (p0, p1) in enumerate(bats):
            r = 0.0042 if k in (0, n + 1) else 0.0028
            g.add("撑条", *tube(p0 - (p1 - p0).normalized()*0.006, p1 + (p1 - p0).normalized()*0.006, r, 6))
        # 帆桁吊索：帆桁约 1/3 处 → 桅顶
        y0, y1 = bats[-1]
        g.add("缆绳", *tube(y0.lerp(y1, 0.3), tp - Vector((0, 0, 0.01)), 0.0016, 5))
        # 桅箍（帆前缘与桅杆的连接环）
        for k in range(1, n + 1, 2):
            p0, p1 = bats[k]
            mp = mast_at(p0.z)
            g.add("缆绳", *tube(Vector((mp.x, my, p0.z)), Vector((mp.x, yb + 0.002, p0.z)), 0.0022, 5))
        # 帆脚索：下部 4 根撑条后端 → 汇成一束 → 船尾甲板（主帆）/ 主桅根部（前帆）
        gather = (bats[0][1] + bats[min(4, n)][1])/2 + Vector((0.055, 0, -0.02))
        anchor_pt = stern if nm == "主" else Vector((main[0] - 0.03, main[1] + 0.03, deck_z(main[0] - 0.03, main[1] + 0.03) + 0.004))
        for k in range(0, min(5, n + 1)):
            g.add("缆绳", *tube(bats[k][1], gather, 0.0011, 4))
        g.add("缆绳", *tube(gather, anchor_pt, 0.0014, 5))
        # 桅顶三角旗
        fl = [tp + Vector((0, 0, -0.005)), tp + Vector((0, 0, -0.035)), tp + Vector((0.075, 0.004, -0.024))]
        rows = [[fl[0], fl[0].lerp(fl[2], 0.5), fl[2]], [fl[1], fl[1].lerp(fl[2], 0.5), fl[2]]]
        g.add("旗", *grid_surface(rows, thick=0.0008))
    return add_obj("B0_新帆装", g, M, col)


# ================================================================ B1 去船舷外侧多余线条
def fix_sides(ob, M, sc, cam, col, views):
    bm = bmesh.new(); bm.from_mesh(ob.data); bm.faces.ensure_lookup_table()
    comp, info = components(bm)
    hull = max(range(len(info)), key=lambda i: info[i]["nv"])
    hb = info[hull]
    cy = (hb["lo"].y + hb["hi"].y)/2
    bvh = bvh_of_faces([f for f in bm.faces if comp[f.verts[0].index] == hull])
    del_c = []
    for i, I in enumerate(info):
        if i == hull or I["nv"] > 150 or I["hi"].z > 0.2 or I["lo"].z > 0.135:
            continue
        outside = 0
        for v in I["verts"]:
            sgn = 1 if v.co.y > cy else -1
            d = Vector((0, -sgn, 0))
            start = v.co - d*0.004
            loc, nrm, idx, dist = bvh.ray_cast(start, d, 0.06)
            if loc is not None and nrm.dot(d) < 0:
                outside += 1
        if outside >= 0.7*I["nv"]:
            del_c.append(i)
    dels = faces_of_comps(bm, comp, del_c)
    L("B1 删除外侧线条部件 %d 个 / 面 %d" % (len(del_c), len(dels)))
    bm.free()
    mark_and_delete(ob, dels, M, sc, cam, col, "B1", views)
    return None


# ================================================================ B2 船舱清理 + 重建
def align_long_axis_y(ob):
    me = ob.data
    xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]
    mx = sum(xs)/len(xs); my = sum(ys)/len(ys)
    sxx = sum((x-mx)**2 for x in xs); syy = sum((y-my)**2 for y in ys)
    sxy = sum((x-mx)*(y-my) for x, y in zip(xs, ys))
    ang = 0.5*math.atan2(2*sxy, sxx - syy)          # 主轴与 X 轴夹角
    rot = math.pi/2 - ang
    T = Matrix.Translation((mx, my, 0)) @ Matrix.Rotation(rot, 4, "Z") @ Matrix.Translation((-mx, -my, 0))
    me.transform(T)
    L("B2 船体主轴偏航 %.1f°，已摆正到 Y 轴" % (90 - math.degrees(ang)))


def hull_profile(ob, cx):
    """在清理后的船体上量截面：舱底（自下而上第二次命中）、内壁半宽、舷高"""
    me = ob.data
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    bvh = bvh_of_faces(bm.faces)
    ys = [v.co.y for v in bm.verts]
    y0, y1 = min(ys), max(ys)
    prof = {}
    y = y0 + 0.03
    while y < y1 - 0.03:
        near = [v.co.z for v in bm.verts if abs(v.co.y - y) < 0.012]
        gun = max(near) if near else 0
        hs = ray_hits(bvh, (cx, y, -1.0), (0, 0, 1), 3.0)
        if len(hs) >= 2:
            floor = -1.0 + hs[1][0]
            widths = {}
            zz = floor + 0.01
            while zz < gun - 0.004:
                w = []
                for sgn in (1, -1):
                    hh = ray_hits(bvh, (cx + sgn*1.0, y, zz), (-sgn, 0, 0), 2.0)
                    if len(hh) >= 2:
                        w.append(1.0 - hh[1][0])
                if len(w) == 2:
                    widths[round(zz, 4)] = min(w)
                zz += 0.012
            if widths:
                prof[round(y, 3)] = {"floor": floor, "gun": gun, "w": widths}
        y += 0.02
    bm.free()
    return prof


def loft_hull(hverts, cx, M, thick=0.011):
    """按原船体顶点逐站量取外形，放样成带内壁厚度的封闭船壳（不用加厚修改器，避免尖端炸刺）"""
    ys = [v.y for v in hverts]
    ylo, yhi = min(ys), max(ys)
    N = 30
    T = [1.0, 0.85, 0.68, 0.5, 0.33, 0.18, 0.07]
    raw = []
    for i in range(N + 1):
        u = i/N
        y = ylo + (yhi - ylo)*(0.5 - 0.5*math.cos(math.pi*u))
        y = min(max(y, ylo + 0.004), yhi - 0.004)
        sl = [v for v in hverts if abs(v.y - y) < 0.018]
        if len(sl) < 6:
            continue
        ax = sorted(abs(v.x - cx) for v in sl)
        maxw = ax[int(0.9*(len(ax) - 1))]
        edge = [v for v in sl if abs(v.x - cx) > 0.7*maxw] or sl
        gun = sorted(v.z for v in edge)[int(0.85*(len(edge) - 1))]
        keel = sorted(v.z for v in sl)[int(0.03*(len(sl) - 1))]
        ws = []
        for t in T:
            zt = keel + t*(gun - keel)
            band = sorted(abs(v.x - cx) for v in sl if abs(v.z - zt) < max(0.006, 0.09*(gun - keel)))
            ws.append(band[int(0.9*(len(band) - 1))] if band else None)
        for k in range(len(ws)):
            if ws[k] is None:
                ws[k] = ws[k-1] if k else maxw
        for k in range(1, len(ws)):
            ws[k] = min(ws[k], ws[k-1])
        raw.append([y, gun, keel, ws])

    def smooth(vals, it=6):
        for _ in range(it):
            vals = [vals[0]] + [(vals[i-1] + 2*vals[i] + vals[i+1])/4 for i in range(1, len(vals)-1)] + [vals[-1]]
        return vals
    gs = smooth([r[1] for r in raw]); kz = smooth([r[2] for r in raw])
    wc = [smooth([r[3][k] for r in raw]) for k in range(len(T))]
    S = len(raw)
    outer, inner = [], []
    for i, r in enumerate(raw):
        y = r[0]; gun = gs[i]; keel = kz[i]
        endf = 0.15 if i in (0, S - 1) else 1.0
        ws = [wc[k][i]*endf for k in range(len(T))]
        sec = [(-ws[k], keel + T[k]*(gun - keel)) for k in range(len(T))] + [(0.0, keel)] + \
              [(ws[k], keel + T[k]*(gun - keel)) for k in range(len(T) - 1, -1, -1)]
        outer.append([(cx + x, y, z) for x, z in sec])
        if i in (0, S - 1):
            inner.append([(cx, y, z) for x, z in sec])              # 端部内环收到中线 → 封闭船首尾
            continue
        isec = []
        n_ = len(sec)
        for k in range(n_):
            a = sec[max(k - 1, 0)]; b = sec[min(k + 1, n_ - 1)]
            tx, tz = b[0] - a[0], b[1] - a[1]
            L_ = math.hypot(tx, tz) or 1.0
            nx, nz = -tz/L_, tx/L_                       # 截面内法线（左→右走向时指向舱内）
            x, z = sec[k]
            xi, zi = x + nx*thick, z + nz*thick
            if k in (0, n_ - 1):
                zi = z                                   # 舷顶保持同高，形成平舷沿
            if (x < 0 and xi > -0.002) or (x > 0 and xi < 0.002):
                xi = math.copysign(0.002, x) if x else 0.0
            isec.append((cx + xi, y, zi))
        inner.append(isec)
    V, F = [], []
    R = len(outer[0])
    for ring in outer:
        V += ring
    off = len(V)
    for ring in inner:
        V += ring
    for i in range(S - 1):
        a, b = i*R, (i + 1)*R
        F += [(a + k, a + k + 1, b + k + 1, b + k) for k in range(R - 1)]                     # 外壳
        ai, bi = off + i*R, off + (i + 1)*R
        F += [(ai + k + 1, ai + k, bi + k, bi + k + 1) for k in range(R - 1)]                 # 内壁
        F.append((a, b, bi, ai)); F.append((a + R - 1, ai + R - 1, bi + R - 1, b + R - 1))    # 舷沿
    for i in (0, S - 1):                                                                       # 首尾封板
        a, ai = i*R, off + i*R
        F += [(a + k, ai + k, ai + k + 1, a + k + 1) for k in range(R - 1)]
    stations = list(zip([r[0] for r in raw], gs, kz))
    return V, F, stations


def fix_cabin(ob, M, sc, cam, col, views):
    align_long_axis_y(ob)
    me = ob.data
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    comp, info = components(bm)
    hull = max(range(len(info)), key=lambda i: info[i]["nv"])
    zmax = max(v.co.z for v in bm.verts)
    tops = [v.co.copy() for v in bm.verts if v.co.z > zmax - 0.03]
    mtop = sum(tops, Vector())/len(tops)
    hverts = [v.co.copy() for v in bm.verts if comp[v.index] == hull]
    low = [p for p in hverts if p.z < info[hull]["lo"].z + 0.04]
    cx = (min(p.x for p in low) + max(p.x for p in low))/2
    dels = {f.index for f in bm.faces}
    bm.free()
    L("B2 舱内杂物与船体粘连严重：按原船体外形重新放样船壳（中线 x=%.3f）" % cx)
    mark_and_delete(ob, dels, M, sc, cam, col, "B2", views)
    # 放样船壳 → 写回原对象（保留对象名/材质槽）
    V, F, stations = loft_hull(hverts, cx, M)
    me = ob.data
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in V]
    for f in F:
        try:
            bm.faces.new([vs[i] for i in f])
        except ValueError:
            pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.faces.ensure_lookup_table()
    bottom = min(bm.faces, key=lambda f: f.calc_center_median().z)
    if bottom.normal.z > 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    for m in me.materials:
        if m:
            m.diffuse_color = (*COL["原模"], 1)
    prof = hull_profile(ob, cx)
    L("B2 新船壳站数 %d，截面 %d" % (len(stations), len(prof)))

    def inner_w(yq, zq):
        ks = sorted(prof.keys(), key=lambda k: abs(k - yq))
        if not ks:
            return 0
        P = prof[ks[0]]
        zs = sorted(P["w"].keys(), key=lambda k: abs(k - zq))
        return P["w"][zs[0]] if zs else 0

    g = G()
    ylist = sorted(prof.keys())
    open_ys = [yy for yy in ylist if prof[yy]["floor"] < prof[yy]["gun"] - 0.04]
    y0, y1 = min(open_ys), max(open_ys)
    # 首尾小甲板
    for yy in ylist:
        if yy < y0 + 0.07 or yy > y1 - 0.07:
            zt = prof[yy]["gun"] - 0.008
            w = inner_w(yy, zt)
            if w > 0.01:
                g.add("舱板", *box((cx, yy, zt), (2*w, 0.021, 0.006)))
    # 肋骨：沿内壁的弯木
    for yy in open_ys[1::3]:
        P = prof[yy]; pts = []
        zs = sorted(P["w"].keys())
        for zz in zs[::-1]:
            pts.append((cx - P["w"][zz] + 0.004, yy, zz))
        pts.append((cx, yy, P["floor"] + 0.003))
        for zz in zs:
            pts.append((cx + P["w"][zz] - 0.004, yy, zz))
        if len(pts) >= 4:
            g.add("坐板", *polyline_tube(pts, 0.0035, 5))
    # 舱底板
    nplank = 7; pw = 0.026
    for k in range(nplank):
        off = (k - (nplank - 1)/2)*(pw + 0.003)
        segs = [yy for yy in open_ys if inner_w(yy, prof[yy]["floor"] + 0.012) > abs(off) + pw/2 + 0.004]
        if len(segs) < 3:
            continue
        ya, yb = min(segs), max(segs)
        zf = max(prof[yy]["floor"] for yy in segs) + 0.008
        g.add("舱板", *box((cx + off, (ya + yb)/2, zf), (pw, yb - ya, 0.005)))
    # 坐板
    my = mtop.y
    thw = []
    for t in (0.22, 0.5, 0.78):
        yy = y0 + (y1 - y0)*t
        if abs(yy - my) < 0.06:
            yy += 0.08 if yy > my else -0.08
        k_ = sorted(prof.keys(), key=lambda k: abs(k - yy))[0]
        zt = prof[k_]["gun"] - 0.04
        w = inner_w(k_, zt)
        if w < 0.04:
            continue
        g.add("坐板", *box((cx, k_, zt), (2*w, 0.04, 0.009)))
        for sgn in (1, -1):
            g.add("坐板", *box((cx + sgn*(w - 0.007), k_, zt - 0.011), (0.012, 0.05, 0.012)))
        thw.append((k_, zt, w))
    # 桅杆 + 桅座 + 支索
    k_ = sorted(prof.keys(), key=lambda k: abs(k - my))[0]
    mb = Vector((cx, my, prof[k_]["floor"] + 0.006)); mt = Vector((cx, my, mtop.z))
    g.add("桅杆", *tube(mb, mt, 0.0085, 10, 0.005))
    g.add("坐板", *box((cx, my, mb.z + 0.006), (0.05, 0.05, 0.012)))
    ends = (min(prof.keys()), max(prof.keys()))
    bow_k = ends[0] if abs(ends[0] - my) < abs(ends[1] - my) else ends[1]
    other = ends[1] if bow_k == ends[0] else ends[0]
    g.add("缆绳", *tube(mt - Vector((0, 0, 0.012)), Vector((cx, bow_k, prof[bow_k]["gun"])), 0.0013, 5))
    ks = sorted(prof.keys(), key=lambda k: abs(k - (my + (other - my)*0.3)))[0]
    for sgn in (1, -1):
        w = inner_w(ks, prof[ks]["gun"] - 0.01)
        g.add("缆绳", *tube(mt - Vector((0, 0, 0.018)), Vector((cx + sgn*(w + 0.006), ks, prof[ks]["gun"])), 0.0012, 5))
    # 盘绳
    yy = y0 + (y1 - y0)*(0.14 if abs(y0 - my) > abs(y1 - my) else 0.86)
    k3 = sorted(prof.keys(), key=lambda kk: abs(kk - yy))[0]
    zc = prof[k3]["floor"] + 0.015
    pts = []
    for i in range(int(3.2*24) + 1):
        a = 2*math.pi*i/24
        r = 0.015 + 0.004*a/(2*math.pi)
        pts.append((cx + r*math.cos(a), k3 + r*math.sin(a), zc + 0.0005*i/24))
    g.add("缆绳", *polyline_tube(pts, 0.003, 6))
    # 双桨：搁在坐板上，收在舷内
    if len(thw) >= 2:
        ya_, yb_ = thw[0][0] - 0.03, thw[-1][0] + 0.03
        zt = max(t[1] for t in thw) + 0.0095
        for sgn in (1, -1):
            wa = min(inner_w(ya_, zt), inner_w(yb_, zt)) - 0.014
            p0 = Vector((cx + sgn*wa, ya_, zt)); p1 = Vector((cx + sgn*wa, yb_, zt))
            g.add("桨", *tube(p0, p1 - Vector((0, 0.05, 0)), 0.0042, 8))
            g.add("桨", *box(p1 - Vector((0, 0.02, -0.0005)), (0.018, 0.07, 0.004)))
    return add_obj("B2_新舱内", g, M, col)


# ================================================================ B3 圆窗镂空
def fix_window(ob, M, sc, cam, col, views):
    bm = bmesh.new(); bm.from_mesh(ob.data); bm.faces.ensure_lookup_table()
    comp, info = components(bm)
    rings = []
    for i, I in enumerate(info):
        s_ = I["hi"] - I["lo"]
        if s_.y < 0.014 and 0.15 < s_.x < 0.32 and 0.15 < s_.z < 0.32 and 0.75 < s_.z/s_.x < 1.05:
            c = (I["lo"] + I["hi"])/2
            r = s_.x/2
            cz = I["hi"].z - r
            inner = sum(1 for v in I["verts"] if (Vector((v.co.x, v.co.z)) - Vector((c.x, cz))).length < r*0.75)
            oncirc = sum(1 for v in I["verts"] if abs((Vector((v.co.x, v.co.z)) - Vector((c.x, cz))).length - r) < 0.025)
            if inner == 0 and I["nv"] >= 24 and oncirc >= 0.8*I["nv"]:
                rings.append((i, Vector((c.x, c.y, cz)), r, I["lo"].z))
    # 每侧取最小（最内）的一圈作为窗洞边界
    sides = {}
    for R_ in rings:
        k = 1 if R_[1].y > 0 else -1
        if k not in sides or R_[2] < sides[k][2]:
            sides[k] = R_
    ring_ids = {R_[0] for R_ in rings}
    L("B3 圆窗：%s" % [(k, round(v[1].x, 3), round(v[1].y, 3), round(v[1].z, 3), round(v[2], 3)) for k, v in sides.items()])
    cutters = []
    for k, (i, c, r, zl) in sides.items():
        rc = r - 0.012
        zs = zl + 0.008
        prof2 = []
        for kk in range(64):
            a = 2*math.pi*kk/64
            prof2.append((c.x + rc*math.cos(a), max(c.z + rc*math.sin(a), zs)))
        n = len(prof2)
        V = [(x, c.y - 0.03, z) for x, z in prof2] + [(x, c.y + 0.03, z) for x, z in prof2]
        F = [(q, (q+1) % n, n + (q+1) % n, n + q) for q in range(n)] + [tuple(range(n))[::-1], tuple(range(n, 2*n))]
        cutters.append((V, F, Vector((c.x - rc, c.y - 0.03, zs)), Vector((c.x + rc, c.y + 0.03, c.z + rc))))
    # 受影响部件 = 与刀具包围盒相交、且不是圆环本身
    hit = set()
    for ci, I in enumerate(info):
        if ci in ring_ids:
            continue
        for V, F, lo, hi in cutters:
            if all(I["lo"][a] < hi[a] and I["hi"][a] > lo[a] for a in range(3)):
                hit.add(ci)
    sel = faces_of_comps(bm, comp, hit)
    L("B3 需要开洞的墙板部件 %d 个（面 %d）" % (len(hit), len(sel)))
    # 预览：刀具范围内、属于受影响部件的面
    dels = set()
    for f in bm.faces:
        if f.index in sel:
            cc = f.calc_center_median()
            for V, F, lo, hi in cutters:
                if all(lo[a] < cc[a] < hi[a] for a in range(3)):
                    dels.add(f.index)
    bm.free()
    me = ob.data
    me.materials.append(M["删除预览"]); red = len(me.materials) - 1
    keep = {p.index: p.material_index for p in me.polygons}
    for p in me.polygons:
        if p.index in dels:
            p.material_index = red
    shoot(sc, cam, col, "B3_0删除预览", views)
    for p in me.polygons:
        p.material_index = keep[p.index]
    me.materials.pop(index=red)
    # 拆出受影响墙板 → 只对它们做布尔 → 合并回去（避免整船三角化）
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    wall_me = bpy.data.meshes.new("墙板")
    bmw = bm.copy(); bmw.faces.ensure_lookup_table()
    bmesh.ops.delete(bmw, geom=[f for f in bmw.faces if f.index not in sel], context="FACES")
    bmesh.ops.delete(bmw, geom=[v for v in bmw.verts if not v.link_faces], context="VERTS")
    bmw.to_mesh(wall_me); bmw.free()
    for m in me.materials:
        wall_me.materials.append(m)
    bmesh.ops.delete(bm, geom=[bm.faces[i] for i in sel], context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bm.to_mesh(me); bm.free()
    wall = bpy.data.objects.new("墙板", wall_me); col.objects.link(wall)
    for q, (V, F, lo, hi) in enumerate(cutters):
        cm = bpy.data.meshes.new("圆窗刀具"); cm.from_pydata(V, [], F); cm.validate()
        b2 = bmesh.new(); b2.from_mesh(cm); bmesh.ops.recalc_face_normals(b2, faces=b2.faces); b2.to_mesh(cm); b2.free()
        co = bpy.data.objects.new("圆窗刀具", cm); col.objects.link(co); co.hide_render = True
        m = wall.modifiers.new("圆窗镂空%d" % q, "BOOLEAN"); m.operation = "DIFFERENCE"; m.object = co; m.solver = "EXACT"
        try:
            m.use_self = False; m.use_hole_tolerant = True
        except Exception:
            pass
        with bpy.context.temp_override(object=wall, active_object=wall):
            bpy.ops.object.modifier_apply(modifier=m.name)
        bpy.data.objects.remove(co)
    with bpy.context.temp_override(active_object=ob, selected_editable_objects=[ob, wall], selected_objects=[ob, wall]):
        bpy.ops.object.join()
    return None


# ================================================================ 主流程
JOBS = [("B0", "traditional_junk_boat_3d_model.fbx", "traditional_junk_boat", fix_junk),
        ("B1", "wooden_boat_3d_model (1).fbx", "wooden_boat_1", fix_sides),
        ("B2", "wooden_boat_3d_model.fbx", "wooden_boat", fix_cabin),
        ("B3", "chinese_houseboat_3d_model.fbx", "chinese_houseboat", fix_window)]


def run():
    bpy.ops.wm.read_homefile(use_empty=True, load_ui=False)
    sc = bpy.context.scene
    M = mats()
    cam = setup_render(sc)
    for tag, f, nm, fn in JOBS:
        if ONLY and tag not in ONLY:
            continue
        col = bpy.data.collections.new(nm + "_修复"); sc.collection.children.link(col)
        ob = import_boat(f, col); ob.name = nm + "_修复"
        # 原模材质改为中性色，便于看清
        for m in ob.data.materials:
            if m:
                m.diffuse_color = (*COL["原模"], 1)
        ax = 0 if (ob.dimensions.x >= ob.dimensions.y) else 1
        side = (0, -1, 0.06) if ax == 0 else (1, 0, 0.06)
        side2 = (0, 1, 0.06) if ax == 0 else (-1, 0, 0.06)
        top34 = (0.8, -0.9, 0.85)
        views = [("侧视", side, 2.3), ("另侧", side2, 2.3), ("高位斜视", top34, 2.2), ("顶视", (0.0001, 0.0, 1), 2.2)]
        if tag == "B2":
            views.append(("舱内", (0.15, -0.2, 1), 1.25))
        if tag == "B3":
            views = [("侧视", side, 1.6), ("另侧", side2, 1.6), ("高位斜视", top34, 2.0)]
        shoot(sc, cam, col, tag + "_原始", views[:3])
        try:
            extra = fn(ob, M, sc, cam, col, views)
        except Exception:
            import traceback
            L(traceback.format_exc()); extra = None
        if extra is not None:
            # 合并为单一网格，保持与 Tripo 输出一致
            with bpy.context.temp_override(active_object=ob, selected_editable_objects=[ob, extra], selected_objects=[ob, extra]):
                bpy.ops.object.join()
        shoot(sc, cam, col, tag + "_修复后", views)
        # 导出 FBX（恢复 Tripo 原始坐标约定：Y 上、-Z 前）
        for o in bpy.context.view_layer.objects:
            o.select_set(False)
        ob.select_set(True); bpy.context.view_layer.objects.active = ob
        with bpy.context.temp_override(selected_objects=[ob], active_object=ob, object=ob):
            bpy.ops.export_scene.fbx(filepath=OUT + nm + "_修复.fbx", use_selection=True, apply_unit_scale=True,
                                     axis_forward="-Z", axis_up="Y", mesh_smooth_type="FACE", path_mode="COPY", embed_textures=True)
        L("%s 完成：顶点 %d 面 %d" % (nm, len(ob.data.vertices), len(ob.data.polygons)))
    if not ONLY:
        bpy.ops.wm.save_as_mainfile(filepath=OUT + "G01_船只_修复.blend", compress=True)
    with open(OUT + "修复日志.txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\nOK\n")


if __name__ == "__main__":
    try:
        run()
    except Exception:
        import traceback
        os.makedirs(OUT, exist_ok=True)
        with open(OUT + "修复日志.txt", "w", encoding="utf-8") as fh:
            fh.write("\n".join(LOG) + "\nFAILED\n" + traceback.format_exc())
        raise
