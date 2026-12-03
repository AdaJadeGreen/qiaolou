// 帛图：建安十三年（208）秋八月孙权案上的军情图。
// 程序绘制水系底图、城邑符号与势力墨色（曹墨黑、孙赭红、刘表土黄、刘琦浅黄、刘备青绿），随军报事件变化；
// 确报用实墨，传闻用淡墨虚线。默认上南下北（马王堆地图惯例），地名小字朝向读图人。
using System.Collections;
using System.Collections.Generic;
using Lousu.Content;
using Lousu.UI;
using UnityEngine;

namespace Lousu.Gameplay
{
    public class SilkMap : MonoBehaviour
    {
        public static readonly Color Cao = new Color(0.10f, 0.10f, 0.11f), Sun = new Color(0.62f, 0.24f, 0.14f),
                                     Biao = new Color(0.72f, 0.57f, 0.26f), Bei = new Color(0.24f, 0.52f, 0.44f);
        const int W = 640, H = 440;

        Q1Content c; BlenderSpace space; Renderer rend;
        Texture2D tex; Color32[] baseCols, cols;
        float silkY = float.NaN;                 // 帛面实际高度（Unity 世界 y），地名与木签贴在它上面
        readonly List<GameObject> labels = new List<GameObject>();

        // 墨迹状态：每个量 0→1，由军报事件驱动、动画插值（见 SetEvent）
        readonly Dictionary<string, float> ink = new Dictionary<string, float>();
        static readonly string[] Keys = { "north", "jx", "jxBack", "liuqi", "crack", "xu", "wan", "camp", "xyFall" };
        float K(string k) => ink.TryGetValue(k, out var v) ? v : 0f;
        float S => c.map.southUp ? 1f : -1f;      // 帛图坐标与 Blender 坐标的符号：上南下北时整体转 180°

        public void Init(Q1Content content, BlenderSpace sp, Renderer r)
        {
            c = content; space = sp; rend = r;
            tex = new Texture2D(W, H, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp };
            baseCols = new Color32[W * H]; cols = new Color32[W * H];
            PaintBase();
            var mats = rend.materials;
            for (int i = 0; i < mats.Length; i++)
            {
                if (!mats[i].name.Contains("帛")) continue;
                var m = new Material(Shader.Find("Universal Render Pipeline/Lit"));
                m.SetTexture("_BaseMap", tex); m.SetColor("_BaseColor", Color.white); m.SetFloat("_Smoothness", 0.05f);
                m.mainTexture = tex;
                mats[i] = m;
            }
            rend.materials = mats;
            RemapUV();
            Repaint();
        }

        /// <summary>
        /// 按经纬度换算重算帛面 UV：贴图上的每个像素与 World()/PlaceWorld() 落在同一处，
        /// 不依赖 FBX 自带 UV 的朝向；顺便取帛面真实高度。
        /// </summary>
        void RemapUV()
        {
            var mf = rend.GetComponent<MeshFilter>();
            if (mf == null || mf.sharedMesh == null) return;
            if (!mf.sharedMesh.isReadable) { Debug.LogWarning("[楼溯] 帛图网格未开 Read/Write，沿用 FBX 自带 UV。重跑「搭建第一幕」会自动打开。"); return; }
            var mesh = Instantiate(mf.sharedMesh); mf.sharedMesh = mesh;
            var v = mesh.vertices; var uv = new Vector2[v.Length];
            var m = c.map; var ctr = m.centerB.ToVector3();
            for (int i = 0; i < v.Length; i++)
            {
                var b = space.ToBlender(rend.transform.TransformPoint(v[i]));
                float ex = (b.x - ctr.x) / (S * m.sizeEW), ey = (b.y - ctr.y) / (S * m.sizeNS);
                uv[i] = new Vector2(m.flipU ? 0.5f + ex : 0.5f - ex, m.flipV ? 0.5f + ey : 0.5f - ey);
            }
            mesh.uv = uv;
            Vector2 lo = Vector2.positiveInfinity, hi = Vector2.negativeInfinity;
            foreach (var q in uv) { lo = Vector2.Min(lo, q); hi = Vector2.Max(hi, q); }
            if (lo.x < -0.1f || lo.y < -0.1f || hi.x > 1.1f || hi.y > 1.1f) Debug.LogWarning("[楼溯] 帛面尺寸与 q1_content.json 的 sizeEW/sizeNS 不符，UV 范围 " + lo + " ~ " + hi);
            // 帛面高度：帛材质子网格顶点的最高点
            var mats = rend.sharedMaterials; float top = float.NegativeInfinity;
            for (int sm = 0; sm < mesh.subMeshCount && sm < mats.Length; sm++)
            {
                if (mats[sm] == null || mats[sm].mainTexture != tex) continue;
                foreach (var idx in mesh.GetTriangles(sm)) top = Mathf.Max(top, rend.transform.TransformPoint(v[idx]).y);
            }
            if (!float.IsInfinity(top)) silkY = top;

        }

