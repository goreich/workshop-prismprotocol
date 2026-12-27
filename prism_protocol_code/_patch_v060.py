# -*- coding: utf-8 -*-
"""v0.6.0 补丁：渗透行动链加「傀儡化」收尾决议 + 换政府门槛放宽为全国 ≥50 + 构建路径改到 prism_protocol。"""
import re

GEN = r"C:\Users\zhaoc\3D Objects\thumb\_gen_pact_sharing.py"
V20 = r"C:\Users\zhaoc\3D Objects\thumb\_build_mod_v020.py"
V30 = r"C:\Users\zhaoc\3D Objects\thumb\_build_mod_v030.py"
BS = chr(92)


def rep(path, old, new, label, count=1):
    s = open(path, encoding="utf-8").read()
    assert old in s, "NOT FOUND: " + label
    s = s.replace(old, new, count)
    open(path, "w", encoding="utf-8").write(s)
    print("ok:", label)


def replace_line(path, prefix, newline):
    s = open(path, encoding="utf-8").read()
    pat = re.compile(r"(?m)^" + re.escape(prefix) + r" = .*$")
    assert pat.search(s), "line not found: " + prefix + " in " + path
    s = pat.sub(lambda m: newline, s, count=1)
    open(path, "w", encoding="utf-8").write(s)
    print("line:", newline[:72])


base = "C:" + BS + "Users" + BS + "zhaoc" + BS + "Documents" + BS + "Paradox Interactive" + BS + "Hearts of Iron IV" + BS + "mod" + BS
replace_line(GEN, "MOD", 'MOD = r"' + base + 'prism_protocol"')
replace_line(V20, "MOD", 'MOD = r"' + base + 'prism_protocol"')
replace_line(V20, "OUTER_MOD", 'OUTER_MOD = r"' + base + 'prism_protocol.mod"')
replace_line(V20, "MOD_PATH", 'MOD_PATH = "C:/Users/zhaoc/Documents/Paradox Interactive/Hearts of Iron IV/mod/prism_protocol"')
replace_line(V30, "MOD", 'MOD = r"' + base + 'prism_protocol"')
replace_line(V30, "OUTER", 'OUTER = r"' + base + 'prism_protocol.mod"')

# ---- gen: 换政府网络门槛一律走全国（把 if r["cap"] 条件短路到 else 分支）
rep(GEN, '        if r["cap"]:\n            net = f"""', '        if False:  # v0.6.0：换政府一律按全国情报网判定，不再按首都州\n            net = f"""', "flip net branch")

# ---- gen: 在 POR_pact_fixed 之前插入 POR_puppet 决议
s = open(GEN, encoding="utf-8").read()
anchor = "POR_pact_fixed_{t} = {{"
idx = s.index(anchor)
line_start = s.rfind("\n", 0, idx) + 1
puppet = (
"\t# 收尾：傀儡化（v0.6.0）——窗口开启 + 非傀儡 + 同意识形态（has_government = ROOT）+ 全国情报网 > 69 + 关系 > 79 + 已签满 2 份\n"
"\tPOR_puppet_{t} = {{\n"
"\t\ticon = generic_form_nation\n"
"\t\tcost = 50\n"
"\t\tvisible = {{\n"
"\t\t\tcountry_exists = {t}\n"
"\t\t\thas_decision = POR_share_{t}\n"
"\t\t}}\n"
"\t\tavailable = {{\n"
"\t\t\thas_decision = POR_share_{t}\n"
"\t\t\tNOT = {{ {t} = {{ is_subject_of = ROOT }} }}\n"
"\t\t\t{t} = {{ has_government = ROOT }}\n"
"\t\t\tnetwork_strength = {{\n"
"\t\t\t\ttarget = {t}\n"
"\t\t\t\tvalue > 69\n"
"\t\t\t}}\n"
"\t\t\t{t} = {{ has_opinion = {{ target = ROOT value > 79 }} }}\n"
"\t\t\tcheck_variable = {{ POR_pact_count > 1 }}\n"
"\t\t}}\n"
"\t\tcomplete_effect = {{\n"
"\t\t\tset_autonomy = {{\n"
"\t\t\t\ttarget = {t}\n"
"\t\t\t\tautonomy_state = autonomy_puppet\n"
"\t\t\t}}\n"
"\t\t}}\n"
"\t\tai_will_do = {{ base = 0 }}\n"
"\t}}\n\n"
)
s = s[:line_start] + puppet + s[line_start:]
open(GEN, "w", encoding="utf-8").write(s)
print("ok: puppet block inserted")

# ---- gen: loc
rep(GEN, "要求渗透窗口开启中、情报网在该国达到 50 以上、对方不是你的傀儡。",
    "要求渗透窗口开启中、全国情报网达到 50 以上（不限定州）、对方不是你的傀儡。", "flip desc wording")
s = open(GEN, encoding="utf-8").read()
anchor = " POR_pact_fixed_{t}:0 "
idx = s.index(anchor)
line_start = s.rfind("\n", 0, idx) + 1
loc_add = (" POR_puppet_{t}:0 \"将[{t}.GetNameDef]傀儡化\"\n"
           " POR_puppet_{t}_desc:0 \"50 政治点，收尾一步：要求渗透窗口开启中、[{t}.GetNameDef]不是你的傀儡、政体与葡萄牙同意识形态（先完成「换政府」）、全国情报网 ≥ 70、双方关系 > 79，且已签满 2 份工厂协定。把[{t}.GetNameDef]变为葡萄牙的傀儡（自治度：傀儡）。\"\n")
s = s[:line_start] + loc_add + s[line_start:]
open(GEN, "w", encoding="utf-8").write(s)
print("ok: puppet loc inserted")

# ---- gen: 头注释
rep(GEN, "# 三段式：① 开窗 POR_share_<TAG>（50 PP，365 天，行动成功率 +25% / 消耗 -20%）",
    "# 四步：① 开窗 POR_share_<TAG>（50 PP，365 天，行动成功率 +25% / 消耗 -20%）；② 签约 a/b；③ 换政府（全国情报网 > 49）；④ 傀儡化（v0.6.0）", "header line1")

# ---- v020: 名称 & 分类说明
s = open(V20, encoding="utf-8").read()
n = s.count('name="Prism Protocol（棱镜协议 · 演示）"')
assert n == 2, n
s = s.replace('name="Prism Protocol（棱镜协议 · 演示）"', 'name="Prism Protocol 本地测试"')
open(V20, "w", encoding="utf-8").write(s)
print("ok: v020 names -> 本地测试 (x2)")

old_desc = ' POR_prism_sharing_desc:0 "三段式：对目标开窗（50 政治点、365 天）→ 换政府（75 政治点，需情报网 > 49）→ 签约（定额 25 / 比例 50，二选一）。两份封顶。"'
new_desc = (' POR_prism_sharing_desc:0 "渗透行动四步：开窗（50 政治点、365 天，关系 > 39）→ 签约（定额 25 / 比例 50，两份封顶，先拿第一次工厂）'
            '→ 换政府（75 政治点，全国情报网 > 49，改善关系后完成）→ 傀儡化（50 政治点，政体同意识形态 + 全国情报网 > 69 + 关系 > 79 + 已签满 2 份）。'
            '节奏：先改善关系、拿第一次工厂、换政体、拿第二波工厂、最后傀儡化收尾。"')
rep(V20, old_desc, new_desc, "sharing category desc")
open(V20, "a", encoding="utf-8").write("")

# ---- v030: VER
rep(V30, 'VER = "0.5.3"', 'VER = "0.6.0"', "VER 0.6.0")
print("all patched")
