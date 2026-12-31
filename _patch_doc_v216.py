# -*- coding: utf-8 -*-
"""按 mod v0.10.2 实装口径修订设计文档 v2.15 -> v2.16（保留原版式与国策树图）。

依据：
  - 当前 mod：Documents/Paradox Interactive/Hearts of Iron IV/mod/prism_protocol，v0.10.2
  - 工作空间：prism_protocol_code/src/（模块化构建链）、权力平衡buff代码预览.txt
  - 记忆：.workbuddy/memory/MEMORY.md 的 v0.9.1 / v0.9.2 / v0.10.0 / v0.10.1 / v0.10.2 各段
"""
import os, shutil, zipfile
from copy import deepcopy
from lxml import etree

BASE = r"C:/Users/zhaoc/3D Objects"
SRC = BASE + r"/OneNote Notebooks/棱镜协议-通用设计文档 v2.15.docx"
DST = BASE + r"/OneNote Notebooks/棱镜协议-通用设计文档 v2.16.docx"
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"

shutil.copyfile(SRC, DST)
with zipfile.ZipFile(DST, "r") as zin:
    entries = [(i, zin.read(i.filename)) for i in zin.infolist()]
doc_bytes = dict((i.filename, b) for i, b in entries)["word/document.xml"]
root = etree.fromstring(doc_bytes)
body = root.find(W + "body")


def ptext(p):
    return "".join(t.text or "" for t in p.iter(W + "t"))


def set_ptext(p, text):
    """保留段落样式与首个 run 的格式，把整段文字替换为 text。"""
    runs = p.findall(W + "r")
    if runs:
        r0 = runs[0]
        for r in runs[1:]:
            p.remove(r)
        for child in list(r0):
            if child.tag != W + "rPr":
                r0.remove(child)
        t = etree.SubElement(r0, W + "t")
        t.set(XML_SPACE, "preserve")
        t.text = text
    else:
        r = etree.SubElement(p, W + "r")
        t = etree.SubElement(r, W + "t")
        t.set(XML_SPACE, "preserve")
        t.text = text


def find_p(sub, start=0):
    ps = body.findall(W + "p")
    hits = [i for i in range(start, len(ps)) if sub in ptext(ps[i])]
    assert len(hits) == 1, (sub, hits[:5])
    return ps[hits[0]]


def rep(sub, new):
    p = find_p(sub)
    old = ptext(p)
    assert sub in old, (sub, old[:80])
    set_ptext(p, old.replace(sub, new, 1))
    return old


def cell_text(c):
    return " / ".join(ptext(p) for p in c.findall(W + "p"))


def set_cell_text(c, text):
    ps = c.findall(W + "p")
    if ps:
        set_ptext(ps[0], text)
        for p in ps[1:]:
            c.remove(p)
    else:
        p = etree.SubElement(c, W + "p")
        set_ptext(p, text)


def rep_cell(sub, new):
    hits = [c for tbl in body.findall(W + "tbl") for c in tbl.iter(W + "tc") if sub in cell_text(c)]
    assert len(hits) == 1, (sub, len(hits))
    old = cell_text(hits[0])
    set_cell_text(hits[0], old.replace(sub, new, 1))


# 正文模板：普通段落（非封面、非表格）
TPL = find_p("权力平衡条与推条：平衡条在根国策完成时激活")


def after(anchor, lines):
    """在 anchor 之后顺序插入若干正文段落。"""
    cur = anchor
    for line in lines:
        np = deepcopy(TPL)
        set_ptext(np, line)
        cur.addnext(np)
        cur = np
    return cur


def replace_paragraph(sub, text):
    p = find_p(sub)
    set_ptext(p, text)
    return p


log = []
def L(label, detail=""):
    log.append((label, detail))


# ==================== 一、封面与总纲 ====================
rep("基于 HOI4 1.20.2.1 接口与原版葡萄牙树的完整实现方案（mod v0.9.0 实装口径）",
    "基于 HOI4 1.20.2.1 接口与原版葡萄牙树的完整实现方案（mod v0.10.2 实装口径）")
