// 清理 Unity 里已经被 Blender 端删掉的 FBX（例如柴桑军府旧的「廊下」游廊被「廊庑」取代）。
// 以仓库里每个分组的 fbx 文件夹为准：Assets/CH01_Blender/<分组>/ 里多出来的 .fbx 一律删除。
using System.IO;
using UnityEditor;
using UnityEngine;

namespace Lousu.EditorTools
{
    public static class StaleBlenderAssets
    {
        const string REPO = @"C:\Users\pjwly\3D Objects\qiaolou_本地克隆\楼溯_第1章_巴丘瞭望\02_Blender直接搭建\";
        const string DST = "Assets/CH01_Blender";

        [MenuItem("楼溯/清理已删除的 Blender 资产")]
        public static void CleanMenu() { int n = Clean(); EditorUtility.DisplayDialog("楼溯", "已删除 " + n + " 个过时的 FBX。", "好"); }

        public static int Clean()
        {
            if (!Directory.Exists(DST) || !Directory.Exists(REPO)) return 0;
            int n = 0;
            foreach (var dir in Directory.GetDirectories(DST))
            {
                var group = Path.GetFileName(dir);
                var src = Path.Combine(REPO, group, "fbx");
                if (!Directory.Exists(src)) continue;                       // 仓库里没有这个分组：不动它
                foreach (var f in Directory.GetFiles(dir, "*.fbx"))
                {
                    if (File.Exists(Path.Combine(src, Path.GetFileName(f)))) continue;
                    var asset = f.Replace('\\', '/');
                    if (AssetDatabase.DeleteAsset(asset)) { n++; Debug.Log("[楼溯] 删除过时资产 " + asset); }
                }
            }
            if (n > 0) AssetDatabase.Refresh();
            return n;
        }
    }
}
