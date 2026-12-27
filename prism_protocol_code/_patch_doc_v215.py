# -*- coding: utf-8 -*-
"""按 mod v0.9.0 实装口径修订设计文档 v2.14 -> v2.15（保留原版式与图片）。"""
import os, re, shutil, zipfile
from copy import deepcopy
from lxml import etree

SRC = r"C:/Users/zhaoc/3D Objects/OneNote Notebooks/棱镜协议-通用设计文档 v2.14.docx"
DST = r"C:/Users/zhaoc/3D Objects/OneNote Notebooks/棱镜协议-通用设计文档 v2.15.docx"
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

def rep(sub, new, exact=False):
    p = find_p(sub)
    old = ptext(p)
    if exact:
        assert old == sub, (sub, old[:80])
        out = new
    else:
        assert sub in old, (sub, old[:80])
        out = old.replace(sub, new, 1)
    set_ptext(p, out)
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
    hits = []
    for tbl in body.findall(W + "tbl"):
        for c in tbl.iter(W + "tc"):
            if sub in cell_text(c):
                hits.append(c)
    assert len(hits) == 1, (sub, len(hits))
    set_cell_text(hits[0], new)

log = []
def L(label, old, new=None):
    log.append((label, str(old)[:50], str(new or '')[:50]))

# ---------------- 封面 / 版本 ----------------
L("封面基线", rep("基于 HOI4 1.17.3 接口与原版葡萄牙树的完整实现方案",
                  "基于 HOI4 1.20.2.1 接口与原版葡萄牙树的完整实现方案（mod v0.9.0 实装口径）"))
L("封面载体", rep("载体国家：葡萄牙（POR）",
                  "载体国家：葡萄牙（POR）｜mod 名称：Prism Protocol-棱镜协议｜mod 版本：v0.9.0"))
L("封面版本", rep("文档版本：v2.7", "文档版本：v2.15", exact=True))
# 插入实装口径说明
cover = find_p("文档版本：v2.15")
note = deepcopy(cover)
set_ptext(note, "实装口径说明：本文档保留原设计方案的论证与未实装条目；凡涉及已实装机制的触发条件、数值与代码，以当前 mod「Prism Protocol-棱镜协议」v0.9.0 为准。"
                 "硬前置：原版海军重置（VNR v3.6）；工具链：Toolpack without the Errors；supported_version = 1.20.*；mod 版本规则 x.y.z（第一位彻底翻新、第二位大更新、第三位小更新）；"
                 "每次更新均打包 zip 留在工作空间并同步修改说明文档。目录页码沿用 v2.14 排版参考。")
cover.addnext(note)

# ---------------- 目录 ----------------
L("目录3.5", rep_cell("3.5　推条手段与摩擦设计", "3.5　推条手段与即时重复设计"))
L("目录8.2", rep_cell("8.2　触发机制：1937 年 1 月 1 日之后的启动窗口",
                     "8.2　触发机制：完成国策「棱镜协议」后的启动窗口"))
L("目录8.14.3", rep_cell("8.14.3　生成器：每个 tag 四枚精神", "8.14.3　生成器：每个 tag 六枚精神"))
L("目录8.14.4", rep_cell("8.14.4　必须核实的四件事", "8.14.4　已核实的关键接口"))
L("目录8.14.5", rep_cell("8.14.5　风险", "8.14.5　风险与护栏"))

# ---------------- 1.1 / 2.1 / 2.2 / 2.3.4 ----------------
L("1.1定位", rep("它的入口是一个带下界的启动窗口：情报机构已建成、萨拉查执政，且日期晚于 1937 年 1 月 1 日",
                 "它的入口是完成国策「棱镜协议」后出现的启动窗口：走完原版「间谍之都」、情报机构已建成、萨拉查执政即可点亮「棱镜协议」国策；国策完成时写入 POR_prism_unlocked 并激活权力平衡条，随后可点一次性启动决议（0 政治点）打开后续窗口。原「1936.2.1 之前」与「1937.1.1 之后」的日期门槛以及自动补全原版国策的逻辑均已删除"))
L("2.1基线", rep("版本为 1.17.3（launcher-settings.json 的 rawVersion 为 1.17.3.0）",
                 "版本为 1.20.2.1（Operation Postern v1.20.2.1.0f3f）；原 1.17.3 的接口核验结论保留为设计基线，实装口径以各章标注的 mod v0.9.0 为准"))