rep("mod 版本：v0.9.0", "mod 版本：v0.10.2")
rep("文档版本：v2.15", "文档版本：v2.16")
replace_paragraph("实装口径说明：本文档保留原设计方案的论证与未实装条目",
    "实装口径说明：本文档保留原设计方案的论证与未实装条目；凡涉及已实装机制的触发条件、数值与代码，"
    "以当前 mod「Prism Protocol-棱镜协议」v0.10.2 为准。硬前置：原版海军重置（VNR v3.6）；工具链："
    "Toolpack without the Errors；游戏 1.20.2.1、supported_version = 1.20.*；接口基准为 HOI4 Wiki Modding 与 "
    "1.20.2.1 官方 documentation/{modifiers,triggers,effects}_documentation.md，构建链已迁至 "
    "prism_protocol_code/src/（入口 python -m prism_protocol_code.src.build），内置 audit.py 全量校验结果为 "
    "unknown = 0、括号 = 0、重复键 = 0。8.14 工厂共享已收缩至 1936 年有工业数据的 87 国；v0.10.1 的启动窗口奖励见 8.2，"
    "v0.10.2 的端点减负见 3.6.1，逐版变更见 8.14 末尾的实装变更说明。mod 版本规则 x.y.z（第一位彻底翻新、"
    "第二位大更新、第三位小更新）；每次更新均打包 zip 留在工作空间并同步修改说明文档。目录页码沿用 v2.15 排版参考。")
L("封面 / 版本 / 实装口径说明", "v2.15 + v0.9.0 -> v2.16 + v0.10.2")

# ==================== 二、目录 ====================
try:
    rep_cell("8.14.3　生成器：每个 tag 六枚精神", "8.14.3　生成器：87 国 · 每 tag 五决议六精神")
    L("目录 8.14.3", "438 tag -> 87 国")
except AssertionError as e:
    print("WARN 目录 8.14.3 未修改:", e)

# ==================== 三、2.1 / 3.5 / 3.6.1 / 5.3 ====================
rep("实装口径以各章标注的 mod v0.9.0 为准。",
    "实装口径以各章标注的 mod v0.10.2 为准（v0.10.0 已按 1.20.2.1 官方接口文档与 VNR v3.6 做全量审计，unknown = 0）。")
L("2.1 核验方法", "实装基线 v0.10.2")

rep("v0.9.0 实装口径：本方案原设的「反向成本翻倍 + 冷却延长 50%」摩擦并未实装。",
    "v0.9.0 起实装口径（v0.10.2 未变）：本方案原设的「反向成本翻倍 + 冷却延长 50%」摩擦并未实装。")
L("3.5 推条", "标注 v0.10.2 未变")

after(find_p("第三件事——「宪法军的人力天花板」"), [
    "v0.10.2 实装口径（端点减负）：右端点只保留 set_rule = { can_not_declare_war = yes/no } 一把锁，"
    "country_lock_all_division_template = yes/no 已从 BOP 与端点精神中删除，玩家仍可修改、训练与改编编制；"
    "POR_band_R3 的 recruitable_population_factor 由设计稿的 −0.15 改为 +0.05（适役人口 +5%），其余右端点数值不变。"
    "左端点同步减负：海战 debuff 只留 production_cost_max_ship_hull_heavy = 50（写在 POR_band_L3），"
    "删掉 production_cost_max_ship_hull_carrier = 50（两处）、ship_hull_heavy 的 naval_speed = −0.10 与 "
    "ship_hull_carrier 的 carrier_size = −0.15。这一轮的意图是把设计稿里过重的端点惩罚收敛到「只留造价闸门」，"
    "避免端点变成惩罚箱；上一节 3.6.1 的冻结档论证保留为设计基线。",
])
L("3.6.1 新增实装口径段", "取消编制锁 / 适役人口 +5% / 左端只封 heavy")

rep("VNR 沿用原版修正体系，这两条在 VNR 环境下原样有效。",
    "VNR 沿用原版修正体系，这两条在 VNR 环境下原样有效。v0.10.2 实装口径：只保留 "
    "production_cost_max_ship_hull_heavy = 50（POR_band_L3），_carrier 上限已删除，左端点不再封航母；"
    "这与 3.6.1 的「端点减负」是同一轮改动，代码见 common/ideas/PRISM_band_ideas.txt。")
L("5.3 造价上限", "标注 carrier 上限已删")

# ==================== 四、8.1 / 8.2（v0.10.1 启动窗口奖励）====================
rep("棱镜协议不另起炉灶：mod v0.9.0 以当前安装的 1.20.2.1 原版",
    "棱镜协议不另起炉灶：mod v0.10.2 以当前安装的 1.20.2.1 原版")
rep("与原版树（行 0~9）零重叠，全树共 43 枚 focus。",
    "与原版树（行 0~9）零重叠；1.20.2.1 原版树 126 枚 + PRISM 22 枚 = 全树 148 枚 focus。"
    "8.1 的国策树图为设计示意，PRISM 树 22 枚及其在「间谍之都」下方的挂载关系与实装一致，"
    "原版节点以 1.20.2.1 基线为准。")
