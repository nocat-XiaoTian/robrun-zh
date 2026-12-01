"""合成最终译文：手工词典 > 人工润色 > 机翻 + 术语归一。

输出 out/strings_zh.csv，并给出按来源分的覆盖率与校验失败清单。

用法：python tools/build.py
"""

import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TAG_RE = re.compile(r"<[^>]+>")
PH_RE = re.compile(r"\{[^}]*\}")

# 枪械名保留英文：型号是识别物，翻成中文反而找不到枪。
# 只匹配名字键（weapon_xxx / xxx_m1_name 这类），描述不在此列。
_GUNS = ("apscalar", "cb45", "dp9", "drm14", "harris500", "jp7", "kl545", "lbr44",
         "m249", "mc10", "ordr12", "pdw90", "rc556", "srreaper", "starh",
         "tag12", "tag12k", "vulture")
GUN_NAME_RE = re.compile(r"^(weapon_)?(" + "|".join(_GUNS) + r")(\d+)?(_mk?\d)?(_name)?$")


# 术语归一：机翻的系统性误译，按长词优先替换
TERM_FIX = [
    ("购买结算", "购买定居点"),
    ("和解产权", "地契"),
    ("和解权", "地契"),
    ("加入和解", "进入定居点"),
    ("购买和解", "购买定居点"),
    ("该和解", "该定居点"),
    ("结算", "定居点"),
    ("和解", "定居点"),
    ("氏族", "帮派"),
    ("派系", "帮派"),
    ("参考文献", "资源引用"),
    ("首次发布", "首次启动"),
    ("接口资源", "界面资源"),
    # graphics 全域统一叫“画面”：设置项用「画面质量」，加载提示用「加载画面」，
    # 不许出现「界面图形 / 界面画面」这种半截词。
    ("接口图形", "画面"),
    ("界面图形", "画面"),
    ("界面画面", "画面"),
    ("图形", "画面"),
    ("战利品湾", "洛蒂湾"),
    ("卢蒂湾", "洛蒂湾"),
    ("洛蒂湾湾", "洛蒂湾"),
    ("主要服务武器", "制式主武器"),
    ("服务武器", "制式武器"),
    ("部落", "帮派"),
    ("句子类型", "刑期类型"),
    ("栅栏", "销赃人"),
    ("肮脏现金", "黑钱"),
    ("显着", "显著"),
    ("控制财产", "控制产业"),
    ("财产", "产业"),
    ("Looty Bay", "洛蒂湾"),
    (">Fence<", ">销赃人<"),
    ("洗衣服", "洗钱"),
    ("更多洗涤", "洗更多钱"),
    ("击中要害", "说得对"),
    ("家乡是", "地盘是"),
    ("支付金额", "报酬"),
    ("您", "你"),
]

# 口语化：书面腔 → 口语
SPOKEN_FIX = [
    ("是否要", "要不要"),
    ("您可以", "你可以"),
    ("无法", "不能"),
    ("请稍候", "稍等一下"),
    ("正在进行", "正在"),
    ("该物品", "这件东西"),
    ("已成功", "已经"),
    ("前往", "去"),
]


def load_tsv(path: Path) -> dict[str, str]:
    out = {}
    if not path.exists():
        return out
    for raw in path.read_text(encoding="utf-8").splitlines():
        if not raw or raw.lstrip().startswith("#") or "\t" not in raw:
            continue
        k, _, v = raw.partition("\t")
        k, v = k.strip(), v.strip()
        if not k or not v:
            continue
        # TSV 是单行格式，多行原文用字面量 \n 表示
        out[k.replace("\\n", "\n")] = v.replace("\\n", "\n")
    return out


def apply_fixes(text: str) -> str:
    for a, b in TERM_FIX:
        text = text.replace(a, b)
    for a, b in SPOKEN_FIX:
        text = text.replace(a, b)
    text = re.sub(r"[ \u3000]+([，。！？；：、])", r"\1", text)
    text = re.sub(r"([\u4e00-\u9fff])\s+([\u4e00-\u9fff])", r"\1\2", text)
    return text.strip()


def integrity_ok(src: str, dst: str) -> bool:
    """标签必须逐字一致；占位符只比对编号，因为条件表达式内部的文字需要翻译。"""
    if sorted(TAG_RE.findall(src)) != sorted(TAG_RE.findall(dst)):
        return False
    # 取 {0 / {1 这类前缀，忽略 :cond: 后面的可译内容
    src_ph = sorted(re.findall(r"\{(\d+)[:}]", src))
    dst_ph = sorted(re.findall(r"\{(\d+)[:}]", dst))
    return src_ph == dst_ph


def has_cjk(text: str) -> bool:
    return bool(re.search(r"[\u4e00-\u9fff]", text))


