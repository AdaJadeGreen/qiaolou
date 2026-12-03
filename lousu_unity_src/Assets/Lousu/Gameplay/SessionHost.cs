// 场景里持有一局游戏（GameSession）与服务；负责存档、读档、游玩时长。
using Lousu.Core;
using UnityEngine;

namespace Lousu.Gameplay
{
    public class SessionHost : MonoBehaviour
    {
        public GameSession Session { get; private set; }

        void Awake()
        {
            Services.InitLocal();
            Loc.LoadPref();
            Session = new GameSession(new GameState());
            Services.Analytics.Track("session_start", "CH01/Q1");
        }

        void Update() { Session.State.playSeconds += Time.unscaledDeltaTime; }

        public bool Save(int slot)
        {
            bool ok = Services.Saves.Save(slot, Session.State);
            Services.Analytics.Track("save", slot.ToString());
            return ok;
        }

        public bool Load(int slot)
        {
            var s = Services.Saves.Load(slot);
            if (s == null) return false;
            Session.ReplaceState(s);
            Services.Analytics.Track("load", slot.ToString());
            return true;
        }
    }
}
