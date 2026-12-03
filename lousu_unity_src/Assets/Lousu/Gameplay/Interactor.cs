// 视线检测 + E / 左键交互。
using System;
using UnityEngine;
using UnityEngine.InputSystem;

namespace Lousu.Gameplay
{
    public class Interactor : MonoBehaviour
    {
        public Camera cam;
        public PlayerController player;
        public float reach = 2.3f;
        public Interactable Current { get; private set; }
        public event Action<Interactable> OnInteract;
        /// <summary>手里拿着东西时（木签），按 E 改为「放置」：参数是视线命中点。</summary>
        public Func<Vector3?, bool> placeHandler;
        public Vector3? AimPoint { get; private set; }

        void Update()
        {
            Current = null; AimPoint = null;
            if (cam == null || player == null || player.Locked) return;
            var ray = new Ray(cam.transform.position, cam.transform.forward);
            if (Physics.Raycast(ray, out var hit, reach + (player.thirdPerson ? player.thirdDistance : 0f), ~(1 << 2), QueryTriggerInteraction.Ignore))
            {
                AimPoint = hit.point;
                var it = hit.collider.GetComponentInParent<Interactable>();
                if (it != null && it.available) Current = it;
            }
            var kb = Keyboard.current;
            bool press = (kb != null && kb.eKey.wasPressedThisFrame) || (Mouse.current != null && Mouse.current.leftButton.wasPressedThisFrame && Cursor.lockState == CursorLockMode.Locked);
            if (!press) return;
            if (placeHandler != null) { placeHandler(AimPoint); return; }
            if (Current != null) OnInteract?.Invoke(Current);
        }
    }
}
