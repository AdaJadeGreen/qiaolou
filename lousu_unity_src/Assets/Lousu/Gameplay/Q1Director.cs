// 第一幕「孙权案前」（建安十三年秋八月）流程：展开帛图 → 依次读七封军报（帛图墨色随之变化；第一封后进入回忆）
// → 五枚木签按军报放上帛图 → 军吏送来襄阳急报（刘表卒，刘表签倒下）→ 出书斋沿廊下到江岸。
// 典籍可随时从书笥取读（可选）。
// 所有状态改动都走指令（GameSession.Execute），读档时由 ApplyState 重建画面。
using System.Collections;
using System.Collections.Generic;
using Lousu.Content;
using Lousu.Core;
using Lousu.UI;
using UnityEngine;

namespace Lousu.Gameplay
{
    public class Q1Director : MonoBehaviour
    {
        public SessionHost host;
        public UIRoot ui;
        public PlayerController player;
        public Interactor interactor;
        public BlenderSpace space;

        Q1Content c;
        GameSession S => host.Session;
        readonly Dictionary<string, Transform> objs = new Dictionary<string, Transform>();
        readonly Dictionary<string, Interactable> its = new Dictionary<string, Interactable>();
        SilkMap map;
        bool busy;
        Transform held; TokenDef heldDef;
        Vector3 riverbank;

        void Start()
        {
            c = Q1Content.Load();
            if (c == null || space == null) { Debug.LogError("[楼溯] 第一幕缺少内容数据或坐标换算"); enabled = false; return; }
            foreach (var t in FindObjectsByType<Transform>(FindObjectsInactive.Include))
                if (t.name.StartsWith("Q1_") && !objs.ContainsKey(t.name)) objs[t.name] = t;
            // 新增的军报、木签若还没有模型（Blender 未重新导出），先复制一件同类物体顶替
            foreach (var d in c.dispatches) EnsureObject(d.@object, d.cloneOf, d.cloneOffset, null, null);
            foreach (var t in c.tokens) EnsureObject(t.@object, t.cloneOf, t.cloneOffset, t.tint, t.tintMat);

            // 帛图
            var open = Obj("Q1_帛图_展开");
            if (open != null)
            {
                open.gameObject.SetActive(true);
                map = open.gameObject.AddComponent<SilkMap>();
                map.Init(c, space, open.GetComponentInChildren<Renderer>());
                map.BuildLabels();
            }
            if (Obj("Q1_典籍_展开")) Obj("Q1_典籍_展开").gameObject.SetActive(false);

            // 可交互物
            Make("Q1_帛图_半卷", InteractKind.OpenMap, () => Loc.T("展开帛图", "Unroll the silk map"));
            foreach (var d in c.dispatches) { var dd = d; Make(d.@object, InteractKind.Read, () => { var n = NextDispatch(); return n == null ? "" : Loc.T("读", "Read: ") + Loc.T(n.title); }); }
            foreach (var t in c.tokens) { var tt = t; Make(t.@object, InteractKind.Token, () => Loc.T("拿起木签：", "Take tally: ") + Loc.T(tt.label)); }
            foreach (var k in c.classics) { var kk = k; Make(k.@object, InteractKind.Classic, () => Loc.T("取读", "Read: ") + Loc.T(kk.title)); }

            interactor.OnInteract += OnInteract;
            S.OnStateReplaced += ApplyState;
            ui.onSave = host.Save; ui.onLoad = host.Load;
            ui.listSaves = () => Services.Saves.List(); ui.slotLimit = () => Services.Saves.SlotLimit;
            ui.unlockedCards = () => S.State.cards;
            ui.cardText = id => { var cd = c.Card(id); return cd == null ? (id, "", "") : (Loc.T(cd.title), Loc.T(cd.body), cd.tag); };
            ui.onLanguageChanged = () => { if (map) map.BuildLabels(); RefreshClue(); };

            riverbank = space.ToUnity(c.riverbankB.ToVector3());
            var sp = space.ToUnity(c.spawn.pos.ToVector3());
            player.Teleport(sp + Vector3.up * 0.05f);
            player.Face(space.ToUnity(c.spawn.lookAt.ToVector3()));

            ApplyState();
            if (!S.State.Has("intro")) StartCoroutine(Intro());
        }

        Transform Obj(string n) => objs.TryGetValue(n, out var t) ? t : null;