L("2.2表窗口", rep_cell("1937.1.1 后的启动窗口",
                       "完成国策「棱镜协议」后开启启动窗口 | decision available + has_completed_focus = POR_prism_protocol | 已验证 | 根国策完成时写旗并激活平衡条，启动决议再看已完成国策，见 8.2"))
L("2.3.4第一", rep("三个必须先钉死的边界。第一，1.17 中建立情报机构不是决议",
                   "三个必须先钉死的边界。第一，1.20 中建立情报机构不是决议"))
L("2.3.4第一后", rep("1937 年 1 月 1 日窗口打开时，只有提前建好机构的人能立刻点决议；没建的，从按下按钮那天再等 30 天。",
                     "根国策「棱镜协议」完成、启动决议亮起时，只有提前建好机构的人能立刻点决议；没建的，从按下按钮那天再等 30 天。"))
L("2.3.4第二", rep("第二，国策的 available 是持续检查的：日期下界（date > 1937.1.1）本身不会过期，一旦为真就不回退",
                   "第二，根国策「棱镜协议」不再先认旗帜：走完原版「间谍之都」即可点亮，完成时写入 POR_prism_unlocked、初始化 POR_puppet_count = 0 并激活平衡条；一次性启动决议的 available 改为 has_completed_focus = POR_prism_protocol（不再看日期）"))

# ---------------- 3.5 推条 ----------------
L("3.5标题", rep("3.5　推条手段与摩擦设计", "3.5　推条手段与即时重复设计"))
L("3.5表决议", rep_cell("消耗政治点与时间", "15 政治点，即时可重复、无冷却"))
L("3.5摩擦", rep("摩擦设计的核心是「反向成本高于正向」。具体实现上，向当前方向的反方向推条时，决议的政治点消耗翻倍，且冷却时间延长 50%。这样做的效果是：玩家可以在局势变化时转向，但每次转向都要付出真实代价，从而避免「墙头草」式的无成本横跳。",
                 "v0.9.0 实装口径：本方案原设的「反向成本翻倍 + 冷却延长 50%」摩擦并未实装。当前「向左一格 / 向右一格」仅保留在权力平衡窗口（POR_bop_category），15 政治点、每次立刻 ±0.10，无 days_remove、无 days_re_enable、无锁旗标与每日解锁 tick，按钮点击后不会消失，可连续点击直到平衡条到端点（左端 -1 / 右端 +1）。"
                 "紧急释宪另计：150 政治点、180 天冷却，只在右端点（> 0.75）可用，立刻把平衡条推回 -0.25 并挂 90 天稳定度惩罚精神。"))

# ---------------- 7.1 / 7.2 / 7.3 / 7.4 ----------------
L("7.1基准", rep("原版树里甚至已经有一枚「间谍之都」精神（POR_the_capital_of_espionage）：特工位 +1、四系情报各 +5%，本方案的情报强度全部以它为对照基准。",
                 "原版树里甚至已经有一枚「间谍之都」精神（POR_the_capital_of_espionage）：特工位 +1、四系情报各 +5%、敌特抓捕 +10%、反间谍 −0.25。mod v0.9.0 覆写原版 common/ideas/portugal.txt，只把该精神的 intelligence_agency_defense 从 −0.25 改为 +0.5（反间谍 +0.5），其余数值不变；分支核心国策完成时再用定制精神 POR_prism_agency_core 替换它。"))
L("7.2第0段", rep("原版的「间谍之都」精神（特工位 +1、四系情报 +5%）可以视作这条成长线的第 0 段",
                   "覆写后的「间谍之都」精神（特工位 +1、四系情报 +5%、反间谍 +0.5）可以视作这条成长线的第 0 段；POR_prism_agency_core 为特工位 +2、四系情报各 +20%、情报网增长 +50%"))
L("7.3标题", rep("7.3　左侧：进攻性情报", "7.3　左侧：进攻性情报（设计提案，端点精神未实装情报块）"))
L("7.4标题", rep("7.4　右侧：防御性情报", "7.4　右侧：防御性情报（设计提案，端点精神未实装情报块）"))
L("7.4反间谍说明", rep("intelligence_agency_defense 就是游戏内显示的「反间谍」数值，设为 5 对应你要求的 +5。",
                        "本段代码是原始设计提案；当前 mod v0.9.0 的 POR_shield_extreme_idea 只含陆军、海军与造价修改，没有情报块。已实装的反间谍修正在覆写后的原版「间谍之都」精神中：intelligence_agency_defense = +0.5（原版为 −0.25）。作为设计基线，intelligence_agency_defense 即游戏内显示的「反间谍」数值；提案中的 5 点对应初版 +5 设想。"))

