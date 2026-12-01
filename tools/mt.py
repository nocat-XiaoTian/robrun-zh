"""批量机翻：调用公开翻译接口，带缓存与标签保护。

设计要点：
1. 先把 <富文本标签> 和 {占位符} 替换成私用区哨兵（⟦n⟧），翻译后再还原，
   避免接口把标签当正文翻译或吃掉。
2. 结果按原文缓存到 dict/mt_cache.json，可断点续跑，重复执行不重复请求。
3. 分批发送（按 URL 长度控制），多线程并发。

用法：python tools/mt.py out/strings_en.csv dict/mt_cache.json
"""

import json
import re
import sys
import threading
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

TAG_RE = re.compile(r"<[^>]+>|\{[^}]*\}|\[[^\]]{1,30}\]")
MAX_URL = 1500
BATCH = 40
WORKERS = 6

_lock = threading.Lock()


def protect(text: str) -> tuple[str, list[str]]:
    tokens: list[str] = []

    def repl(m):
        tokens.append(m.group(0))
        return f"⟦{len(tokens) - 1}⟧"

    return TAG_RE.sub(repl, text), tokens


def restore(text: str, tokens: list[str]) -> str:
    for i, tok in enumerate(tokens):
        text = text.replace(f"⟦{i}⟧", tok)
        text = text.replace(f"⟦ {i}⟧", tok).replace(f"⟦{i} ⟧", tok)
    return text


def request_batch(items: list[tuple[str, str]]) -> dict[str, str]:
    """items: [(原文, 受保护文本)]，返回 {原文: 译文}"""
    q = "&".join("q=" + urllib.parse.quote(t) for _, t in items)
    url = f"https://translate.googleapis.com/translate_a/t?client=gtx&sl=en&tl=zh-CN&{q}"
    data = None
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=25) as r:
                data = json.loads(r.read().decode("utf-8"))
            break
        except Exception:
            if attempt == 2:
                return {}
    if isinstance(data, str):
        data = [data]
    if not isinstance(data, list) or len(data) != len(items):
        return {}
    return {items[i][0]: data[i] for i in range(len(items))}


def main() -> int:
    csv_path, cache_path = Path(sys.argv[1]), Path(sys.argv[2])
    import csv as _csv

    rows = list(_csv.DictReader(open(csv_path, encoding="utf-8-sig")))
    todo = sorted({r["source"] for r in rows if not r.get("target")})
    cache = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.exists() else {}
    pending = [s for s in todo if s not in cache]
    print(f"待翻译 {len(todo)} 条，其中已缓存 {len(todo) - len(pending)}，本次需请求 {len(pending)}")

    protected = [(s, protect(s)) for s in pending]
    tokens_by_src = {s: toks for s, (_, toks) in protected}
    batches: list[list[tuple[str, str]]] = []
    cur: list[tuple[str, str]] = []
    size = 0
    for src, (ptxt, _) in protected:
        add = len(urllib.parse.quote(ptxt)) + 3
        if cur and (size + add > MAX_URL or len(cur) >= BATCH):
            batches.append(cur)
            cur, size = [], 0
        cur.append((src, ptxt))
        size += add
    if cur:
        batches.append(cur)
    print(f"分 {len(batches)} 批")

    done = [0]
    def work(b):
        res = request_batch(b)
        with _lock:
            for src, _ptxt in b:
                if src in res:
                    cache[src] = restore(res[src], tokens_by_src[src])
            done[0] += len(b)
            if done[0] % 400 == 0:
                print(f"  进度 {done[0]}/{len(pending)}")
                cache_path.write_text(json.dumps(cache, ensure_ascii=False, indent=0), encoding="utf-8")

    with ThreadPoolExecutor(max_workers=WORKERS) as ex:
        list(ex.map(work, batches))

    cache_path.parent.mkdir(parents=True, exist_ok=True)
    cache_path.write_text(json.dumps(cache, ensure_ascii=False, indent=0), encoding="utf-8")
    got = sum(1 for s in todo if s in cache)
    print(f"完成：缓存 {got} / {len(todo)}")
    if pending and got < len(todo):
        print("  未补齐的条目会保留原文。若新增为 0，检查能否访问 translate.googleapis.com")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