rep("mod v0.9.0 已彻底取消日期门槛与自动补全原版国策链。",
    "mod v0.8.0 起彻底取消日期门槛与自动补全原版国策链（v0.10.2 沿用）。")
rep("→ 之后按 8.13 / 8.14 走工业与渗透链。",
    "→ v0.10.1 起开窗即兑现 150 政治点、15% 基础稳定度、PIDE 精神与 8 个满经验摩托化师 "
    "→ 之后按 8.13 / 8.14 走工业与渗透链。")
L("8.1 / 8.2 入口链", "补 v0.10.1 奖励节点")

# 把骨架里的单行 complete_effect 展开为 v0.10.1 实装写法
code_anchor = find_p("        complete_effect = { set_country_flag = POR_prism_unlocked }")
set_ptext(code_anchor, "        complete_effect = {")
after(code_anchor, [
    "            # v0.10.1：开窗即刻兑现",
    "            add_political_power = 150",
    "            add_stability = 0.15",
    "            add_ideas = POR_pide_drive_idea",
    "            if = { limit = { NOT = { has_template = \"PIDE Motorized\" } }",
    "                division_template = { name = \"PIDE Motorized\" is_locked = yes",
    "                    regiments = { 9 × motorized + 4 × mot_artillery_brigade } } }",
    "            create_unit = {",
    "                division = \"division_template = \\\"PIDE Motorized\\\" start_experience_factor = 1.0 start_equipment_factor = 1.0\"",
    "                owner = POR",
    "                count = 8",
    "            }",
    "            set_country_flag = POR_prism_unlocked",
    "        }",
])
L("8.2 代码骨架", "complete_effect 展开为 v0.10.1 奖励")

after(find_p("权力平衡条与推条：平衡条在根国策完成时激活"), [
    "v0.10.1 启动窗口奖励（实装）：一次性决议 POR_prism_protocol_trigger 的 complete_effect 在写旗标之外，"
    "额外给 150 政治点、add_stability = 0.15（Effects 文档为 0~1 小数，不是 15）、挂上 POR_pide_drive_idea，"
    "并创建锁定模板「PIDE Motorized」（9 摩托化 + 4 摩托化炮兵）后用 create_unit 生成 8 个满经验、满装备的师"
    "（start_experience_factor = 1.0、start_equipment_factor = 1.0）；模板仅在 has_template 为假时创建，避免重复。",
    "新精神 POR_pide_drive_idea「推动PIDE行动」写在 common/ideas/PRISM_window_ideas.txt："
    "stability_factor = 0.10、political_power_factor = 0.15、political_power_gain = 0.5、operative_slot = 1、"
    "intel_network_gain_factor = 0.25、own_operative_capture_chance_factor = −0.25、intelligence_agency_defense = 2。"
    "接口依据为 Wiki Effects 与 1.20.2.1 effects_documentation.md 的 add_stability / add_political_power / create_unit 条目，"
    "以及原版 AFG / SOV 用例；审计 unknown = 0。这把「开窗口」从纯状态切换变成一次可见的实力兑现，"
    "也让 10.x 的抢线读招多了一个可以观察的信号。",
])
L("8.2 新增说明段", "150PP / +15% 稳定度 / PIDE 精神 / 8 个满经验师")

# ==================== 五、8.14（87 国收缩与构建链重构）====================
rep("8.14　工厂共享协定（v0.9.0 实装口径）", "8.14　工厂共享协定（v0.10.2 实装口径）")
rep("8.14.1　代码骨架（v0.9.0）", "8.14.1　代码骨架（v0.10.2 沿用 v0.9.0 规则）")
rep("8.14.3　生成器：每个 tag 六枚精神、五条决议",
    "8.14.3　生成器：87 国 · 每 tag 五条决议六枚精神")

replace_paragraph("8.14 由国策 POR_prism_factory_sharing",
    "8.14 由国策 POR_prism_factory_sharing（cost 5，前置 POR_prism_crossroads，完成写 POR_factory_sharing_ready）"
    "解锁决议分类 POR_prism_sharing；v0.10.2 的国策描述补明「该国策解锁一个决议『向<目标国>开启渗透窗口』」。"
    "唯一真源是 prism_protocol_code/src/sharing.py（构建时自动同步到 mod/tools/gen_pact_sharing.py），"
    "它读取当前安装游戏的 country_tags、history/countries 与 history/states，只为 1936 年有工业数据的 87 个非 POR 国家"
    "输出 5 条决议与 6 枚精神：435 条决议、522 枚精神、2054 个本地化键（1916 行 yml），数据表 "
    "documentation/POR_pact_factories.csv 共 87 行。v0.9.1 起从 438 tag 收缩到 87 国，是加载慢与卡顿的性能应对；"
    "规则与数值一律未改，详见本节末尾的实装变更说明。")