# ---------------- 8.1 ----------------
L("8.1挂载", rep("棱镜协议不另起炉灶：全部新增国策放进独立的 focus 文件，通过 relative_position_id 挂在 1.17 原版葡萄牙树的政治区上，原版文件一行不改。",
                 "棱镜协议不另起炉灶：mod v0.9.0 以当前安装的 1.20.2.1 原版 common/national_focus/portugal.txt 为基线复制到 mod 同名路径，再追加 22 枚 PRISM 国策，通过 relative_position_id 挂在「间谍之都」正下方；绝对列 43~51、行 11~20，与原版树（行 0~9）零重叠，全树共 43 枚 focus。"))
L("8.1图注", rep("图：第八章国策树全图（钢铁雄心4 1.17 原版国策树样式",
                 "图：第八章国策树全图（钢铁雄心4 1.20 原版国策树样式"))
L("8.1表锚点", rep_cell("分支核心完成时将其替换为定制精神",
                       "mod 覆写本精神：反间谍由 −0.25 改 +0.5；棱镜协议完成时替换为 POR_prism_agency_core"))
L("8.1表共用", rep_cell("窗口决议写入旗帜",
                       "根国策完成时写 POR_prism_unlocked 并初始化 POR_puppet_count = 0；启动决议再看已完成国策"))

# ---------------- 8.2 整段替换 ----------------
ps = body.findall(W + "p")
i_start = next(i for i, p in enumerate(ps) if ptext(p).startswith("8.2　触发机制："))
i_end = next(i for i, p in enumerate(ps) if ptext(p).startswith("8.3　阵营创建："))
# 保留标题，替换其后直到 8.3 之前的内容
anchor = ps[i_start]
for el in list(body):
    if el is anchor:
        continue
    # 通过位置判断：收集 anchor 与 8.3 标题之间的 body 子元素
    pass
children = list(body)
a = children.index(anchor)
b = next(k for k in range(a + 1, len(children)) if children[k] in ps and ptext(children[k]).startswith("8.3　阵营创建："))
for el in children[a + 1: b]:
    body.remove(el)
new_82 = [
    "mod v0.9.0 已彻底取消日期门槛与自动补全原版国策链。入口顺序是：原版「间谍之都」→ 国策「棱镜协议」（POR_prism_protocol，cost 10，萨拉查执政即可，不再先看 POR_prism_unlocked）→ 完成奖励写入 POR_prism_unlocked、初始化 POR_puppet_count = 0、创建阵营、激活权力平衡条并替换「间谍之都」精神 → 一次性启动决议 POR_prism_protocol_trigger 亮起（0 政治点、只可一次）→ 之后按 8.13 / 8.14 走工业与渗透链。",
    "# common/national_focus/portugal.txt（根国策，节选）",
    "focus = {",
    "    id = POR_prism_protocol",
    "    available = { has_country_leader = { character = POR_antonio_de_oliveira_salazar ruling_only = yes } }",
    "    prerequisite = { focus = POR_the_capital_of_espionage }",
    "    relative_position_id = POR_the_capital_of_espionage",
    "    x = 0",
    "    y = 7",
    "    completion_reward = {",
    "        set_country_flag = POR_prism_unlocked",
    "        set_variable = { POR_puppet_count = 0 }",
    "        set_rule = { can_create_factions = yes }",
    "        create_faction_from_template = { template = faction_template_prism_protocol name = PRISM_PROTOCOL_FACTION }",
    "        set_power_balance = { id = POR_spear_vs_shield set_default = yes }",
    "        swap_ideas = { remove_idea = POR_the_capital_of_espionage add_idea = POR_prism_agency_core }",
    "    }",
    "}",
    "",
    "# common/decisions/PRISM_decisions.txt",
    "POR_prism_category = {",
    "    POR_prism_protocol_trigger = {",
    "        icon = generic_operation",
    "        cost = 0",
    "        fire_only_once = yes",
    "        visible = { original_tag = POR  has_dlc = \"La Resistance\" }",
    "        available = {",
    "            has_intelligence_agency = yes",
    "            has_country_leader = { character = POR_antonio_de_oliveira_salazar ruling_only = yes }",
    "            # v0.8.0：不再看日期，改看已完成国策「棱镜协议」",
    "            has_completed_focus = POR_prism_protocol",
    "        }",
    "        complete_effect = { set_country_flag = POR_prism_unlocked }",
    "        ai_will_do = { base = 0 }",
    "    }",
    "}",
    "",
    "权力平衡条与推条：平衡条在根国策完成时激活，推条按钮的 visible 为 has_country_flag = POR_prism_unlocked，因此平衡条一出现即可点。v0.9.0 起「向左一格 / 向右一格」只在 POR_bop_category 中各保留一个入口，15 政治点、±0.10、即时可重复、无冷却；主决议面板里的 _alt 第二入口已删除。",
    "",
    "PVP 读招随之改变：不再有「1937.1.1 之后看有没有点启动决议」的日期线，而是看葡萄牙走完「间谍之都」后是否立刻点亮「棱镜协议」与启动决议；情报机构仍需在启动决议前建成（5 座民工厂、30 天），但不再是开局一个月的死线。",
]
tpl = next(p for p in body.findall(W + "p") if ptext(p) == "文档版本：v2.15")
set_ptext(anchor, "8.2　触发机制：完成国策「棱镜协议」后的启动窗口（v0.8.0 实装）")
insert_at = b
for line in new_82:
    np = deepcopy(tpl)
    set_ptext(np, line)
    body.insert(insert_at, np)
    insert_at += 1
