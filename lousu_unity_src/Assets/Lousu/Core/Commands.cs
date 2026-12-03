// 《楼·溯》指令：每个玩家动作是一条可序列化的指令（谁、做了什么、对哪个编号）。
// 单机时本地直接执行；联机时先发给主机再广播（INetSession），上层代码不变。
using System;
using System.Collections.Generic;
using UnityEngine;

namespace Lousu.Core
{
    public interface ICommand
    {
        string PlayerId { get; }
        string Kind { get; }
        /// <summary>修改状态；返回 false 表示指令无效（状态不变、不发事件）。</summary>
        bool Apply(GameState s);
    }

    [Serializable]
    public abstract class CommandBase : ICommand
    {
        public string playerId = "P1";
        public string PlayerId => playerId;
        public abstract string Kind { get; }
        public abstract bool Apply(GameState s);
    }

    [Serializable]
    public class SetFlagCmd : CommandBase
    {
        public string flag;
        public SetFlagCmd(string flag) { this.flag = flag; }
        public override string Kind => "SetFlag";
        public override bool Apply(GameState s)
        {
            if (s.flags.Contains(flag)) return false;
            s.flags.Add(flag);
            return true;
        }
    }

    [Serializable]
    public class ReadItemCmd : CommandBase
    {
        public string item;
        public ReadItemCmd(string item) { this.item = item; }
        public override string Kind => "ReadItem";
        public override bool Apply(GameState s)
        {
            if (s.readItems.Contains(item)) return false;
            s.readItems.Add(item);
            return true;
        }
    }

    [Serializable]
    public class PlaceTokenCmd : CommandBase
    {
        public string token;
        public string place;
        public PlaceTokenCmd(string token, string place) { this.token = token; this.place = place; }
        public override string Kind => "PlaceToken";
        public override bool Apply(GameState s)
        {
            foreach (var t in s.tokens)
                if (t.token == token) { if (t.place == place) return false; t.place = place; return true; }
            s.tokens.Add(new TokenPlacement { token = token, place = place });
            return true;
        }
    }

    [Serializable]
    public class UnlockCardCmd : CommandBase
    {
        public string card;
        public UnlockCardCmd(string card) { this.card = card; }
        public override string Kind => "UnlockCard";
        public override bool Apply(GameState s)
        {
            if (string.IsNullOrEmpty(card) || s.cards.Contains(card)) return false;
            s.cards.Add(card);
            return true;
        }
    }

    /// <summary>一局游戏：持有状态，执行指令并广播。不是静态单例，由场景里的 SessionHost 持有。</summary>
    public class GameSession
    {
        public GameState State { get; private set; }
        public string LocalPlayerId { get; } = "P1";
        public event Action<ICommand> OnCommand;
        public event Action OnStateReplaced;
        readonly List<string> log = new List<string>();

        public GameSession(GameState s) { State = s ?? new GameState(); }

        public bool Execute(ICommand cmd)
        {
            if (!cmd.Apply(State)) return false;
            log.Add(cmd.Kind + ":" + JsonUtility.ToJson(cmd));
            OnCommand?.Invoke(cmd);
            return true;
        }

        /// <summary>读档或回到回溯点：整体替换状态，表现层据此重建画面。</summary>
        public void ReplaceState(GameState s)
        {
            State = s ?? new GameState();
            OnStateReplaced?.Invoke();
        }

        public IReadOnlyList<string> Log => log;
    }
}
