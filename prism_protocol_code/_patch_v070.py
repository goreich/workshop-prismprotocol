# -*- coding: utf-8 -*-
"""v0.7.0 补丁：
1) 修复「条件满足但没生效」：targeted_modifier 只能带 vanilla 的 against 类修正
   → 定额代的代偿改为直接 {TAG} = { add_ideas = ... }（idea 里写普通 modifier）；
     比例档不再用 donations，改为离岸工厂（add_offsite_building）按 1936 座数交割，额外贸易仍用 targeted_modifier。
2) 比例档下调：15%/30%/10%（第二份 9%/18%/6%）；兜底 3/4/0 与 1/2/0。
3) 傀儡化加限制：非主要国家、无阵营、无战争、世界紧张度 > 0.49、与该目标签满 2 份（逐国计数 POR_pactn_<TAG>）、
   傀儡总数 < 3（POR_puppet_count），政治点 50 → 100。
"""
import re

GEN = r"C:\Users\zhaoc\3D Objects\thumb\_gen_pact_sharing.py"
V30 = r"C:\Users\zhaoc\3D Objects\thumb\_build_mod_v030.py"
s = open(GEN, encoding="utf-8").read()


def rep(old, new, label, count=1):
    global s
    assert old in s, "NOT FOUND: " + label
    s = s.replace(old, new, count)
    print("ok:", label)


# ---------------- 1) 常量 + 辅助函数
rep("""RATIO_1_SHARE = (0.35, 0.65, 0.25)
RATIO_2_SHARE = (0.21, 0.39, 0.15)
RATIO_TRADE = 0.75""",
    """# v0.7.0：比例档下调（第一份 15%/30%/10%；第二份 9%/18%/6%），改为离岸工厂交割
RATIO_1_SHARE = (0.15, 0.30, 0.10)
RATIO_2_SHARE = (0.09, 0.18, 0.06)
RATIO_TRADE = 0.75""", "ratio shares")

rep("""RATIO_FALLBACK_1 = (8, 10, 3)
RATIO_FALLBACK_2 = (5, 6, 2)""",
    """RATIO_FALLBACK_1 = (3, 4, 0)
RATIO_FALLBACK_2 = (1, 2, 0)

OFF_TYPES = ("industrial_complex", "arms_factory", "dockyard")


def offsite_lines(counts, indent=4):
    \"\"\"按座数生成 add_offsite_building 行（0 座跳过）；indent 单位为 tab。\"\"\"
    out = ""
    for typ, n in zip(OFF_TYPES, counts):
        if n > 0:
            out += ("\\t" * indent) + "add_offsite_building = { type = %s level = %d }\\n" % (typ, n)
    return out""", "fallback + helper")

# ---------------- 2) 定额决议：代偿精神加给对方；逐国计数
rep("""				limit = {{ check_variable = {{ POR_pact_count > 0 }} }}
				add_ideas = POR_pact_{t}_fixed_2
				add_offsite_building = {{ type = industrial_complex level = {FIXED_2['civ']} }}
				add_offsite_building = {{ type = arms_factory level = {FIXED_2['mil']} }}
				add_offsite_building = {{ type = dockyard level = {FIXED_2['dock']} }}
			}}
			else = {{
				add_ideas = POR_pact_{t}_fixed_1
				add_offsite_building = {{ type = industrial_complex level = {FIXED_1['civ']} }}
				add_offsite_building = {{ type = arms_factory level = {FIXED_1['mil']} }}
				add_offsite_building = {{ type = dockyard level = {FIXED_1['dock']} }}
			}}
			add_to_variable = {{ POR_pact_count = 1 }}
		}}""",
    """				limit = {{ check_variable = {{ POR_pact_count > 0 }} }}
				{t} = {{ add_ideas = POR_pact_{t}_fixed_2 }}
				add_offsite_building = {{ type = industrial_complex level = {FIXED_2['civ']} }}
				add_offsite_building = {{ type = arms_factory level = {FIXED_2['mil']} }}
				add_offsite_building = {{ type = dockyard level = {FIXED_2['dock']} }}
			}}
			else = {{
				{t} = {{ add_ideas = POR_pact_{t}_fixed_1 }}
				add_offsite_building = {{ type = industrial_complex level = {FIXED_1['civ']} }}
				add_offsite_building = {{ type = arms_factory level = {FIXED_1['mil']} }}
				add_offsite_building = {{ type = dockyard level = {FIXED_1['dock']} }}
			}}
			add_to_variable = {{ POR_pact_count = 1 }}
			add_to_variable = {{ POR_pactn_{t} = 1 }}
		}}""", "fixed effect")