L("8.2整段", "旧窗口机制（date > 1937.1.1）", "新窗口机制（has_completed_focus）")

# ---------------- 8.3 ----------------
L("8.3版本", rep("国策完成时创建阵营。1.17 的阵营走模板系统",
                 "国策完成时创建阵营。1.20 的阵营走模板系统"))
L("8.3路径", rep("# common/factions/templates/POR.txt", "# common/factions/templates/PRISM_factions.txt"))

# ---------------- 8.14 整段替换 ----------------
ps = body.findall(W + "p")
a_p = next(p for p in ps if ptext(p).startswith("8.14　工厂共享协定"))
b_p = next(p for p in ps if ptext(p).startswith("8.15　七色光的终点"))
children = list(body)
a = children.index(a_p)
b = children.index(b_p)
for el in children[a:b]:
    body.remove(el)
new_814 = [
    "8.14　工厂共享协定（v0.9.0 实装口径）",
    "8.14 由国策 POR_prism_factory_sharing（cost 5，前置 POR_prism_crossroads，完成写 POR_factory_sharing_ready）解锁决议分类 POR_prism_sharing。生成器 mod/tools/gen_pact_sharing.py 读取当前安装游戏的 country_tags、history/countries 与 history/states，为每个非 POR 的 tag 输出 5 条决议与 6 枚精神，共 438 个 tag：2190 条决议、2628 枚精神；数据表 documentation/POR_pact_factories.csv 为唯一真源。",
    "整条链与文档初版最大的差别：① 取消全局「两份封顶」（POR_pact_count 限制已移除），改为 120 天冷却可循环续签；② 收益不再走离岸工厂 add_offsite_building，改为挂在葡萄牙身上的 120 天定时精神，普通 modifier 内的 donations（Flat 座数）；③ 工厂共享与傀儡化拆成两条并列路径，互不阻塞；④ 换政府同意识形态自动隐藏，去掉 fire_only_once；⑤ 反间谍、代偿等数值按 v0.7.0 / v0.9.0 口径固定。",
    "表：两条路径与四/五条决议（按 ENG 举例）",
    "① 开窗 POR_share_<TAG> | 50 政治点，days_remove = 365 / days_re_enable = 365 | visible: country_exists；available: NOT is_subject_of ROOT + has_opinion > 39 | modifier: operation_outcome +0.25、operation_cost −0.20 | ai_will_do base = 0",
    "② 换政府 POR_flip_<TAG> | 75 政治点，无 fire_only_once | visible: country_exists + has_decision POR_share + NOT (<TAG> = has_government = ROOT)；available 另加 network_strength = { target = <TAG> value > 49 } + NOT is_subject_of + NOT has_government = ROOT | 效果：<TAG> = { set_politics = { ruling_party = ROOT elections_allowed = no } } | 对方与葡萄牙同意识形态时不显示（自动跳过），若之后改变意识形态可重新出现",
    "路一 · 续签循环 POR_pact_fixed_<TAG> / POR_pact_ratio_<TAG> | 25 / 50 政治点，均 days_re_enable = 120，无全局份数上限 | 定额门槛：关系 > 59、目标总工厂 > 39；比例门槛：关系 > 79 | 均要求 has_decision POR_share + NOT is_subject_of ROOT；首签/续签用 has_variable = POR_pactn_<TAG> 判定，完成后 set_variable = { POR_pactn_<TAG> = 1 }",
    "路二 · 直接傀儡化 POR_puppet_<TAG> | 100 政治点 | 窗口开启 + 非傀儡 + has_government = ROOT + is_major = no + is_in_faction = no + has_war = no + threat > 0.49 + network_strength target > 69 + has_opinion > 79 + check_variable POR_puppet_count < 3 | 效果：set_autonomy = { target = <TAG> autonomy_state = autonomy_puppet } + add_to_variable POR_puppet_count = 1 | 不再要求「与该国签满 2 份」",
    "",
    "8.14.1　代码骨架（v0.9.0）",
    "# common/decisions/PRISM_sharing_decisions.txt（生成器逐 tag 输出）",
    "POR_share_ENG = { icon = generic_intelligence_operation  cost = 50  days_remove = 365  days_re_enable = 365",
    "    visible = { country_exists = ENG }",
    "    available = { NOT = { ENG = { is_subject_of = ROOT } }  ENG = { has_opinion = { target = ROOT value > 39 } } }",
    "    modifier = { operation_outcome = 0.25  operation_cost = -0.20 }  ai_will_do = { base = 0 } }",
    "",
    "POR_flip_ENG = { icon = generic_political_discourse  cost = 75",
    "    visible = { country_exists = ENG  has_decision = POR_share_ENG  NOT = { ENG = { has_government = ROOT } } }",
    "    available = { has_decision = POR_share_ENG  network_strength = { target = ENG value > 49 }",
    "                  NOT = { ENG = { is_subject_of = ROOT } }  NOT = { ENG = { has_government = ROOT } } }",
    "    complete_effect = { ENG = { set_politics = { ruling_party = ROOT  elections_allowed = no } } }  ai_will_do = { base = 0 } }",
    "",
    "POR_pact_fixed_ENG = { icon = generic_construction  cost = 25  days_re_enable = 120",
    "    visible = { country_exists = ENG  has_decision = POR_share_ENG }",
    "    available = { has_decision = POR_share_ENG  NOT = { ENG = { is_subject_of = ROOT } }",
    "                  ENG = { has_opinion = { target = ROOT value > 59 } }  ENG = { num_of_factories > 39 } }",
    "    complete_effect = {",
    "        if = { limit = { has_variable = POR_pactn_ENG }  ENG = { add_ideas = POR_pact_ENG_fixed_2 } }",
    "        else = { ENG = { add_ideas = POR_pact_ENG_fixed_1 } }",
    "        add_timed_idea = { idea = POR_gain_ENG_fixed days = 120 }",
    "        set_variable = { POR_pactn_ENG = 1 } }",
    "    ai_will_do = { base = 0 } }",
    "",
    "POR_pact_ratio_ENG = { icon = generic_industry  cost = 50  days_re_enable = 120",
    "    visible = { country_exists = ENG  has_decision = POR_share_ENG }",
    "    available = { has_decision = POR_share_ENG  NOT = { ENG = { is_subject_of = ROOT } }",
    "                  ENG = { has_opinion = { target = ROOT value > 79 } } }",
    "    complete_effect = {",
    "        if = { limit = { has_variable = POR_pactn_ENG }  add_timed_idea = { idea = POR_gain_ENG_ratio_2 days = 120 } }",
    "        else = { add_timed_idea = { idea = POR_gain_ENG_ratio_1 days = 120 } }",
    "        add_ideas = POR_pact_ENG_ratio_1",
    "        set_variable = { POR_pactn_ENG = 1 } }",
    "    ai_will_do = { base = 0 } }",
    "",
    "POR_puppet_ENG = { icon = generic_form_nation  cost = 100",
    "    visible = { country_exists = ENG  has_decision = POR_share_ENG }",
    "    available = { has_decision = POR_share_ENG  NOT = { ENG = { is_subject_of = ROOT } }",
    "                  ENG = { has_government = ROOT }  ENG = { is_major = no }  ENG = { is_in_faction = no }",
    "                  ENG = { has_war = no }  threat > 0.49  network_strength = { target = ENG value > 69 }",
    "                  ENG = { has_opinion = { target = ROOT value > 79 } }  check_variable = { POR_puppet_count < 3 } }",
    "    complete_effect = { set_autonomy = { target = ENG autonomy_state = autonomy_puppet }",
    "                        add_to_variable = { POR_puppet_count = 1 } }  ai_will_do = { base = 0 } }",
    "",
    "8.14.2　定额与比例：两条结算通道（ donations 为 Flat 座数）",
    "量纲已核实：industrial_factory_donations / military_factory_donations / dockyard_donations 是 Flat 工厂座数，不是百分比。因此 v0.8.0 起把收益改为挂在葡萄牙身上的 120 天定时精神，普通 modifier 内写捐赠座数；120 天后失效，每 120 天可续签刷新，不叠加永久离岸工厂。",
    "定额档 POR_gain_<TAG>_fixed：民用 +1、军用 +1、船坞 +1，120 天。对方代偿按逐国计数分档挂在目标国身上（普通 modifier）：第一份 POR_pact_<TAG>_fixed_1 为 industrial_capacity_factory = −0.05 + production_speed_buildings_factor = −0.05；第二份起 POR_pact_<TAG>_fixed_2 只挂 stability_factor = −0.10（不再叠加产出/建造惩罚）。",
    "比例档：POR_gain_<TAG>_ratio_1 按目标国 1936 开局工业的第一份份额折算成整数座数；POR_gain_<TAG>_ratio_2 按第二份份额折算。v0.9.0 份额（较初版 35%/65%/25% 与 21%/39%/15% 两度下调）：第一份 民用 10% / 军用 20% / 船坞 8%（floor）；第二份 6% / 12% / 5%（floor）。无 1936 工业基数的 tag 兜底：第一份 2 / 3 / 0，第二份 1 / 1 / 0。永久贸易优惠 POR_pact_<TAG>_ratio_1 只保留 targeted_modifier 的 extra_trade_to_target_factor = 0.75（引擎支持的 against 类修正）。",
    "表：两档的数值与分野",
    "档位 | 民用 / 军用 / 船坞（120 天捐赠工厂） | 目标国代偿",
    "定额 第一份 | 1 / 1 / 1 | 工业产出 −5%、建造速度 −5%",
    "定额 第二份起 | 1 / 1 / 1 | 稳定度 −10%（不叠加产出/建造惩罚）",
    "比例 第一份 | 1936 工业的 10% / 20% / 8%（整数折算），另加额外贸易 +75% | 无",
    "比例 第二份起 | 1936 工业的 6% / 12% / 5%（整数折算） | 无",
    "示例：GER（35 / 28 / 10）第一份 3 / 5 / 0，第二份 2 / 3 / 0；ENG（32 / 14 / 19）第一份 3 / 2 / 1，第二份 1 / 1 / 0；USA（129 / 10 / 22）第一份 12 / 2 / 1，第二份 7 / 1 / 1。与 v0.7.0 的 15%/30%/10% 与 9%/18%/6% 相比进一步下调；所有座数按目标国 1936 工业一次性写死，不随对方后续工业增长变化。",
    "8.14.3　生成器：每个 tag 六枚精神、五条决议",
    "目标 tag 共 438 个（排除 POR）。生成器 mod/tools/gen_pact_sharing.py 输出五条决议：POR_share_<TAG>、POR_flip_<TAG>、POR_puppet_<TAG>、POR_pact_fixed_<TAG>、POR_pact_ratio_<TAG>；六枚精神：POR_gain_<TAG>_fixed、POR_gain_<TAG>_ratio_1、POR_gain_<TAG>_ratio_2（挂在葡萄牙，普通 modifier 的 donations）、POR_pact_<TAG>_ratio_1（targeted_modifier 的 extra_trade_to_target_factor）、POR_pact_<TAG>_fixed_1 与 POR_pact_<TAG>_fixed_2（挂在目标国，普通 modifier 的代偿）。本地化与主表同步生成；每次重跑 rebuild 时用 _build_mod_v030.py 调用。",
    "8.14.4　已核实的关键接口",
    " donations 字段量纲：Flat 座数，已按 1936 工业整数折算；普通 modifier 挂在葡萄牙生效，不再写进 targeted_modifier。",
    " extra_trade_to_target_factor：属 against 类修正，targeted_modifier 可承载，保留在 POR_pact_<TAG>_ratio_1 内；普通国家修正（代偿与 donations）一律不写 targeted_modifier。",
    " 改变意识形态：ruling_party = ROOT + elections_allowed = no 在 set_politics 内实测可用；同意识形态隐藏用 NOT = { <TAG> = { has_government = ROOT } } 双写 visible / available，去掉 fire_only_once 后可随政体变动重现。",
    " 定时收益与变量：add_timed_idea = { idea = POR_gain_<TAG>_* days = 120 } 到期自动摘除；首签/续签用 has_variable = POR_pactn_<TAG> 判定并 set_variable，避免未初始化变量比较；POR_puppet_count 在根国策完成时初始化为 0。",
    "8.14.5　风险与护栏",
    " 续签循环不封顶，但每次都要重新支付 25 / 50 政治点且受 120 天冷却约束，120 天收益与冷却对齐，不会叠加成永久存量。",
    " 定额与比例不互斥，可在同一目标上分别循环；两条路都不阻塞「直接傀儡化」，玩家可按需选择先榨取产能还是先收傀儡。",
    " 关系门槛：定额 60（> 59）、比例 80（> 79），在 PVP 中仍偏高，界面文案已写明原因。",
    " 8.13 与 8.14 抢的是国策排期与政治点预算，而非同一笔钱：十字路口一轮 150~200 点，单次签约 25~50 点。",
    "",
]
tpl2 = next(p for p in body.findall(W + "p") if ptext(p).startswith("8.14　工厂共享协定")) if False else tpl
insert_at = b
for line in new_814:
    np = deepcopy(tpl)
    set_ptext(np, line)
    body.insert(insert_at, np)
    insert_at += 1
