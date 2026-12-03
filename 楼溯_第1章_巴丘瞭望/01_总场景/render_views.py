# -*- coding: utf-8 -*-
"""后台渲染：blender -b <file.blend> --python render_views.py -- <输出目录> <相机名前缀,逗号分隔|ALL>
相机名含"点火态"或"燃烧态"时：打开名字以 _火焰与烟 结尾的集合，并换用名字以 _火夜 结尾的世界；
其余相机关闭这些集合、用原世界。前缀不是 ALL 时不做切换（总场景按原样渲染）。"""
import bpy, sys, os

argv = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
out = argv[0]; pref = argv[1] if len(argv) > 1 else "ALL"
os.makedirs(out, exist_ok=True)
log = []
for sc in bpy.data.scenes:
    cams = [o for o in sc.objects if o.type == "CAMERA"]
    if pref != "ALL":
        ps = pref.split(",")
        cams = [c for c in cams if any(c.name[4:].startswith(p) or c.name.startswith(p) for p in ps)]
    if not cams:
        continue
    fire = [lc for lc in sc.view_layers[0].layer_collection.children if lc.name.endswith("_火焰与烟")]
    night = next((w for w in bpy.data.worlds if w.name.endswith("_火夜")), None)
    day = sc.world if (sc.world is None or not sc.world.name.endswith("_火夜")) else next((w for w in bpy.data.worlds if not w.name.endswith("_火夜")), sc.world)
    for c in sorted(cams, key=lambda o: o.name):
        if pref == "ALL" and fire:
            on = ("点火态" in c.name) or ("燃烧态" in c.name)
            for lc in fire:
                lc.exclude = not on
            if night and day:
                sc.world = night if on else day
        sc.camera = c
        sc.render.filepath = os.path.join(out, c.name[4:] + ".png")
        bpy.ops.render.render(write_still=True, scene=sc.name)
        log.append(c.name)
print("RENDERED", len(log), log)
with open(os.path.join(out, "_渲染记录.txt"), "a", encoding="utf-8") as fh:
    fh.write("%s: %s\n" % (bpy.data.filepath, ", ".join(log)))
