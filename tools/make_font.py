"""为 ROB RUN 生成中文字体资源包（不依赖任何第三方汉化）。

做法：
  1. 从 out/strings_zh.csv 收集译文实际用到的汉字
  2. 用系统里的 Noto Sans SC（OFL 授权）逐字渲染，计算 SDF
  3. 把原图集整体搬到新图集的左下角，汉字排在上方空白区
  4. 扩充 TMP 字形表 / 字符表，同步材质的 _TextureWidth / _TextureHeight

用法：
    python tools/make_font.py                # 全量
    python tools/make_font.py --limit 30     # 只做 30 个字，用于验证管线
    python tools/make_font.py --out out/zh0/inbuild_assets_zh0.bundle
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys
from pathlib import Path

import numpy as np
import UnityPy
from PIL import Image
from scipy.ndimage import distance_transform_edt

BASE = Path(__file__).resolve().parent.parent
FONT_FILE = Path("C:/Windows/Fonts/Noto Sans SC (TrueType).otf")

# Noto Sans SC 不是 Windows 自带字体，用户可能装在别处或根本没装
FONT_CANDIDATES = [
    Path("C:/Windows/Fonts/Noto Sans SC (TrueType).otf"),
    Path("C:/Windows/Fonts/NotoSansSC-Regular.otf"),
    Path("C:/Windows/Fonts/NotoSansCJKsc-Regular.otf"),
    Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft/Windows/Fonts/NotoSansSC-Regular.otf",
    BASE / "fonts/NotoSansSC-Regular.otf",
]


def find_font(explicit: str | None) -> Path:
    if explicit:
        p = Path(explicit)
        if not p.exists():
            raise SystemExit(f"找不到字体文件：{p}")
        return p
    for c in FONT_CANDIDATES:
        if c.exists():
            return c
    raise SystemExit(
        "找不到 Noto Sans SC 字体。下载后用 --font 指定，或放到 fonts/NotoSansSC-Regular.otf：\n"
        "  https://fonts.google.com/noto/specimen/Noto+Sans+SC\n"
        "（OFL 授权，可自由分发与嵌入）"
    )

# 需要补汉字的字体资产：名字 -> 图集候选尺寸
TARGETS = {
    "TT_Bluescreens SDF": (1024, 2048, 3072, 4096, 5120, 6144, 8192),
    "RobotoBoldCondensed": (1024, 2048, 3072, 4096, 5120, 6144, 8192),
}

# SDF 斜率（alpha 每像素变化量），从原图集距离场回归实测得出。
# 必须一致，否则新字与英文字重、边缘软硬会明显不同。
SLOPE = {
    "TT_Bluescreens SDF": 17.0,
    "RobotoBoldCondensed": 5.8,
}


def collect_chars() -> list[str]:
    rows = list(csv.DictReader(open(BASE / "out/strings_zh.csv", encoding="utf-8-sig")))
    seen: dict[str, None] = {}
    for r in rows:
        for ch in r["target"] or "":
            o = ord(ch)
            if 0x4E00 <= o <= 0x9FFF or 0x3000 <= o <= 0x303F or 0xFF00 <= o <= 0xFF65:
                seen[ch] = None
    return sorted(seen)


def sdf_from_bitmap(bitmap: np.ndarray, pad: int, slope: float) -> np.ndarray:
    """把 0/1 位图转成 TMP 用的 8bit SDF（128 = 边界，slope 为每像素变化量）。"""
    h, w = bitmap.shape
    padded = np.zeros((h + 2 * pad, w + 2 * pad), dtype=bool)
    padded[pad:pad + h, pad:pad + w] = bitmap > 0
    if not padded.any():
        return np.full((h + 2 * pad, w + 2 * pad), 0, dtype=np.uint8)
    inside = distance_transform_edt(padded)
    outside = distance_transform_edt(~padded)
    signed = inside - outside
    alpha = 128.0 + signed * slope
    return np.clip(alpha, 0, 255).astype(np.uint8)


def render_glyph(face, ch: str, point_size: int):
    """渲染单字，返回 (位图, 左轴承, 上轴承, 步进)。"""
    import freetype
    idx = face.get_char_index(ch)
    if idx == 0:
        return None
    face.load_glyph(idx, freetype.FT_LOAD_RENDER | freetype.FT_LOAD_TARGET_NORMAL)
    g = face.glyph
    bmp = g.bitmap
    w, h = bmp.width, bmp.rows
    if w == 0 or h == 0:
        return ((np.zeros((0, 0), dtype=np.uint8), 0, 0,
                 round(g.advance.x / 64.0)))
    buf = np.array(bmp.buffer, dtype=np.uint8)
    if bmp.pitch != w:
        buf = buf.reshape(h, bmp.pitch)[:, :w]
    else:
        buf = buf.reshape(h, w)
    return (buf, g.bitmap_left, g.bitmap_top, round(g.advance.x / 64.0))


def pack(glyphs, atlas_w, atlas_h, pad, reserved_rows, limit_area=None):
    """货架式打包。reserved_rows 表示底部这些行已被原图集占用。"""
    gap = 1
    x = 0
    y = 0
    placed = []
    shelf_h = 0
    usable_h = atlas_h - reserved_rows
    for item in glyphs:
        w, h = item["w"], item["h"]
        cw, chh = w + 2 * pad + gap, h + 2 * pad + gap
        if x + cw > atlas_w:
            x = 0
            y += shelf_h
            shelf_h = 0
        if y + chh > usable_h:
            return None
        item["x"] = x
        item["y"] = y
        placed.append(item)
        x += cw
        shelf_h = max(shelf_h, chh)
    return placed


def build_target(env, name, chars, limit=None, font_path=FONT_FILE):
    import freetype
    face = freetype.Face(str(font_path))
    face.set_pixel_sizes(0, 100)  # 先占位，稍后按 pointSize 重设

    font_obj = None
    for o in env.objects:
        if o.type.name != "MonoBehaviour":
            continue
        t = o.read_typetree()
        if t.get("m_Name") == name:
            font_obj = (o, t)
            break
    if font_obj is None:
        raise SystemExit(f"找不到字体资产 {name}")
    obj, tree = font_obj

    point_size = int(round(tree["m_FaceInfo"]["m_PointSize"]))
    pad = int(tree["m_AtlasPadding"])
    slope = SLOPE[name]
    old_w = int(tree["m_AtlasWidth"])
    old_h = int(tree["m_AtlasHeight"])
    tex_ref = tree["m_AtlasTextures"][0]["m_PathID"]

    tex_obj = [o for o in env.objects if o.path_id == tex_ref][0]
    tex_tree = tex_obj.read_typetree()
    tex = tex_obj.read()
    old_img = np.array(tex.image).astype(np.uint8)[..., 3]  # Alpha8 -> A 通道
    if old_img.shape != (old_h, old_w):
        raise SystemExit(f"图集尺寸与资产不一致：{old_img.shape} vs {old_w}x{old_h}")

    face.set_pixel_sizes(0, point_size)

    # 已存在的字符，避免重复
    have = {c["m_Unicode"] for c in tree["m_CharacterTable"]}

    rendered = []
    missing = []
    for ch in chars:
        u = ord(ch)
        if u in have:
            continue
        r = render_glyph(face, ch, point_size)
        if r is None:
            missing.append(ch)
            continue
        bmp, bl, bt, adv = r
        if bmp.size == 0:
            continue
        rendered.append({"ch": ch, "u": u, "bmp": bmp, "bl": bl, "bt": bt,
                         "adv": adv, "w": bmp.shape[1], "h": bmp.shape[0]})
    if limit:
        rendered = rendered[:limit]

    print(f"  {name}: 字号 {point_size} padding {pad}，待补 {len(rendered)} 字，缺字 {len(missing)}")

    # 选图集尺寸
    placed = None
    chosen = None
    for size in TARGETS[name]:
        if size < old_w or size < old_h:
            continue
        p = pack([dict(it) for it in rendered], size, size, pad, old_h)
        if p is not None:
            placed, chosen = p, size
            break
    if placed is None:
        raise SystemExit(f"{name}: 图集训到 8192 仍放不下 {len(rendered)} 个字形")

    W = H = chosen
    atlas = np.zeros((H, W), dtype=np.uint8)
    atlas[H - old_h:H, 0:old_w] = old_img  # 原内容固定在左下角

    glyph_table = list(tree["m_GlyphTable"])
    char_table = list(tree["m_CharacterTable"])
    next_index = max(g["m_Index"] for g in glyph_table) + 1

    for it in placed:
        h, w = it["h"], it["w"]
        # 计算 SDF（含裙边）并贴到图集
        sdf = sdf_from_bitmap(it["bmp"] > 128, pad, slope)
        atlas[it["y"]:it["y"] + sdf.shape[0], it["x"]:it["x"] + sdf.shape[1]] = sdf
        rx = it["x"] + pad
        ry = H - it["y"] - pad - h
        glyph_table.append({
            "m_Index": next_index,
            "m_Metrics": {"m_Width": float(w), "m_Height": float(h),
                          "m_HorizontalBearingX": float(it["bl"]),
                          "m_HorizontalBearingY": float(it["bt"]),
                          "m_HorizontalAdvance": float(it["adv"])},
            "m_GlyphRect": {"m_X": int(rx), "m_Y": int(ry),
                            "m_Width": int(w), "m_Height": int(h)},
            "m_Scale": 1.0,
            "m_AtlasIndex": 0,
            "m_ClassDefinitionType": 0,
        })
        char_table.append({"m_ElementType": 1, "m_Unicode": it["u"],
                           "m_GlyphIndex": next_index, "m_Scale": 1.0})
        next_index += 1

    # 字体资产
    tree["m_AtlasWidth"] = W
    tree["m_AtlasHeight"] = H
    tree["m_GlyphTable"] = glyph_table
    tree["m_CharacterTable"] = char_table
    obj.save_typetree(tree)

    # 材质里的图集尺寸也要改，否则 UV 全错
    mat_id = tree.get("m_Material", {}).get("m_PathID", 0)
    if mat_id:
        for m in env.objects:
            if m.path_id == mat_id and m.type.name == "Material":
                mt = m.read_typetree()
                props = mt["m_SavedProperties"]
                props["m_Floats"] = [
                    (it[0], float(W) if it[0] == "_TextureWidth"
                     else float(H) if it[0] == "_TextureHeight" else it[1])
                    for it in props["m_Floats"]
                ]
                m.save_typetree(mt)
                break

    # 纹理：改成内联存储（原先在外置 resS 里）
    tex_tree["m_Width"] = W
    tex_tree["m_Height"] = H
    tex_tree["m_CompleteImageSize"] = W * H
    tex_tree["m_StreamData"] = {"offset": 0, "size": 0, "path": ""}
    tex_tree["image data"] = atlas[::-1].tobytes()  # Unity 纹理自底向上存
    tex_obj.save_typetree(tex_tree)

    print(f"    图集 {old_w}x{old_h} -> {W}x{H}，新增 {len(placed)} 字形")
    return {"name": name, "atlas": [W, H], "added": len(placed),
            "missing": "".join(missing), "point": point_size, "pad": pad}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0, help="只处理前 N 个字，用于验证")
    ap.add_argument("--out", default=str(BASE / "out/zh0/inbuild_assets_zh0.bundle"))
    ap.add_argument("--src", default=str(BASE / "src/inbuild_assets_all.bundle"))
    ap.add_argument("--font", default=None, help="Noto Sans SC 字体路径，不填则自动查找")
    args = ap.parse_args()
    font_path = find_font(args.font)

    chars = collect_chars()
    print(f"译文用到字符 {len(chars)} 个")

    stats = []
    env = UnityPy.load(args.src)
    for name in TARGETS:
        stats.append(build_target(env, name, chars, args.limit or None, font_path))

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    data = env.file.save("original")
    out.write_bytes(data)
    print(f"\n已写出 {out}  ({len(data)/1048576:.1f} MB)")
    for s in stats:
        print(f"  {s['name']}: 图集 {s['atlas']}  +{s['added']} 字形")
        if s["missing"]:
            print(f"    字体里缺这些字：{s['missing'][:60]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
