// 菜单「楼溯 → 搭建第一幕 孙权案前」：用已导入的柴桑军府与案前道具 FBX 生成可玩场景。
using System.IO;
using Lousu.Gameplay;
using Lousu.UI;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;

namespace Lousu.EditorTools
{
    public static class Q1SceneBuilder
    {
        const string ARC08 = "Assets/CH01_Blender/14_柴桑军府";
        const string Q1 = "Assets/CH01_Blender/21_第一幕_孙权案前";
        const string SCENE = "Assets/Scenes/CH01_Q1_孙权案前.unity";

        // 三件道具在 Blender 里的位置（与 build_ch1_q1_desk.py 一致），用来求坐标换算
        static readonly (string name, Vector3 b)[] REFS =
        {
            ("Q1_帛图_半卷", new Vector3(17.4f, 3.0f, 1.145f)),
            ("Q1_书笥", new Vector3(15.85f, 4.25f, 0.84f)),
            ("Q1_签筒", new Vector3(16.7f, 2.5f, 1.145f)),
        };

        [MenuItem("楼溯/搭建第一幕 孙权案前")]
        public static void Build()
        {
            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            if (!Directory.Exists(ARC08) || !Directory.Exists(Q1))
            {
                if (EditorUtility.DisplayDialog("楼溯", "还没有导入柴桑军府或案前道具，先导入吗？", "导入", "取消")) LousuCH01Importer.CopyAll();
                else return;
            }
            StaleBlenderAssets.Clean();                                        // 先删掉 Blender 端已经不存在的旧件（如旧游廊）
            // 案前道具需要运行时读网格（帛图按经纬度重算 UV）：打开 Read/Write
            foreach (var path in Directory.GetFiles(Q1, "*.fbx"))
            {
                var mi = AssetImporter.GetAtPath(path.Replace('\\', '/')) as ModelImporter;
                if (mi != null && !mi.isReadable) { mi.isReadable = true; mi.SaveAndReimport(); }
            }
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);

            // ---- 环境：柴桑军府（不含厅堂状态件）+ 案前道具，同一原点
            var env = new GameObject("柴桑军府");
            foreach (var path in Directory.GetFiles(ARC08, "*.fbx"))
                Inst(path.Replace('\\', '/'), env.transform);
            var props = new GameObject("第一幕_案前道具");
            foreach (var path in Directory.GetFiles(Q1, "*.fbx"))
                Inst(path.Replace('\\', '/'), props.transform);
            foreach (var mf in env.GetComponentsInChildren<MeshFilter>(true))
                if (mf.GetComponent<Collider>() == null) mf.gameObject.AddComponent<MeshCollider>().sharedMesh = mf.sharedMesh;
            foreach (var mf in props.GetComponentsInChildren<MeshFilter>(true))
                if (mf.GetComponent<Collider>() == null) mf.gameObject.AddComponent<MeshCollider>().sharedMesh = mf.sharedMesh;

            // ---- 坐标换算
            var spaceGo = new GameObject("BlenderSpace");
            var space = spaceGo.AddComponent<BlenderSpace>();
            Transform a = Find(props, REFS[0].name), b = Find(props, REFS[1].name), c = Find(props, REFS[2].name);
            if (a && b && c && BlenderSpace.Solve(REFS[0].b, a.position, REFS[1].b, b.position, REFS[2].b, c.position, out var ax, out var ay, out var az))
            {
                space.refBlender = REFS[0].b; space.refUnity = a.position; space.axisX = ax; space.axisY = ay; space.axisZ = az;
                Debug.Log("[楼溯] 坐标换算 X→" + ax + " Y→" + ay + " Z→" + az);
            }
            else Debug.LogError("[楼溯] 找不到参照道具，坐标换算失败");