        void EnsureObject(string name, string cloneOf, V3 offset, string tint, string tintMat)
        {
            if (Obj(name) != null || string.IsNullOrEmpty(cloneOf)) return;
            var src = Obj(cloneOf);
            if (src == null) { Debug.LogWarning("[楼溯] 无法复制 " + cloneOf + " 来顶替 " + name); return; }
            var go = Instantiate(src.gameObject, src.parent);
            go.name = name;
            var off = offset != null ? offset.ToVector3() : Vector3.zero;
            go.transform.SetPositionAndRotation(space.ToUnity(space.ToBlender(src.position) + off), src.rotation);
            if (!string.IsNullOrEmpty(tint) && ColorUtility.TryParseHtmlString(tint, out var col))
                foreach (var r in go.GetComponentsInChildren<Renderer>())
                {
                    var mats = r.materials;
                    foreach (var m in mats)
                        if (string.IsNullOrEmpty(tintMat) || m.name.Contains(tintMat)) { m.SetColor("_BaseColor", col); m.color = col; }
                    r.materials = mats;
                }
            objs[name] = go.transform;
            Debug.Log("[楼溯] 临时复制 " + cloneOf + " → " + name + "（Blender 重新导出后会换成正式模型）");
        }

        void Make(string name, InteractKind kind, System.Func<string> prompt)
        {
            var t = Obj(name);
            if (t == null) { Debug.LogWarning("[楼溯] 场景里没有 " + name); return; }
            if (t.GetComponentInChildren<Collider>() == null)
                foreach (var mf in t.GetComponentsInChildren<MeshFilter>()) { var mc = mf.gameObject.AddComponent<MeshCollider>(); mc.sharedMesh = mf.sharedMesh; }
            var it = t.gameObject.AddComponent<Interactable>();
            it.id = name; it.kind = kind; it.prompt = prompt;
            its[name] = it;
        }

        // ---------------------------------------------------------------- 状态 → 画面
        void ApplyState()
        {
            var st = S.State;
            bool mapOpen = st.Has("map_open");
            if (Obj("Q1_帛图_半卷")) Obj("Q1_帛图_半卷").gameObject.SetActive(!mapOpen);
            if (Obj("Q1_帛图_展开")) Obj("Q1_帛图_展开").gameObject.SetActive(mapOpen);
            if (map)
            {
                map.ResetInk();
                foreach (var f in st.flags) if (f.StartsWith("map:")) map.SetEvent(f.Substring(4));
                map.Repaint();
            }
            foreach (var t in c.tokens)
            {
                var tr = Obj(t.@object); if (tr == null) continue;
                var it = its.ContainsKey(t.@object) ? its[t.@object] : null;
                string place = st.TokenPlace(t.@object);
                if (place != null && map)
                {
                    tr.position = map.PlaceWorld(place); tr.rotation = Quaternion.LookRotation(Flat(player.transform.position - tr.position), Vector3.up);
                    if (Fallen(t.@object)) tr.SetPositionAndRotation(FallPose(tr).pos, FallPose(tr).rot);
                }
                else if (it) { tr.SetPositionAndRotation(it.homePos, it.homeRot); }
            }
            foreach (var d in c.dispatches)                                   // 急报：摆完木签才送到
                if (d.late && Obj(d.@object)) Obj(d.@object).gameObject.SetActive(AllPlaced || st.HasRead(d.@object));
            UpdateAvailability();
            RefreshClue();
        }

        static Vector3 Flat(Vector3 v) { v.y = 0; return v.sqrMagnitude < 1e-4f ? Vector3.forward : v; }

        DispatchDef NextDispatch()
        {
            foreach (var d in c.dispatches) if (!d.late && !S.State.HasRead(d.@object)) return d;
            if (!AllPlaced) return null;
            foreach (var d in c.dispatches) if (d.late && !S.State.HasRead(d.@object)) return d;
            return null;
        }

        int EarlyCount() { int n = 0; foreach (var d in c.dispatches) if (!d.late) n++; return n; }
        int ReadCount() { int n = 0; foreach (var d in c.dispatches) if (!d.late && S.State.HasRead(d.@object)) n++; return n; }
        int PlacedCount() { int n = 0; foreach (var t in c.tokens) if (S.State.TokenPlace(t.@object) == t.target) n++; return n; }
        bool AllRead => ReadCount() == EarlyCount();
        bool AllPlaced => PlacedCount() == c.tokens.Length;
        bool LateDone { get { foreach (var d in c.dispatches) if (d.late && !S.State.HasRead(d.@object)) return false; return true; } }

