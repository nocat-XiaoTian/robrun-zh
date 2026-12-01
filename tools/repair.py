"""补译：修复机翻返回空值的条目。

策略：
1. 找出缓存里为空或缺失的原文。
2. 按 <标签> / {占位符} / [方括号] 切分成纯文本片段，逐段单独翻译。
3. 用原样的标签与占位符拼回，保证结构不变。
4. 结果写回缓存，交由 build.py 统一合成。

用法：python tools/repair.py out/strings_en.csv dict/mt_cache.json
"""

import csv
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

TOKEN_RE = re.compile(r"(<[^>]+>|\{[^}]*\}|\[[^\]]{1,30}\])")
LETTER_RE = re.compile(r"[A-Za-z]{2,}")


def translate_one(text: str) -> str:
    url = (
        "https://translate.googleapis.com/translate_a/t?client=gtx&sl=en&tl=zh-CN&q="
        + urllib.parse.quote(text)
    )
    for attempt in range(3):
        try:
            with urllib.request.urlopen(url, timeout=20) as r:
                data = json.loads(r.read().decode("utf-8"))
            if isinstance(data, list):
                return data[0] if isinstance(data[0], str) else ""
            return data if isinstance(data, str) else ""
        except Exception:
            time.sleep(0.5 * (attempt + 1))
    return ""


def translate_with_tokens(src: str) -> str:
    parts = TOKEN_RE.split(src)
    out = []
    for p in parts:
        if not p:
            continue
        if TOKEN_RE.fullmatch(p):
            out.append(p)
            continue
        if not LETTER_RE.search(p):
            out.append(p)
            continue
        zh = translate_one(p.strip())
        if not zh:
            return ""
        lead = " " if p.startswith(" ") and not zh.startswith(" ") else ""
        out.append(lead + zh)
    return "".join(out)


def main() -> int:
    csv_path, cache_path = Path(sys.argv[1]), Path(sys.argv[2])
    rows = list(csv.DictReader(open(csv_path, encoding="utf-8-sig")))
    sources = {r["source"] for r in rows}
    cache = json.loads(cache_path.read_text(encoding="utf-8"))

    todo = [s for s in sorted(sources) if LETTER_RE.search(s) and not (cache.get(s) or "").strip()]
    print(f"需补译 {len(todo)} 条")

    ok = 0
    for i, s in enumerate(todo, 1):
        zh = translate_with_tokens(s)
        if zh and LETTER_RE.sub("", zh).strip():
            cache[s] = zh
            ok += 1
        if i % 25 == 0:
            print(f"  {i}/{len(todo)}")
            cache_path.write_text(json.dumps(cache, ensure_ascii=False, indent=0), encoding="utf-8")

    cache_path.write_text(json.dumps(cache, ensure_ascii=False, indent=0), encoding="utf-8")
    print(f"补译成功 {ok} / {len(todo)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