        // ---------------------------------------------------------------- 坐标
        public Vector2 Norm(float lon, float lat)
        {
            var m = c.map;
            return new Vector2((lon - (m.lonMin + m.lonMax) / 2f) / (m.lonMax - m.lonMin), (lat - (m.latMin + m.latMax) / 2f) / (m.latMax - m.latMin));
        }

        Vector2 Px(float lon, float lat)
        {
            var e = Norm(lon, lat);
            float u = c.map.flipU ? 0.5f + e.x : 0.5f - e.x;
            float v = c.map.flipV ? 0.5f + e.y : 0.5f - e.y;
            return new Vector2(u * W, v * H);
        }

        public Vector3 World(float lon, float lat, float lift = 0.002f)
        {
            var e = Norm(lon, lat); var m = c.map;
            var b = m.centerB.ToVector3() + new Vector3(S * e.x * m.sizeEW, S * e.y * m.sizeNS, lift);
            var w = space.ToUnity(b);
            if (!float.IsNaN(silkY)) w.y = silkY + lift;
            return w;
        }

        public Vector3 PlaceWorld(string id) { var p = c.Place(id); return p == null ? transform.position : World(p.lon, p.lat); }

        public PlaceDef Nearest(Vector3 world, float maxDist)
        {
            PlaceDef best = null; float bd = maxDist;
            foreach (var p in c.places)
            {
                float d = Vector3.Distance(world, World(p.lon, p.lat));
                if (d < bd) { bd = d; best = p; }
            }
            return best;
        }

        // ---------------------------------------------------------------- 地名
        public void BuildLabels()
        {
            foreach (var g in labels) Destroy(g);
            labels.Clear();
            Vector3 north = (World(115.5f, 31.2f) - World(115.5f, 30.2f)).normalized;
            Vector3 up = c.map.southUp ? -north : north;      // 字头朝帛图上方（上南下北时朝南），读图人看去是正的
            Vector3 down = -Vector3.up;
            foreach (var p in c.places)
            {
                var go = new GameObject("地名_" + p.id);
                go.transform.SetParent(transform, true);
                go.transform.position = World(p.lon, p.lat, 0.004f) + up * 0.022f;
                go.transform.rotation = Quaternion.LookRotation(down, up);
                var tm = go.AddComponent<TextMesh>();
                tm.font = Fonts.Cjk; tm.text = Lousu.Core.Loc.T(p.zh, p.en); tm.fontSize = 96; tm.characterSize = 0.0045f; tm.fontStyle = FontStyle.Bold;
                tm.anchor = TextAnchor.LowerCenter; tm.color = new Color(0.08f, 0.06f, 0.05f, 1);
                go.GetComponent<MeshRenderer>().sharedMaterial = Fonts.Cjk.material;
                labels.Add(go);
            }
        }

        // ---------------------------------------------------------------- 绘制工具
        static float Smooth(float e0, float e1, float x) { float t = Mathf.Clamp01((x - e0) / (e1 - e0)); return t * t * (3f - 2f * t); }

        static void Blend(Color32[] buf, int x, int y, Color col, float k)
        {
            int i = y * W + x; Color o = buf[i];
            buf[i] = Color.Lerp(o, col, Mathf.Clamp01(k));
        }