# ---------------- 3) 比例决议：离岸工厂交割 + 逐国计数
rep("""				limit = {{ check_variable = {{ POR_pact_count > 0 }} }}
				add_ideas = POR_pact_{t}_ratio_2
			}}
			else = {{
				add_ideas = POR_pact_{t}_ratio_1
			}}
			add_to_variable = {{ POR_pact_count = 1 }}
		}}""",
    """				limit = {{ check_variable = {{ POR_pact_count > 0 }} }}
				add_ideas = POR_pact_{t}_ratio_2
{offsite_lines(r['r2'], 4)}			}}
			else = {{
				add_ideas = POR_pact_{t}_ratio_1
{offsite_lines(r['r1'], 4)}			}}
			add_to_variable = {{ POR_pact_count = 1 }}
			add_to_variable = {{ POR_pactn_{t} = 1 }}
		}}""", "ratio effect")

# ---------------- 4) 傀儡化：成本 100 + 更多限制
rep("""		icon = generic_form_nation
		cost = 50
		visible = {{
			country_exists = {t}
			has_decision = POR_share_{t}
		}}
		available = {{
			has_decision = POR_share_{t}
			NOT = {{ {t} = {{ is_subject_of = ROOT }} }}
			{t} = {{ has_government = ROOT }}
			network_strength = {{
				target = {t}
				value > 69
			}}
			{t} = {{ has_opinion = {{ target = ROOT value > 79 }} }}
			check_variable = {{ POR_pact_count > 1 }}
		}}
		complete_effect = {{
			set_autonomy = {{
				target = {t}
				autonomy_state = autonomy_puppet
			}}
		}}""",
    """		icon = generic_form_nation
		cost = 100
		visible = {{
			country_exists = {t}
			has_decision = POR_share_{t}
		}}
		available = {{
			has_decision = POR_share_{t}
			NOT = {{ {t} = {{ is_subject_of = ROOT }} }}
			{t} = {{ has_government = ROOT }}
			{t} = {{ is_major = no }}
			{t} = {{ is_in_faction = no }}
			{t} = {{ has_war = no }}
			threat > 0.49
			network_strength = {{
				target = {t}
				value > 69
			}}
			{t} = {{ has_opinion = {{ target = ROOT value > 79 }} }}
			check_variable = {{ POR_pactn_{t} > 1 }}
			check_variable = {{ POR_puppet_count < 3 }}
		}}
		complete_effect = {{
			set_autonomy = {{
				target = {t}
				autonomy_state = autonomy_puppet
			}}
			add_to_variable = {{ POR_puppet_count = 1 }}
		}}""", "puppet decision")

# ---------------- 5) 精神：ratio 只留额外贸易；fixed 用普通 modifier（挂在目标身上）
rep("""		POR_pact_{t}_ratio_1 = {{
			allowed = {{ always = yes }}
			removal_cost = -1
			picture = generic_foreign_capital
			targeted_modifier = {{
				tag = {t}
				industrial_factory_donations = {r1[0]}
				military_factory_donations = {r1[1]}
				dockyard_donations = {r1[2]}
				extra_trade_to_target_factor = {RATIO_TRADE}
			}}
		}}""",
    """		POR_pact_{t}_ratio_1 = {{
			allowed = {{ always = yes }}
			removal_cost = -1
			picture = generic_foreign_capital
			targeted_modifier = {{
				tag = {t}
				extra_trade_to_target_factor = {RATIO_TRADE}
			}}
		}}""", "ratio_1 idea")