L("8.14整段", "旧35/65/25两份封顶", "新10/20/8可续签两路")

# ---------------- 9.x / 10.x / 11.x / 附录 ----------------
L("9.1入口", rep("人的第一步是尽早建好情报机构、等 1937 年 1 月 1 日点启动决议",
                 "人的第一步是尽早建好情报机构、走完「间谍之都」点亮「棱镜协议」国策并点启动决议"))
L("9.1原则", rep("「1937.1.1 之后 + 机构 + 萨拉查」是这条线的身份",
                 "「完成国策棱镜协议（间谍之都 + 机构 + 萨拉查）+ 启动决议」是这条线的身份"))
L("9.1 AI脚本", rep("保证 1937.1.1 之后、条件满足的第一次每日检查就触发",
                    "保证国策完成后、条件满足的第一次每日检查就触发（当前 mod 仍将 ai_will_do 设为 base = 0，AI 不走这条线）"))
L("9.4 AI推条", rep("中局之后，AI 靠决议微调档位。写法与 MD 的第九条决议完全同构",
                     "原始设计中局之后 AI 靠决议微调档位，写法与 MD 的第九条决议同构；但当前 mod v0.9.0 中 POR_prism_push_left / right 的 ai_will_do 都是 base = 0（AI 不走棱镜协议），以下 ai_will_do 片段保留为设计提案"))
