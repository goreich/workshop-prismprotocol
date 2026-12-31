# -*- coding: utf-8 -*-
"""v0.8.0 补丁：
A) 窗口决议条件 日期 -> 已完成国策「棱镜协议」；根国策去掉旗标门槛、完成时自行写旗标。
B) 删除主面板的推条第二入口（_alt 两个决议 + 相关 loc/互锁），推条只留在权力平衡窗口。
C) 换政府：同意识形态时隐藏（自动跳过），去掉 fire_only_once（政体若再变可重新出现）。
D) 工厂共享拆两条路：
   - 路 A：定额/比例两份协定可每 120 天续签循环，收益改为 120 天「捐赠工厂」精神（donations 写进普通 modifier），
           不再用离岸工厂；取消全局两份封顶；
   - 路 B：傀儡化直接走苛刻条件（去掉“与该国签满 2 份”要求，其余保留）。
"""
import re

GEN = r"C:\Users\zhaoc\3D Objects\thumb\_gen_pact_sharing.py"
V20 = r"C:\Users\zhaoc\3D Objects\thumb\_build_mod_v020.py"
V30 = r"C:\Users\zhaoc\3D Objects\thumb\_build_mod_v030.py"

T = "\t"


def rd(p):
    return open(p, encoding="utf-8").read()


def wr(p, s):
    open(p, "w", encoding="utf-8").write(s)


# =====================================================================  generator
g = rd(GEN)

# ---------- G1 flip：同意识形态即隐藏 + 去掉 fire_only_once
i = g.index("POR_flip_{t} = {{")
j = g.index(T + "POR_puppet_{t} = {{", i)
flip = g[i:j]
assert T + T + "fire_only_once = yes\n" in flip
flip = flip.replace(T + T + "fire_only_once = yes\n", "", 1)
old_vis = T + T + "visible = {{\n" + T * 3 + "country_exists = {t}\n" + T * 3 + "has_decision = POR_share_{t}\n" + T + T + "}}\n"
new_vis = (T + T + "visible = {{\n" + T * 3 + "country_exists = {t}\n" + T * 3 + "has_decision = POR_share_{t}\n"
           + T * 3 + "NOT = {{ {t} = {{ has_government = ROOT }} }}\n" + T + T + "}}\n")
assert old_vis in flip
flip = flip.replace(old_vis, new_vis, 1)
old_av = T * 3 + "NOT = {{ {t} = {{ is_subject_of = ROOT }} }}\n"
new_av = old_av + T * 3 + "NOT = {{ {t} = {{ has_government = ROOT }} }}\n"
assert old_av in flip
flip = flip.replace(old_av, new_av, 1)
g = g[:i] + flip + g[j:]
print("G1 flip ok")

# ---------- G2 puppet：去掉“与该国签满 2 份”门槛
i = g.index("POR_puppet_{t} = {{")
j = g.index(T + "POR_pact_fixed_{t} = {{", i)
pup = g[i:j]
line = T * 3 + "check_variable = {{ POR_pactn_{t} > 1 }}\n"
assert line in pup
pup = pup.replace(line, "", 1)
g = g[:i] + pup + g[j:]
print("G2 puppet ok")

# ---------- G3 定额决议：成本行加 days_re_enable=120、去掉 <2、效果换 120 天收益精神
i = g.index("POR_pact_fixed_{t} = {{")
j = g.index(T + "POR_pact_ratio_{t} = {{", i)
fx = g[i:j]
assert T + T + "cost = 25\n" in fx
fx = fx.replace(T + T + "cost = 25\n", T + T + "cost = 25\n" + T + T + "days_re_enable = 120\n", 1)
line = T * 3 + "check_variable = {{ POR_pact_count < 2 }}\n"
assert line in fx
fx = fx.replace(line, "", 1)
m = re.search(r"\t\tcomplete_effect = \{\{.*?\n\t\t\}\}\n", fx, re.S)
assert m
new_fx_fx = (T + T + "complete_effect = {{\n"
             + T * 3 + "if = {{\n"
             + T * 4 + "limit = {{ check_variable = {{ POR_pact_count > 0 }} }}\n"
             + T * 4 + "{t} = {{ add_ideas = POR_pact_{t}_fixed_2 }}\n"
             + T * 3 + "}}\n"
             + T * 3 + "else = {{\n"
             + T * 4 + "{t} = {{ add_ideas = POR_pact_{t}_fixed_1 }}\n"
             + T * 3 + "}}\n"
             + T * 3 + "add_timed_idea = {{ idea = POR_gain_{t}_fixed days = 120 }}\n"
             + T * 3 + "add_to_variable = {{ POR_pact_count = 1 }}\n"
             + T * 3 + "add_to_variable = {{ POR_pactn_{t} = 1 }}\n"
             + T + T + "}}\n")