rep("""		POR_pact_{t}_ratio_2 = {{
			allowed = {{ always = yes }}
			removal_cost = -1
			picture = generic_foreign_capital
			targeted_modifier = {{
				tag = {t}
				industrial_factory_donations = {r2[0]}
				military_factory_donations = {r2[1]}
				dockyard_donations = {r2[2]}
				extra_trade_to_target_factor = {RATIO_TRADE}
			}}
		}}""",
    """		POR_pact_{t}_ratio_2 = {{
			allowed = {{ always = yes }}
			removal_cost = -1
			picture = generic_foreign_capital
			targeted_modifier = {{
				tag = {t}
				extra_trade_to_target_factor = {RATIO_TRADE}
			}}
		}}""", "ratio_2 idea")

rep("""		POR_pact_{t}_fixed_1 = {{
			allowed = {{ always = yes }}
			removal_cost = -1
			picture = generic_production_bonus
			targeted_modifier = {{
				tag = {t}
				industrial_capacity_factory = {FIXED_1['capacity']}
				production_speed_buildings_factor = {FIXED_1['build_speed']}
			}}
		}}""",
    """		POR_pact_{t}_fixed_1 = {{
			allowed = {{ always = yes }}
			removal_cost = -1
			picture = generic_production_bonus
			modifier = {{
				industrial_capacity_factory = {FIXED_1['capacity']}
				production_speed_buildings_factor = {FIXED_1['build_speed']}
			}}
		}}""", "fixed_1 idea")

rep("""		POR_pact_{t}_fixed_2 = {{
			allowed = {{ always = yes }}
			removal_cost = -1
			picture = generic_production_bonus
			targeted_modifier = {{
				tag = {t}
				stability_factor = {FIXED_2['stability']}
			}}
		}}""",
    """		POR_pact_{t}_fixed_2 = {{
			allowed = {{ always = yes }}
			removal_cost = -1
			picture = generic_production_bonus
			modifier = {{
				stability_factor = {FIXED_2['stability']}
			}}
		}}""", "fixed_2 idea")

# ---------------- 6) 本地化
rep("""            ratio_desc = (f"50 政治点。要求窗口开启中、关系 > 79、已签协定少于 2 份。\\\\n"
                          f"获得 [{t}.GetNameDef] 的民用工厂 {r1[0]} 座、军用工厂 {r1[1]} 座、船坞 {r1[2]} 座（第二份 {r2[0]} / {r2[1]} / {r2[2]}），"
                          f"以及对其的额外贸易 +75%。\\\\n该目标没有 1936 工业基数，座数按「约 40 座工厂的国家」的比例份额兜底写入；两份封顶。")
            i1 = f"从[{t}.GetNameDef]获得民用工厂 {r1[0]} 座、军用工厂 {r1[1]} 座、船坞 {r1[2]} 座；对[{t}.GetNameDef]的额外贸易 +75%。"
            i2 = f"从[{t}.GetNameDef]获得民用工厂 {r2[0]} 座、军用工厂 {r2[1]} 座、船坞 {r2[2]} 座；对[{t}.GetNameDef]的额外贸易 +75%。\"""",
    """            ratio_desc = (f"50 政治点。要求窗口开启中、关系 > 79、已签协定少于 2 份。\\\\n"
                          f"以离岸工厂交割：民用 {r1[0]} 座、军用 {r1[1]} 座、船坞 {r1[2]} 座（第二份 {r2[0]} / {r2[1]} / {r2[2]}），"
                          f"并获对[{t}.GetNameDef]的额外贸易 +75%。\\\\n该目标没有 1936 工业基数，座数按「约 40 座工厂的国家」的比例份额兜底写入；两份封顶。")
            i1 = f"对[{t}.GetNameDef]的额外贸易 +75%（比例工厂协定第一份）。"
            i2 = f"对[{t}.GetNameDef]的额外贸易 +75%（比例工厂协定第二份）。\"""", "loc fallback block")

