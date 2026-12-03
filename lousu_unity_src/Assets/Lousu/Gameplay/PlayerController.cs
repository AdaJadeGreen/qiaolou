// 第一 / 第三人称切换的角色控制。WASD 走动，鼠标看，V 切换视角，Shift 快走。
using UnityEngine;
using UnityEngine.InputSystem;

namespace Lousu.Gameplay
{
    [RequireComponent(typeof(CharacterController))]
    public class PlayerController : MonoBehaviour
    {
        public string playerId = "P1";
        public Camera cam;
        public Transform body;               // 第三人称时可见的身体（占位）
        public float walkSpeed = 1.6f, fastSpeed = 3.2f;
        public float lookSpeed = 0.12f;
        public float eyeHeight = 1.55f;
        public float thirdDistance = 2.4f;
        public bool thirdPerson;

        /// <summary>阅读、演出、菜单时锁住移动与视角。</summary>
        public int lockCount;
        public bool Locked => lockCount > 0;

        CharacterController cc;
        float yaw, pitch, vy;

        void Awake()
        {
            cc = GetComponent<CharacterController>();
            yaw = transform.eulerAngles.y;
        }

        public void Face(Vector3 worldTarget)
        {
            var d = worldTarget - (transform.position + Vector3.up * eyeHeight);
            yaw = Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg;
            pitch = -Mathf.Atan2(d.y, new Vector2(d.x, d.z).magnitude) * Mathf.Rad2Deg;
            transform.rotation = Quaternion.Euler(0, yaw, 0);
            UpdateCamera();
        }

        public void Teleport(Vector3 pos)
        {
            cc.enabled = false; transform.position = pos; cc.enabled = true; vy = 0;
        }

        void Update()
        {
            var kb = Keyboard.current; var ms = Mouse.current;
            if (kb == null) return;
            if (!Locked)
            {
                if (ms != null && Cursor.lockState == CursorLockMode.Locked)
                {
                    var d = ms.delta.ReadValue();
                    yaw += d.x * lookSpeed;
                    pitch = Mathf.Clamp(pitch - d.y * lookSpeed, -80f, 80f);
                }
                if (kb.vKey.wasPressedThisFrame) thirdPerson = !thirdPerson;
                Vector3 mv = Vector3.zero;
                if (kb.wKey.isPressed) mv += Vector3.forward;
                if (kb.sKey.isPressed) mv += Vector3.back;
                if (kb.aKey.isPressed) mv += Vector3.left;
                if (kb.dKey.isPressed) mv += Vector3.right;
                float sp = kb.leftShiftKey.isPressed ? fastSpeed : walkSpeed;
                transform.rotation = Quaternion.Euler(0, yaw, 0);
                Vector3 v = transform.TransformDirection(mv.normalized) * sp;
                vy = cc.isGrounded ? -1f : vy - 9.8f * Time.deltaTime;
                v.y = vy;
                cc.Move(v * Time.deltaTime);
            }
            UpdateCamera();
        }

        void UpdateCamera()
        {
            if (cam == null) return;
            var eye = transform.position + Vector3.up * eyeHeight;
            var rot = Quaternion.Euler(pitch, yaw, 0);
            if (thirdPerson)
            {
                var want = eye - rot * Vector3.forward * thirdDistance + Vector3.up * 0.2f;
                if (Physics.Linecast(eye, want, out var hit, ~(1 << 2), QueryTriggerInteraction.Ignore)) want = hit.point + hit.normal * 0.1f;
                cam.transform.SetPositionAndRotation(want, rot);
            }
            else cam.transform.SetPositionAndRotation(eye, rot);
            if (body) body.gameObject.SetActive(thirdPerson);
        }
    }
}
