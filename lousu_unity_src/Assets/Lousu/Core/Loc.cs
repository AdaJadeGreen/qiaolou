// 《楼·溯》本地化：中英两套字符串。以后可换 Unity Localization，调用方式不变。
using System;
using UnityEngine;

namespace Lousu.Core
{
    [Serializable]
    public class LocText
    {
        public string zh;
        public string en;
        public override string ToString() => Loc.T(this);
    }

    public static class Loc
    {
        public static string Lang { get; private set; } = "zh";
        public static event Action OnChanged;

        public static void Set(string lang)
        {
            if (lang != "zh" && lang != "en") return;
            Lang = lang;
            PlayerPrefs.SetString("lousu.lang", lang);
            OnChanged?.Invoke();
        }

        public static void LoadPref() { Lang = PlayerPrefs.GetString("lousu.lang", "zh"); }

        public static string T(LocText t)
        {
            if (t == null) return "";
            return Lang == "en" && !string.IsNullOrEmpty(t.en) ? t.en : t.zh;
        }

        public static string T(string zh, string en) => Lang == "en" ? en : zh;
    }
}
