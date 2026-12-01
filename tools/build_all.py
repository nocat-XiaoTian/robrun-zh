"""一键重建文本包：刷新副本 → 提取 → 补译 → 合成 → 回写 zh0。

游戏更新后按顺序跑三个脚本即可：
    python tools/build_all.py       # 文本
    python tools/make_font.py       # 字体
    python tools/patch_catalog.py --game "游戏根目录"

已有译文不会重翻（走词典与机翻缓存）。
"""

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PY = sys.executable
WORK = ROOT / "src"

# 需要从游戏目录刷新的原始包
NEEDED = [
    "localization-string-tables-english(unitedstates)(en-us)_assets_all.bundle",
    "localization-assets-shared_assets_all.bundle",
    "localization-string-tables-russian(russia)(ru-ru)_assets_all.bundle",
    "inbuild_assets_all.bundle",
]

GAME_CANDIDATES = [
    Path("D:/SteamLibrary/steamapps/common/Rob Run"),
    Path("E:/SteamLibrary/steamapps/common/Rob Run"),
    Path("F:/SteamLibrary/steamapps/common/Rob Run"),
    Path("C:/Steam/steamapps/common/Rob Run"),
    Path("C:/Program Files (x86)/Steam/steamapps/common/Rob Run"),
]

RU_ALL = WORK / "localization-string-tables-russian(russia)(ru-ru)_assets_all.bundle"
OUT_ZH0 = ROOT / "out/zh0/localization-string-tables-russian(russia)(ru-ru)_assets_zh0.bundle"


def refresh() -> None:
    """从游戏目录重新复制原始包，保证基于当前版本构建。"""
    WORK.mkdir(parents=True, exist_ok=True)
    src = None
    for cand in GAME_CANDIDATES:
        d = cand / "ROB RUN_Data/StreamingAssets/aa/StandaloneWindows64"
        if d.exists():
            src = d
            break
    if src is None:
        print("  [跳过] 没找到游戏目录，沿用 src/ 里的旧副本")
        return
    copied = 0
    for name in NEEDED:
        f = src / name
        if f.exists():
            shutil.copy2(f, WORK / name)
            copied += 1
    print(f"  已从 {src} 刷新 {copied}/{len(NEEDED)} 个原始包")


STEPS = [
    ["tools/extract.py",
     "src/localization-string-tables-english(unitedstates)(en-us)_assets_all.bundle",
     "src/localization-assets-shared_assets_all.bundle",
     "out/strings_en.csv"],
    ["tools/mt.py", "out/strings_en.csv", "dict/mt_cache.json"],
    ["tools/repair.py", "out/strings_en.csv", "dict/mt_cache.json"],
    ["tools/build.py"],
    ["tools/repack.py", "out/strings_zh.csv",
     str(RU_ALL), str(OUT_ZH0)],
]


def main() -> int:
    print("$ 刷新原始包")
    refresh()
    for step in STEPS:
        print(f"\n$ {' '.join(step)}")
        r = subprocess.run([PY] + step, cwd=ROOT)
        if r.returncode != 0:
            print(f"步骤失败：{step[0]}")
            return r.returncode
    print("\n文本包已生成：" + str(OUT_ZH0.relative_to(ROOT)))
    print("接着跑 make_font.py 与 patch_catalog.py，然后双击 安装汉化.bat")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