# 含换行符或特殊转义的条目无法用 TSV 表示，直接按键名覆盖
BY_KEY = {
    "ban_modal_dialog_description": "游戏访问已被暂停：<color=#{:palette(Second)}>{0:time:}</color>\n原因：{1}。有疑问请联系客服。",
    "evict_plot_1_description": "把玩家从地皮上驱逐，并夺走他在上面的资产。驱逐后你可以留一部分。\n\n地契要用在<color=#{:palette(Main)}>地皮规划图</color>上。要驱逐，得先破解对方基地<color=#{:palette(Main)}>所有安防系统</color>。",
    "capacity_cash_max_value": "背包上限：{1:<color=#{:palette(Attention)}>|<color=#{:palette(Black)}>}${0}</color>",
    "roulette_exchange_chips_dialog_description": "背包容量：{1:<color=#{:palette(Attention)}>|<color=#{:palette(Black)}>}{0}</color>",
    "money_table_inventory_limit_null": "背包上限：<color=red> $0 </color>",
    # Fan 有 5 处同名：种植台的通风扇才是"风扇"，面具皮肤那处是折扇，只能按键区分
    "fan_1_name": "风扇",
    "fan_2_name": "风扇",
    "fan_3_name": "风扇",
    "builder_cargo_charge_workbench_fan_slot_name": "风扇",
    "battle_pass_1_description": "化学讲究精准，街头讲究胆子。真金白银两样都得要。\n\n在洛蒂湾干几票，攒<color=#{:palette(Main)}>\u200b 通行证代币</color>，换成<color=#{:palette(Main)}>免费</color>奖励。买<color=#{:palette(Main)}>高级</color>通行证，拿下专属外观。",
    # 货币兑换面板：原文是开发占位键名（*_ru / daily_en），机翻会把键名当中文
    # 硬拆（profit_amount_ru→"利润_金额_ru"），甚至把 daily_en 改成 daily_cn。
    # 这些界面确实会渲染，只能按键名给正经文案。
    "currency_exchange_graph_tab_daily": "每日",
    "currency_exchange_graph_tab_all_time": "全部",
    "currency_exchange_blocked_timer": "兑换受限中 {0:time:dyn}",
    "currency_exchange_enter_amount_hint": "输入金额",
    "currency_exchange_profit_amount": "利润",
    "currency_exchange_cost_amount": "成本",
    "currency_exchange_tooltip_buy_header": "买入",
    "currency_exchange_tooltip_sell_header": "卖出",
    "currency_exchange_tooltip_limit_remaining": "可兑剩余",
    "currency_exchange_tooltip_limit_maximum": "兑换上限",
}


def main() -> int:
    manual = load_tsv(ROOT / "dict/zh.tsv")
    polish = load_tsv(ROOT / "dict/polish.tsv")
    mt = json.loads((ROOT / "dict/mt_cache.json").read_text(encoding="utf-8"))
    en_csv = ROOT / "out/strings_en.csv"
    if not en_csv.exists():
        raise SystemExit("缺少 out/strings_en.csv，先跑 python tools/build_all.py（会从游戏里导出原文）")
    rows = list(csv.DictReader(open(en_csv, encoding="utf-8-sig")))

    stat = {"manual": 0, "polish": 0, "mt": 0, "reject": 0, "miss": 0, "passthrough": 0}
    rejects: list[tuple[str, str, str]] = []

    for r in rows:
        src = r["source"]
        if src not in manual and src.strip() in manual:
            src = src.strip()
        if GUN_NAME_RE.match(r["key"]):
            t, how = src, "passthrough"
        elif r["key"] in BY_KEY:
            t, how = BY_KEY[r["key"]], "polish"
        elif src in manual:
            t, how = manual[src], "manual"
        elif src.strip() in polish:
            t, how = polish[src.strip()], "polish"
        elif src in polish:
            t, how = polish[src], "polish"
        elif src in mt:
            t, how = apply_fixes(mt[src]), "mt"
        else:
            t, how = "", "miss"

        # 机翻对纯格式模板常返回空串，绝不能把空串当译文写回去，
        # 否则界面拿到空名字会退回兜底文案（玩家名显示成"未知"就是这么来的）
        if src and not (t or "").strip():
            t, how = src, "passthrough"

        if t and not integrity_ok(src, t):
            rejects.append((r["key"], src, t))
            t, how = "", "reject"
        r["target"] = t
        r["method"] = how
        stat[how] += 1

    out = ROOT / "out/strings_zh.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["table", "id", "key", "source", "target", "method"])
        w.writeheader()
        w.writerows(rows)

    total = len(rows)
    done = total - stat["miss"] - stat["reject"]
    unchanged = sum(1 for r in rows if r["target"] and r["target"] == r["source"])
    print(f"总计 {total}")
    print(f"  手工词典 {stat['manual']}")
    print(f"  人工润色 {stat['polish']}")
    print(f"  机翻      {stat['mt']}")
    print(f"  校验拒绝  {stat['reject']}")
    print(f"  未覆盖    {stat['miss']}")
    print(f"  译文与原文相同（型号/模板）{unchanged}")
    print(f"覆盖率 {done / total * 100:.1f}%  实际改写 {100 - unchanged / total * 100:.1f}%")
    for k, s, t in rejects[:10]:
        print(f"  拒绝 {k}: {s[:50]} || {t[:50]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