        bool Fallen(string token)
        {
            foreach (var d in c.dispatches) if (d.fallToken == token && S.State.HasRead(d.@object)) return true;
            return false;
        }

        static (Vector3 pos, Quaternion rot) FallPose(Transform tr)
        {
            var side = tr.right; side.y = 0; side = side.sqrMagnitude < 1e-4f ? Vector3.right : side.normalized;
            return (tr.position + side * 0.1f + Vector3.up * 0.006f, Quaternion.AngleAxis(88f, tr.forward) * tr.rotation);
        }

        void UpdateAvailability()
        {
            var st = S.State;
            if (its.TryGetValue("Q1_帛图_半卷", out var m)) m.available = !st.Has("map_open");
            foreach (var d in c.dispatches)
            {
                if (!its.TryGetValue(d.@object, out var it)) continue;
                it.available = st.Has("map_open") && NextDispatch() != null;   // 整堆都可点（已读的放回堆上会挡住下面的），实际读的是顺序上的下一封
            }
            foreach (var t in c.tokens)
                if (its.TryGetValue(t.@object, out var it)) it.available = AllRead && st.TokenPlace(t.@object) != t.target && held == null;
            foreach (var k in c.classics)
                if (its.TryGetValue(k.@object, out var it)) it.available = true;
        }

        void RefreshClue()
        {
            var st = S.State; string s;
            if (!st.Has("map_open")) s = Line("m_unroll");
            else if (!AllRead) s = Loc.T("案角军报：已读 ", "Reports read: ") + ReadCount() + " / " + EarlyCount();
            else if (!AllPlaced) s = Line("m_tokens") + "  (" + PlacedCount() + " / " + c.tokens.Length + ")";
            else if (!LateDone) s = Line("m_urgent_clue");
            else if (!st.Has("q1_done")) s = Line("m_goout");
            else s = Loc.T("第一幕已完成。", "Act I complete.");
            ui.SetClue(s);
        }

        string Line(string id) { var l = c.Line(id); return l == null ? id : Loc.T(l.zh, l.en); }

        void SayLine(string id)
        {
            var l = c.Line(id); if (l == null) return;
            ui.Say(Q1Content.SpeakerLabel(l.speaker), Loc.T(l.zh, l.en));
        }

        // ---------------------------------------------------------------- 输入
        void Update()
        {
            if (ui.Paused) { player.lockCount = Mathf.Max(player.lockCount, 1); return; }
            if (!busy && player.lockCount > 0 && !ui.Paused) player.lockCount = 0;
            var cur = interactor.Current;
            if (held != null) ui.ShowPrompt(Loc.T("对准帛图上的位置，按 E 放下", "Aim at a place on the map and press E"));
            else ui.ShowPrompt(cur != null && !busy && cur.prompt != null ? "E  " + cur.prompt() : "");
            if (held != null) FollowHand();
            if (!busy && AllPlaced && LateDone && !S.State.Has("q1_done") && Vector3.Distance(player.transform.position, riverbank) < 9f)
                StartCoroutine(Riverbank());
        }

        void OnInteract(Interactable it)
        {
            if (busy || ui.Paused) return;
            switch (it.kind)
            {
                case InteractKind.OpenMap: OpenMap(); break;
                case InteractKind.Read: StartCoroutine(ReadDispatch(NextDispatch())); break;   // 点军报堆任一封，都按顺序读下一封
                case InteractKind.Token: PickToken(it); break;
                case InteractKind.Classic: StartCoroutine(ReadClassic(System.Array.Find(c.classics, k => k.@object == it.id))); break;
            }
        }

        IEnumerator Intro()
        {
            busy = true; player.lockCount = 1;
            ui.ShowCaption(Loc.T(c.caption), 4f);
            yield return new WaitForSeconds(1.2f);
            ui.ShowCaption(Loc.T(c.title), 3f);
            S.Execute(new SetFlagCmd("intro"));
            busy = false; player.lockCount = 0;
        }

        void OpenMap()
        {
            S.Execute(new SetFlagCmd("map_open"));
            ApplyState();
            if (c.map.southUp)                                               // 第一次看帛图：上南下北
            {
                SayLine("m_southup");
                if (S.Execute(new UnlockCardCmd("KC-Q1-08"))) ui.Toast(Loc.T("考据册新增：", "Notebook: ") + Loc.T(c.Card("KC-Q1-08").title));
            }
            Services.Analytics.Track("q1_map_open", "");
        }

