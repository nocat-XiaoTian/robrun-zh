# ROB RUN 简体中文汉化

**当前版本：v1.0**

## 简介

给 *ROB RUN*（Kefir Studio）做的简体中文本地化，全程自己动手，不依赖任何第三方补丁。

**别名与搜索词**：ROB RUN 汉化补丁 · Rob Run 中文 · ROB RUN 简体中文包 · ROB RUN 汉化下载 · Simplified Chinese fan translation / Chinese localization patch for the Steam game *ROB RUN* by Kefir Studio。原版只有俄语（游戏内语言显示为 Русский），本补丁把该槽位换成简体中文，英文槽位保留可对照。

**优势**

- **不碰反作弊名单**：exe、dll、`*_assets_all.bundle`、安装目录 catalog 一个字节都不改，中文写进校验名单外的 `*_assets_zh0.bundle`
- **自绘中文字体**：Noto Sans SC 渲染成 SDF 图集，解决原版缺字形的问题，不是简单替换字体文件
- **全量人工处理**：4947 条里人工处理 4738 条（95.8%），真正的机翻只有 22 条（0.4%）
- **一键装、一键还原**：安装前后校验 5 个受保护文件的指纹，有任何变化立即报警；还原回到官方原版
- **保留英文对照**：占用俄语槽位，英文原样不动，随时切回去看原文

**当前进度**

- 4947 条文本全部处理，4751 条显示中文（**96.0%**）
- 剩下 196 条是故意保留：枪械型号、纯格式模板、单位品牌、开发占位符
- 标签与占位符零丢失，0 条校验失败

## 作者

B 站：https://space.bilibili.com/37465984

## 免责声明

> 仅供学习交流，请支持正版。游戏文本与资源版权归 Kefir Studio 所有。
> 本仓库不托管任何游戏原始文件，译文由本项目自行翻译。如有侵权请联系删除。

## 封号风险（如实说明）

### 实测到的边界

改 `*_assets_all.bundle` 会立刻被抓：

```
AntiCheatViolationError { Code = AntiCheatViolation,
  ViolationMessage = 未知的文件版本 (...ru-ru)_assets_all.bundle) }
```

说明 EAC 校验的是**清单内文件的哈希**：`ROB RUN.exe`、`GameAssembly.dll`、`UnityPlayer.dll`、所有 `_all.bundle`、安装目录的 `catalog.bin`。

### 本补丁动的东西

