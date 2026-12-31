# -*- coding: utf-8 -*-
"""按 mod v0.10.3 实装口径修订设计文档 v2.16 -> v2.17（保留版式与国策树图）。"""
import os, shutil, zipfile
from lxml import etree

BASE = r"C:/Users/zhaoc/3D Objects"
SRC = BASE + r"/OneNote Notebooks/棱镜协议-通用设计文档 v2.16.docx"
DST = BASE + r"/OneNote Notebooks/棱镜协议-通用设计文档 v2.17.docx"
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
def find_p(sub, start=0):
    hits = [i for i in range(start, len(body.findall(W + "p"))) if sub in ptext(body.findall(W + "p")[i])]
    assert len(hits) == 1, (sub, hits[:5])
    return body.findall(W + "p")[hits[0]]
def rep_all(sub, new):
    ps=body.findall(W + "p"); n=0
    for p in ps:
        t=ptext(p)
        if sub in t:
            set_ptext(p, t.replace(sub, new)); n+=1
    assert n>0, sub
    print("rep_all:", sub[:40], "x", n)
def rep_at(sub, new, anchor):
    ps=body.findall(W + "p")
    start=next(i for i,p in enumerate(ps) if anchor in ptext(p))
    hits=[i for i in range(start,len(ps)) if sub in ptext(ps[i])]
    assert len(hits)>=1, (sub,anchor)
    p=ps[hits[0]]; old=ptext(p)
    set_ptext(p, old.replace(sub,new,1))
    print("rep_at:", sub[:40], "->", new[:40])
def rep(sub, new):
    p = find_p(sub); old = ptext(p)
    assert sub in old
    set_ptext(p, old.replace(sub, new, 1))
    print("rep:", sub[:45], "->", new[:45])

# 封面与全局版本
rep("mod v0.10.2 实装口径", "mod v0.10.3 实装口径")
rep("mod 版本：v0.10.2", "mod 版本：v0.10.3")
rep("文档版本：v2.16", "文档版本：v2.17")
rep("以当前 mod「Prism Protocol-棱镜协议」v0.10.2 为准",
    "以当前 mod「Prism Protocol-棱镜协议」v0.10.3 为准")
rep("（v0.10.2 沿用）", "（v0.10.3 沿用）")
rep("8.14　工厂共享协定（v0.10.2 实装口径）", "8.14　工厂共享协定（v0.10.3 实装口径）")
rep("本版对应设计文档 v2.16", "本版对应设计文档 v2.17")
rep("版本 v0.10.2；构建链 prism_protocol_code/src/", "版本 v0.10.3；构建链 prism_protocol_code/src/")
rep("已与 mod v0.10.2 对齐", "已与 mod v0.10.3 对齐")
rep("当前 mod v0.10.2 中 POR_prism_push_left", "当前 mod v0.10.3 中 POR_prism_push_left")
rep("当前 mod v0.10.2 的 POR_shield_extreme_idea", "当前 mod v0.10.3 的 POR_shield_extreme_idea")
rep_all("v0.9.0 起（v0.10.2 未变）", "v0.9.0 起（v0.10.3 未变）")

# 3.5 / 3.6.4 紧急释宪
rep("并挂 90 天稳定度惩罚精神。", "同时返还 50 政治点并挂 90 天 +5% 稳定度精神。")
rep("代价是 150 政治点与一枚 90 天的稳定度惩罚精神。",
    "花 150 政治点，同时返还 50 政治点并挂一枚 90 天 +5% 稳定度精神。")
rep("加上 90 天的稳定度惩罚", "又返还 50 政治点并挂上 90 天 +5% 稳定度加成")

# 8.2 PIDE 师团与紧急释宪代码骨架
rep("division_template = { name = \"PIDE Motorized\" is_locked = yes",
    "division_template = { name = \"PIDE Motorized\" is_locked = no  # v0.10.3：锁模板会导致不能训练/改编制")
rep("regiments = { 9 × motorized + 4 × mot_artillery_brigade } } }",
    "regiments = { 9 × motorized + 6 × mot_artillery_brigade } } }")
rep("            create_unit = {", "            capital_scope = {\n                create_unit = {")
rep_at("                count = 8", "                    count = 8", "create_unit = {")
rep_at("            }", "                }", "                    count = 8")
rep("v0.10.1 启动窗口奖励（实装）：", "v0.10.1 启动窗口奖励（v0.10.3 修正实装）：")
rep("（9 摩托化 + 4 摩托化炮兵）", "（9 摩托化 + 6 摩托化炮兵）")
rep("模板仅在 has_template 为假时创建，避免重复。",
    "模板仅在 has_template 为假时创建，避免重复。v0.10.3 修复：原 create_unit 写在国家作用域触发 "
    "create_unit -- invalid scope state 导致 8 个师未刷出，现包入 capital_scope（州作用域，与原版 AFG 用例一致）；"
    "is_locked 由 yes 改为 no，使 PIDE 模板可训练、可改编制；摩托化炮兵营由 4 个增至 6 个。")
rep("（0 政治点、只可一次）→ v0.10.1 起开窗即兑现 150 政治点、15% 基础稳定度、PIDE 精神与 8 个满经验摩托化师",
    "（0 政治点、只可一次）→ v0.10.1 起开窗即兑现 150 政治点、15% 基础稳定度、PIDE 精神与 8 个满经验摩托化师（v0.10.3 修正为 9 摩 + 6 摩炮并在 capital_scope 中生成）")

new_doc = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
with zipfile.ZipFile(DST, "w") as zout:
    for info, data in entries:
        zout.writestr(info, new_doc if info.filename == "word/document.xml" else data)
print("->", DST)
