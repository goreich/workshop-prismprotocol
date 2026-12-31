# -*- coding: utf-8 -*-
"""v2.19 -> v2.20：补齐目录中遗漏的 8.14.6 条目（正文已有该节）。"""
import shutil, zipfile
from copy import deepcopy
from lxml import etree

BASE = r"C:/Users/zhaoc/3D Objects"
SRC = BASE + r"/OneNote Notebooks/棱镜协议-通用设计文档 v2.19.docx"
DST = BASE + r"/OneNote Notebooks/棱镜协议-通用设计文档 v2.20.docx"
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

# 1) 目录表补 8.14.6 行
tbl = body.findall(W + "tbl")[0]
rows = tbl.findall(W + "tr")
anchor = next(r for r in rows if "8.14.5" in " ".join(ptext(p) for p in r.iter(W + "p")))
new_row = deepcopy(anchor)
cells = new_row.findall(W + "tc")
assert len(cells) == 2
set_ptext(cells[0].findall(W + "p")[0], "　　　　8.14.6　促使目标国释放可释放 tag")
set_ptext(cells[1].findall(W + "p")[0], "90")
anchor.addnext(new_row)
print("TOC row added after 8.14.5")

# 2) 封面文档版本 +1
for p in body.findall(W + "p"):
    t = ptext(p)
    if t == "文档版本：v2.19":
        set_ptext(p, "文档版本：v2.20")
    elif "本版对应设计文档 v2.19" in t:
        set_ptext(p, t.replace("本版对应设计文档 v2.19", "本版对应设计文档 v2.20", 1))

new_doc = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
with zipfile.ZipFile(DST, "w") as zout:
    for info, data in entries:
        zout.writestr(info, new_doc if info.filename == "word/document.xml" else data)
print("->", DST)