replace_paragraph("目标 tag 共 438 个（排除 POR）。",
    "目标 tag 共 87 个（1936 年有工业数据的国家，排除 POR；动态 tag D01~D99 与无工业微型国已剔除）。"
    "生成器输出五条决议：POR_share_<TAG>、POR_flip_<TAG>、POR_puppet_<TAG>、POR_pact_fixed_<TAG>、"
    "POR_pact_ratio_<TAG>；六枚精神：POR_gain_<TAG>_fixed、POR_gain_<TAG>_ratio_1、POR_gain_<TAG>_ratio_2"
    "（挂在葡萄牙，普通 modifier 的 donations）、POR_pact_<TAG>_ratio_1（targeted_modifier 的 "
    "extra_trade_to_target_factor）、POR_pact_<TAG>_fixed_1 与 POR_pact_<TAG>_fixed_2（挂在目标国，普通 modifier 的代偿）。"
    "本地化与主表同步生成；构建入口为 python -m prism_protocol_code.src.build，构建时自动把生成器同步到 "
    "mod/tools/gen_pact_sharing.py，再由 src/audit.py 对 881 modifier / 597 trigger / 554 effect / 2417 个 VNR 键"
    "与原版、VNR 的 scripted_effects 做全量校验。经验：性能收缩必须以最新主线生成器为基线，不能从旧版生成器裁 tag，"
    "否则会把 v0.9.0 的规则回退成 v0.7.0（v0.9.2 已修复）。")
L("8.14 首段 / 8.14.3", "438 tag / 2190 决议 / 2628 精神 -> 87 国 / 435 决议 / 522 精神")

# 8.14 末尾追加逐版实装变更说明（不新增编号小节，目录无需改页码）
after(find_p(" 8.13 与 8.14 抢的是国策排期与政治点预算"), [
    "附：v0.9.1 → v0.10.2 实装变更与性能收缩（8.14 补充）",
    "v0.9.1（性能收缩）：工厂共享生成器只保留 1936 年有工业数据的 87 国，剔除 D01~D99 动态 tag 与无工业微型国；"
    "生成物由约 3.5 MB 降到 636 KB（−82%），zip 由 611 KB 降到 477 KB，规则与数值未改。"
    "同期排查确认 error.log 的 125189 行里 122883 行是原版 AI deploy_air_wing_command 刷屏，PRISM 报错 0 条，"
    "同意识形态隐藏用的 NOT = { has_government = ROOT } 不是卡顿与闪退的根因。",
    "v0.9.2（签约封顶 bug 修复）：与第一个国家签满两份后，其他国家签约条件满足也不生效。根因是 v0.9.1 收缩时"
    "误用了旧版 v0.7.0 生成器（POR_pact_count < 2 全局两份封顶 + 离岸工厂 + 15/30/10 比例），把 v0.9.0 的生成物覆盖回退了。"
    "修复办法是把 v0.9.0 正确规则（无全局封顶、has_variable / set_variable POR_pactn_<TAG>、120 天 donations 收益精神、"
    "10/20/8 与 6/12/5）与 87 国收缩合并，重建为 435 决议 / 522 精神 / 2054 个本地化键。",
    "v0.10.0（接口与构建链重构）：以 HOI4 Wiki Modding、1.20.2.1 官方 documentation（881 modifier / 597 trigger / "
    "554 effect）与 VNR v3.6 的 Modding_Tutorial.md、Guide.md、VNR_naval_defines.lua 为基准审计，"
    "v0.9.2 未知接口键 0、图标 / 本地化 / 括号全合法；重构主要是架构与基线对齐，玩法数值不变。"
    "单片脚本拆为 prism_protocol_code/src/ 模块化包，构建入口统一，并在构建时自动同步 mod/tools/gen_pact_sharing.py，"
    "从机制上杜绝旧生成器回退；国策树基线同步为 12 月 26 日更新的 1.20.2.1 原版 portugal.txt。",
    "v0.10.1（启动窗口奖励）与 v0.10.2（端点减负）分别见 8.2 与 3.6.1；v0.10.2 另在 "
    "POR_prism_factory_sharing_desc 补充「解锁一个决议『向<目标国>开启渗透窗口』」，使国策描述与实际解锁的分类一致。",
    "交付与同步：每个 mod 版本都打包为「Prism Protocol-棱镜协议 v<版本号>.zip」留在工作空间，"
    "并同步 workshop/workshop_desc_zh/en/pt.txt 与 workshop_title_tags.txt；本版对应设计文档 v2.16。",
])
L("8.14 末尾新增实装变更说明", "6 段：v0.9.1 / v0.9.2 / v0.10.0 / v0.10.1 / v0.10.2 / 交付同步")

