// 《楼·溯》界面：交互淡提示、字幕、简牍阅读、线索栏、知识卡提示、暂停 / 存读档 / 考据册 / 语言。
// 少用图标；字体取系统中文字体（隶书授权到位后替换）。
using System;
using System.Collections;
using System.Collections.Generic;
using Lousu.Core;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.UI;
using UnityEngine.UI;

namespace Lousu.UI
{
    public static class Fonts
    {
        static Font cjk;
        public static Font Cjk
        {
            get
            {
                if (cjk == null)
                    cjk = Font.CreateDynamicFontFromOSFont(new[] { "Microsoft YaHei", "微软雅黑", "Microsoft YaHei UI", "SimHei", "黑体", "SimSun", "宋体", "DengXian", "等线", "PingFang SC", "Noto Sans CJK SC" }, 32);
                return cjk;
            }
        }
    }

    public class UIRoot : MonoBehaviour
    {
        public Func<int, bool> onSave;
        public Func<int, bool> onLoad;
        public Func<SaveMeta[]> listSaves;
        public Func<int> slotLimit;
        public Func<List<string>> unlockedCards;
        public Func<string, (string title, string body, string tag)> cardText;
        public Action onLanguageChanged;
        public bool Paused { get; private set; }

        Canvas canvas;
        Text prompt, subtitle, speaker, caption, clue, toast, readTitle, readBody, readFoot;
        GameObject readPanel, pausePanel, cardsPanel;
        Image tint;
        Transform pauseList, cardsList;
        Text slotInfo;
        readonly Queue<(string, string, float)> sayQueue = new Queue<(string, string, float)>();
        bool saying;
        public bool Speaking => saying || sayQueue.Count > 0;

        static readonly Color Ink = new Color(0.12f, 0.11f, 0.10f, 1f);
        static readonly Color Paper = new Color(0.93f, 0.90f, 0.82f, 0.96f);

        void Awake()
        {
            if (FindAnyObjectByType<EventSystem>() == null)
            {
                var es = new GameObject("EventSystem", typeof(EventSystem), typeof(InputSystemUIInputModule));
                es.transform.SetParent(transform, false);
            }
            var cgo = new GameObject("Canvas", typeof(Canvas), typeof(CanvasScaler), typeof(GraphicRaycaster));
            cgo.transform.SetParent(transform, false);
            canvas = cgo.GetComponent<Canvas>(); canvas.renderMode = RenderMode.ScreenSpaceOverlay; canvas.sortingOrder = 10;
            var sc = cgo.GetComponent<CanvasScaler>(); sc.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize; sc.referenceResolution = new Vector2(1920, 1080); sc.matchWidthOrHeight = 0.5f;

            tint = MakeImage(canvas.transform, "Tint", new Color(0.95f, 0.75f, 0.45f, 0f), Vector2.zero, Vector2.one, Vector2.zero, Vector2.zero);
            tint.raycastTarget = false;

            var cross = MakeText(canvas.transform, "Cross", "·", 40, TextAnchor.MiddleCenter, new Color(1, 1, 1, 0.55f));
            Place(cross.rectTransform, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(40, 40));

            prompt = MakeText(canvas.transform, "Prompt", "", 28, TextAnchor.MiddleCenter, new Color(1, 1, 1, 0.8f));
            Place(prompt.rectTransform, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(0, -70), new Vector2(900, 50));

            speaker = MakeText(canvas.transform, "Speaker", "", 26, TextAnchor.LowerCenter, new Color(0.95f, 0.85f, 0.6f, 1));
            Place(speaker.rectTransform, new Vector2(0.5f, 0), new Vector2(0.5f, 0), new Vector2(0, 175), new Vector2(1400, 40));
            subtitle = MakeText(canvas.transform, "Subtitle", "", 34, TextAnchor.UpperCenter, Color.white);
            Place(subtitle.rectTransform, new Vector2(0.5f, 0), new Vector2(0.5f, 0), new Vector2(0, 110), new Vector2(1500, 110));
            AddShadow(subtitle); AddShadow(speaker); AddShadow(prompt);

            caption = MakeText(canvas.transform, "Caption", "", 40, TextAnchor.MiddleCenter, new Color(1, 1, 1, 0));
            Place(caption.rectTransform, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(0, 220), new Vector2(1400, 80));
            AddShadow(caption);

            clue = MakeText(canvas.transform, "Clue", "", 24, TextAnchor.UpperLeft, new Color(1, 1, 1, 0.75f));
            Place(clue.rectTransform, new Vector2(0, 1), new Vector2(0, 1), new Vector2(40, -40), new Vector2(700, 200));
            clue.rectTransform.pivot = new Vector2(0, 1); AddShadow(clue);

            toast = MakeText(canvas.transform, "Toast", "", 24, TextAnchor.UpperRight, new Color(0.95f, 0.85f, 0.6f, 0));
            Place(toast.rectTransform, new Vector2(1, 1), new Vector2(1, 1), new Vector2(-40, -40), new Vector2(700, 80));
            toast.rectTransform.pivot = new Vector2(1, 1); AddShadow(toast);

            // 简牍阅读
            readPanel = new GameObject("ReadPanel", typeof(RectTransform));
            readPanel.transform.SetParent(canvas.transform, false);
            var rp = (RectTransform)readPanel.transform; Place(rp, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(0, 40), new Vector2(1100, 520));
            MakeImage(rp, "Bg", Paper, Vector2.zero, Vector2.one, Vector2.zero, Vector2.zero);
            readTitle = MakeText(rp, "Title", "", 34, TextAnchor.UpperCenter, Ink);
            Place(readTitle.rectTransform, new Vector2(0, 1), new Vector2(1, 1), new Vector2(0, -30), new Vector2(-80, 60)); readTitle.rectTransform.pivot = new Vector2(0.5f, 1);
            readBody = MakeText(rp, "Body", "", 36, TextAnchor.MiddleCenter, Ink);
            Place(readBody.rectTransform, new Vector2(0, 0), new Vector2(1, 1), new Vector2(0, 0), new Vector2(-140, -200));
            readFoot = MakeText(rp, "Foot", "", 22, TextAnchor.LowerCenter, new Color(0.35f, 0.3f, 0.25f, 1));
            Place(readFoot.rectTransform, new Vector2(0, 0), new Vector2(1, 0), new Vector2(0, 26), new Vector2(-80, 40)); readFoot.rectTransform.pivot = new Vector2(0.5f, 0);
            readPanel.SetActive(false);

            BuildPause();
            Loc.OnChanged += RefreshStatic;
            LockCursor(true);
        }

