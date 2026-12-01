"""生成改写过的 Addressables catalog，供安装脚本写入游戏缓存。

为什么要改 catalog：
    游戏启动时按 catalog 里的包名去本地目录找 bundle。我们把汉化内容写进
    *_assets_zh0.bundle（不在 EAC 校验清单里的文件），再让 catalog 指向它们，
    就能在不改动任何受保护文件的前提下换掉文本与字体。

两个关键点（弄错任何一个都会「装了但没生效」）：
    1. 缓存文件名必须与 settings.json 里 AddressablesMainContentCatalogRemoteHash
       指向的名字一致，形如 catalog_2026.11.23.11.50.55.bin。写错名字游戏不看。
    2. 必须同时写同名 .hash 文件，内容取自安装目录里的 remote hash。
       缺了它，游戏判定缓存过期，直接回退到安装目录的原版 catalog。

产出（out/zh0/）：
    catalog.bin    改写后的 catalog
    catalog.hash   与它配套的哈希（32 位十六进制）
    _target.txt    缓存里应该使用的文件名

用法：
    python tools/patch_catalog.py --game "D:\\SteamLibrary\\steamapps\\common\\Rob Run"
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent

# 只替换我们自己提供的这两个包
TARGETS = [
    b"inbuild_assets_all.bundle",
    b"localization-string-tables-russian(russia)(ru-ru)_assets_all.bundle",
]

DEFAULT_PLATFORM = "StandaloneWindows64"


def find_aa_dir(game: Path) -> Path:
    for cand in (game / "ROB RUN_Data/StreamingAssets/aa", game / "StreamingAssets/aa", game / "aa", game):
        if (cand / "catalog.bin").exists() and (cand / "settings.json").exists():
            return cand
    raise SystemExit(f"在 {game} 下找不到 StreamAssets/aa（需要 catalog.bin 与 settings.json）")


def catalog_name_from_settings(aa: Path) -> str:
    """从 settings.json 读出缓存 catalog 该叫什么名字。"""
    sj = aa / "settings.json"
    data = json.loads(sj.read_text(encoding="utf-8"))
    for loc in data.get("m_CatalogLocations", []):
        keys = loc.get("m_Keys") or []
        if "AddressablesMainContentCatalogRemoteHash" in keys:
            leaf = loc["m_InternalId"].replace("\\", "/").rsplit("/", 1)[-1]
            if leaf.startswith("catalog_") and leaf.endswith(".hash"):
                return leaf[:-5] + ".bin"
    raise SystemExit("settings.json 里没找到 catalog 名称，可能是游戏版本结构有变")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--game", required=True, help="游戏根目录，或 .../StreamingAssets/aa")
    ap.add_argument("--out", default=str(BASE / "out/zh0"))
    ap.add_argument("--platform", default=DEFAULT_PLATFORM)
    args = ap.parse_args()

    aa = find_aa_dir(Path(args.game))
    name = catalog_name_from_settings(aa)
    print(f"settings.json 指定的 catalog：{name}")

    bin_src = aa / "catalog.bin"
    hash_src = aa / args.platform / (name[:-4] + ".hash")
    if not hash_src.exists():
        hash_src = aa / "catalog.hash"
    hash_text = hash_src.read_text(encoding="ascii", errors="ignore").strip()
    if len(hash_text) != 32:
        raise SystemExit(f"哈希文件内容异常（长度 {len(hash_text)}）：{hash_src}")

    data = bytearray(bin_src.read_bytes())
    print(f"源 catalog：{bin_src}  ({len(data)} 字节)")

    for raw in TARGETS:
        zh0 = raw.replace(b"_assets_all.bundle", b"_assets_zh0.bundle")
        if len(zh0) != len(raw):
            raise SystemExit("替换前后长度不一致，不能原地改")
        n = data.count(raw)
        if n != 1:
            raise SystemExit(f"{raw.decode()} 出现 {n} 次，预期 1 次，拒绝继续")
        data = bytearray(bytes(data).replace(raw, zh0))
        print(f"  替换 {raw.decode()} -> {zh0.decode()}")

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "catalog.bin").write_bytes(bytes(data))
    (out / "catalog.hash").write_text(hash_text, encoding="ascii")
    (out / "_target.txt").write_text(name, encoding="ascii")

    print(f"已写出 {out/'catalog.bin'}（{len(data)} 字节，与源同大小：{len(data)==bin_src.stat().st_size}）")
    print(f"已写出 {out/'catalog.hash'}（{hash_text}）")
    print(f"已写出 {out/'_target.txt'}（{name}）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
