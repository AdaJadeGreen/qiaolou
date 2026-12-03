// 《楼·溯》状态层：只放可序列化的数据，不挂在 GameObject 上。只能经指令（ICommand）修改。
using System;
using System.Collections.Generic;

namespace Lousu.Core
{
    [Serializable]
    public class TokenPlacement
    {
        public string token;
        public string place;
    }

    [Serializable]
    public class GameState
    {
        public const int CurrentVersion = 1;

        public int version = CurrentVersion;
        public string chapter = "CH01";
        public string sceneId = "Q1";
        public int rngSeed = 20800;
        public float playSeconds;
        public string savedAtUtc = "";

        public List<string> flags = new List<string>();          // 例如 "map_open"、"map:jiangxia_push"、"q1_done"
        public List<string> readItems = new List<string>();      // 已读的军报、典籍（物体名）
        public List<TokenPlacement> tokens = new List<TokenPlacement>();
        public List<string> cards = new List<string>();          // 已解锁知识卡编号

        public bool Has(string flag) => flags.Contains(flag);
        public bool HasRead(string item) => readItems.Contains(item);

        public string TokenPlace(string token)
        {
            foreach (var t in tokens) if (t.token == token) return t.place;
            return null;
        }

        public GameState Clone()
        {
            return UnityEngine.JsonUtility.FromJson<GameState>(UnityEngine.JsonUtility.ToJson(this));
        }
    }
}
