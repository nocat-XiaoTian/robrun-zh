"""把译文写回指定语种的 StringTable 资源包。

做法：按 m_Id 匹配条目，替换 m_Localized。m_Id 来自共享表，各语种一致，
所以英文表导出的译文可以直接按 id 落到其他语种的表里。

用法：
    python tools/repack.py out/strings_zh.csv <输入 bundle> <输出 bundle> [<输入2> <输出2> ...]
第一参数固定为译文 CSV，其后是成对的输入/输出路径。
"""

import csv
import sys
from pathlib import Path

import UnityPy


def load_translations(csv_path: Path) -> dict[int, str]:
    """id -> 译文。table 名里的语种后缀去掉，只按 id 建索引。"""
    out: dict[int, str] = {}
    for r in csv.DictReader(open(csv_path, encoding="utf-8-sig")):
        if not r.get("target"):
            continue
        out[int(r["id"])] = r["target"]
    return out


def patch_bundle(bundle_path: Path, tr: dict[int, str], out_path: Path) -> tuple[int, int]:
    env = UnityPy.load(str(bundle_path))
    replaced = 0
    tables = 0
    for obj in env.objects:
        if obj.type.name != "MonoBehaviour":
            continue
        tree = obj.read_typetree()
        entries = tree.get("m_TableData")
        if not entries:
            continue
        tables += 1
        for e in entries:
            eid = e.get("m_Id")
            if eid in tr:
                e["m_Localized"] = tr[eid]
                replaced += 1
        obj.save_typetree(tree)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("wb") as f:
        f.write(env.file.save(packer="lz4"))
    return replaced, tables


def main() -> int:
    csv_path = Path(sys.argv[1])
    pairs = sys.argv[2:]
    if len(pairs) % 2 != 0:
        print("输入/输出路径必须成对出现", file=sys.stderr)
        return 2

    tr = load_translations(csv_path)
    print(f"译文条目：{len(tr)}")

    for i in range(0, len(pairs), 2):
        src, dst = Path(pairs[i]), Path(pairs[i + 1])
        replaced, tables = patch_bundle(src, tr, dst)
        print(f"{dst.name}: 处理 {tables} 张表，替换 {replaced} 条")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