        void Line(Color32[] buf, Vector2 a, Vector2 b, float w, Color col, float alpha)
        {
            int x0 = Mathf.Max(0, (int)(Mathf.Min(a.x, b.x) - w - 2)), x1 = Mathf.Min(W - 1, (int)(Mathf.Max(a.x, b.x) + w + 2));
            int y0 = Mathf.Max(0, (int)(Mathf.Min(a.y, b.y) - w - 2)), y1 = Mathf.Min(H - 1, (int)(Mathf.Max(a.y, b.y) + w + 2));
            Vector2 ab = b - a; float L2 = Mathf.Max(ab.sqrMagnitude, 1e-4f);
            for (int y = y0; y <= y1; y++)
                for (int x = x0; x <= x1; x++)
                {
                    var p = new Vector2(x, y);
                    float t = Mathf.Clamp01(Vector2.Dot(p - a, ab) / L2);
                    float d = (a + ab * t - p).magnitude;
                    float k = alpha * (1f - Smooth(w * 0.5f, w, d));
                    if (k > 0) Blend(buf, x, y, col, k);
                }
        }

        /// <summary>淡墨虚线：传闻、未确之事。</summary>
        void Dashed(Color32[] buf, Vector2 a, Vector2 b, float w, Color col, float alpha, float dash = 9f, float gap = 7f)
        {
            float L = (b - a).magnitude; if (L < 1f) return;
            var dir = (b - a) / L;
            for (float s = 0; s < L; s += dash + gap)
                Line(buf, a + dir * s, a + dir * Mathf.Min(L, s + dash), w, col, alpha);
        }

        void Arrow(Color32[] buf, Vector2 a, Vector2 b, float w, Color col, float alpha)
        {
            Line(buf, a, b, w, col, alpha);
            var d = (b - a).normalized; var n = new Vector2(-d.y, d.x);
            Line(buf, b, b - d * 12f + n * 7f, w, col, alpha);
            Line(buf, b, b - d * 12f - n * 7f, w, col, alpha);
        }

        void Blob(Color32[] buf, float lon, float lat, float rDeg, Color col, float alpha)
        {
            if (rDeg <= 0.01f || alpha <= 0.005f) return;
            var ctr = Px(lon, lat);
            float rx = rDeg / (c.map.lonMax - c.map.lonMin) * W, ry = rDeg / (c.map.latMax - c.map.latMin) * H;
            int x0 = Mathf.Max(0, (int)(ctr.x - rx - 2)), x1 = Mathf.Min(W - 1, (int)(ctr.x + rx + 2));
            int y0 = Mathf.Max(0, (int)(ctr.y - ry - 2)), y1 = Mathf.Min(H - 1, (int)(ctr.y + ry + 2));
            for (int y = y0; y <= y1; y++)
                for (int x = x0; x <= x1; x++)
                {
                    float dx = (x - ctr.x) / rx, dy = (y - ctr.y) / ry;
                    float d = Mathf.Sqrt(dx * dx + dy * dy) + (Mathf.PerlinNoise(x * 0.06f, y * 0.06f) - 0.5f) * 0.25f;
                    float k = alpha * (1f - Smooth(0.65f, 1.0f, d));
                    if (k > 0) Blend(buf, x, y, col, k);
                }
        }

        void Poly(Color32[] buf, float[] ll, float w, Color col, float a)
        {
            for (int i = 0; i + 3 < ll.Length; i += 2) Line(buf, Px(ll[i], ll[i + 1]), Px(ll[i + 2], ll[i + 3]), w, col, a);
        }

        /// <summary>城邑符号：郡、州治所用方框，县城用圆圈（马王堆《驻军图》画法的简化）。</summary>
        void City(Color32[] buf, float lon, float lat, bool seat, Color col, float a, float size = 6f, float w = 2.2f)
        {
            var p = Px(lon, lat);
            if (seat)
            {
                Vector2 A = p + new Vector2(-size, -size), B = p + new Vector2(size, -size), C = p + new Vector2(size, size), D = p + new Vector2(-size, size);
                Line(buf, A, B, w, col, a); Line(buf, B, C, w, col, a); Line(buf, C, D, w, col, a); Line(buf, D, A, w, col, a);
            }
            else
            {
                for (int i = 0; i < 16; i++)
                {
                    float t0 = Mathf.PI * 2 * i / 16, t1 = Mathf.PI * 2 * (i + 1) / 16;
                    Line(buf, p + new Vector2(Mathf.Cos(t0), Mathf.Sin(t0)) * size * 0.8f, p + new Vector2(Mathf.Cos(t1), Mathf.Sin(t1)) * size * 0.8f, w, col, a);
                }
            }
        }