L("10.x时间线", rep("棱镜协议的窗口在 1937 年 1 月 1 日之后才开，而且不再关闭。",
                     "棱镜协议的窗口在完成国策「棱镜协议」之后才开，而且不再按日期关闭。"))
L("10.x抢线", rep("1936 年先看葡萄牙有没有把 5 座民工厂投给情报机构（30 天工期，藏不住）；1937 年 1 月 1 日过线后，看它有没有当天点下启动决议。",
                  "1936 年先看葡萄牙有没有把 5 座民工厂投给情报机构（30 天工期，藏不住）；走完「间谍之都」并点亮「棱镜协议」后，看它有没有当天点下启动决议。"))
L("10.x开法", rep("抢线：1936 年提前建机构，1937.1.1 一到就点决议",
                  "抢线：1936 年提前建机构，国策一亮就点启动决议"))
L("11.2反间谍", rep("反间谍数值。5 点在高水平对局中可能过强，建议从 4 开始测试。",
                     "间谍之都反间谍。v0.9.0 已把覆写后的 POR_the_capital_of_espionage 反间谍定为 +0.5（原版 −0.25）；设计提案中的端点反间谍 +5 未实装，如需回调只需修改 common/ideas/portugal.txt 该行。"))
L("11.2摩擦", rep("推条摩擦。反向成本翻倍可能过重，如果玩家反馈「不敢转向」，应下调到 1.5 倍。",
                   "推条摩擦。v0.9.0 已取消冷却、锁与反向成本，改为即时可重复（15 政治点、±0.10）；若实测认为可无成本刷满平衡条，应重新引入 15 天锁或 days_re_enable。"))