# ==================== 六、8.15 逐 tag 规模口径 ====================
rep("（8.14 的做法，两百个 tag 乘三条决议）", "（8.14 的做法，87 国乘五条决议）")
rep("只是决议从三条变成六百条。", "只是决议从三条变成 87 国逐 tag 各一份（共 435 条）。")
rep("逻辑不变、决议数变成六百。", "逻辑不变、决议按 87 国逐 tag 生成。")
rep("逻辑不变、决议从三条变六百条。", "逻辑不变、决议按 87 国逐 tag 生成。")
L("8.15 / 附录 D 的 tag 规模", "两百 tag / 六百条 -> 87 国 / 435 条")

# ==================== 七、7.x / 9.x / 11.x / 附录 ====================
rep("mod v0.9.0 覆写原版 common/ideas/portugal.txt",
    "mod v0.9.0 起（v0.10.2 未变）覆写原版 common/ideas/portugal.txt")
rep("当前 mod v0.9.0 的 POR_shield_extreme_idea 只含陆军、海军与造价修改",
    "当前 mod v0.10.2 的 POR_shield_extreme_idea 只含陆军、海军与造价修改")
rep("但当前 mod v0.9.0 中 POR_prism_push_left / right 的 ai_will_do 都是 base = 0",
    "但当前 mod v0.10.2 中 POR_prism_push_left / right 的 ai_will_do 都是 base = 0")
rep("间谍之都反间谍。v0.9.0 已把覆写后", "间谍之都反间谍。v0.9.0 起（v0.10.2 未变）已把覆写后")
rep("推条摩擦。v0.9.0 已取消冷却", "推条摩擦。v0.9.0 起（v0.10.2 未变）已取消冷却")
rep("当前实装环境为 1.20.2.1（VNR v3.6 + Toolpack without the Errors）。",
    "当前实装环境为 1.20.2.1（VNR v3.6 + Toolpack without the Errors）；v0.10.0 已按官方 documentation "
    "对 881 modifier / 597 trigger / 554 effect 做全量审计，unknown = 0。")
rep("名称 Prism Protocol-棱镜协议，版本 v0.9.0。",
    "名称 Prism Protocol-棱镜协议，版本 v0.10.2；构建链 prism_protocol_code/src/，"
    "入口 python -m prism_protocol_code.src.build，descriptor 的 remote_file_id = 3860246078。")
rep("已与 mod v0.9.0 对齐；原 1.17.3 的接口核验仅是设计基线",
    "已与 mod v0.10.2 对齐；原 1.17.3 的接口核验仅是设计基线")
rep("不能直接沿用人类的数值。",
    "不能直接沿用人类的数值。v0.10.0 已按 VNR_naval_defines.lua 复核：BASE_POSITIONING = 0.8、"
    "阵位惩罚上限 1.5 + 0.5 + 0.15、屏卫比 1:2、夜间鱼雷命中 +25% / 穿深 +35%；"
    "mod 的 positioning = 3.5 与轻 / 重炮命中 150 / 250 沿用 v2.15 设计口径不变。")
L("7.x / 9.x / 11.x / 附录 A / 附录 D", "版本口径统一到 v0.10.2，补审计与 VNR defines 依据")

# ==================== 八、v2.15 遗留的日期窗口措辞 ====================
rep("——1937.1.1 之后随时可点启动决议，不再有",
    "——国策完成后随时可点启动决议，不再有")
rep("它不会为一条隐藏分支去抢 1937.1.1 的日期线——等它排到这一项",
    "它不会为一条隐藏分支去抢国策排期——等它排到这一项")
rep("正确做法是给它一只脚本化的手，让它也能在日期跨线时按下启动决议。",
    "正确做法是给它一只脚本化的手，让它也能在国策完成、条件满足时按下启动决议。")
L("1.1 / 9.1 / 9.2 日期口径", "清除 v2.15 残留的日期窗口措辞")

# ==================== 写回 zip ====================
new_doc = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
with zipfile.ZipFile(DST, "w") as zout:
    for info, data in entries:
        zout.writestr(info, new_doc if info.filename == "word/document.xml" else data)
print("patched", len(log), "groups ->", DST)
for a, b in log:
    print("  -", a, "|", b)
