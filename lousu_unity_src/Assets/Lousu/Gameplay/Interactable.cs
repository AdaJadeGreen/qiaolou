// 可交互物：Interactor 视线命中时出现提示。
using System;
using UnityEngine;

namespace Lousu.Gameplay
{
    public class Interactable : MonoBehaviour
    {
        public string id;                    // 资产编号或物体名
        public InteractKind kind;
        public bool available = true;
        public Func<string> prompt;          // 动态提示文字
        public Vector3 homePos;
        public Quaternion homeRot;

        void Awake() { homePos = transform.position; homeRot = transform.rotation; }
    }
}
