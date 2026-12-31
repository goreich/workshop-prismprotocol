# -*- coding: utf-8 -*-
"""v2.20 -> v2.21：取消独立第九章，把 AI 运营内容并入第八章为 8.16，原第十/十一章顺移。"""
import shutil, zipfile, re
from lxml import etree

BASE = r"C:/Users/zhaoc/3D Objects"
SRC = BASE + r"/OneNote Notebooks/棱镜协议-通用设计文档 v2.20.docx"
DST = BASE + r"/OneNote Notebooks/棱镜协议-通用设计文档 v2.21.docx"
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

i_815 = idx("8.15　七色光的终点")
i_ch9 = idx("第九章　AI 国家运营")
i_814 = idx("8.14　工厂共享协定")
i_92 = idx("9.2　入口")
i_ch10 = idx("第十章　PVP 对局策略")
i_ch11 = idx("第十一章　平衡性")
assert i_ch9 < i_814 < i_92 < i_ch10 < i_ch11, (i_ch9, i_814, i_92, i_ch10, i_ch11)

# 1) 把误夹在第九章内部的 8.14 整段搬回 8.13 之后、8.15 之前
block_814 = children[i_814:i_92]
for e in block_814: body.remove(e)
anchor_815 = children[i_815]
for e in block_814:
    anchor_815.addprevious(e)
print("moved 8.14 block:", len(block_814), "elements")

# 2) 重排章节编号与标题
ps = body.findall(W + "p")
def rep_one(sub, new, must=True):
    hits = [p for p in ps if sub in ptext(p)]
    if not hits:
        if must: raise AssertionError(sub)
        return
    p = hits[0]
    set_ptext(p, ptext(p).replace(sub, new, 1))

# 封面版本
rep_one("文档版本：v2.20", "文档版本：v2.21")
rep_one("本版对应设计文档 v2.20", "本版对应设计文档 v2.21")

# 第九章 -> 8.16
rep_one("第九章　AI 国家运营：把同一套规则交给机器", "8.16　AI 国家运营：把同一套规则交给机器")
rep_one("前面八章默认了一件事", "前面八节与 8.1~8.15 默认了一件事")
rep_one("这一章要解决的就是这件事", "本节要解决的就是这件事")
rep_one("后者在第十章。", "后者在第九章。")
for n in range(1, 8):
    rep_one(f"9.{n}　", f"8.16.{n}　")

# 原第十章 -> 第九章；原第十一章 -> 第十章
rep_one("第十章　PVP 对局策略", "第九章　PVP 对局策略")
rep_one("第十一章　平衡性：护栏与实测", "第十章　平衡性：护栏与实测")
rep_one("AI 的运营逻辑见第九章，设计侧的护栏与实测清单在第十一章。",
        "AI 的运营逻辑见 8.16，设计侧的护栏与实测清单在第十章。")
rep_one("策略与运营分别在第十、第九章。", "策略与运营分别在第九章、8.16。")

# 正文交叉引用
for p in ps:
    t = ptext(p)
    new = t
    new = new.replace("第九章的 ai_strategy", "8.16 的 ai_strategy")
    new = new.replace("（见 9.4）", "（见 8.16.4）")
    new = new.replace("（9.2 的对价精神", "（8.16.2 的对价精神")
    new = new.replace("换路要靠 9.5 的", "换路要靠 8.16.5 的")
    new = new.replace("这也是 10.6 要单独列一张对照表", "这也是 9.6 要单独列一张对照表")
    if new != t:
        set_ptext(p, new)
        print("xref:", t[:60], "->", new[:60])

# 3) 目录表：第九章 9.1~9.7 -> 8.16 / 8.16.1~8.16.7；第十/十一章顺移
tbl = body.findall(W + "tbl")[0]
for row in tbl.findall(W + "tr"):
    cells = row.findall(W + "tc")
    if len(cells) != 2: continue
    p0, p1 = cells[0].findall(W + "p")[0], cells[1].findall(W + "p")[0]
    t = ptext(p0)
    if not t.strip(): continue
    new = t
    # 标题与缩进统一
    if "第九章　AI 国家运营" in t:
        new = "　　8.16　AI 国家运营：把同一套规则交给机器"
    elif re.match(r"^\s*9\.[1-7]　", t):
        new = re.sub(r"^(\s*)9\.([1-7])　", lambda m: m.group(1) + "8.16." + m.group(2) + "　", t)
    elif "第十章　PVP 对局策略" in t:
        new = "第九章　PVP 对局策略"
    elif re.match(r"^\s*10\.\d", t):
        new = re.sub(r"^(\s*)10\.", r"\g<1>9.", t)
    elif "第十一章　平衡性" in t:
        new = "第十章　平衡性：护栏与实测"
    elif re.match(r"^\s*11\.\d", t):
        new = re.sub(r"^(\s*)11\.", r"\g<1>10.", t)
    if new != t:
        set_ptext(p0, new)
        print("TOC:", t[:45], "->", new[:45])

new_doc = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
with zipfile.ZipFile(DST, "w") as zout:
    for info, data in entries:
        zout.writestr(info, new_doc if info.filename == "word/document.xml" else data)
print("->", DST)