        void OnDestroy() { Loc.OnChanged -= RefreshStatic; }

        // ---------------------------------------------------------------- 基础件
        static void Place(RectTransform r, Vector2 aMin, Vector2 aMax, Vector2 pos, Vector2 size)
        {
            r.anchorMin = aMin; r.anchorMax = aMax; r.anchoredPosition = pos; r.sizeDelta = size;
        }

        static Text MakeText(Transform parent, string name, string s, int size, TextAnchor a, Color c)
        {
            var go = new GameObject(name, typeof(RectTransform), typeof(Text));
            go.transform.SetParent(parent, false);
            var t = go.GetComponent<Text>();
            t.font = Fonts.Cjk; t.fontSize = size; t.alignment = a; t.color = c; t.text = s;
            t.horizontalOverflow = HorizontalWrapMode.Wrap; t.verticalOverflow = VerticalWrapMode.Overflow;
            t.raycastTarget = false;
            return t;
        }

        static Image MakeImage(Transform parent, string name, Color c, Vector2 aMin, Vector2 aMax, Vector2 pos, Vector2 size)
        {
            var go = new GameObject(name, typeof(RectTransform), typeof(Image));
            go.transform.SetParent(parent, false);
            var i = go.GetComponent<Image>(); i.color = c;
            Place((RectTransform)go.transform, aMin, aMax, pos, size);
            return i;
        }

        static void AddShadow(Text t)
        {
            var s = t.gameObject.AddComponent<UnityEngine.UI.Shadow>(); s.effectColor = new Color(0, 0, 0, 0.7f); s.effectDistance = new Vector2(2, -2);
        }

        Button MakeButton(Transform parent, string label, Action onClick)
        {
            var go = new GameObject("Btn_" + label, typeof(RectTransform), typeof(Image), typeof(Button), typeof(LayoutElement));
            go.transform.SetParent(parent, false);
            go.GetComponent<Image>().color = new Color(0.2f, 0.18f, 0.16f, 0.85f);
            go.GetComponent<LayoutElement>().preferredHeight = 54;
            var t = MakeText(go.transform, "Label", label, 26, TextAnchor.MiddleCenter, new Color(0.95f, 0.9f, 0.8f));
            Place(t.rectTransform, Vector2.zero, Vector2.one, Vector2.zero, Vector2.zero);
            go.GetComponent<Button>().onClick.AddListener(() => onClick());
            return go.GetComponent<Button>();
        }

        // ---------------------------------------------------------------- 对外接口
        public void ShowPrompt(string s) { prompt.text = s ?? ""; }