        IEnumerator ReadDispatch(DispatchDef d)
        {
            if (d == null) yield break;
            busy = true; player.lockCount = 1;
            var tr = Obj(d.@object); var it = its[d.@object];
            yield return MoveTo(tr, HandPose(0.45f), 0.35f);
            ui.ShowRead(Loc.T(d.title), Loc.T(d.text), Loc.T("（军吏读）按 E 放回", "(read aloud by the clerk) Press E to put it back"));
            ui.Say(Q1Content.SpeakerLabel("军吏"), Loc.T(d.text));
            yield return null;
            while (!PressedE()) yield return null;
            ui.HideRead();
            yield return MoveTo(tr, (it.homePos, it.homeRot), 0.3f);
            S.Execute(new ReadItemCmd(d.@object));
            if (!string.IsNullOrEmpty(d.card) && S.Execute(new UnlockCardCmd(d.card))) ui.Toast(Loc.T("考据册新增：", "Notebook: ") + Loc.T(c.Card(d.card).title));
            if (!string.IsNullOrEmpty(d.mapEvent) && map)
            {
                S.Execute(new SetFlagCmd("map:" + d.mapEvent));
                yield return map.Animate(d.mapEvent);
            }
            if (!string.IsNullOrEmpty(d.fallToken) && Obj(d.fallToken) && S.State.TokenPlace(d.fallToken) != null)
                yield return MoveTo(Obj(d.fallToken), FallPose(Obj(d.fallToken)), 0.6f);     // 木签倒下
            foreach (var id in d.after) SayLine(id);
            yield return ui.WaitSpeech();
            if (d.flashback) yield return Flashback();
            Services.Analytics.Track("q1_read", d.id);
            UpdateAvailability(); RefreshClue();
            if (AllRead && !d.late)
            {
                SayLine("m_tokens");
                yield return ui.WaitSpeech();
            }
            if (d.late && LateDone) { SayLine("m_goout"); yield return ui.WaitSpeech(); }
            busy = false; player.lockCount = 0;
        }

        IEnumerator Flashback()
        {
            var warm = new Color(0.95f, 0.78f, 0.5f);
            yield return ui.Tint(warm, 0.55f, 1.2f);
            ui.ShowCaption(Line("fb_cap"), 3.5f);
            yield return new WaitForSeconds(1.5f);
            foreach (var id in new[] { "fb_1", "fb_2", "fb_3", "fb_4", "fb_5", "fb_6", "fb_7" }) SayLine(id);
            yield return ui.WaitSpeech();
            ui.Toast(Line("fb_note"));
            if (S.Execute(new UnlockCardCmd("KC-Q1-07"))) ui.Toast(Loc.T("考据册新增：", "Notebook: ") + Loc.T(c.Card("KC-Q1-07").title));
            yield return ui.Tint(warm, 0f, 1.2f);
        }

        IEnumerator ReadClassic(ClassicDef k)
        {
            if (k == null) yield break;
            busy = true; player.lockCount = 1;
            var tr = Obj(k.@object); var it = its[k.@object];
            var openRoll = Obj("Q1_典籍_展开");
            yield return MoveTo(tr, HandPose(0.4f), 0.35f);
            ui.ShowRead(Loc.T(k.title), Loc.T(k.text), Loc.T("按 E 卷起放回", "Press E to roll it up"));
            while (!PressedE()) yield return null;
            ui.HideRead();
            yield return MoveTo(tr, (it.homePos, it.homeRot), 0.3f);
            S.Execute(new ReadItemCmd(k.@object));
            foreach (var id in k.after) SayLine(id);
            yield return ui.WaitSpeech();
            if (!string.IsNullOrEmpty(k.card) && S.Execute(new UnlockCardCmd(k.card))) ui.Toast(Loc.T("考据册新增：", "Notebook: ") + Loc.T(c.Card(k.card).title));
            if (openRoll) openRoll.gameObject.SetActive(false);
            Services.Analytics.Track("q1_classic", k.@object);
            busy = false; player.lockCount = 0;
        }