rep("""            ratio_desc = (f"50 政治点。要求窗口开启中、关系 > 79、已签协定少于 2 份。\\\\n"
                          f"获得 [{t}.GetNameDef] 的民用工厂 {r1[0]} 座（其 1936 民用 {r['civ']} 座 ×35%）、军用工厂 {r1[1]} 座（{r['mil']} 座 ×65%）、船坞 {r1[2]} 座（{r['dock']} 座 ×25%），"
                          f"以及对其的额外贸易 +75%。\\\\n第二份为 {r2[0]} / {r2[1]} / {r2[2]}（21% / 39% / 15%）。座数按 1936 工业一次性写死，对方后来扩张不会变多；两份封顶。")
            i1 = f"从[{t}.GetNameDef]获得民用工厂 {r1[0]} 座、军用工厂 {r1[1]} 座、船坞 {r1[2]} 座（按其 1936 工业 35% / 65% / 25% 折算）；对[{t}.GetNameDef]的额外贸易 +75%。"
            i2 = f"从[{t}.GetNameDef]获得民用工厂 {r2[0]} 座、军用工厂 {r2[1]} 座、船坞 {r2[2]} 座（按其 1936 工业 21% / 39% / 15% 折算）；对[{t}.GetNameDef]的额外贸易 +75%。\"""",
    """            ratio_desc = (f"50 政治点。要求窗口开启中、关系 > 79、已签协定少于 2 份。\\\\n"
                          f"以离岸工厂交割（按其 1936 工业 15% / 30% / 10% 折算）：民用 {r1[0]} 座、军用 {r1[1]} 座、船坞 {r1[2]} 座，"
                          f"并获对[{t}.GetNameDef]的额外贸易 +75%。\\\\n第二份为 {r2[0]} / {r2[1]} / {r2[2]}（9% / 18% / 6%）。座数按 1936 工业一次性写死；两份封顶。")
            i1 = f"对[{t}.GetNameDef]的额外贸易 +75%（比例工厂协定第一份，份额 15% / 30% / 10%）。"
            i2 = f"对[{t}.GetNameDef]的额外贸易 +75%（比例工厂协定第二份，份额 9% / 18% / 6%）。\"""", "loc normal block")

rep(' POR_puppet_{t}_desc:0 "50 政治点，收尾一步：要求渗透窗口开启中、[{t}.GetNameDef]不是你的傀儡、政体与葡萄牙同意识形态（先完成「换政府」）、全国情报网 ≥ 70、双方关系 > 79，且已签满 2 份工厂协定。把[{t}.GetNameDef]变为葡萄牙的傀儡（自治度：傀儡）。"',
    ' POR_puppet_{t}_desc:0 "100 政治点，收尾一步：要求渗透窗口开启中、[{t}.GetNameDef]不是你的傀儡、政体与葡萄牙同意识形态（先完成「换政府」）、非主要国家、不属任何阵营、未处于战争；世界紧张度 > 50%；全国情报网 ≥ 70；双方关系 > 79；与该国已签满 2 份工厂协定；全国傀儡总数 < 3。把[{t}.GetNameDef]变为葡萄牙的傀儡（自治度：傀儡）。"',
    "puppet loc desc")

rep("""[{t}.GetNameDef]永久承受代偿：第一份工业产出 -5%、建造速度 -5%；第二份稳定度 -10%。""",
    """[{t}.GetNameDef]获得代偿：第一份工业产出 -5%、建造速度 -5%；第二份稳定度 -10%。""", "fixed desc wording")

rep(' POR_pact_{t}_ratio_1:0 "[{t}.GetNameDef] · 工厂共享（比例）"',
    ' POR_pact_{t}_ratio_1:0 "[{t}.GetNameDef] · 比例协定贸易优惠（第一份）"', "ratio_1 loc name")