fx = fx[:m.start()] + new_fx_fx + fx[m.end():]
g = g[:i] + fx + g[j:]
print("G3 fixed ok")

# ---------- G4 比例决议：cost 行加 days_re_enable=120、去掉 <2、效果换 120 天收益 + 贸易精神
i = g.index("POR_pact_ratio_{t} = {{")
j = g.index("\n\"\"\")", i)
rx = g[i:j]
assert T + T + "cost = 50\n" in rx
rx = rx.replace(T + T + "cost = 50\n", T + T + "cost = 50\n" + T + T + "days_re_enable = 120\n", 1)
line = T * 3 + "check_variable = {{ POR_pact_count < 2 }}\n"
assert line in rx
rx = rx.replace(line, "", 1)
m = re.search(r"\t\tcomplete_effect = \{\{.*?\n\t\t\}\}\n\t\tai_will_do", rx, re.S)
assert m
new_rx_ef = (T + T + "complete_effect = {{\n"
             + T * 3 + "if = {{\n"
             + T * 4 + "limit = {{ check_variable = {{ POR_pact_count > 0 }} }}\n"
             + T * 4 + "add_timed_idea = {{ idea = POR_gain_{t}_ratio_2 days = 120 }}\n"
             + T * 3 + "}}\n"
             + T * 3 + "else = {{\n"
             + T * 4 + "add_timed_idea = {{ idea = POR_gain_{t}_ratio_1 days = 120 }}\n"
             + T * 3 + "}}\n"
             + T * 3 + "add_ideas = POR_pact_{t}_ratio_1\n"
             + T * 3 + "add_to_variable = {{ POR_pact_count = 1 }}\n"
             + T * 3 + "add_to_variable = {{ POR_pactn_{t} = 1 }}\n"
             + T + T + "}}\n"
             + T + T + "ai_will_do")
rx = rx[:m.start()] + new_rx_ef + rx[m.end():]
g = g[:i] + rx + g[j:]
print("G4 ratio decision ok")

# ---------- G5 精神：删 ratio_2；ratio_1 仅留贸易；加 3 枚收益精神（donations）
i = g.index("POR_pact_{t}_ratio_1 = {{")
j = g.index("\n\"\"\")", i)
idb = g[i:j]
m = re.search(r"\n\t\tPOR_pact_\{t\}_ratio_2 = \{\{.*?\n\t\t\}\}\n", idb, re.S)
assert m
idb = idb[:m.start()] + "\n" + idb[m.end():]
gain = (
    "\n\t\tPOR_gain_{t}_fixed = {{\n"
    "\t\t\tallowed = {{ always = yes }}\n"
    "\t\t\tremoval_cost = -1\n"
    "\t\t\tpicture = generic_production_bonus\n"
    "\t\t\tmodifier = {{\n"
    "\t\t\t\tindustrial_factory_donations = {FIXED_1['civ']}\n"
    "\t\t\t\tmilitary_factory_donations = {FIXED_1['mil']}\n"
    "\t\t\t\tdockyard_donations = {FIXED_1['dock']}\n"
    "\t\t\t}}\n"
    "\t\t}}\n"
    "\n\t\tPOR_gain_{t}_ratio_1 = {{\n"
    "\t\t\tallowed = {{ always = yes }}\n"
    "\t\t\tremoval_cost = -1\n"
    "\t\t\tpicture = generic_foreign_capital\n"
    "\t\t\tmodifier = {{\n"
    "\t\t\t\tindustrial_factory_donations = {r1[0]}\n"
    "\t\t\t\tmilitary_factory_donations = {r1[1]}\n"
    "\t\t\t\tdockyard_donations = {r1[2]}\n"
    "\t\t\t}}\n"
    "\t\t}}\n"
    "\n\t\tPOR_gain_{t}_ratio_2 = {{\n"
    "\t\t\tallowed = {{ always = yes }}\n"
    "\t\t\tremoval_cost = -1\n"
    "\t\t\tpicture = generic_foreign_capital\n"
    "\t\t\tmodifier = {{\n"
    "\t\t\t\tindustrial_factory_donations = {r2[0]}\n"
    "\t\t\t\tmilitary_factory_donations = {r2[1]}\n"
    "\t\t\t\tdockyard_donations = {r2[2]}\n"
    "\t\t\t}}\n"
    "\t\t}}\n"
)
k = idb.index("POR_pact_{t}_fixed_1 = {{")
# 在 ratio_1 块结束后、fixed_1 前插入收益精神
idb = idb[:k] + gain.lstrip("\n") + "\n" + idb[k:]
g = g[:i] + idb + g[j:]
print("G5 ideas ok")

