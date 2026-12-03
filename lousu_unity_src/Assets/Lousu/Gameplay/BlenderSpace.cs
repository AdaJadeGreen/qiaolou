// 把 Blender 里的坐标换算成 Unity 世界坐标。由「搭建场景」菜单根据几件已知道具的位置求出，存在场景里。
using UnityEngine;

namespace Lousu.Gameplay
{
    public class BlenderSpace : MonoBehaviour
    {
        public Vector3 refBlender;      // 参照点的 Blender 坐标
        public Vector3 refUnity;        // 同一点的 Unity 坐标
        public Vector3 axisX = Vector3.right;   // Blender +X 一米在 Unity 里的向量
        public Vector3 axisY = Vector3.forward; // Blender +Y
        public Vector3 axisZ = Vector3.up;      // Blender +Z

        public Vector3 ToUnity(Vector3 b)
        {
            var d = b - refBlender;
            return refUnity + axisX * d.x + axisY * d.y + axisZ * d.z;
        }

        /// <summary>Unity 世界坐标 → Blender 坐标（ToUnity 的逆）。</summary>
        public Vector3 ToBlender(Vector3 u)
        {
            var m = new Matrix4x4(axisX, axisY, axisZ, new Vector4(0, 0, 0, 1));
            return refBlender + (Vector3)(m.inverse * (u - refUnity));
        }

        public Vector3 DirToUnity(Vector3 b) => (axisX * b.x + axisY * b.y + axisZ * b.z).normalized;

        /// <summary>由三件道具的 Blender 坐标与 Unity 坐标求换算（假定 Blender Z 对应 Unity 的竖直方向）。</summary>
        public static bool Solve(Vector3 bA, Vector3 uA, Vector3 bB, Vector3 uB, Vector3 bC, Vector3 uC,
                                 out Vector3 ax, out Vector3 ay, out Vector3 az)
        {
            ax = Vector3.right; ay = Vector3.forward; az = Vector3.up;
            Vector3 db = bB - bA, dc = bC - bA;
            Vector3 ub = uB - uA, uc = uC - uA;
            float hb = new Vector2(db.x, db.y).magnitude;
            if (hb < 1e-4f) return false;
            // 先由水平距离求比例，竖直轴取 Unity 上方
            Vector3 ubH = new Vector3(ub.x, 0, ub.z);
            float scale = ubH.magnitude / hb;
            az = Vector3.up * scale;
            Vector3 ub2 = ub - az * db.z, uc2 = uc - az * dc.z;
            float det = db.x * dc.y - db.y * dc.x;
            if (Mathf.Abs(det) < 1e-5f) return false;
            // ub2 = db.x*ax + db.y*ay ; uc2 = dc.x*ax + dc.y*ay
            ax = (ub2 * dc.y - uc2 * db.y) / det;
            ay = (uc2 * db.x - ub2 * dc.x) / det;
            return true;
        }
    }
}
