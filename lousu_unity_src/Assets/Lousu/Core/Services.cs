// 《楼·溯》服务层：全部是接口。现在接本地实现；以后换 Steam（Cloud、Inventory、Leaderboards、Lobby），上层不动。
using System;
using System.IO;
using UnityEngine;

namespace Lousu.Core
{
    [Serializable]
    public class SaveMeta
    {
        public int slot;
        public bool used;
        public string chapter;
        public string sceneId;
        public string savedAtUtc;
        public float playSeconds;
    }

    public interface ISaveService
    {
        int SlotLimit { get; }
        SaveMeta[] List();
        bool Save(int slot, GameState s);
        GameState Load(int slot);
    }

    public interface IEntitlementService
    {
        /// <summary>已购的存档扩容数量（Steam Inventory 里的「存档槽」物品数）。</summary>
        int ExtraSaveSlots { get; }
        bool Owns(string itemId);
    }

    public interface IAnalyticsService
    {
        bool Enabled { get; set; }
        void Track(string evt, string detail);
    }

    public interface INetSession
    {
        bool IsOnline { get; }
        bool IsHost { get; }
        void Send(ICommand cmd);
    }

    // ---------------------------------------------------------------- 本地实现
    public class LocalEntitlements : IEntitlementService
    {
        public int ExtraSaveSlots => 0;
        public bool Owns(string itemId) => false;
    }

    public class LocalSaveService : ISaveService
    {
        public const int FreeSlots = 3;
        readonly IEntitlementService ent;
        readonly string dir;

        public LocalSaveService(IEntitlementService ent)
        {
            this.ent = ent;
            dir = Path.Combine(Application.persistentDataPath, "saves");
            Directory.CreateDirectory(dir);
        }

        public int SlotLimit => FreeSlots + Mathf.Max(0, ent.ExtraSaveSlots);
        string PathOf(int slot) => Path.Combine(dir, "slot_" + slot + ".json");

        public SaveMeta[] List()
        {
            var r = new SaveMeta[SlotLimit];
            for (int i = 0; i < r.Length; i++)
            {
                r[i] = new SaveMeta { slot = i + 1 };
                var p = PathOf(i + 1);
                if (!File.Exists(p)) continue;
                try
                {
                    var s = JsonUtility.FromJson<GameState>(File.ReadAllText(p));
                    r[i].used = true; r[i].chapter = s.chapter; r[i].sceneId = s.sceneId;
                    r[i].savedAtUtc = s.savedAtUtc; r[i].playSeconds = s.playSeconds;
                }
                catch (Exception e) { Debug.LogWarning("[楼溯] 存档损坏 " + p + "：" + e.Message); }
            }
            return r;
        }

        public bool Save(int slot, GameState s)
        {
            if (slot < 1 || slot > SlotLimit) return false;
            var c = s.Clone();
            c.savedAtUtc = DateTime.UtcNow.ToString("yyyy-MM-dd HH:mm");
            File.WriteAllText(PathOf(slot), JsonUtility.ToJson(c, true));
            return true;
        }

        public GameState Load(int slot)
        {
            var p = PathOf(slot);
            if (!File.Exists(p)) return null;
            var s = JsonUtility.FromJson<GameState>(File.ReadAllText(p));
            return Migrate(s);
        }

        static GameState Migrate(GameState s)
        {
            // 版本迁移放这里；当前只有 v1。
            if (s.version < GameState.CurrentVersion) s.version = GameState.CurrentVersion;
            return s;
        }
    }

    public class LocalAnalytics : IAnalyticsService
    {
        public bool Enabled { get; set; } = true;
        public void Track(string evt, string detail)
        {
            if (Enabled) Debug.Log("[楼溯·统计] " + evt + " " + detail);
        }
    }

    public class OfflineNetSession : INetSession
    {
        public bool IsOnline => false;
        public bool IsHost => true;
        public void Send(ICommand cmd) { }
    }

    /// <summary>服务注册表：只放服务，不放剧情状态。</summary>
    public static class Services
    {
        public static IEntitlementService Entitlements { get; private set; }
        public static ISaveService Saves { get; private set; }
        public static IAnalyticsService Analytics { get; private set; }
        public static INetSession Net { get; private set; }

        public static void InitLocal()
        {
            if (Saves != null) return;
            Entitlements = new LocalEntitlements();
            Saves = new LocalSaveService(Entitlements);
            Analytics = new LocalAnalytics();
            Net = new OfflineNetSession();
        }
    }
}