| 动作 | 位置 | 是否在 EAC 清单 |
|---|---|---|
| 新增 `inbuild_assets_zh0.bundle` | 游戏 `aa\StandaloneWindows64\` | 否（原版没有这类文件，catalog 里引用 0 次） |
| 新增 `localization-..._assets_zh0.bundle` | 同上 | 否 |
| 改写 `catalog_*.bin` | `%USERPROFILE%\AppData\LocalLow\Kefir\ROB RUN\` | 否（用户目录，不在游戏安装路径内） |

受保护的 exe / dll / `_all` 包 / 安装目录 catalog **一个字节都不碰**。

### 安装器里的四道保险

1. **游戏或 EAC 在运行时直接拒绝安装**，不在反作弊眼皮底下写文件
2. 安装前登记 5 个受保护文件的 MD5，装完逐个复核，有任何变化立即报警并提示还原
3. 只写 3 个文件，不遍历、不批量改名、不做任何额外操作
4. 每个文件写入后立刻比对指纹，不一致就中止

### 残余风险（不粉饰）

1. **多出来的文件本身**：目前 EAC 不管多出的 bundle，但官方日后可以改。这是这类补丁的固有风险，任何"往游戏目录加文件"的方案都一样。
2. **缓存 catalog 被动过**：属于非常规状态，理论上可被识别。目前没有证据表明它在检测范围内。
3. **客观事实**：任何客户端改动都有封号风险，期限、概率都不由我们决定。要绝对安全，只有不装——用屏幕翻译工具（有道/百度悬浮取词）虽然难用，但不碰游戏文件。
4. **出事后的退路**：`还原汉化.bat` → 目录回到安装前状态；再用 Steam「验证文件完整性」→ 回到官方状态。EAC 的违规记录不会因为还原而消除，所以一旦看到告警，先还原，别继续玩。

### 降低风险的操作纪律

- 装之前完全退出游戏（含托盘里的 EAC）
- 不要边玩边手动改文件，也不要在补丁之外再叠别的修改
- 游戏更新后重新走一遍三个构建脚本，别硬套旧包（旧 catalog 与新 build 不匹配，反而更容易出问题）

## 下载

| 渠道 | 地址 | 说明 |
|---|---|---|
| **蓝奏云**（国内推荐，免登录不限速） | https://xiaotian714.lanzoue.com/b01jtlh3eb | 提取码 **`7144`** |
| GitHub Releases | [Releases](../../releases) | 直连可用时优先 |

两个地址放的是同一个包（文件名带版本号，约 13 MB），下哪个都行；蓝奏云打不开时再走 GitHub。蓝奏云是固定文件夹，新版直接覆盖在里面，地址和提取码长期有效。

## 安装方式（完全自包含，不依赖任何第三方补丁）

### 安装

1. 完全退出游戏（含托盘里的 Easy Anti-Cheat）
2. 从上面任一渠道下载 zip，**先解压整个压缩包**，再双击里面的 **`安装汉化.bat`**
3. 脚本自动探测游戏目录与缓存目录；装在自定义盘找不到时，把 `Rob Run` 文件夹拖到 bat 上
4. 进游戏 → 设置 → 语言 → 选 **Русский**（该槽位现在显示为「简体中文」）。英文槽位完全没动，随时可以切回对照
5. 窗口结束后会停住，不会一闪而过；看到 `[完成]` 与校验通过的指纹再关窗口

脚本做四件事：

1. 自动探测游戏目录与游戏缓存目录（也接受把游戏根目录拖到脚本上）
2. 检查三件产物是否存在，缓存 catalog 是否已生成（没生成说明游戏还没跑过）
3. 备份会被覆盖/新增的文件到 `backup\<时间戳>\`，附 `info.txt`
4. 写入 3 个文件并逐个校验 MD5

| 写入的文件 | 位置 | 作用 |
|---|---|---|
| `inbuild_assets_zh0.bundle` | 游戏 `aa\StandaloneWindows64\` | 中文字体（1860 个字形，含 1851 个汉字，SDF 图集 5120² + 4096²） |
| `localization-...ru-ru_assets_zh0.bundle` | 同上 | 汉化文本（4947 条） |
| `catalog.bin` | `%USERPROFILE%\AppData\LocalLow\Kefir\ROB RUN\com.unity.addressables\catalog_*.bin` | 把两个包名指向 zh0 |

参数：

```bat
install.bat /n                     :: 演练，只检查不写入
install.bat /y                     :: 跳过确认
install.bat "D:\Games\Rob Run"     :: 指定游戏根目录
```

游戏不在默认 Steam 库时，脚本会问 Steam 要库列表（读注册表 + `libraryfolders.vdf`），
自定义盘符也能找到；实在找不到就把游戏根目录文件夹拖到脚本上。

### 还原

双击 **`还原汉化.bat`**。备份里有的文件被还原，原本不存在的新增文件被删除，缓存 catalog 恢复原样。

### 原理

游戏的 `*_assets_all.bundle` 在 Easy Anti-Cheat 的校验清单里，改它必被抓（实测报 `AntiCheatViolationError`）。
`*_assets_zh0.bundle` 不在清单里，于是：

1. 中文文本与中文字体都打包成 `*_zh0.bundle`
2. 改写 Addressables 的 catalog，把包名从 `_all.bundle` 换成 `_zh0.bundle`（两者长度相同，可原地替换，不破坏内部偏移表）
3. 把改好的 catalog 写进用户目录的缓存，游戏按新包名加载

受保护的 exe、dll、`_all` 包、安装目录 catalog 全部不动。

## 结论先行

全量覆盖完成：**4947 条中 4751 条显示中文，196 条保留原文或仅有格式占位符**。

分层构成：手工词典 347 条 + 人工润色 4391 条 + 机翻 139 条 + 原样保留 70 条（共 4947 条）。
补丁包内中文占比 96.0%（4751/4947）。机翻那 139 条里有 117 条原文本身就是型号或模板，真正未经人工的译文只有 **22 条（0.4%）**。标签与占位符零丢失，0 条校验失败。

**命名规则（型号 / 品牌）**：

| 类型 | 处理方式 | 例子 |
|---|---|---|
| 载具 | 品牌意译 + 车型意译/音译 | `Longhorn Titan` → 长角·泰坦；`Buletti Soltempra` → 布雷蒂·索尔坦普拉 |
| 载具调校 / 漆面 | 全中文化 | `Factory Moss Green` → 原厂苔绿；`Blood Line Tuning` → 血线调校 |
| 枪械名 | **一律保留原文**（型号是识别物，翻成中文找不到枪） | `SR Reaper Mk2`、`AP Scalar`、`Vulture 50`、`RC 5.56` 全部不翻 |
| 平台/软件品牌 | 原样保留 | `Discord`、`Telegram`、`OBS Studio`、`ATM` |

剩 196 条不含中文，全部是**不该翻译**的内容：

| 类别 | 条数 | 例子 |
|---|---|---|
| 枪械名 | 63 | `SR Reaper Mk2`、`AP Scalar`、`Vulture 50`、`RC 5.56` |
| 纯格式模板 | 105 | `{0:time:dyn}`、`+{0:N0}%`、`MMM d, yyyy, HH:mm` |
| 开发占位符 | 34 | `item_type_consumable_RU`、`mail_test_common_title` |
| 单位 / 档位 / 品牌 | 66 | `s`、`m`、`II`、`120`、`ATM`、`OBS Studio` |

（四类有重叠，实际不含中文的条目共 196 条。）

也就是说：**所有面向玩家的文本都已是人工译文**。

## 进度

| 模块 | 条数 | 处理方式 | 状态 |
|---|---|---|---|
| 设置 / 音频 / 语音 | 310 | 手工翻译 | 完成 |
| 操作按键 / 货币兑换 | 140 | 手工翻译 | 完成 |
| 提示（hint_*） | 97 | 人工润色 | 完成 |
| 教程 / 监狱 / 聊天 | 160 | 人工润色 | 完成 |
| 武器与杂物描述 | 47 | 人工润色 | 完成 |
| 图鉴（codex_*） | 62 | 人工润色 | 完成 |
| 帮派 / 定居点 / 城市 / 货物 / 车辆 | 约 1200 | 人工润色 + 术语归一 | 完成 |
| NPC 对话（tsd_*） | 302 | 人工润色 | 完成 |
| **合计** | **4947** | 人工 4738 / 机翻 139 / 原样 70 | 中文 96.0% |

## 技术判断

| 项目 | 结论 | 依据 |
|---|---|---|
| 引擎 | Unity 6000.3.18f1 | 资源包头 `UnityFS` + 版本串 |
| 文本方案 | Unity Localization（StringTable） | 3 张表：StaticStrings / RealmNames / TimeFormatterAbbreviations |
| 现有语种 | en-US / ru-RU / fr / de / pt-br / es-es | `localization-locales` 包内 Locale 资产 |
| 中文支持 | 无官方中文 | 需新占一个语种槽位 |
| 所选槽位 | 俄语（ru-RU） | 保留英文原样，中文与英文可随时切换对照 |
| bundle 校验 | 目录内未见 CRC / 哈希字段 | 判定为未启用 CRC 校验，替换文件不会因校验失败被拒（待实测确认） |
| 反作弊 | Easy Anti-Cheat（内核级） | 修改资源文件存在被判定为篡改的风险 |

## 方案要点

中文不能写进 `*_assets_all.bundle`——实测被反作弊拦截。

`_assets_all.bundle`、安装目录的 `catalog.bin`、`ROB RUN.exe`、`GameAssembly.dll` 都在 EAC 校验范围内，改一个字节就会被判篡改。

| 环节 | 做法 |
|---|---|
| 文本 | 中文写进 `*_assets_zh0.bundle`（不在校验名单） |
| 字体 | 自己用 Noto Sans SC 渲染 SDF 图集，补进 `inbuild_assets_zh0.bundle` |
| 加载 | 改写 Addressables catalog，把包名 `_all.bundle` → `_zh0.bundle`（等长替换，偏移不变） |

改写 catalog 有两个容易踩空的前提，弄错就是「装了但没生效」：

1. **缓存文件名必须和 `settings.json` 里 `AddressablesMainContentCatalogRemoteHash` 指向的名字一致**，形如 `catalog_2026.11.23.11.50.55.bin`。游戏更新后这个时间戳会变，写旧名字等于没写。
2. **必须同时写同名 `.hash`**，内容取自安装目录 `StandaloneWindows64\catalog_<版本>.hash`。缺了它，游戏判定缓存过期，直接回退到安装目录的原版 catalog。

`_assets_all` 与 `_assets_zh0` 长度完全相同（`all` / `zh0` 都是 3 字符），这是整个方案成立的前提。
受保护的 exe、dll、`_all` 包、安装目录 catalog 一个字节都不动。

## 目录

```
robrun-cn/
├─ 安装汉化.bat                双击安装
├─ 还原汉化.bat                双击还原
├─ README.md
├─ LICENSE                     MIT（脚本与译文）
├─ requirements.txt            重建依赖（只安装补丁的话不需要）
├─ .gitignore                  排除 src/ backup/ out/ .venv/
├─ dict/                       词典层（唯一不可再生的资产）
│   ├─ zh.tsv                  手工词典（原文<TAB>译文），优先级最高
│   ├─ polish.tsv              人工润色表，覆盖机翻
│   └─ mt_cache.json           机翻缓存，重建时不再联网
├─ src/                        原始包副本（重建时的输入，只读）
│   ├─ inbuild_assets_all.bundle                        字体源
│   ├─ localization-assets-shared_assets_all.bundle     键名源
│   ├─ localization-string-tables-english(...)_all      原文源
│   └─ localization-string-tables-russian(...)_all      回写模板
├─ out/                        构建输出
│   ├─ strings_en.csv          导出的原文 + 键名（中间件）
│   ├─ strings_zh.csv          合成后的译文总表（中间件）
│   └─ zh0/                    安装用的三件产物
│       ├─ localization-..._assets_zh0.bundle   中文文本
│       ├─ inbuild_assets_zh0.bundle            中文字体
│       ├─ catalog.bin                          改写过包名的 catalog
│       ├─ catalog.hash                         配套哈希（缺它不生效）
│       └─ _target.txt                          缓存里对应的 catalog 文件名
├─ tools/
│   ├─ build.py                三层合成：手工词典 → 润色表 → 机翻 + 术语归一
│   ├─ build_all.py            一键重建文本（含刷新 src/）
│   ├─ extract.py              导出字符串表为 CSV
│   ├─ mt.py                   机翻补缺（带缓存）
│   ├─ repair.py               补译失败条目
│   ├─ repack.py               译文回写进 bundle
│   ├─ make_font.py            渲染中文字体（Noto Sans SC → SDF 图集）
│   ├─ patch_catalog.py        生成改写包名的 catalog
│   ├─ install.bat             安装：四道保护 → 备份 → 写 3 个文件 → 复核
│   └─ uninstall.bat           还原：取最近备份 → 覆盖/删除 → 恢复 catalog
├─ backup/                     首次安装前对官方 catalog 的备份（zh0 属新增文件，卸载直接删）
└─ .venv/                      Python 依赖（UnityPy / numpy / scipy / freetype）
```

`.venv/` 约 250 MB。删掉不影响已生成产物和安装，只是不能再重建，需要重装依赖。

### 仓库里有什么、没有什么

`src/`、`backup/`、`out/` 三个目录被 `.gitignore` 排除了 —— 里面全是游戏原始资源
（原始 bundle、改写后的 catalog、字体图集）。所以 **clone 下来的仓库不能直接安装**：

- 想装补丁 → 下 [下载](#下载) 里的 zip（蓝奏云或 Releases）
- 想自己构建 → 装依赖，按下一节的三个脚本跑一遍（会用你自己游戏目录里的原始文件）

这样分是为了不把游戏资产放进版本库。

## 翻译规则

1. **标签与占位符逐字保留**。`<color=#{:palette(Main)}>`、`{0}`、`{0:time:dyn}` 一旦丢失，游戏内会报格式化异常或排版错乱。`build.py` 做两级校验：标签必须逐字一致，占位符只比对编号（条件表达式内部的文字需要翻译）。
2. **三层优先级**：手工词典 `dict/zh.tsv` > 人工润色 `dict/polish.tsv` > 机翻 + 术语归一。改一条译文只需改对应 TSV 的一行，重跑 `build.py` 即可。
3. **术语归一表**在 `tools/build.py` 的 `TERM_FIX`。机翻的系统性误译在此统一修正，例如 settlement→定居点（不是「结算/和解」）、clan→帮派（不是「氏族/部落」）、Fence→销赃人（不是「栅栏」）。
4. **保留原文的几类**：武器型号（`PDW90 Mk1`）、纯格式模板（`{0:time:dyn}`）、开发占位符（`item_type_consumable_RU`）。合计 196 条不含中文。