rep(' POR_pact_{t}_ratio_2:0 "[{t}.GetNameDef] · 工厂共享（比例 · 第二份）"',
    ' POR_pact_{t}_ratio_2:0 "[{t}.GetNameDef] · 比例协定贸易优惠（第二份）"', "ratio_2 loc name")

rep(""" POR_pact_{t}_fixed_1:0 "[{t}.GetNameDef] · 定额代偿（第一份）"
 POR_pact_{t}_fixed_1_desc:0 "离岸产能已交割给葡萄牙（三种工厂各 1 座）：[{t}.GetNameDef]工业产出 -5%、建造速度 -5%。"
 POR_pact_{t}_fixed_2:0 "[{t}.GetNameDef] · 定额代偿（第二份）"
 POR_pact_{t}_fixed_2_desc:0 "第二份离岸产能已交割（三种工厂各 1 座）：[{t}.GetNameDef]稳定度 -10%。\"""",
    """ POR_pact_{t}_fixed_1:0 "定额工厂协定 · 代偿（第一份）"
 POR_pact_{t}_fixed_1_desc:0 "与葡萄牙的定额工厂协定：工业产出 -5%、建造速度 -5%。"
 POR_pact_{t}_fixed_2:0 "定额工厂协定 · 代偿（第二份）"
 POR_pact_{t}_fixed_2_desc:0 "与葡萄牙的第二份定额工厂协定：稳定度 -10%。\"""", "fixed idea loc")

# ---------------- 7) 注释头
rep("""#   ratio_1 / ratio_2  比例档：targeted_modifier 里的 donations 是 Flat 座数（按目标 1936 工业换算），
#                      外加 extra_trade_to_target_factor 0.75；不会随对方工业增长而增加。
#   fixed_1 / fixed_2  定额档的代偿：离岸产能已在签约时交割，这枚只负责给对方挂产出/建造惩罚。""",
    """#   ratio_1 / ratio_2  比例档：v0.7.0 起只带 extra_trade_to_target_factor（targeted_modifier，vanilla 支持的 against 类）；
#                      工厂份额改由决议用离岸工厂交割（1996 工业座数写死），不再用 donations。
#   fixed_1 / fixed_2  定额档的代偿：v0.7.0 起挂在「目标国」身上（决议里 TAG = { add_ideas }），普通 modifier。""",
    "ideas header")

open(GEN, "w", encoding="utf-8").write(s)
print("generator patched -> v0.7.0")

# ---------------- 8) v030：分类描述 & 版本号
t = open(V30, encoding="utf-8").read()
old = ' POR_prism_sharing_desc:0 "渗透行动四步：开窗（50 政治点、365 天，关系 > 39）→ 签约（定额 25 / 比例 50，两份封顶，先拿第一次工厂）→ 换政府（75 政治点，全国情报网 > 49，改善关系后完成）→ 傀儡化（50 政治点，需同意识形态 + 全国情报网 > 69 + 关系 > 79 + 已签满 2 份）。节奏：先改善关系、拿第一次工厂、换政体、拿第二波工厂、最后傀儡化收尾。"'
assert old in t, "v030 sharing desc"
new = (' POR_prism_sharing_desc:0 "渗透行动四步：开窗（50 政治点、365 天，关系 > 39）→ 签约（定额 25 / 比例 50，两份封顶；'
       '定额每次三种工厂各 1 座、比例按其 1936 工业 15%/30%/10%（第二份 9%/18%/6%）离岸交割）→ 换政府（75 政治点，全国情报网 > 49）'
       '→ 傀儡化（100 政治点：同意识形态 + 非主要国家 + 无阵营 + 和平 + 世界紧张度 > 50% + 全国情报网 > 69 + 关系 > 79 + 与该国签满 2 份，傀儡上限 3）。"')
t = t.replace(old, new, 1)
assert 'VER = "0.6.0"' in t
t = t.replace('VER = "0.6.0"', 'VER = "0.7.0"', 1)
open(V30, "w", encoding="utf-8").write(t)
print("v030 patched -> VER 0.7.0")