# ---------- G6 本地化
# flip 文案
old = ' POR_flip_{t}_desc:0 "75 政治点，每个目标一次。要求渗透窗口开启中、全国情报网达到 50 以上（不限定州）、对方不是你的傀儡。把[{t}.GetNameDef]的执政党直接换成你的意识形态，并取消选举。"'
new = ' POR_flip_{t}_desc:0 "75 政治点。要求渗透窗口开启中、全国情报网达到 50 以上（不限定州）、对方不是你的傀儡。把[{t}.GetNameDef]的执政党直接换成你的意识形态，并取消选举。\\n若对方政体本已与葡萄牙同意识形态则不显示（自动跳过）；若之后其意识形态改变会重新出现。"'
assert old in g, "flip loc"
g = g.replace(old, new, 1)

# puppet 文案去掉签满两份
assert "与该国已签满 2 份工厂协定；" in g
g = g.replace("与该国已签满 2 份工厂协定；", "", 1)

# 定额决议文案
m = re.search(r' POR_pact_fixed_\{t\}_desc:0 "[^"]*"', g)
assert m
new_fx_desc = (' POR_pact_fixed_{t}_desc:0 "25 政治点。要求窗口开启中、关系 > 59、[{t}.GetNameDef]的总工厂 > 39。'
               '\\\\n每次签约你获得 120 天「定额协定收益」：来自[{t}.GetNameDef]的三种工厂各 1 座（作为捐赠工厂直接计入你的工厂总数，120 天后失效、可续签刷新）。'
               '\\\\n[{t}.GetNameDef]同时获得代偿：第一份 工业产出 -5%、建造速度 -5%；第二份起追加 稳定度 -10%。'
               '\\\\n冷却 120 天：两份协定签完后可每 120 天续签一次循环，不封顶。"')
g = g[:m.start()] + new_fx_desc + g[m.end():]

# 比例 desc/i1/i2 计算块整体重写
m = re.search(r'        if r\["fallback"\]:\n            ratio_desc = \(f"50 政治点。.*?\n            i2 = f"[^\n]*\n', g, re.S)
assert m, "ratio loc block"
new_ratio_block = (
    '        if r["fallback"]:\n'
    '            ratio_desc = (f"50 政治点。要求窗口开启中、关系 > 79。\\\\n"\n'
    '                          f"每次签约你获得 120 天「比例协定收益」：来自[{t}.GetNameDef]的民用工厂 {r1[0]} 座、军用 {r1[1]} 座、船坞 {r1[2]} 座（第二份起 {r2[0]} / {r2[1]} / {r2[2]}），"\n'
    '                          f"作为捐赠工厂直接计入你的工厂总数，120 天后失效、可续签刷新；并永久获得对[{t}.GetNameDef]的额外贸易 +75%。\\\\n该目标没有 1936 工业基数，座数按「约 40 座工厂的国家」的比例份额兜底；冷却 120 天，可循环续签，不封顶。")\n'
    '            i1 = f"对[{t}.GetNameDef]的额外贸易 +75%（比例工厂协定，永久）。"\n'
    '            i2 = i1\n'
    '        else:\n'
    '            ratio_desc = (f"50 政治点。要求窗口开启中、关系 > 79。\\\\n"\n'
    '                          f"每次签约你获得 120 天「比例协定收益」：来自[{t}.GetNameDef]的民用工厂 {r1[0]} 座、军用 {r1[1]} 座、船坞 {r1[2]} 座（按其 1936 工业 15% / 30% / 10% 折算；第二份起 {r2[0]} / {r2[1]} / {r2[2]}，即 9% / 18% / 6%），"\n'
    '                          f"作为捐赠工厂直接计入你的工厂总数，120 天后失效、可续签刷新；并永久获得对[{t}.GetNameDef]的额外贸易 +75%。\\\\n冷却 120 天：可反复续签循环，不封顶。")\n'
    '            i1 = f"对[{t}.GetNameDef]的额外贸易 +75%（比例工厂协定，永久）。"\n'
    '            i2 = i1\n')