            // ---- 光照与雾：清晨，冷光自东南窗入
            var sun = new GameObject("晨光").AddComponent<Light>();
            sun.type = LightType.Directional; sun.color = new Color(0.86f, 0.9f, 1f); sun.intensity = 1.3f; sun.shadows = LightShadows.Soft;
            sun.transform.rotation = Quaternion.LookRotation(space.DirToUnity(new Vector3(-0.8f, 0.55f, -0.45f)), Vector3.up);
            RenderSettings.ambientMode = AmbientMode.Trilight;
            RenderSettings.ambientSkyColor = new Color(0.62f, 0.66f, 0.72f);
            RenderSettings.ambientEquatorColor = new Color(0.5f, 0.5f, 0.52f);
            RenderSettings.ambientGroundColor = new Color(0.28f, 0.26f, 0.24f);
            RenderSettings.fog = true; RenderSettings.fogMode = FogMode.ExponentialSquared;
            RenderSettings.fogColor = new Color(0.74f, 0.77f, 0.8f); RenderSettings.fogDensity = 0.018f;

            // ---- 玩家
            var player = new GameObject("Player");
            player.layer = 2;                                       // Ignore Raycast：视线检测不打到自己
            var cc = player.AddComponent<CharacterController>();
            cc.height = 1.7f; cc.radius = 0.25f; cc.center = new Vector3(0, 0.85f, 0); cc.stepOffset = 0.35f; cc.slopeLimit = 50;
            var pc = player.AddComponent<PlayerController>();
            var camGo = new GameObject("Main Camera"); camGo.tag = "MainCamera";
            camGo.transform.SetParent(player.transform, false);
            var cam = camGo.AddComponent<Camera>(); cam.nearClipPlane = 0.03f; cam.farClipPlane = 1500; cam.fieldOfView = 60;
            cam.clearFlags = CameraClearFlags.SolidColor; cam.backgroundColor = new Color(0.74f, 0.77f, 0.8f);
            camGo.AddComponent<AudioListener>();
            var body = GameObject.CreatePrimitive(PrimitiveType.Capsule);
            Object.DestroyImmediate(body.GetComponent<Collider>());
            body.name = "Body(第三人称占位)"; body.layer = 2;
            body.transform.SetParent(player.transform, false); body.transform.localPosition = new Vector3(0, 0.85f, 0); body.transform.localScale = new Vector3(0.5f, 0.85f, 0.5f);
            body.SetActive(false);
            pc.cam = cam; pc.body = body.transform;
            var inter = camGo.AddComponent<Interactor>(); inter.cam = cam; inter.player = pc;

            // ---- 系统
            var sys = new GameObject("Systems");
            var host = sys.AddComponent<SessionHost>();
            var ui = sys.AddComponent<UIRoot>();
            var dir = sys.AddComponent<Q1Director>();
            dir.host = host; dir.ui = ui; dir.player = pc; dir.interactor = inter; dir.space = space;
            if (a) { player.transform.position = a.position + Vector3.up * 0.2f; }

            Directory.CreateDirectory("Assets/Scenes");
            EditorSceneManager.SaveScene(scene, SCENE);
            var list = new System.Collections.Generic.List<EditorBuildSettingsScene>(EditorBuildSettings.scenes);
            if (!list.Exists(s => s.path == SCENE)) { list.Insert(0, new EditorBuildSettingsScene(SCENE, true)); EditorBuildSettings.scenes = list.ToArray(); }
            Debug.Log("[楼溯] 第一幕场景已生成：" + SCENE + "。按 Play 试玩：WASD 走、鼠标看、E 交互、V 切视角、Space 跳过字幕、Esc 暂停 / 存读档。");
        }

        static void Inst(string path, Transform parent)
        {
            var asset = AssetDatabase.LoadAssetAtPath<GameObject>(path);
            if (asset == null) return;
            var go = (GameObject)PrefabUtility.InstantiatePrefab(asset, parent);
            go.transform.localPosition = Vector3.zero;
            LousuCH01Importer.HideStates(go);
        }

        static Transform Find(GameObject root, string name)
        {
            foreach (var t in root.GetComponentsInChildren<Transform>(true)) if (t.name == name) return t;
            return null;
        }
    }
}
