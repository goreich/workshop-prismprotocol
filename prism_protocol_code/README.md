# Prism Protocol-棱镜协议 · 构建与辅助脚本

本仓库收录游戏 mod「Prism Protocol-棱镜协议」（钢铁雄心 IV，基线 1.20.*，硬前置「原版海军重置 VNR 3.6」）的离线构建、代码生成、文档修订与封面排版脚本。**仅包含 Python 代码，不含 mod 资源与设计文档正文。**

当前 mod 版本：**v0.10.2**；对应主线设计文档：**v2.16**（按 v0.10.2 实装口径修订，补丁见工作区 `_patch_doc_v216.py`）。

## 脚本清单

| 文件 | 用途 | 状态 |
|---|---|---|
| `_build_mod_v020.py` | 第一批构建器：国策树主干/政治线/军事线、BOP 七档、档位精神、海军与潜艇装备分流 | 基线，由 v0.3.0 构建器调用 |
| `_build_mod_v030.py` | 历史构建器：在 v0.2 基线上追加十字路口与工厂共享；`VER = "0.9.2"`，已由 `src/` 模块化链取代 | 历史版本留存 |
| `_gen_pact_sharing.py` | 8.14 工厂共享离线生成器：按 1936 年工业数据逐 tag 生成决议、精神、本地化与工厂表；已收缩至 87 个有工业数据的国家 | **当前主线生成器** |
| `_patch_v060.py` | v0.6.0 迁移补丁：傀儡化收尾决议、换政府门槛放宽、构建路径改至 `prism_protocol` | 历史演进记录 |
| `_patch_v070.py` | v0.7.0 迁移补丁：修正 `targeted_modifier` 用法、比例档改离岸工厂、傀儡化条件收紧 | 历史演进记录 |
| `_patch_v080.py` | v0.8.0 迁移补丁：窗口条件改为完成国策、推条入口收敛、工厂共享拆为签约循环与直接傀儡化两路 | 历史演进记录 |
| `_patch_doc_v215.py` | 按 mod v0.9.0 实装口径将设计文档 v2.14 修订为 v2.15（基于 OOXML / lxml，保留版式与图片） | 文档工具 |
| `_make_cover.py` | 创意工坊 1920×1080 封面排版（Pillow） | 素材工具 |
| `_make_square_cover.py` | 1:1 缩略封面 512×512 与 1536 主图排版（Pillow） | 素材工具 |

## 重建 mod 的标准流程

在**包含 `prism_protocol_code/` 的父目录**执行（例如代码位于 `C:\Users\zhaoc\Desktop\workshop\prism_protocol_code` 时，先进入 `C:\Users\zhaoc\Desktop\workshop`）：

```bash
python -m prism_protocol_code.src.build
```

统一入口 `src/build.py` 会依次完成：
1. 清理 demo 遗留文件、写 `descriptor.mod` 与外层 `.mod`（版本取 `src/common.py` 的 `VER`）；
2. 优先读取当前安装的 1.20.2.1 原版 `common/national_focus/portugal.txt` 作为国策树基线（读不到则回落到 `_backup_mod_v010` 的 1.19 备份），再补丁与追加 PRISM 国策；
3. 生成 BOP、决议、分类、精神（含 VNR 海军端点接口注释）、覆写原版「间谍之都」精神、事件、`on_actions`、脚本效果、GFX、阵营模板与本地化；
4. 调用唯一规范生成器 `src/sharing.py`（87 国），并同步复制到 mod 的 `tools/gen_pact_sharing.py`；
5. 调用 `src/audit.py` 按 1.20.2.1 官方接口文档与 VNR 做全量校验。

**重要经验**：更新或收缩性能时，必须以最新主线生成器为基线。曾因从旧版生成器裁剪 tag，导致全局两份封顶、离岸工厂与旧比例档回退（v0.9.2 已修复）。`src/sharing.py` 是唯一规范源，mod 内 `tools/gen_pact_sharing.py` 由构建器自动同步。

## 运行环境与路径配置

- Python 3.x；第三方依赖见 `requirements.txt`（仅封面脚本需 Pillow，文档修订脚本需 lxml，其余为标准库）。
- 依赖本机已安装的《钢铁雄心 IV》与「原版海军重置」mod 文件，用于读取原版国策树与 1936 工业数据。
- **脚本中的路径为作者本机绝对路径，直接跨平台运行前需替换以下常量**：
  - `BASE`：`src/common.py` 中的工作数据目录（默认 `C:\Users\zhaoc\3D Objects\thumb`）
  - `MOD` / `OUTER_MOD` / `MOD_PATH`：mod 输出目录与外层 `.mod` 描述符
  - `GAME` / `VNR`：本机游戏与「原版海军重置」安装目录
  - `GEN` / `V20` / `V30`：各 `_patch_v*.py` 中指向脚本的绝对路径
  - `SRC` / `DST`：`_patch_doc_v215.py` / `_patch_doc_v216.py` 中的文档输入输出路径
  - `_make_cover.py` / `_make_square_cover.py` 中的 `BASE`、`OUT` 及 `C:/Windows/Fonts` 字体路径
- **代码目录迁移提示**：`src/build.py` 第 128 行按 `BASE` 拼接 `prism_protocol_code/src/sharing.py`，若把代码目录移出 `BASE`（如移至 `Desktop\workshop`），需同步调整该行，否则构建时找不到生成器。

## v0.10.0 模块化源码（src/）

| 模块 | 职责 |
|---|---|
| `src/common.py` | 路径、版本 `0.10.2`、写入工具 |
| `src/focus.py` | 22 枚 PRISM 国策与 1.20.2.1 原版基线挂载 |
| `src/bop.py` | 七档权力平衡条 |
| `src/decisions.py` | 启动窗口（含奖励与 8 个满经验摩托化师）/ 推条 / 十字路口 / 分类 |
| `src/ideas.py` | PRISM 精神、七档精神、工业精神、VNR 海军端点精神、PIDE 精神 |
| `src/events.py` | 十字路口事件、`on_daily_POR`、脚本效果 |
| `src/gfx.py` | BOP 侧图标与阵营模板 |
| `src/loc.py` | 简体中文本地化（UTF-8 BOM + CRLF） |
| `src/sharing.py` | 8.14 工厂共享唯一规范生成器（87 国） |
| `src/audit.py` | 按 1.20.2.1 官方接口文档 + VNR 做全量校验 |
| `src/build.py` | 统一入口：生成 mod、同步 `tools/gen_pact_sharing.py`、运行审计 |

接口依据：HOI4 Wiki Modding、1.20.2.1 `documentation/{modifiers,triggers,effects}_documentation.md`、
VNR v3.6 `documentation/Modding_Tutorial.md` / `Guide.md` / `VNR_naval_defines.lua`。

## 版本规则

- mod 版本 `x.y.z`：第一位为彻底翻新（后两位归零），第二位为大更新（第三位归零），第三位为小更新。
- 设计文档每提一次修改要求版本号 +1，生成新文件，不覆盖旧版本。
