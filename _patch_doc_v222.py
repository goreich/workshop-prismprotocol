# -*- coding: utf-8 -*-
"""v2.21 -> v2.22：彻底删除原第九章（AI 国家运营，现 8.16），并补齐 8.14.6 的代码骨架与流程。"""
import shutil, zipfile
from copy import deepcopy
from lxml import etree

BASE = r"C:/Users/zhaoc/3D Objects"
SRC = BASE + r"/OneNote Notebooks/棱镜协议-通用设计文档 v2.21.docx"
DST = BASE + r"/OneNote Notebooks/棱镜协议-通用设计文档 v2.22.docx"
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"

shutil.copyfile(SRC, DST)
with zipfile.ZipFile(DST, "r") as zin:
    entries = [(i, zin.read(i.filename)) for i in zin.infolist()]
root = etree.fromstring(dict((i.filename, b) for i, b in entries)["word/document.xml"])
body = root.find(W + "body")

def ptext(p): return "".join(t.text or "" for t in p.iter(W + "t"))
def set_ptext(p, text):
    runs = p.findall(W + "r")
    if runs:
        r0 = runs[0]
        for r in runs[1:]: p.remove(r)
        for c in list(r0):
            if c.tag != W + "rPr": r0.remove(c)
        t = etree.SubElement(r0, W + "t"); t.set(XML_SPACE, "preserve"); t.text = text
    else:
        r = etree.SubElement(p, W + "r"); t = etree.SubElement(r, W + "t"); t.set(XML_SPACE, "preserve"); t.text = text

children = list(body)
def idx(prefix):
    hits = [i for i, e in enumerate(children) if e.tag == W + "p" and ptext(e).startswith(prefix)]
    assert len(hits) == 1, (prefix, hits[:5])
    return hits[0]

i_816 = idx("8.16　AI 国家运营")
i_ch9 = idx("第九章　PVP 对局策略")

# 1) 删除 8.16 整段（原第九章 AI 国家运营）
removed = children[i_816:i_ch9]
for e in removed: body.remove(e)
print("deleted AI chapter:", len(removed), "elements")

# 2) 目录删除 8.16~8.16.7 行
tbl = body.findall(W + "tbl")[0]
for row in list(tbl.findall(W + "tr")):
    txt = " ".join(ptext(p) for p in row.iter(W + "p"))
    if "8.16" in txt:
        tbl.remove(row)
        print("TOC removed:", txt[:60])

# 3) 清理正文对已删章节的交叉引用
for p in body.findall(W + "p"):
    t = ptext(p)
    new = t
    if "换路要靠 8.16.5 的 ai_equipment 分层用 factor = 0 补上。" in t:
        new = t.replace("指望价格让 AI 换路是无效的，换路要靠 8.16.5 的 ai_equipment 分层用 factor = 0 补上。",
                        "指望价格让 AI 换路是无效的，必须靠 ai_equipment 分层用 factor = 0 补上。")
    elif "这一点在8.16 的 ai_strategy 里要补一条。" in t:
        new = t.replace("这一点在8.16 的 ai_strategy 里要补一条。", "这一点需要在 ai_strategy 里补一条。")
    elif "AI 的运营逻辑见 8.16，" in t:
        new = t.replace("AI 的运营逻辑见 8.16，", "")
    elif "策略与运营分别在第九章、8.16。" in t:
        new = t.replace("策略与运营分别在第九章、8.16。", "策略见第九章，护栏与实测清单见本章。")
    elif "本版对应设计文档 v2.21" in t:
        new = t.replace("本版对应设计文档 v2.21", "本版对应设计文档 v2.22")
    elif t == "文档版本：v2.21":
        new = "文档版本：v2.22"
    if new != t:
        set_ptext(p, new)
        print("xref:", t[:60], "->", new[:60])

# 4) 补齐 8.14.6：在 8.14.6 末尾段落之后插入代码骨架与流程/规模说明
ps = body.findall(W + "p")
anchor = next(p for p in ps if ptext(p).startswith("8.14.6　促使目标国释放"))
# 找到 8.14.6 最后一段（最后一个以「效果在 <FROM> 作用域执行」开头的段落）
last = None
start_i = ps.index(anchor)
for p in ps[start_i:]:
    if ptext(p).startswith("效果在 <FROM> 作用域执行"):
        last = p
    elif ptext(p).startswith("入口。人的第一步"):
        break
assert last is not None

extra_lines = [
    "代码骨架（POR_release_<FROM>_<TAG>，生成器逐对输出）：",
    "POR_release_GER_BAY = { icon = generic_form_nation  cost = 75  fire_only_once = yes",
    "    visible = { country_exists = GER  has_decision = POR_share_GER  NOT = { country_exists = BAY }  NOT = { has_country_flag = POR_released_GER_BAY } }",
    "    available = { has_decision = POR_share_GER  NOT = { GER = { is_subject_of = ROOT } }  NOT = { country_exists = BAY }",
    "                  GER = { has_opinion = { target = ROOT value > 79 } }  network_strength = { target = GER value > 59 }",
    "                  GER = { has_war = no }  NOT = { has_country_flag = POR_released_GER_BAY } }",
    "    complete_effect = { GER = { release = BAY }  set_country_flag = POR_released_GER_BAY }",
    "    ai_will_do = { base = 0 } }",
    "代码：释放后 <TAG> 存在且为 <FROM> 的傀儡；旗标 POR_released_<FROM>_<TAG> 阻止同一对重复释放，但不同 <TAG> 彼此独立，因此每次仍只释放一个。",
    "可释放 tag 的完整渗透链（v0.10.5 补齐）：232 个可释放目标中，15 个本来就在 87 国工业清单内，已有五条决议与六枚精神；其余 217 个无 1936 工业数据，v0.10.5 为其生成 POR_share_<TAG>（开窗 50 政治点、365 天）、POR_flip_<TAG>（换政府 75 政治点、全国情报网 > 49）与 POR_puppet_<TAG>（傀儡化 100 政治点、苛刻条件）三条决议与本地化，不生成工厂协定与收益精神，以免无工业小国造成数据膨胀。",
    "因此完整流程为：对 <FROM> 开窗 → POR_release_<FROM>_<TAG>（<TAG> 成为 <FROM> 的傀儡）→ 对 <TAG> 开窗 POR_share_<TAG> → 换政府 POR_flip_<TAG>（执政党改为葡萄牙意识形态）→ POR_puppet_<TAG>（set_autonomy = { target = <TAG> autonomy_state = autonomy_puppet }，把宗主改为葡萄牙）。原有 POR_puppet_<FROM> 直接傀儡路径保留，玩家可在「直接吞原宗主」与「逐个释放再改宗」之间自行取舍。",
    "规模与校验：8.14 决议总数 435（v0.9.2 工业 87 国）→ 716（v0.10.4 加 281 条释放）→ 1367（v0.10.5 加 217×3 条可释放 tag 渗透链）；全 mod 本地化键 2055 → 2617 → 3919；232 个可释放目标全部拥有 POR_share 与 POR_puppet，缺失 0，括号平衡、无重复键。",
]
for line in extra_lines:
    np = deepcopy(anchor)
    set_ptext(np, line)
    last.addnext(np)
    last = np
print("8.14.6 appended:", len(extra_lines), "paragraphs")

new_doc = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
with zipfile.ZipFile(DST, "w") as zout:
    for info, data in entries:
        zout.writestr(info, new_doc if info.filename == "word/document.xml" else data)
print("->", DST)
