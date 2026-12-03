// 《楼·溯》内容层：第一幕「孙权案前」的数据（军报、木签、地名、典籍、台词、知识卡）。
// 数据在 Resources/Lousu/q1_content.json，由剧本与资产总表导出；代码里不写台词。
using System;
using System.Collections.Generic;
using Lousu.Core;
using UnityEngine;

namespace Lousu.Content
{
    [Serializable] public class V3 { public float x, y, z; public Vector3 ToVector3() => new Vector3(x, y, z); }

    [Serializable]
    public class MapDef
    {
        public V3 centerB;            // 帛图中心（Blender 坐标）
        public float sizeEW, sizeNS;  // 东西、南北尺寸（米）
        public float lonMin, lonMax, latMin, latMax;
        public bool flipU, flipV;
        public bool southUp;          // 上南下北（马王堆地图惯例）：南在离读图人远的一侧
    }

    [Serializable] public class SpawnDef { public V3 pos; public V3 lookAt; }
    [Serializable] public class PlaceDef { public string id, zh, en; public float lon, lat; }

    [Serializable]
    public class DispatchDef
    {
        public string id, @object, mapEvent, card;
        public LocText title, text;
        public bool flashback;
        public string[] after;
        public bool late;             // 迟到的急报：摆完木签后才由军吏送到案前，读完才可出书斋
        public string fallToken;      // 读完后在帛图上倒下的木签（如刘表卒 → 刘表签）
        public string cloneOf;        // 场景里还没有这件模型时，临时复制哪一件（Blender 重新导出后不再需要）
        public V3 cloneOffset;        // 复制件相对原件的位移（Blender 坐标，米）
    }

    [Serializable]
    public class TokenDef
    {
        public string @object, target; public LocText label;
        public string cloneOf; public V3 cloneOffset;   // 同 DispatchDef：临时复制件
        public string tint;                             // 复制件签首颜色（#RRGGBB），只改名字含 tintMat 的材质
        public string tintMat;
    }

    [Serializable]
    public class ClassicDef
    {
        public string @object, card;
        public LocText title, text;
        public string[] after;
    }

    [Serializable] public class LineDef { public string id, speaker, zh, en; }
    [Serializable] public class CardDef { public string id, tag; public LocText title, body; }

    [Serializable]
    public class Q1Content
    {
        public string sceneId;
        public LocText title, caption;
        public MapDef map;
        public SpawnDef spawn;
        public V3 riverbankB;
        public PlaceDef[] places;
        public DispatchDef[] dispatches;
        public TokenDef[] tokens;
        public ClassicDef[] classics;
        public LineDef[] lines;
        public CardDef[] cards;

        [NonSerialized] Dictionary<string, LineDef> lineIndex;

        public static Q1Content Load()
        {
            var ta = Resources.Load<TextAsset>("Lousu/q1_content");
            if (ta == null) { Debug.LogError("[楼溯] 找不到 Resources/Lousu/q1_content.json"); return null; }
            return JsonUtility.FromJson<Q1Content>(ta.text);
        }

        public LineDef Line(string id)
        {
            if (lineIndex == null)
            {
                lineIndex = new Dictionary<string, LineDef>();
                foreach (var l in lines) lineIndex[l.id] = l;
            }
            return lineIndex.TryGetValue(id, out var r) ? r : null;
        }

        public PlaceDef Place(string id) => Array.Find(places, p => p.id == id);
        public CardDef Card(string id) => Array.Find(cards, c => c.id == id);

        public static string SpeakerLabel(string speaker)
        {
            switch (speaker)
            {
                case "独白": return Loc.T("", "");
                case "提示": return Loc.T("", "");
                case "字幕": return Loc.T("", "");
                case "周瑜": return Loc.T("周瑜", "Zhou Yu");
                case "鲁肃": return Loc.T("鲁肃", "Lu Su");
                case "孙权": return Loc.T("孙权", "Sun Quan");
                case "水军校尉": return Loc.T("水军校尉", "Naval officer");
                case "军吏": return Loc.T("军吏", "Clerk");
                default: return speaker;
            }
        }
    }
}