        public void Say(string who, string text, float seconds = 0f)
        {
            if (seconds <= 0f) seconds = Mathf.Clamp(1.4f + text.Length * 0.11f, 2.2f, 7.5f);
            sayQueue.Enqueue((who, text, seconds));
            if (!saying) StartCoroutine(SayLoop());
        }

        IEnumerator SayLoop()
        {
            saying = true;
            while (sayQueue.Count > 0)
            {
                var (who, text, sec) = sayQueue.Dequeue();
                speaker.text = who; subtitle.text = text;
                float t = 0;
                while (t < sec)
                {
                    t += Time.unscaledDeltaTime;
                    if (t > 0.4f && Keyboard.current != null && Keyboard.current.spaceKey.wasPressedThisFrame) break;
                    yield return null;
                }
            }
            speaker.text = ""; subtitle.text = ""; saying = false;
        }

        public IEnumerator WaitSpeech() { while (Speaking) yield return null; }

        public void ShowCaption(string s, float seconds = 3.5f) { StartCoroutine(CaptionRoutine(s, seconds)); }

        IEnumerator CaptionRoutine(string s, float seconds)
        {
            caption.text = s;
            for (float t = 0; t < seconds; t += Time.unscaledDeltaTime)
            {
                float a = Mathf.Min(1, t / 0.6f) * Mathf.Min(1, (seconds - t) / 0.6f);
                caption.color = new Color(1, 1, 1, a);
                yield return null;
            }
            caption.color = new Color(1, 1, 1, 0);
        }

        public void SetClue(string s) { clue.text = s ?? ""; }

        public void Toast(string s) { StartCoroutine(ToastRoutine(s)); }

        IEnumerator ToastRoutine(string s)
        {
            toast.text = s;
            for (float t = 0; t < 4f; t += Time.unscaledDeltaTime)
            {
                toast.color = new Color(0.95f, 0.85f, 0.6f, Mathf.Min(1, t / 0.4f) * Mathf.Min(1, (4f - t) / 0.6f));
                yield return null;
            }
            toast.color = new Color(0, 0, 0, 0);
        }

        public void ShowRead(string title, string body, string foot)
        {
            readTitle.text = title; readBody.text = body; readFoot.text = foot; readPanel.SetActive(true);
        }

        public void HideRead() { readPanel.SetActive(false); }

        public IEnumerator Tint(Color c, float to, float seconds)
        {
            float from = tint.color.a;
            for (float t = 0; t < seconds; t += Time.unscaledDeltaTime)
            {
                tint.color = new Color(c.r, c.g, c.b, Mathf.Lerp(from, to, t / seconds));
                yield return null;
            }
            tint.color = new Color(c.r, c.g, c.b, to);
        }

        public static void LockCursor(bool locked)
        {
            Cursor.lockState = locked ? CursorLockMode.Locked : CursorLockMode.None;
            Cursor.visible = !locked;
        }

        // ---------------------------------------------------------------- 暂停菜单
        void BuildPause()
        {
            pausePanel = new GameObject("Pause", typeof(RectTransform), typeof(Image));
            pausePanel.transform.SetParent(canvas.transform, false);
            Place((RectTransform)pausePanel.transform, Vector2.zero, Vector2.one, Vector2.zero, Vector2.zero);
            pausePanel.GetComponent<Image>().color = new Color(0.05f, 0.05f, 0.06f, 0.75f);
            var col = new GameObject("Col", typeof(RectTransform), typeof(VerticalLayoutGroup));
            col.transform.SetParent(pausePanel.transform, false);
            Place((RectTransform)col.transform, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(520, 820));
            var vl = col.GetComponent<VerticalLayoutGroup>(); vl.spacing = 10; vl.childForceExpandHeight = false; vl.childControlHeight = true; vl.childControlWidth = true;
            pauseList = col.transform;

            cardsPanel = new GameObject("Cards", typeof(RectTransform), typeof(Image));
            cardsPanel.transform.SetParent(canvas.transform, false);
            Place((RectTransform)cardsPanel.transform, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(1300, 860));
            cardsPanel.GetComponent<Image>().color = Paper;
            var cc = new GameObject("List", typeof(RectTransform), typeof(VerticalLayoutGroup));
            cc.transform.SetParent(cardsPanel.transform, false);
            Place((RectTransform)cc.transform, Vector2.zero, Vector2.one, Vector2.zero, new Vector2(-80, -80));
            var cl = cc.GetComponent<VerticalLayoutGroup>(); cl.spacing = 14; cl.childForceExpandHeight = false; cl.childControlHeight = true; cl.childControlWidth = true;
            cardsList = cc.transform;
            cardsPanel.SetActive(false);
            pausePanel.SetActive(false);
        }

