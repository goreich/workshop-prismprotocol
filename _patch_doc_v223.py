# -*- coding: utf-8 -*-
"""v2.22 -> v2.23：按 mod v0.10.6 实装口径修订设计文档（不覆盖 v2.22）。

同步三项改动：
1) 国策「棱镜协议」swap_ideas 净差值：POR_prism_agency_core 新增 intelligence_agency_defense = 0.75、
   enemy_operative_capture_chance_factor = 0.20，使国策提示显示反间谍 +0.25、敌方特工被捕几率 +10%。
2) 右端点（POR_shield_extreme_idea）：删除 ship_hull_light 的鱼雷 -25% / 潜探 -10%，巡洋舰鱼雷 -0.15 → 0.15，
   screening_efficiency -0.15 → 0.15，保留轻舰造价上限 50。
3) 8.14 明确「定额 / 比例工厂捐赠无跨国家数量上限」，同步 README 历史残留清理与构建自检。
"""
import os
import shutil
import zipfile
from copy import deepcopy
from lxml import etree

BASE = r"C:/Users/zhaoc/3D Objects/OneNote Notebooks"
SRC = BASE + r"/棱镜协议-通用设计文档 v2.22.docx"
DST = BASE + r"/棱镜协议-通用设计文档 v2.23.docx"
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"

assert os.path.exists(SRC), SRC
assert SRC != DST
if os.path.exists(DST):
    os.remove(DST)
shutil.copyfile(SRC, DST)

with zipfile.ZipFile(DST, "r") as zin:
    entries = [(i, zin.read(i.filename)) for i in zin.infolist()]
root = etree.fromstring(dict((i.filename, b) for i, b in entries)["word/document.xml"])
body = root.find(W + "body")


def ptext(p):
    return "".join(t.text or "" for t in p.iter(W + "t"))


def set_ptext(p, text):
    runs = p.findall(W + "r")
    if runs:
        r0 = runs[0]
        for r in runs[1:]:
            p.remove(r)
        for c in list(r0):
            if c.tag != W + "rPr":
                r0.remove(c)
        t = etree.SubElement(r0, W + "t")
        t.set(XML_SPACE, "preserve")
        t.text = text
    else:
        r = etree.SubElement(p, W + "r")
        t = etree.SubElement(r, W + "t")
        t.set(XML_SPACE, "preserve")
        t.text = text


def all_p():
    return list(body.iter(W + "p"))


def find_unique(prefix, exact=False):
    hits = [p for p in all_p() if (ptext(p) == prefix if exact else ptext(p).startswith(prefix))]
    assert len(hits) == 1, (prefix, len(hits))
    return hits[0]


def rep_para(prefix, old, new, exact=False):
    p = find_unique(prefix, exact=exact)
    t = ptext(p)
    assert old in t, (prefix, old)
    set_ptext(p, t.replace(old, new, 1))
    print("rep:", prefix[:40], "->", new[:50])
    return p


def insert_after(anchor_p, lines):
    cur = anchor_p
    for line in lines:
        np = deepcopy(anchor_p)
        set_ptext(np, line)
        cur.addnext(np)
        cur = np
    print("inserted:", len(lines), "paragraphs after", ptext(anchor_p)[:40])


# 1) 封面版本
rep_para("基于 HOI4 1.20.2.1 接口与原版葡萄牙树的完整实现方案", "v0.10.5", "v0.10.6")
rep_para("载体国家：葡萄牙（POR）｜mod 名称", "v0.10.5", "v0.10.6")
rep_para("文档版本：v2.22", "文档版本：v2.22", "文档版本：v2.23", exact=True)
rep_para("实装口径说明：", "「Prism Protocol-棱镜协议」v0.10.5 为准", "「Prism Protocol-棱镜协议」v0.10.6 为准")

# 2) 5.4 右端点海军（说明段 + 代码块 + 实装口径补充）
rep_para("右侧的海军封锁只用一条上限：",
         "巡洋不设限也不降价——它是这条轴的中间物，谁都能造，谁都不便宜。",
         "巡洋不设造价上限也不降价——它是这条轴的中间物；v0.10.6 起给它鱼雷攻击 +15% 的增益，并撤去右端对轻舰鱼雷与对潜探测的削弱。")

rep_para("# 前排：造价写死，数值削弱", "# 前排：造价写死，数值削弱",
         "# 前排：造价写死；v0.10.6 删除轻舰鱼雷/潜探削弱，巡洋舰鱼雷 +15%", exact=True)

# 删除 5.4 代码块里的 ship_hull_light 五行（精确按相邻块定位）
children = list(body)
idx_light = None
for i in range(len(children) - 5):
    if children[i].tag == W + "p" and ptext(children[i]) == "ship_hull_light = {":
        seg = [ptext(children[i + k]).strip() for k in range(5)]
        if seg[1] == "torpedo_attack = -0.25" and seg[2] == "sub_detection = -0.10" and seg[3] == "instant = yes" and seg[4] == "}":
            idx_light = i
            break