        static readonly Color Ink = new Color(0.30f, 0.33f, 0.35f), InkDark = new Color(0.16f, 0.15f, 0.14f),
                              Water = new Color(0.52f, 0.58f, 0.58f), Qi = new Color(0.86f, 0.74f, 0.44f),
                              Burn = new Color(0.32f, 0.14f, 0.08f);

        // ---------------------------------------------------------------- 底图（不随军报变化）
        void PaintBase()
        {
            var silk = new Color(0.86f, 0.81f, 0.69f);
            for (int y = 0; y < H; y++)
                for (int x = 0; x < W; x++)
                {
                    float n = Mathf.PerlinNoise(x * 0.03f, y * 0.03f) * 0.05f + Mathf.PerlinNoise(x * 0.4f, y * 0.4f) * 0.02f;
                    baseCols[y * W + x] = new Color(silk.r - n, silk.g - n, silk.b - n * 1.2f, 1);
                }
            // 水系（示意，按今经纬度取点）
            Poly(baseCols, new float[] { 110.5f, 30.6f, 111.3f, 30.7f, 112.2f, 30.3f, 113.1f, 29.9f, 113.6f, 29.9f, 114.3f, 30.55f, 115.0f, 30.2f,
                                         116.0f, 29.75f, 117.0f, 30.5f, 118.0f, 31.2f, 118.8f, 32.0f, 119.45f, 32.2f, 120.3f, 31.95f, 120.8f, 31.85f }, 4.5f, Ink, 0.9f);   // 长江
            Poly(baseCols, new float[] { 110.5f, 32.75f, 111.4f, 32.5f, 112.1f, 32.05f, 112.6f, 31.3f, 113.0f, 30.6f, 114.28f, 30.57f }, 3f, Ink, 0.85f);   // 汉水（沔）
            Poly(baseCols, new float[] { 112.55f, 33.6f, 112.53f, 33.0f, 112.36f, 32.52f, 112.2f, 32.08f }, 2.2f, Ink, 0.75f);                              // 淯水：宛→新野→樊
            Poly(baseCols, new float[] { 112.9f, 32.6f, 114.2f, 32.45f, 115.4f, 32.5f, 116.5f, 32.65f, 117.4f, 32.95f, 118.6f, 33.3f, 119.3f, 33.6f, 120.8f, 33.9f }, 3f, Ink, 0.7f); // 淮水
            Poly(baseCols, new float[] { 112.9f, 28.3f, 112.95f, 29.1f }, 2.2f, Ink, 0.7f);                                                                // 湘水
            Poly(baseCols, new float[] { 115.85f, 28.3f, 116.0f, 28.75f, 116.1f, 29.2f }, 2.2f, Ink, 0.7f);                                               // 赣水
            Poly(baseCols, new float[] { 117.6f, 29.4f, 117.1f, 29.2f, 116.6f, 29.15f }, 1.8f, Ink, 0.6f);                                                // 鄱水
            Blob(baseCols, 112.8f, 29.25f, 0.45f, Water, 0.55f);           // 洞庭
            Blob(baseCols, 116.3f, 29.15f, 0.38f, Water, 0.55f);           // 彭蠡
            Blob(baseCols, 117.55f, 31.55f, 0.2f, Water, 0.55f);           // 巢湖
            Blob(baseCols, 120.2f, 31.15f, 0.3f, Water, 0.5f);             // 震泽（太湖）
            // 城邑符号：治所方框，县城圆圈
            City(baseCols, 113.85f, 34.03f, true, InkDark, 0.9f, 8f, 2.8f);   // 许（天子所在）
            City(baseCols, 112.53f, 33.0f, true, InkDark, 0.85f);            // 宛
            City(baseCols, 112.36f, 32.52f, false, InkDark, 0.8f);           // 新野
            City(baseCols, 112.0f, 31.95f, true, InkDark, 0.85f, 7f);        // 襄阳（荆州治所）
            City(baseCols, 112.3f, 32.2f, false, InkDark, 0.8f);             // 樊
            City(baseCols, 112.2f, 30.35f, true, InkDark, 0.85f);            // 江陵
            City(baseCols, 114.3f, 30.55f, true, InkDark, 0.85f);            // 江夏（夏口）
            City(baseCols, 115.98f, 29.7f, false, InkDark, 0.85f);           // 柴桑
            City(baseCols, 116.68f, 29.0f, false, InkDark, 0.8f);            // 鄱阳
            City(baseCols, 117.25f, 31.85f, false, InkDark, 0.8f);           // 合肥
            City(baseCols, 119.45f, 32.2f, false, InkDark, 0.8f);            // 京口
            City(baseCols, 120.55f, 31.3f, true, InkDark, 0.85f);            // 吴
            // 江陵：仓（军实所在）
            var jl = Px(112.2f, 30.35f) + new Vector2(0, 14f);
            Line(baseCols, jl + new Vector2(-7, 0), jl + new Vector2(7, 0), 2f, InkDark, 0.8f);
            Line(baseCols, jl + new Vector2(-7, 0), jl + new Vector2(0, 6), 2f, InkDark, 0.8f);
            Line(baseCols, jl + new Vector2(7, 0), jl + new Vector2(0, 6), 2f, InkDark, 0.8f);
            // 邺在图外：北缘箭头
            var ye0 = Px(114.4f, c.map.latMax - 0.05f); var ye1 = Px(114.4f, c.map.latMax - 0.45f);
            Arrow(baseCols, ye0, ye1, 2.4f, InkDark, 0.8f);
            // 帛边
            for (int x = 0; x < W; x++) for (int k = 0; k < 6; k++) { Blend(baseCols, x, k, Ink, 0.5f); Blend(baseCols, x, H - 1 - k, Ink, 0.5f); }
            for (int y = 0; y < H; y++) for (int k = 0; k < 6; k++) { Blend(baseCols, k, y, Ink, 0.5f); Blend(baseCols, W - 1 - k, y, Ink, 0.5f); }
        }

