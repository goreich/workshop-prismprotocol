# -*- coding: utf-8 -*-
"""按 mod v0.10.5 实装口径修订设计文档 v2.18 -> v2.19（保留版式与国策树图）。"""
import shutil, zipfile
from lxml import etree

BASE = r"C:/Users/zhaoc/3D Objects"
SRC = BASE + r"/OneNote Notebooks/棱镜协议-通用设计文档 v2.18.docx"
DST = BASE + r"/OneNote Notebooks/棱镜协议-通用设计文档 v2.19.docx"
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
def rep(sub, new):
    ps = body.findall(W + "p")
    hits = [p for p in ps if sub in ptext(p)]
    assert len(hits) == 1, (sub, len(hits))
    p = hits[0]; old = ptext(p)
    set_ptext(p, old.replace(sub, new, 1))
    print("rep:", sub[:50])
def rep_all(sub, new):
    n = 0
    for p in body.findall(W + "p"):
        t = ptext(p)
        if sub in t:
            set_ptext(p, t.replace(sub, new)); n += 1
    assert n > 0, sub
    print("rep_all:", sub[:50], "x", n)

rep("mod v0.10.4 实装口径", "mod v0.10.5 实装口径")
rep("mod 版本：v0.10.4", "mod 版本：v0.10.5")
rep("文档版本：v2.18", "文档版本：v2.19")
rep("以当前 mod「Prism Protocol-棱镜协议」v0.10.4 为准", "以当前 mod「Prism Protocol-棱镜协议」v0.10.5 为准")
rep("8.14 工厂共享已收缩至 1936 年有工业数据的 87 国；",
    "8.14 工厂共享的完整链（含工厂协定）覆盖 1936 年有工业数据的 87 国，v0.10.5 另为 217 个可释放但无工业数据的 tag 补齐开窗 / 换政府 / 傀儡化三决议；")
rep_all("v0.10.4 沿用", "v0.10.5 沿用")
rep("8.14　工厂共享协定（v0.10.4 实装口径）", "8.14　工厂共享协定（v0.10.5 实装口径）")
rep("本版对应设计文档 v2.18", "本版对应设计文档 v2.19")
rep("8.14.6　促使目标国释放可释放 tag（v0.10.4 新增）",
    "8.14.6　促使目标国释放可释放 tag（v0.10.4 新增；v0.10.5 补齐可释放 tag 的渗透链）")
rep("本地化 POR_release_<FROM>_<TAG> 与 _desc 共 562 条同步生成；8.14 决议总数 435 → 716 条，本地化 2055 → 2617 条。",
    "本地化 POR_release_<FROM>_<TAG> 与 _desc 共 562 条同步生成；8.14 决议总数 435 → 716 条，本地化 2055 → 2617 条。"
    "v0.10.5 修正：原 232 个可释放目标中只有 15 个本来就有 POR_share / POR_puppet，其余 217 个释放后没有可用的渗透决议，无法按既定链转为葡萄牙傀儡；"
    "现为这 217 个 tag 补齐 POR_share_<TAG> / POR_flip_<TAG> / POR_puppet_<TAG> 三条决议与对应本地化（不加工厂协定，避免无工业小国继续膨胀）；"
    "8.14 决议总数 716 → 1367 条，全 mod 本地化键 2617 → 3919 条，决议文件约 1.0 MB。")
new_doc = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
with zipfile.ZipFile(DST, "w") as zout:
    for info, data in entries:
        zout.writestr(info, new_doc if info.filename == "word/document.xml" else data)
print("->", DST)