assert idx_light is not None, "5.4 ship_hull_light block not found"
anchor_light = children[idx_light]
set_ptext(anchor_light, "# v0.10.6：删除 ship_hull_light 块（原鱼雷攻击 -0.25、对潜探测 -0.10 不再施加）")
for k in range(4, 0, -1):
    body.remove(children[idx_light + k])
print("5.4 ship_hull_light block replaced by 1 comment line")

rep_para("torpedo_attack = -0.15", "torpedo_attack = -0.15", "torpedo_attack = 0.15", exact=True)
rep_para("screening_efficiency = -0.15", "screening_efficiency = -0.15", "screening_efficiency = 0.15", exact=True)

p917 = find_unique("screening_without_screens 是盾牌侧的设计灵魂")
insert_after(p917, [
    "v0.10.6 实装口径（右端点海军减负）：POR_shield_extreme_idea 的 equipment_bonus 中，ship_hull_light 整块删除（不再施加轻型舰船鱼雷攻击 −25% 与对潜探测 −10%）；ship_hull_cruiser 的 torpedo_attack 由 −0.15 改为 +0.15（巡洋舰鱼雷攻击 +15%）；modifier 中的 screening_efficiency 由 −0.15 改为 +0.15（屏卫效率 +15%）。保留未要求改动的部分：production_cost_max_ship_hull_light = 50（与 POR_band_R3 一致）、主力舰与航母强化、虚空屏卫 +30%、省油与重炮修正、潜艇护航以及本土核心防御修正不变。游戏内「右端点 · 宪法冻结」tooltip 的激活效果与「盾牌侧 · 后排压倒」精神提示同步显示上述新值。"
])

# 3) 棱镜情报核心与反间谍说明（7.2 / 7.4 / 8.2 / 8.8）
rep_para("表中「建立」一行在 1.17 里有精确的引擎定义：",
         "POR_prism_agency_core 为特工位 +2、四系情报各 +20%、情报网增长 +50%——",
         "POR_prism_agency_core 为特工位 +2、四系情报各 +20%、情报网增长 +50%（v0.10.6 起另含反间谍 +0.75、敌方特工被捕几率 +20%）——")

p1272 = find_unique("本段代码是原始设计提案；当前 mod v0.10.3")
t = ptext(p1272)
t = t.replace("当前 mod v0.10.3 的 POR_shield_extreme_idea", "当前 mod v0.10.6 的 POR_shield_extreme_idea")
t = t.replace("已实装的反间谍修正在覆写后的原版「间谍之都」精神中：intelligence_agency_defense = +0.5（原版为 −0.25）。",
              "已实装的反间谍修正有两处：覆写后的原版「间谍之都」精神为 intelligence_agency_defense = +0.5（原版为 −0.25）；完成「棱镜协议」后换入的 POR_prism_agency_core 为 intelligence_agency_defense = +0.75（相对间谍之都净 +0.25）。")
set_ptext(p1272, t)
print("7.4 counter-intel note updated")

# 在 8.2 国策代码块（以 swap_ideas 结尾的 } 与 }）之后插入 v0.10.6 说明
swap_p = find_unique("        swap_ideas = { remove_idea = POR_the_capital_of_espionage add_idea = POR_prism_agency_core }")
# 插入位置：swap_p 所在的 focus 代码块闭合之后（其后连续两行 }）
sib1 = swap_p.getnext()
sib2 = sib1.getnext() if sib1 is not None else None
assert sib1 is not None and ptext(sib1).strip() == "}" and sib2 is not None and ptext(sib2).strip() == "}"
# 若 sib2 后紧跟空段，插在空段前
anchor_end = sib2
insert_after(anchor_end, [
    "v0.10.6 实装口径（「棱镜协议」反间谍与敌特抓捕净收益）：国策 tooltip 的「效果」栏对 swap_ideas 显示的是「新精神 − 被替换精神」的净差值。原「间谍之都」（mod 覆写后）为反间谍 +0.5、敌方特工被捕几率 +10%；v0.10.5 的 POR_prism_agency_core 未写这两项，导致减去原精神后在国策提示里显示为红色「反间谍 −0.50」「敌方特工被捕几率 −10%」。v0.10.6 在 POR_prism_agency_core 中加入 intelligence_agency_defense = 0.75 与 enemy_operative_capture_chance_factor = 0.20：0.75 − 0.50 = +0.25、0.20 − 0.10 = +10%，因此国策提示显示「反间谍 +0.25」「敌方特工被捕几率 +10%」，且替换完成后国家的实际净收益也正是这两项。原版「间谍之都」覆写值（+0.5）本身不变，POR_prism_agency_core 其余数值（特工位 +2、四系情报 +20%、网络增长 +50%）不变。"
])