        // ---------------------------------------------------------------- 势力墨色（随军报变化）
        public void Repaint()
        {
            System.Array.Copy(baseCols, cols, cols.Length);
            float north = K("north"), jx = K("jx"), back = K("jxBack"), qi = K("liuqi"), crack = K("crack"),
                  xu = K("xu"), wan = K("wan"), camp = K("camp"), fall = K("xyFall");

            // 曹：河北、中原，北缘逐封南压；东线合肥
            Blob(cols, 114.0f, Mathf.Lerp(35.4f, 34.3f, north), Mathf.Lerp(1.6f, 2.2f, north), SilkMap.Cao, 0.5f);
            Blob(cols, 117.6f, Mathf.Lerp(35.0f, 34.0f, north), 1.5f, SilkMap.Cao, 0.42f);
            Blob(cols, 117.25f, 31.85f, 0.22f, SilkMap.Cao, 0.5f);
            if (xu > 0.01f) City(cols, 113.85f, 34.03f, true, SilkMap.Cao, 0.9f * xu, 11f, 3.4f);         // 丞相：许城框加重
            if (wan > 0.01f)
            {
                var a = Px(112.53f, 33.0f); var b = Px(112.36f, 32.52f); var f = Px(112.2f, 32.15f);
                Blob(cols, 112.53f, 33.05f, 0.35f * wan, SilkMap.Cao, 0.55f);
                Arrow(cols, a, Vector2.Lerp(a, b, Mathf.Clamp01(wan * 1.4f)), 4f, SilkMap.Cao, 0.8f);  // 确报：出宛
                if (wan > 0.6f) Dashed(cols, b, Vector2.Lerp(b, f, (wan - 0.6f) / 0.4f), 3f, SilkMap.Cao, 0.45f); // 传闻：前锋
            }

            // 荆州：刘表（襄阳）、刘琦（江夏），二子之间一道裂纹
            Blob(cols, 112.3f, 31.1f, 1.15f, SilkMap.Biao, 0.38f * (1f - 0.5f * fall));
            Blob(cols, 112.3f, 32.2f, 0.18f, SilkMap.Bei, 0.65f);                                    // 刘备寄于樊
            Blob(cols, 114.3f, 30.55f, 0.45f * qi, Qi, 0.65f);
            if (crack > 0.01f)
            {
                var a = Px(112.0f, 31.95f); var b = Px(114.3f, 30.55f);
                Dashed(cols, a, Vector2.Lerp(a, b, crack), 2f, InkDark, 0.55f, 5f, 5f);
            }
            if (fall > 0.01f) Blob(cols, 112.0f, 31.95f, 0.45f * fall, InkDark, 0.45f);            // 刘表卒：襄阳墨晕

            // 孙：江东、柴桑行营、鄱阳（周瑜）、黟歙（贺齐）
            Blob(cols, 119.4f, 30.9f, 1.6f, SilkMap.Sun, 0.4f);
            Blob(cols, 116.1f, 29.75f, 0.6f, SilkMap.Sun, 0.42f);
            var py = Px(116.68f, 29.0f) + new Vector2(10f, 0);                                     // 鄱阳小旗
            Line(cols, py, py + new Vector2(0, -16f), 2f, SilkMap.Sun, 0.85f);
            Line(cols, py + new Vector2(0, -16f), py + new Vector2(9f, -12f), 2.4f, SilkMap.Sun, 0.85f);
            Line(cols, py + new Vector2(9f, -12f), py + new Vector2(0, -8f), 2.4f, SilkMap.Sun, 0.85f);
            if (jx > 0.01f)                                                                          // 江夏之役：沿江西推，又退回
            {
                var a = Px(115.98f, 29.7f); var b = Px(114.3f, 30.55f);
                float reach = jx * (1f - 0.65f * back);
                Line(cols, a, Vector2.Lerp(a, b, reach), 9f, SilkMap.Sun, 0.7f);
            }
            if (back > 0.01f) Blob(cols, 114.3f, 30.55f, 0.16f * back, Burn, 0.55f);                // 屠城后撤回：夏口焦痕
            Blob(cols, 118.2f, 29.9f, 0.32f * camp, SilkMap.Sun, 0.8f);

            tex.SetPixels32(cols); tex.Apply(false);
        }