## 二次精修方法

机翻底稿要人工改，直接改 `dict/polish.tsv`（加一行原文+新译文），然后：

```bash
.venv/Scripts/python.exe tools/build.py
.venv/Scripts/python.exe tools/repack.py out/strings_zh.csv \
  "src/localization-string-tables-russian(russia)(ru-ru)_assets_all.bundle" \
  "out/zh0/localization-string-tables-russian(russia)(ru-ru)_assets_zh0.bundle"
```

或直接跑 `python tools/build_all.py`（全流程重建，已有译文不重翻）。

## 游戏更新后如何重建

首次构建先装依赖（只需一次）：

```bat
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
```

游戏更新会换掉 `catalog.bin` 与 `inbuild_assets_all.bundle`，三件产物都要重做：

```bash
cd <解压目录>

# 1. 文本：从游戏里重新导出原文 → 合成 → 回写
.venv/Scripts/python.exe tools/build_all.py

# 2. 字体：重新渲染中文字体包（约 10 秒）
.venv/Scripts/python.exe tools/make_font.py

# 3. catalog：按新 build 重新替换包名
.venv/Scripts/python.exe tools/patch_catalog.py --game "D:\SteamLibrary\steamapps\common\Rob Run"
```

然后重新双击 `安装汉化.bat`。已有译文全部保留，不会重翻。

## 许可

脚本与译文采用 [MIT](LICENSE)。游戏本体与英文原文的一切权利归 Kefir Studio，
本项目与其无任何关联。仅供学习交流，请支持正版。