g = g[:m.start()] + new_ratio_block + g[m.end():]

# 比例 idea 名称与收益精神 loc 增删
old = ' POR_pact_{t}_ratio_1:0 "[{t}.GetNameDef] · 比例协定贸易优惠（第一份）"'
assert old in g
g = g.replace(old, ' POR_pact_{t}_ratio_1:0 "[{t}.GetNameDef] · 比例协定贸易优惠"', 1)
m = re.search(r' POR_pact_\{t\}_ratio_2:0 "\[\{t\}\.GetNameDef\] · 比例协定贸易优惠（第二份）"\n POR_pact_\{t\}_ratio_2_desc:0 "\{i2\}"\n', g)
assert m, "ratio_2 loc lines"
gain_loc = (' POR_gain_{t}_fixed:0 "定额协定收益（三种工厂各 1 座）"\n'
            ' POR_gain_{t}_fixed_desc:0 "来自[{t}.GetNameDef]的定额工厂协定：民用工厂 +1、军用工厂 +1、船坞 +1（作为捐赠工厂计入总数）。120 天后失效，可续签刷新。"\n'
            ' POR_gain_{t}_ratio_1:0 "比例协定收益（第一份）"\n'
            ' POR_gain_{t}_ratio_1_desc:0 "来自[{t}.GetNameDef]的比例工厂协定：民用工厂 +{r1[0]}、军用工厂 +{r1[1]}、船坞 +{r1[2]}（捐赠工厂）。120 天后失效，可续签刷新。"\n'
            ' POR_gain_{t}_ratio_2:0 "比例协定收益（第二份）"\n'
            ' POR_gain_{t}_ratio_2_desc:0 "来自[{t}.GetNameDef]的比例工厂协定：民用工厂 +{r2[0]}、军用工厂 +{r2[1]}、船坞 +{r2[2]}（捐赠工厂）。120 天后失效，可续签刷新。"\n')
g = g[:m.start()] + gain_loc + g[m.end():]

# 精神头注释
g = g.replace("#   ratio_1 / ratio_2  比例档：v0.7.0 起只带 extra_trade_to_target_factor（targeted_modifier，vanilla 支持的 against 类）；\n#                      工厂份额改由决议用离岸工厂交割（1996 工业座数写死），不再用 donations。",
              "#   ratio_1            比例档贸易优惠：只带 targeted_modifier 的 extra_trade_to_target_factor。\n#   gain_fixed / gain_ratio_1 / gain_ratio_2  收益精神（120 天定时）：普通 modifier 里的 donations（Flat 座数），\n#                      挂在葡萄牙身上直接增加工厂总数（v0.8.0 起，替代离岸工厂）。", 1)

wr(GEN, g)
print("generator -> v0.8.0 patched")

# =====================================================================  v020
s = rd(V20)

# ---------- V1 根国策：去掉旗标门槛 + 完成时写旗标
old_av = ("        avail='''\\t\\t\\thas_country_flag = POR_prism_unlocked\n"
          "\\t\\t\\thas_country_leader = {\n"
          "\\t\\t\\t\\tcharacter = POR_antonio_de_oliveira_salazar\n"
          "\\t\\t\\t\\truling_only = yes\n"
          "\\t\\t\\t}''',")
new_av = ("        avail='''\\t\\t\\t# v0.8.0：根国策不再先看窗口旗标（窗口改为国策完成后可点）\n"
          "\\t\\t\\thas_country_leader = {\n"
          "\\t\\t\\t\\tcharacter = POR_antonio_de_oliveira_salazar\n"
          "\\t\\t\\t\\truling_only = yes\n"
          "\\t\\t\\t}''',")
assert old_av in s, "root avail"
s = s.replace(old_av, new_av, 1)
old_rw = "        reward='''\\t\\t\\tset_rule = { can_create_factions = yes }"
new_rw = "        reward='''\\t\\t\\tset_country_flag = POR_prism_unlocked\\n\\t\\t\\tset_rule = { can_create_factions = yes }"
assert old_rw in s, "root reward"
s = s.replace(old_rw, new_rw, 1)

