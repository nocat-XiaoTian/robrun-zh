"""从 Unity Localization 资源包导出字符串表为 CSV。

用法：
    python tools/extract.py <stringtable.bundle> <shared.bundle> <输出.csv>
"""

import csv
import sys
from pathlib import Path

import UnityPy


def load_objects(path):
    env = UnityPy.load(path)
    out = []
    for obj in env.objects:
        if obj.type.name != "MonoBehaviour":
            continue
        out.append(obj.read(check_read=False))
    return out


def build_key_map(shared_path):
    """SharedTableData: m_Entries 里是 {m_Id, m_Key}，用来还原可读键名。"""
    keys = {}
    for data in load_objects(shared_path):
        entries = getattr(data, "m_Entries", None)
        if not entries:
            continue
        for e in entries:
            try:
                keys[int(e.m_Id)] = str(e.m_Key)
            except Exception:
                continue
    return keys


def main() -> int:
    bundle_path, shared_path, out_path = sys.argv[1], sys.argv[2], sys.argv[3]
    keys = build_key_map(shared_path)
    print(f"共享表键名：{len(keys)} 条")

    rows = []
    for data in load_objects(bundle_path):
        table = getattr(data, "m_Name", "")
        entries = getattr(data, "m_TableData", None) or []
        for e in entries:
            try:
                eid = int(e.m_Id)
                text = str(e.m_Localized)
            except Exception:
                continue
            rows.append({
                "table": table,
                "id": eid,
                "key": keys.get(eid, ""),
                "source": text,
                "target": "",
            })
        print(f"  {table:<40} {len(entries):>5} 条")

    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["table", "id", "key", "source", "target"])
        w.writeheader()
        w.writerows(rows)

    print(f"\n合计 {len(rows)} 条，已写入 {out}")
    uniq = len({r["source"] for r in rows})
    print(f"去重后唯一原文：{uniq} 条")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