        // ---------------------------------------------------------------- 木签
        void PickToken(Interactable it)
        {
            held = it.transform; heldDef = System.Array.Find(c.tokens, t => t.@object == it.id);
            foreach (var col in held.GetComponentsInChildren<Collider>()) col.enabled = false;   // 拿在手里时不挡视线
            foreach (var x in its.Values) if (x.kind == InteractKind.Token) x.available = false;
            interactor.placeHandler = TryPlace;
        }

        void FollowHand()
        {
            var (p, r) = HandPose(0.38f);
            var aim = interactor.AimPoint;
            if (aim.HasValue && map != null && Vector3.Distance(aim.Value, map.transform.position) < 1.2f)
            {
                p = aim.Value + Vector3.up * 0.06f;
                r = Quaternion.LookRotation(Flat(player.transform.position - p), Vector3.up);
            }
            held.SetPositionAndRotation(Vector3.Lerp(held.position, p, 0.35f), Quaternion.Slerp(held.rotation, r, 0.35f));
        }

        bool TryPlace(Vector3? aim)
        {
            if (held == null) { interactor.placeHandler = null; return false; }
            var tr = held; var def = heldDef; var it = its[def.@object];
            held = null; heldDef = null; interactor.placeHandler = null;
            foreach (var col in tr.GetComponentsInChildren<Collider>()) col.enabled = true;
            PlaceDef near = aim.HasValue && map ? map.Nearest(aim.Value, 0.09f) : null;
            if (near != null && near.id == def.target)
            {
                S.Execute(new PlaceTokenCmd(def.@object, near.id));
                StartCoroutine(PlacedRoutine(tr, map.PlaceWorld(near.id)));
            }
            else
            {
                StartCoroutine(MoveTo(tr, (it.homePos, it.homeRot), 0.5f));          // 放错：滑回签筒
                Services.Analytics.Track("q1_token_wrong", def.@object + "@" + (near != null ? near.id : "none"));
                UpdateAvailability();
            }
            return true;
        }

        IEnumerator PlacedRoutine(Transform tr, Vector3 pos)
        {
            busy = true;
            yield return MoveTo(tr, (pos, Quaternion.LookRotation(Flat(player.transform.position - pos), Vector3.up)), 0.25f);
            UpdateAvailability(); RefreshClue();
            if (AllPlaced)
            {
                SayLine("m_place1"); SayLine("m_place2");
                yield return ui.WaitSpeech();
                if (!LateDone)                                                   // 军吏送来襄阳急报
                {
                    yield return new WaitForSeconds(0.8f);
                    ApplyState();
                    SayLine("m_urgent");
                    yield return ui.WaitSpeech();
                }
                else SayLine("m_goout");
                RefreshClue();
            }
            busy = false;
        }

        // ---------------------------------------------------------------- 场1-4 江岸
        IEnumerator Riverbank()
        {
            busy = true;
            S.Execute(new SetFlagCmd("q1_done"));
            ui.ShowCaption(Line("rb_cap"), 3.5f);
            yield return new WaitForSeconds(1.5f);
            SayLine("rb_1"); SayLine("rb_2"); SayLine("rb_3");
            yield return ui.WaitSpeech();
            ui.ShowCaption(Line("end"), 4f);
            Services.Analytics.Track("q1_done", ((int)S.State.playSeconds).ToString());
            RefreshClue();
            busy = false;
        }

        // ---------------------------------------------------------------- 工具
        (Vector3, Quaternion) HandPose(float dist)
        {
            var cam = player.cam.transform;
            var p = cam.position + cam.forward * dist - cam.up * 0.08f;
            var r = Quaternion.LookRotation(-cam.up, cam.forward) * Quaternion.Euler(0, 0, 90);
            return (p, r);
        }

        IEnumerator MoveTo(Transform tr, (Vector3 pos, Quaternion rot) to, float seconds)
        {
            Vector3 p0 = tr.position; Quaternion r0 = tr.rotation;
            for (float t = 0; t < seconds; t += Time.deltaTime)
            {
                float k = Mathf.SmoothStep(0, 1, t / seconds);
                tr.SetPositionAndRotation(Vector3.Lerp(p0, to.pos, k), Quaternion.Slerp(r0, to.rot, k));
                yield return null;
            }
            tr.SetPositionAndRotation(to.pos, to.rot);
        }

        static bool PressedE()
        {
            var kb = UnityEngine.InputSystem.Keyboard.current;
            return kb != null && kb.eKey.wasPressedThisFrame;
        }
    }
}
