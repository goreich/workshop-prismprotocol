# -*- coding: utf-8 -*-
"""把已验证的 v0.9.2 构建内容按 AST 提取，重构为模块化源码（v0.10.0）。"""
import ast, os
SRC = r"C:/Users/zhaoc/3D Objects/thumb"
DST = os.path.join(SRC, "prism_protocol_code", "src")
os.makedirs(DST, exist_ok=True)
v20s = open(os.path.join(SRC, "_build_mod_v020.py"), encoding="utf-8").read()
v30s = open(os.path.join(SRC, "_build_mod_v030.py"), encoding="utf-8").read()
t20, t30 = ast.parse(v20s), ast.parse(v30s)

def const(tree, name):
    for n in tree.body:
        if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in n.targets):
            return ast.literal_eval(n.value)
    raise KeyError(name)

def augconst(tree, name):
    for n in tree.body:
        if isinstance(n, ast.AugAssign) and isinstance(n.target, ast.Name) and n.target.id == name:
            return ast.literal_eval(n.value)
    raise KeyError(name)

def node(tree, name):
    for n in tree.body:
        if (isinstance(n, (ast.FunctionDef, ast.Assign)) and getattr(n, "name", None) == name) or \
           (isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in n.targets)):
            return n
    raise KeyError(name)

def seg(tree, text, name):
    return ast.get_source_segment(text, node(tree, name))

def write(name, header, consts=None, extra=""):
    s = "# -*- coding: utf-8 -*-\n" + header + "\n\n"
    for k, v in (consts or {}).items():
        s += f"{k} = {v!r}\n\n"
    s += extra
    p = os.path.join(DST, name)
    open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("emitted", name, len(s))

write("common.py", '''"""共享路径、版本与写入工具。
接口依据：HOI4 Wiki Modding / Localisation；本机 1.20.2.1 documentation/*.md；VNR v3.6。
"""
import os
MOD = r"C://Users//zhaoc//Documents//Paradox Interactive//Hearts of Iron IV//mod//prism_protocol"
OUTER_MOD = r"C://Users//zhaoc//Documents//Paradox Interactive//Hearts of Iron IV//mod//prism_protocol.mod"
MOD_PATH = "C:/Users/zhaoc/Documents/Paradox Interactive/Hearts of Iron IV/mod/prism_protocol"
GAME = r"D://STEAM//steamapps//common//Hearts of Iron IV"
VNR = r"D://STEAM//steamapps//workshop//content//394360//2993772482"
BASE = r"C://Users//zhaoc//3D Objects//thumb"
VER = "0.10.0"

def w(rel, text, bom=False, crlf=False):
    path = os.path.join(MOD, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    text = text.replace("\\r\\n", "\\n")
    if crlf:
        text = text.replace("\\n", "\\r\\n")
    data = text.encode("utf-8-sig" if bom else "utf-8")
    with open(path, "wb") as f:
        f.write(data)
    print("written", rel, len(data), "bytes")
''')

write("bop.py", '"""权力平衡条七档（Wiki Balance of power modding）。"""',
      {"BOP": const(t20, "BOP")})

write("decisions.py", '"""决议与分类（Wiki Decision modding：days_remove / days_re_enable / fire_only_once / has_decision）。"""',
      {"DECISIONS": const(t20, "DECISIONS"), "CATS": const(t30, "CATS"),
       "DEC_INDUSTRY": const(t30, "DEC_INDUSTRY")})

write("ideas.py", '''"""国家精神、七档精神、工业精神与 VNR 海军端点精神。
接口依据：Wiki Idea modding；1.20.2.1 modifiers_documentation.md；VNR v3.6 Modding_Tutorial.md / Guide.md / VNR_naval_defines.lua。
"""''',
      {"IDEAS_PRISM": const(t20, "IDEAS_PRISM"), "IDEAS_BAND": const(t20, "IDEAS_BAND"),
       "IDEAS_INDUSTRY": const(t30, "IDEAS_INDUSTRY")})

write("events.py", '"""事件、on_actions 与脚本效果（Wiki On_actions / Effects）。"""',
      {"EFFECTS_BASE": const(t20, "EFFECTS"), "EFFECTS_EXTRA": augconst(t30, "eff"),
       "ON_ACTIONS": const(t30, "ON_ACTIONS"), "EVENTS": const(t30, "EVENTS")})

write("gfx.py", '"""GFX 与阵营模板（Wiki Idea modding sprite 规则）。"""',
      {"GFX": const(t20, "GFX"), "FACTIONS": const(t20, "FACTIONS")})

write("loc.py", '"""简体中文本地化（UTF-8 BOM + CRLF，Wiki Localisation）。"""',
      {"LOC_BASE": const(t20, "LOC"), "LOC_ADD": const(t30, "LOC_ADD")})

# focus.py: 保留原始 FOCUSES / focus_block / PRISM_BLOCK 定义 + 两个入口函数
focus = '''# -*- coding: utf-8 -*-
"""8.1 国策树：以 1.20.2.1 原版 portugal.txt 为基线，追加 22 枚 PRISM 国策。
接口依据：Wiki National focus modding；relative_position_id / prerequisite / available / completion_reward。
"""
import os, re
from .common import MOD, GAME, w

'''
focus += seg(t20, v20s, "FOCUSES") + "\n\n"
focus += seg(t20, v20s, "focus_block") + "\n\n"
focus += seg(t20, v20s, "PRISM_BLOCK") + "\n\n"

# patch_focus 语句：取 v20 中 pt_path 到 print("patched ...") 之间的顶层语句
def stmts_between(tree, text, start_pred, end_pred):
    out = []
    active = False
    for n in tree.body:
        s = ast.get_source_segment(text, n)
        if not active and start_pred(n, s):
            active = True
        if active:
            out.append(s)
            if end_pred(n, s):
                break
    return "\n".join(out)

body20 = stmts_between(t20, v20s,
    lambda n, s: s.startswith("pt_path ="),
    lambda n, s: s.startswith("print(\"patched portugal.txt"))
body30 = stmts_between(t30, v30s,
    lambda n, s: s.startswith("pt = os.path.join"),
    lambda n, s: s.startswith("print(\"portugal.txt focuses"))
def indent(s, n=4):
    return "\n".join(((" "*n) + l if l.strip() else l) for l in s.splitlines())
focus += "def patch_focus():\n" + indent(body20) + "\n\n\n"
focus += seg(t30, v30s, "FOCUS_ADD") + "\n\n"
focus += "def append_focus():\n" + indent(body30) + "\n"
open(os.path.join(DST, "focus.py"), "w", encoding="utf-8", newline="\n").write(focus)
print("emitted focus.py", len(focus))

# sharing.py：规范生成器（87 tag，v0.9.2 已修复口径）
sh = open(os.path.join(SRC, "_gen_pact_sharing.py"), encoding="utf-8").read()
open(os.path.join(DST, "sharing.py"), "w", encoding="utf-8", newline="\n").write(sh)
print("emitted sharing.py", len(sh))