L("11.2窗口", rep("启动窗口的日期边界。date > 1937.1.1 在 1.19.3 的判定以实测为准；机构建成与跨过 1937.1.1 同日时，先由机构后由日期或反之，记入实测。",
                   "启动窗口条件。v0.8.0 起改为 has_completed_focus = POR_prism_protocol，不再依赖日期；根国策完成时写 POR_prism_unlocked，启动决议立即可点。"))
L("11.2 RT56", rep("整文件覆盖时确认本 mod 排在 RT56 之后且未误删 RT56 的坦克模块改动",
                    "当前仅启用 Toolpack without the Errors + VNR（不含 RT56），整文件覆盖需确认未误删工具链模块改动"))
L("附录A基线", rep("下表列出本方案使用的全部修正项，均已在 1.17.0 版本中验证存在。",
                   "下表列出本方案使用的全部修正项，原核验基线为 1.17.0，当前实装环境为 1.20.2.1（VNR v3.6 + Toolpack without the Errors）。"))
L("附录D BOM", rep("本地化文件必须是 UTF-8 with BOM，否则中文会乱码。",
                    "本地化文件必须是 UTF-8 with BOM + CRLF，否则中文会乱码；生成器与构建脚本已统一按该格式输出。"))
L("附录D依赖", rep("VNR 接入前核对依赖链：游戏 1.20 以上（本地 VNR v3.5.5 的 supported_version 为 1.20.*），RT56 → Last Stand → VNR → 本 mod 的加载顺序，1936 剧本开局。",
                   "VNR 接入依赖链：游戏 1.20.2.1，硬前置 dependencies = { \"原版海军重置\" }（VNR v3.6，supported_version = 1.20.*），工具链 Toolpack without the Errors；不涉及 RT56 / Last Stand / TFR，1936 剧本开局。mod 目录使用纯 ASCII 路径 mod/prism_protocol，名称 Prism Protocol-棱镜协议，版本 v0.9.0。"))