        // ---------------------------------------------------------------- 军报事件
        public void SetEvent(string ev)
        {
            switch (ev)
            {
                case "jiangxia_push": ink["jx"] = 1f; break;
                case "jiangxia_retreat": ink["jxBack"] = 1f; ink["liuqi"] = 1f; ink["crack"] = 1f; break;
                case "north_1": ink["north"] = 0.4f; break;
                case "north_2": ink["north"] = 0.7f; break;
                case "xu_chancellor": ink["north"] = Mathf.Max(K("north"), 0.85f); ink["xu"] = 1f; break;
                case "wan_south": ink["north"] = 1f; ink["wan"] = 1f; break;
                case "danyang_camp": ink["camp"] = 1f; break;
                case "xiangyang_death": ink["xyFall"] = 1f; break;
                case "north_3": ink["north"] = 1f; ink["wan"] = 1f; break;   // 旧存档兼容
            }
        }

        public IEnumerator Animate(string ev, float seconds = 1.6f)
        {
            var from = new Dictionary<string, float>(); foreach (var k in Keys) from[k] = K(k);
            SetEvent(ev);
            var to = new Dictionary<string, float>(); foreach (var k in Keys) to[k] = K(k);
            for (float t = 0; t < seconds; t += Time.deltaTime)
            {
                float a = Mathf.SmoothStep(0, 1, t / seconds);
                foreach (var k in Keys) ink[k] = Mathf.Lerp(from[k], to[k], a);
                Repaint();
                yield return null;
            }
            foreach (var k in Keys) ink[k] = to[k];
            Repaint();
        }

        public void ResetInk() { ink.Clear(); }
    }
}