        void RebuildPause()
        {
            foreach (Transform c in pauseList) Destroy(c.gameObject);
            var title = MakeText(pauseList, "T", Loc.T("暂停", "Paused"), 40, TextAnchor.MiddleCenter, new Color(0.95f, 0.9f, 0.8f));
            title.gameObject.AddComponent<LayoutElement>().preferredHeight = 70;
            MakeButton(pauseList, Loc.T("继续", "Resume"), () => SetPaused(false));
            var metas = listSaves != null ? listSaves() : new SaveMeta[0];
            slotInfo = MakeText(pauseList, "Slots", Loc.T("存档位 ", "Save slots ") + Count(metas) + " / " + (slotLimit != null ? slotLimit() : 3), 22, TextAnchor.MiddleCenter, new Color(0.8f, 0.78f, 0.7f));
            slotInfo.gameObject.AddComponent<LayoutElement>().preferredHeight = 36;
            foreach (var m in metas)
            {
                int slot = m.slot;
                string d = m.used ? (m.chapter + " " + m.sceneId + "  " + m.savedAtUtc) : Loc.T("空", "Empty");
                MakeButton(pauseList, Loc.T("存入 ", "Save to ") + slot + "  ·  " + d, () => { if (onSave != null && onSave(slot)) { Toast(Loc.T("已存档 ", "Saved to slot ") + slot); RebuildPause(); } });
                if (m.used) MakeButton(pauseList, Loc.T("读取 ", "Load ") + slot, () => { if (onLoad != null && onLoad(slot)) { Toast(Loc.T("已读档 ", "Loaded slot ") + slot); SetPaused(false); } });
            }
            var buy = MakeText(pauseList, "Buy", Loc.T("扩容存档位：商店（微交易，待接入）", "More save slots: store (in-game purchase, coming)"), 20, TextAnchor.MiddleCenter, new Color(0.7f, 0.68f, 0.6f));
            buy.gameObject.AddComponent<LayoutElement>().preferredHeight = 32;
            MakeButton(pauseList, Loc.T("考据册", "Notebook"), ShowCards);
            MakeButton(pauseList, Loc.T("语言：中文 / English", "Language: 中文 / English"), () => { Loc.Set(Loc.Lang == "zh" ? "en" : "zh"); onLanguageChanged?.Invoke(); RebuildPause(); });
            MakeButton(pauseList, Loc.T("退出试玩", "Quit"), () =>
            {
#if UNITY_EDITOR
                UnityEditor.EditorApplication.isPlaying = false;
#else
                Application.Quit();
#endif
            });
        }

        static int Count(SaveMeta[] m) { int n = 0; foreach (var x in m) if (x.used) n++; return n; }

        void ShowCards()
        {
            foreach (Transform c in cardsList) Destroy(c.gameObject);
            var head = MakeText(cardsList, "H", Loc.T("考据册（A 正史 · B 裴注 · C 推演 · D 艺术创作）", "Notebook (A history · B Pei's notes · C reconstruction · D artistic)"), 28, TextAnchor.MiddleLeft, Ink);
            head.gameObject.AddComponent<LayoutElement>().preferredHeight = 50;
            var ids = unlockedCards != null ? unlockedCards() : new List<string>();
            if (ids.Count == 0)
            {
                var e = MakeText(cardsList, "E", Loc.T("还没有条目。", "Nothing yet."), 24, TextAnchor.MiddleLeft, Ink);
                e.gameObject.AddComponent<LayoutElement>().preferredHeight = 40;
            }
            foreach (var id in ids)
            {
                var (title, body, tag) = cardText(id);
                var t = MakeText(cardsList, id, "【" + tag + "】" + title + "\n" + body, 22, TextAnchor.UpperLeft, Ink);
                t.gameObject.AddComponent<LayoutElement>().preferredHeight = 110;
            }
            MakeButton(cardsList, Loc.T("返回", "Back"), () => { cardsPanel.SetActive(false); pausePanel.SetActive(true); });
            pausePanel.SetActive(false); cardsPanel.SetActive(true);
        }

        public void SetPaused(bool p)
        {
            Paused = p;
            if (p) RebuildPause(); else cardsPanel.SetActive(false);
            pausePanel.SetActive(p);
            LockCursor(!p);
        }

        void RefreshStatic() { if (Paused) RebuildPause(); }

        void Update()
        {
            var kb = Keyboard.current;
            if (kb != null && kb.escapeKey.wasPressedThisFrame) SetPaused(!Paused);
            if (!Paused && Cursor.lockState != CursorLockMode.Locked && Mouse.current != null && Mouse.current.leftButton.wasPressedThisFrame && !readPanel.activeSelf)
                LockCursor(true);
        }
    }
}