L("附录D方向", rep("extra_trade_to_target_factor 的方向要确认：本地化是「对宗主的额外贸易」，写在谁身上决定它有没有效果。",
                 "extra_trade_to_target_factor 方向已核实：写在葡萄牙的 targeted_modifier（tag = 目标国）内，平铺于 POR_pact_<TAG>_ratio_1；v0.9.0 取 0.75。"))
L("附录D量纲", rep("8.14 的 donations 量纲决定比例档怎么落地：截图显示百分比，但 TFR 用例里 CAN 写 50/250、PRC 决议写 3。若是工厂数，比例档要先按目标国工厂数换算并逐 tag 写死；定额档不走这条通道，不受影响。",
                   "8.14 的 donations 量纲已核实为 Flat 座数，比例档按目标国 1936 工业份额（10%/20%/8%、6%/12%/5%）换算整数逐 tag 写死，与定额档统一走 120 天定时收益精神。"))
L("VNR版本账", rep("VNR 的版本账。本地 VNR 副本是 v3.5.5「Sicilian Defense」，supported_version = 1.20.*；而本文档的接口核验基线是 1.17.3。这两个版本对不上",
                   "VNR 的版本账。当前 VNR 为 v3.6、supported_version = 1.20.*，游戏本体 1.20.2.1，已与 mod v0.9.0 对齐；原 1.17.3 的接口核验仅是设计基线"))
L("表38旗帜", rep_cell("1937.1.1 后即拿到旗帜",
                     "完成国策「棱镜协议」即拿到旗帜"))

# 附录 A 表：donations 行
for sub, new in [
    ("使用他国民用工厂；TFR 加拿大/中国决议在用，量纲待核", "Flat 座数：民用工厂捐赠座数；v0.8.0 起写在 120 天定时收益精神的普通 modifier"),
    ("使用他国军用工厂；TFR 用例同上，量纲待核", "Flat 座数：军用工厂捐赠座数；同上"),
    ("使用他国船坞；TFR 用例同上，量纲待核", "Flat 座数：船坞捐赠座数；同上"),
    ("额外贸易；TFR 澳大利亚/缅甸精神在用（0.5），方向待核", "对目标国额外贸易；targeted_modifier 内平铺，v0.9.0 取 0.75（已核实）"),
]:
    try:
        L("附录A表 " + sub.split(" ")[0], rep_cell(sub, new))
    except AssertionError as e:
        print("WARN table cell skip:", sub, e)

# ---------------- 写回 zip ----------------
new_doc = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
with zipfile.ZipFile(DST, "w") as zout:
    for info, data in entries:
        if info.filename == "word/document.xml":
            data = new_doc
        zout.writestr(info, data)
print("patched", len(log), "locations ->", DST)
for a, b, c in log[:10]:
    print(" ", a, "|", b, "->", c)