# ---------- V2 窗口决议：日期 -> has_completed_focus
old_w = ("\\t\\t\\t# v0.5.3：启动窗口 = 1937.1.1 之后（原 1936.2.1 之前）\n"
         "\\t\\t\\tdate > 1937.1.1")
new_w = ("\\t\\t\\t# v0.8.0：启动窗口条件 = 已完成国策「棱镜协议」（不再看日期）\n"
         "\\t\\t\\thas_completed_focus = POR_prism_protocol")
assert old_w in s, "window cond"
s = s.replace(old_w, new_w, 1)

# ---------- V3 删除主面板推条第二入口（两个 _alt 决议）
i = s.index("\\t# 第二入口：主决议面板里的同名推条")
j = s.index("\\n}\\n\\nPOR_bop_category = {", i)
s = s[:i] + s[j+1:]
assert "POR_prism_push_left_alt = {" not in s and "POR_prism_push_right_alt = {" not in s
print("V3 alt decisions removed")

# 主推条里对 _alt 的互锁删掉
s = s.replace("\\t\\t\\tNOT = { has_decision = POR_prism_push_left_alt }\n", "", 1)
s = s.replace("\\t\\t\\tNOT = { has_decision = POR_prism_push_right_alt }\n", "", 1)
assert "_alt" not in s.replace("_alt 的", "")

# 注释微调
s = s.replace("（15 天内四个入口都不能再推）", "（15 天内左右两格都不能再推）")
s = s.replace("POR_prism_push_locked（15 天内四个入口都不能再推）", "POR_prism_push_locked（15 天内左右两格都不能再推）")

# ---------- V4 LOC：窗口描述 + 删 alt loc
m = re.search(r' POR_prism_protocol_trigger_desc:0 "[^"]*"', s)
assert m, "window loc"
new_wloc = (' POR_prism_protocol_trigger_desc:0 "完成国策「棱镜协议」之后可点（0 政治点、只可一次）：打开棱镜协议窗口并写入旗帜「棱镜协议已解锁」。'
            '棱镜协议国策不再需要先点窗口——走完原版「间谍之都」即可点亮它。"')
s = s[:m.start()] + new_wloc + s[m.end():]
for key in ["POR_prism_push_left_alt", "POR_prism_push_left_alt_desc", "POR_prism_push_right_alt", "POR_prism_push_right_alt_desc"]:
    s2 = re.sub(r'\n POR_' + key + r':0 "[^"]*"', "", s)
    assert s2 != s, key
    s = s2
wr(V20, s)
print("v020 -> v0.8.0 patched")

# =====================================================================  v030
t = rd(V30)
old = ' POR_prism_sharing_desc:0 "渗透行动四步：开窗（50 政治点、365 天，关系 > 39）→ 签约（定额 25 / 比例 50，两份封顶；定额每次三种工厂各 1 座、比例按其 1936 工业 15%/30%/10%（第二份 9%/18%/6%）离岸交割）→ 换政府（75 政治点，全国情报网 > 49）→ 傀儡化（100 政治点：同意识形态 + 非主要国家 + 无阵营 + 和平 + 世界紧张度 > 50% + 全国情报网 > 69 + 关系 > 79 + 与该国签满 2 份，傀儡上限 3）。"'
assert old in t, "v030 desc"
new = (' POR_prism_sharing_desc:0 "开窗（50 政治点、365 天，关系 > 39）并改善关系后分两条路：'
       '① 续签循环：签订「定额 / 比例」工厂协定（各 25 / 50 政治点，冷却 120 天可反复续签，不封顶）；每次续签获得 120 天「协定收益」——'
       '定额 三种工厂各 1 座、比例 按对方 1936 工业 15%/30%/10%（第二份 9%/18%/6%）的捐赠工厂；对方获代偿（第一份 产出 -5%/建造 -5%，第二份起追加 稳定度 -10%）。'
       '「换政府」75 政治点（全国情报网 > 49；对方若已同意识形态则自动跳过）。'
       '② 傀儡化：100 政治点，要求同意识形态 + 非主要国家 + 无阵营 + 和平 + 世界紧张度 > 50% + 全国情报网 > 69 + 关系 > 79 + 全国傀儡 < 3。"')
t = t.replace(old, new, 1)
assert 'VER = "0.7.0"' in t
t = t.replace('VER = "0.7.0"', 'VER = "0.8.0"', 1)
wr(V30, t)
print("v030 -> VER 0.8.0")