rep_para("relative_position_id 把这枚国策钉在「巩固政权」右下方",
         "swap_ideas 用定制精神 POR_prism_agency_core（特工位 +2、四系情报 +20%、网络增长 +50%）替换原版间谍之都",
         "swap_ideas 用定制精神 POR_prism_agency_core（特工位 +2、四系情报 +20%、网络增长 +50%、反间谍 +0.75、敌方特工被捕几率 +20%，v0.10.6）替换原版间谍之都")

# 4) 8.14 工厂共享：国家数量上限说明
rep_para("8.14　工厂共享协定（v0.10.5 实装口径）",
         "8.14　工厂共享协定（v0.10.5 实装口径）",
         "8.14　工厂共享协定（v0.10.6 实装口径）", exact=True)
p2419 = find_unique("整条链与文档初版最大的差别：① 取消全局「两份封顶」")
insert_after(p2419, [
    "v0.10.6 国家数量上限口径（无跨国家限制）：定额工厂捐赠与比例工厂捐赠均不存在「一次不超过两个国家」或「全局两份封顶」的限制——生成代码中 POR_pact_count 自 v0.9.2 起已为 0 处；days_re_enable = 120 按决议 ID（逐 tag）独立计时，A 国签约进入冷却不会影响与 B 国签约。此前造成误解的两处来源已在 v0.10.6 清理：① mod 内 README.txt 的 v0.6.0~v0.7.0 历史段落仍残留「POR_pact_count < 2 没动」「两份封顶」字样，现已在该文件顶部加 v0.10.6 说明，并为全部历史 POR_pact_count 行加「已于 v0.9.2 移除」标注；② 定额决议描述中的「两份协定签完后…」改为明示「冷却 120 天（按目标国独立计算，不同国家互不影响）：不限国家数量」。sharing.py 同步加入构建断言：所有 POR_pact_fixed_<TAG> / POR_pact_ratio_<TAG> 的 visible / available 区段禁止出现 POR_pact_count、POR_pactn_ 或跨国家计数条件。注意：同一国家内部的「首签 / 第二份起」换档（POR_pactn_<TAG>：比例第二份 6%/12%/5%、定额代偿切换）属于单国档位，不是国家数量上限，本次保持不变。"
])
rep_para("路一 · 续签循环 POR_pact_fixed_<TAG>", "无全局份数上限", "无全局份数或国家数量上限（逐国冷却独立）")
rep_para("8.14.1　代码骨架（v0.10.2 沿用 v0.9.0 规则）",
         "8.14.1　代码骨架（v0.10.2 沿用 v0.9.0 规则）",
         "8.14.1　代码骨架（v0.10.6 沿用 v0.9.0 规则，无国家数量上限）", exact=True)

# 5) 交付与附录 D 版本同步与校验条目
rep_para("交付与同步：每个 mod 版本都打包为", "本版对应设计文档 v2.22", "本版对应设计文档 v2.23")
rep_para("VNR 接入依赖链：游戏 1.20.2.1，",
         "版本 v0.10.4；构建链 prism_protocol_code/src/，入口 python -m prism_protocol_code.src.build，descriptor 的 remote_file_id = 3860246078。",
         "版本 v0.10.6；构建链 prism_protocol_code/src/，入口在 prism_protocol_code 所在目录（本机 Desktop/workshop）执行 python -m prism_protocol_code.src.build（build.py 已改为按包目录解析 sharing.py，并在 descriptor 与外层 .mod 模板中保留 remote_file_id = 3860246078）。")

sectPr = body.find(W + "sectPr")
last_p = [c for c in body if c.tag == W + "p"][-1]
for line in [
    "v0.10.6 swap_ideas 净差值校验：POR_prism_agency_core 的 intelligence_agency_defense = 0.75、enemy_operative_capture_chance_factor = 0.20 必须与「间谍之都」覆写值 0.5 / 0.10 成对核对；若将来调整间谍之都覆写值，国策「棱镜协议」提示上的 +0.25 / +10% 也要同步重算。",
    "v0.10.6 右端点校验：POR_shield_extreme_idea 的 equipment_bonus 不再包含 ship_hull_light 块；ship_hull_cruiser 的 torpedo_attack = 0.15，modifier 的 screening_efficiency = 0.15；production_cost_max_ship_hull_light = 50 保留。",
    "v0.10.6 工厂协定校验：构建后检索 PRISM_sharing_decisions.txt，POR_pact_count 必须为 0 处；不得从 v0.7.0 旧生成器或 README 历史段落恢复任何全局份数 / 国家数上限。",
]:
    np = deepcopy(last_p)
    set_ptext(np, line)
    if sectPr is not None:
        sectPr.addprevious(np)
    else:
        body.append(np)
print("Appendix D appended 3 checklist items")

new_doc = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
with zipfile.ZipFile(DST, "w") as zout:
    for info, data in entries:
        zout.writestr(info, new_doc if info.filename == "word/document.xml" else data)
print("->", DST, os.path.getsize(DST), "bytes")
