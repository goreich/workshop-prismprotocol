# -*- coding: utf-8 -*-
"""Prism Protocol demo mod builder v0.2.0.

把 8.1 国策树第一批（主干 + 政治线 + 军事线左右支，共 20 枚）
+BOP 七档 + 档位精神 + 海军/潜艇装备分流（VNR 版）
写进 prism_protocol_demo 模组目录。
"""
import os
import re

MOD = r"C:\Users\zhaoc\Documents\Paradox Interactive\Hearts of Iron IV\mod\prism_protocol"
OUTER_MOD = r"C:\Users\zhaoc\Documents\Paradox Interactive\Hearts of Iron IV\mod\prism_protocol.mod"
MOD_PATH = "C:/Users/zhaoc/Documents/Paradox Interactive/Hearts of Iron IV/mod/prism_protocol"

VER = "0.2.0"


def w(rel, text, bom=False, crlf=False):
    path = os.path.join(MOD, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    text = text.replace("\r\n", "\n")
    if crlf:
        text = text.replace("\n", "\r\n")
    data = text.encode("utf-8-sig" if bom else "utf-8")
    with open(path, "wb") as f:
        f.write(data)
    print("written", rel, len(data), "bytes")


# ---------------------------------------------------------------- 清理旧文件
OLD = [
    "common/decisions/PRISM_demo_decisions.txt",
    "common/decisions/categories/PRISM_demo_categories.txt",
    "common/ideas/PRISM_demo_ideas.txt",
    "common/on_actions/PRISM_demo_on_actions.txt",
    "common/scripted_effects/PRISM_demo_effects.txt",
    "localisation/simp_chinese/PRISM_demo_l_simp_chinese.yml",
]
for rel in OLD:
    p = os.path.join(MOD, rel)
    if os.path.exists(p):
        os.remove(p)
        print("removed", rel)
for d in ["gfx/interface/goals"]:
    p = os.path.join(MOD, d)
    if os.path.isdir(p) and not os.listdir(p):
        os.rmdir(p)

# ---------------------------------------------------------------- descriptor
DESCRIPTOR = f'''version="{VER}"
tags={{
	"Alternative History"
	"National Focuses"
	"Gameplay"
	"Balance"
	"Military"
}}
name="Prism Protocol-棱镜协议"
dependencies={{
	"原版海军重置"
}}
supported_version="1.20.*"
'''
w("descriptor.mod", DESCRIPTOR)

OUTER = f'''version="{VER}"
tags={{
	"Alternative History"
	"National Focuses"
	"Gameplay"
	"Balance"
	"Military"
}}
name="Prism Protocol-棱镜协议"
dependencies={{
	"原版海军重置"
}}
supported_version="1.20.*"
path="{MOD_PATH}"
'''
with open(OUTER_MOD, "wb") as f:
    f.write(OUTER.replace("\n", "\r\n").encode("utf-8"))
print("written outer mod", OUTER_MOD)

# ---------------------------------------------------------------- 国策树
# (id, icon, cost, rel, x, y, prereq, available_body, reward_body, filters)
FOCUSES = [
    dict(
        id="POR_prism_protocol", icon="GFX_focus_generic_secret_service_agency", cost=10,
        rel="POR_the_capital_of_espionage", x=0, y=7, prereq=["POR_the_capital_of_espionage"],
        avail='''\t\t\t# v0.8.0：根国策不再先看窗口旗标（窗口改为国策完成后可点）
\t\t\thas_country_leader = {
\t\t\t\tcharacter = POR_antonio_de_oliveira_salazar
\t\t\t\truling_only = yes
\t\t\t}''',
        reward='''\t\t\tset_country_flag = POR_prism_unlocked
\t\t\tset_variable = { POR_puppet_count = 0 }
\t\t\tset_rule = { can_create_factions = yes }
\t\t\tcreate_faction_from_template = {
\t\t\t\ttemplate = faction_template_prism_protocol
\t\t\t\tname = PRISM_PROTOCOL_FACTION
\t\t\t}
\t\t\tset_power_balance = {
\t\t\t\tid = POR_spear_vs_shield
\t\t\t\tset_default = yes
\t\t\t}
\t\t\tswap_ideas = {
\t\t\t\tremove_idea = POR_the_capital_of_espionage
\t\t\t\tadd_idea = POR_prism_agency_core
\t\t\t}
\t\t\tcustom_effect_tooltip = POR_prism_faction_created_tt''',
        filters="FOCUS_FILTER_POLITICAL FOCUS_FILTER_BALANCE_OF_POWER",
    ),
    # ---------------- 政治线
    dict(
        id="POR_prism_neutral_charter", icon="GFX_focus_POL_complete_april_constitution", cost=8,
        rel="POR_prism_protocol", x=-4, y=1, prereq=["POR_prism_protocol"],
        avail=None,
        reward="\t\t\tadd_ideas = POR_prism_neutral_charter",
        filters="FOCUS_FILTER_POLITICAL FOCUS_FILTER_STABILITY",
    ),
    dict(
        id="POR_prism_strategic_assessment", icon="GFX_focus_generic_central_planning", cost=8,
        rel="POR_prism_neutral_charter", x=0, y=1, prereq=["POR_prism_neutral_charter"],
        avail=None,
        reward="\t\t\tadd_ideas = POR_prism_strategic_assessment",
        filters="FOCUS_FILTER_POLITICAL",
    ),
    dict(
        id="POR_prism_route_choice", icon="GFX_focus_ARG_our_own_path", cost=8,
        rel="POR_prism_strategic_assessment", x=0, y=1, prereq=["POR_prism_strategic_assessment"],
        avail=None,
        reward="\t\t\tadd_ideas = POR_prism_route_choice\n\t\t\tadd_political_power = 25",
        filters="FOCUS_FILTER_POLITICAL FOCUS_FILTER_BALANCE_OF_POWER",
    ),
    # ---------------- 军事线入口
    dict(
        id="POR_prism_wiped_clean", icon="GFX_focus_generic_turning_a_blind_eye", cost=5,
        rel="POR_prism_protocol", x=0, y=1, prereq=["POR_prism_protocol"],
        avail="\t\t\thas_country_flag = POR_prism_unlocked",
        reward="\t\t\tarmy_experience = 50\n\t\t\tset_country_flag = POR_military_line",
        filters="FOCUS_FILTER_ARMY_XP",
    ),
    dict(
        id="POR_prism_defence_white_paper", icon="GFX_focus_PHI_national_defense_act", cost=8,
        rel="POR_prism_wiped_clean", x=0, y=1, prereq=["POR_prism_wiped_clean"],
        avail=None,
        reward="\t\t\tset_country_flag = POR_white_paper\n\t\t\tadd_ideas = POR_prism_white_paper\n\t\t\tPOR_prism_sync_band = yes",
        filters="FOCUS_FILTER_ARMY_XP FOCUS_FILTER_WAR_SUPPORT",
    ),
    # ---------------- 军事线 · 左支（长矛）
    dict(
        id="POR_prism_arms_first", icon="GFX_focus_generic_military_industry", cost=8,
        rel="POR_prism_defence_white_paper", x=-2, y=1, prereq=["POR_prism_defence_white_paper"],
        avail='''\t\t\thas_country_flag = POR_military_line
\t\t\tpower_balance_value = {
\t\t\t\tid = POR_spear_vs_shield
\t\t\t\tvalue < -0.20
\t\t\t}''',
        reward="\t\t\tadd_ideas = POR_arms_first",
        filters="FOCUS_FILTER_INDUSTRY FOCUS_FILTER_BALANCE_OF_POWER",
    ),
    dict(
        id="POR_prism_mobile_warfare", icon="GFX_goal_generic_army_motorized", cost=8,
        rel="POR_prism_arms_first", x=0, y=1, prereq=["POR_prism_arms_first"],
        avail=None,
        reward="\t\t\tadd_ideas = POR_mobile_warfare\n" + "RECALL:-0.10",
        filters="FOCUS_FILTER_ARMY_XP FOCUS_FILTER_BALANCE_OF_POWER",
    ),
    dict(
        id="POR_prism_armor_cluster", icon="GFX_goal_generic_army_tanks", cost=8,
        rel="POR_prism_mobile_warfare", x=0, y=1, prereq=["POR_prism_mobile_warfare"],
        avail=None,
        reward="\t\t\tadd_ideas = POR_armor_cluster\n" + "RECALL:-0.15",
        filters="FOCUS_FILTER_ARMY_XP FOCUS_FILTER_BALANCE_OF_POWER",
    ),
    dict(
        id="POR_prism_deep_operations", icon="GFX_focus_generic_tank_assault", cost=8,
        rel="POR_prism_armor_cluster", x=0, y=1, prereq=["POR_prism_armor_cluster"],
        avail=None,
        reward="\t\t\tadd_ideas = POR_deep_operations\n" + "RECALL:-0.15",
        filters="FOCUS_FILTER_ARMY_XP FOCUS_FILTER_BALANCE_OF_POWER",
    ),
    dict(
        id="POR_prism_armor_line", icon="GFX_focus_generic_tank_production", cost=8,
        rel="POR_prism_deep_operations", x=0, y=1, prereq=["POR_prism_deep_operations"],
        avail=None,
        reward="\t\t\tadd_ideas = POR_armor_line",
        filters="FOCUS_FILTER_INDUSTRY",
    ),
    dict(
        id="POR_prism_blitzkrieg", icon="GFX_focus_LAT_lightning_strike", cost=8,
        rel="POR_prism_armor_line", x=0, y=1, prereq=["POR_prism_armor_line"],
        avail=None,
        reward="\t\t\tadd_ideas = POR_blitzkrieg\n" + "RECALL:-0.20",
        filters="FOCUS_FILTER_ARMY_XP FOCUS_FILTER_BALANCE_OF_POWER",
    ),
    dict(
        id="POR_prism_all_out_offensive", icon="GFX_focus_PRC_hundred_regiments_offensive", cost=10,
        rel="POR_prism_blitzkrieg", x=0, y=1, prereq=["POR_prism_blitzkrieg"],
        avail=None,
        reward="\t\t\tadd_ideas = POR_all_out_offensive\n" + "RECALL:-0.20",
        filters="FOCUS_FILTER_ARMY_XP FOCUS_FILTER_BALANCE_OF_POWER",
    ),
    # ---------------- 军事线 · 右支（盾牌）
    dict(
        id="POR_prism_civil_to_military", icon="GFX_goal_generic_construct_mil_factory", cost=8,
        rel="POR_prism_defence_white_paper", x=2, y=1, prereq=["POR_prism_defence_white_paper"],
        avail='''\t\t\thas_country_flag = POR_military_line
\t\t\tpower_balance_value = {
\t\t\t\tid = POR_spear_vs_shield
\t\t\t\tvalue > 0.20
\t\t\t}''',
        reward="\t\t\tadd_ideas = POR_civil_to_military",
        filters="FOCUS_FILTER_INDUSTRY FOCUS_FILTER_BALANCE_OF_POWER",
    ),
    dict(
        id="POR_prism_fortress_doctrine", icon="GFX_focus_BEL_eben_emael_fortress", cost=8,
        rel="POR_prism_civil_to_military", x=0, y=1, prereq=["POR_prism_civil_to_military"],
        avail=None,
        reward="\t\t\tadd_ideas = POR_fortress_doctrine\n" + "RECALL:0.10",
        filters="FOCUS_FILTER_ARMY_XP FOCUS_FILTER_BALANCE_OF_POWER",
    ),
    dict(
        id="POR_prism_defence_in_depth", icon="GFX_focus_CHI_the_4_defence_areas", cost=8,
        rel="POR_prism_fortress_doctrine", x=0, y=1, prereq=["POR_prism_fortress_doctrine"],
        avail=None,
        reward="\t\t\tadd_ideas = POR_defence_in_depth\n" + "RECALL:0.15",
        filters="FOCUS_FILTER_ARMY_XP FOCUS_FILTER_BALANCE_OF_POWER",
    ),
    dict(
        id="POR_prism_nation_in_arms", icon="GFX_focus_generic_full_social_mobilization", cost=8,
        rel="POR_prism_defence_in_depth", x=0, y=1, prereq=["POR_prism_defence_in_depth"],
        avail=None,
        reward="\t\t\tadd_ideas = POR_prism_nation_in_arms\n" + "RECALL:0.15",
        filters="FOCUS_FILTER_MANPOWER FOCUS_FILTER_BALANCE_OF_POWER",
    ),
    dict(
        id="POR_prism_infantry_standard", icon="GFX_goal_generic_small_arms", cost=8,
        rel="POR_prism_nation_in_arms", x=0, y=1, prereq=["POR_prism_nation_in_arms"],
        avail=None,
        reward="\t\t\tadd_ideas = POR_infantry_standard",
        filters="FOCUS_FILTER_INDUSTRY",
    ),
    dict(
        id="POR_prism_iron_wall", icon="GFX_focus_GER_northern_shield", cost=8,
        rel="POR_prism_infantry_standard", x=0, y=1, prereq=["POR_prism_infantry_standard"],
        avail=None,
        reward="\t\t\tadd_ideas = POR_iron_wall\n" + "RECALL:0.20",
        filters="FOCUS_FILTER_ARMY_XP FOCUS_FILTER_BALANCE_OF_POWER",
    ),
    dict(
        id="POR_prism_absolute_security", icon="GFX_focus_AUS_totalitarian_safety", cost=10,
        rel="POR_prism_iron_wall", x=0, y=1, prereq=["POR_prism_iron_wall"],
        avail=None,
        reward="\t\t\tadd_ideas = POR_absolute_security\n" + "RECALL:0.20",
        filters="FOCUS_FILTER_STABILITY FOCUS_FILTER_BALANCE_OF_POWER",
    ),
]


def reward_text(f):
    r = f["reward"]
    if "RECALL:" in r:
        val = r.split("RECALL:")[1].strip()
        side = "POR_bop_spear" if val.startswith("-") else "POR_bop_shield"
        r = r.split("RECALL:")[0] + (
            "\t\t\tadd_power_balance_value = {\n"
            "\t\t\t\tid = POR_spear_vs_shield\n"
            f"\t\t\t\tvalue = {val}\n"
            f"\t\t\t\ttooltip_side = {side}\n"
            "\t\t\t}"
        )
    return r


MILITARY_LEFT = {
    "POR_prism_arms_first", "POR_prism_mobile_warfare", "POR_prism_armor_cluster",
    "POR_prism_deep_operations", "POR_prism_armor_line", "POR_prism_blitzkrieg",
    "POR_prism_all_out_offensive",
}
MILITARY_RIGHT = {
    "POR_prism_civil_to_military", "POR_prism_fortress_doctrine", "POR_prism_defence_in_depth",
    "POR_prism_nation_in_arms", "POR_prism_infantry_standard", "POR_prism_iron_wall",
    "POR_prism_absolute_security",
}
MILITARY_ENTRIES = {"POR_prism_arms_first", "POR_prism_civil_to_military"}


def focus_block(f):
    # 军事左右支互斥：两枚入口互相 mutually_exclusive（界面出一对红叉），
    # 且 14 枚全部加 available 守卫——只要对面任意一枚完成，本支全部永久不可点。
    other_entry = None
    if f["id"] in MILITARY_LEFT:
        other_entry = "POR_prism_civil_to_military"
    elif f["id"] in MILITARY_RIGHT:
        other_entry = "POR_prism_arms_first"
    if other_entry:
        guard = "\t\t\tNOT = { has_completed_focus = %s }" % other_entry
        f["avail"] = (f["avail"] + "\n" + guard) if f["avail"] else guard
    lines = ["\tfocus = {"]
    lines.append(f"\t\tid = {f['id']}")
    lines.append(f"\t\ticon = {f['icon']}")
    if f["id"] in MILITARY_ENTRIES and other_entry:
        lines.append(f"\t\tmutually_exclusive = {{ focus = {other_entry} }}")
    lines.append(f"\t\tcost = {f['cost']}")
    if f["avail"]:
        lines.append("\t\tavailable = {")
        lines.append(f["avail"])
        lines.append("\t\t}")
    if len(f["prereq"]) == 1:
        lines.append(f"\t\tprerequisite = {{ focus = {f['prereq'][0]} }}")
    else:
        lines.append("\t\tprerequisite = { " + " ".join(f"focus = {p}" for p in f["prereq"]) + " }")
    lines.append(f"\t\trelative_position_id = {f['rel']}")
    lines.append(f"\t\tx = {f['x']}")
    lines.append(f"\t\ty = {f['y']}")
    lines.append("\t\tcompletion_reward = {")
    lines.append(reward_text(f))
    lines.append("\t\t}")
    lines.append(f"\t\tsearch_filters = {{ {f['filters']} }}")
    lines.append("\t}")
    return "\n".join(lines)


PRISM_BLOCK = (
    "\t# ==================== 棱镜协议（PRISM Protocol）国策树 · 第一批（mod v0.2.0） ====================\n"
    "\t# 位置：整棵树挂在「间谍之都」（绝对格 49,4）下方，自 y=7 起（绝对行 11），占绝对行 11~20、列 45~51。\n"
    "\t# 原版葡萄牙树只占绝对行 0~9，因此与任何原版节点都不重叠；原版节点一个未动。\n"
    "\t# 基线：原版 1.20.2.1 的 common/national_focus/portugal.txt（由构建脚本从游戏目录直接取用）。\n"
    "\t# 本批：主干 3 + 政治线 3 + 军事线左右支 14 = 20 枚；十字路口 / 工厂共享 / 渗透巴西 /\n"
    "\t# 伊比利亚的七色光芒 / 七色光的终点 留待后续批次，其槽位（行 12~13·列 43/53/55 等）在本布局中已预留。\n\n"
    + "\n\n".join(focus_block(f) for f in FOCUSES)
    + "\n\t# ===============================================================================================\n"
)

pt_path = os.path.join(MOD, "common/national_focus/portugal.txt")
src = open(pt_path, encoding="utf-8-sig").read()
marker = "# ==================== PRISM Protocol Demo ===================="
if marker in src:
    # 旧线（v0.1 演示版）文件：从演示块处截断
    prefix = src[:src.index(marker)]
else:
    # 干净的原版文件（1.20 基线）：去掉文件末尾的 focus_tree 闭合大括号，再把棱镜树插进去
    prefix = src.rstrip()
    assert prefix.endswith("}"), prefix[-80:]
    prefix = prefix[:-1].rstrip()
assert prefix.rstrip().endswith("}"), prefix[-80:]
new_src = prefix.rstrip() + "\n\n" + PRISM_BLOCK + "\n}\n"
with open(pt_path, "w", encoding="utf-8", newline="\n") as f:
    f.write(new_src)
print("patched portugal.txt; focuses in file:", len(re.findall(r"(?m)^\t\tid = POR_prism_", new_src)))

# ---------------------------------------------------------------- BOP
BOP = '''# 棱镜协议 · 权力平衡条「长矛 vs 盾牌」（七档）
# 设计文档 3.1 / 3.3 / 3.6 / 3.7：区间互斥，每档只在当前区间生效；
# 国家级修正与装备造价封装在档位精神（POR_band_*）里，由 on_activate / on_deactivate 挂摘；
# 装备造价与封锁只在完成「国防白皮书」（国旗 POR_white_paper）后挂载，宪法冻结随右端点本身生效。

POR_spear_vs_shield = {
	initial_value = 0
	left_side = POR_bop_spear
	right_side = POR_bop_shield
	decision_category = POR_bop_category

	# ===== 平衡派：-0.25 ~ 0.25 =====
	range = {
		id = POR_bop_balanced
		min = -0.25
		max = 0.25
		modifier = {
		}
		on_activate = {
			if = {
				limit = { has_country_flag = POR_white_paper }
				add_ideas = POR_band_C1
			}
		}
		on_deactivate = {
			remove_ideas = POR_band_C1
		}
	}

	# ===== 左侧：长矛（进攻侧）=====
	side = {
		id = POR_bop_spear
		icon = GFX_bop_POR_spear_side

		# 左端点：-1.00 ~ -0.75
		range = {
			id = POR_bop_left_extreme
			min = -1
			max = -0.75
			modifier = {
			}
			on_activate = {
				if = {
					limit = { has_country_flag = POR_white_paper }
					add_ideas = POR_band_L3
					add_ideas = POR_spear_extreme_idea
				}
			}
			on_deactivate = {
				remove_ideas = POR_band_L3
				remove_ideas = POR_spear_extreme_idea
			}
		}

		# 偏左二：-0.75 ~ -0.50
		range = {
			id = POR_bop_left_two
			min = -0.75
			max = -0.50
			modifier = {
			}
			on_activate = {
				if = {
					limit = { has_country_flag = POR_white_paper }
					add_ideas = POR_band_L2
				}
			}
			on_deactivate = {
				remove_ideas = POR_band_L2
			}
		}

		# 偏左一：-0.50 ~ -0.25
		range = {
			id = POR_bop_left_one
			min = -0.50
			max = -0.25
			modifier = {
			}
			on_activate = {
				if = {
					limit = { has_country_flag = POR_white_paper }
					add_ideas = POR_band_L1
				}
			}
			on_deactivate = {
				remove_ideas = POR_band_L1
			}
		}
	}

	# ===== 右侧：盾牌（防守侧）=====
	side = {
		id = POR_bop_shield
		icon = GFX_bop_POR_shield_side

		# 偏右一：0.25 ~ 0.50
		range = {
			id = POR_bop_right_one
			min = 0.25
			max = 0.50
			modifier = {
			}
			on_activate = {
				if = {
					limit = { has_country_flag = POR_white_paper }
					add_ideas = POR_band_R1
				}
			}
			on_deactivate = {
				remove_ideas = POR_band_R1
			}
		}

		# 偏右二：0.50 ~ 0.75
		range = {
			id = POR_bop_right_two
			min = 0.50
			max = 0.75
			modifier = {
			}
			on_activate = {
				if = {
					limit = { has_country_flag = POR_white_paper }
					add_ideas = POR_band_R2
				}
			}
			on_deactivate = {
				remove_ideas = POR_band_R2
			}
		}

		# 右端点：0.75 ~ 1.00 —— 宪法冻结（3.6.1）
		range = {
			id = POR_bop_right_extreme
			min = 0.75
			max = 1
			modifier = {
			}
			on_activate = {
				if = {
					limit = { has_country_flag = POR_white_paper }
					add_ideas = POR_band_R3
					add_ideas = POR_shield_extreme_idea
				}
				country_lock_all_division_template = yes
				set_rule = { can_not_declare_war = yes }
			}
			on_deactivate = {
				remove_ideas = POR_band_R3
				remove_ideas = POR_shield_extreme_idea
				country_lock_all_division_template = no
				set_rule = { can_not_declare_war = no }
			}
		}
	}
}
'''
w("common/bop/POR_spear_vs_shield.txt", BOP)

# ---------------------------------------------------------------- 决议
DECISIONS = '''# 棱镜协议 · 决议
# 8.2 启动窗口（一次性旗帜；v0.8.0 起条件为已完成国策「棱镜协议」，且已删除自动跳国策逻辑）
# + 3.6.4 紧急释宪 + 3.5 推条（±0.10，v0.9.0 起即时无冷却）

POR_prism_category = {

	POR_prism_protocol_trigger = {
		icon = generic_operation
		cost = 0
		fire_only_once = yes
		visible = {
			original_tag = POR
			has_dlc = "La Resistance"
		}
		available = {
			has_intelligence_agency = yes
			has_country_leader = {
				character = POR_antonio_de_oliveira_salazar
				ruling_only = yes
			}
			# v0.8.0：启动窗口条件 = 已完成国策「棱镜协议」（不再看日期）
			has_completed_focus = POR_prism_protocol
		}
		complete_effect = {
			set_country_flag = POR_prism_unlocked
		}
		ai_will_do = { base = 0 }
	}

	POR_prism_emergency_interpretation = {
		icon = generic_political_actions
		cost = 150
		days_re_enable = 180
		visible = {
			has_country_flag = POR_prism_unlocked
		}
		available = {
			has_country_flag = POR_prism_unlocked
			power_balance_value = {
				id = POR_spear_vs_shield
				value > 0.75
			}
		}
		complete_effect = {
			add_power_balance_value = {
				id = POR_spear_vs_shield
				value = -0.25
				tooltip_side = POR_bop_spear
			}
			add_timed_idea = {
				idea = POR_emergency_interpretation
				days = 90
			}
		}
		ai_will_do = { base = 0 }
	}

}

POR_bop_category = {

	# 推条（v0.9.0 起为即时可重复决议）：点一次立刻 ±0.10，无 days_remove / days_re_enable / 锁，
	# 按钮不再消失，可连续点击直到平衡条到端点（左端 -1 / 右端 +1）。
	POR_prism_push_left = {
		icon = generic_political_discourse
		cost = 15
		visible = {
			has_country_flag = POR_prism_unlocked
		}
		available = {
			power_balance_value = {
				id = POR_spear_vs_shield
				value > -1
			}
		}
		complete_effect = {
			POR_prism_push_left_effect = yes
		}
		ai_will_do = { base = 0 }
	}

	POR_prism_push_right = {
		icon = generic_political_discourse
		cost = 15
		visible = {
			has_country_flag = POR_prism_unlocked
		}
		available = {
			power_balance_value = {
				id = POR_spear_vs_shield
				value < 1
			}
		}
		complete_effect = {
			POR_prism_push_right_effect = yes
		}
		ai_will_do = { base = 0 }
	}
}'''
w("common/decisions/PRISM_decisions.txt", DECISIONS)

CATEGORIES = '''POR_prism_category = {
	icon = generic_political_actions
	priority = 5
	allowed = { original_tag = POR }
	visible = { original_tag = POR }
}

POR_bop_category = {
	icon = GFX_decision_category_power_struggle
	priority = 6
	allowed = { original_tag = POR }
	visible = { original_tag = POR }
}
'''
w("common/decisions/categories/PRISM_categories.txt", CATEGORIES)

# ---------------------------------------------------------------- 阵营模板（8.3）
FACTIONS = '''# 棱镜协议阵营模板（8.3）
faction_template_prism_protocol = {
	name = PRISM_PROTOCOL_FACTION
	icon = GFX_faction_logo_generic_17
	manifest = faction_manifest_defense_of_democracy
	can_leader_join_other_factions = yes

	goals = {
		faction_goal_growing_the_faction
		faction_goal_industrial_expansion
	}
}
'''
w("common/factions/templates/PRISM_factions.txt", FACTIONS)

# ---------------------------------------------------------------- 国策 / 政治线精神
IDEAS_PRISM = '''ideas = {

	country = {

		# ==================== 政治线 ====================

		# 棱镜情报核心：替换原版「间谍之都」（7.2 / 8.8：特工位 +2、四系情报各 +20%、网络增长 +50%）
		POR_prism_agency_core = {
			allowed = { always = yes }
			removal_cost = -1
			picture = generic_secret_police
			modifier = {
				operative_slot = 2
				civilian_intel_factor = 0.20
				army_intel_factor = 0.20
				navy_intel_factor = 0.20
				airforce_intel_factor = 0.20
				intel_network_gain_factor = 0.50
			}
		}

		# 中立宪章（7.1：极高的 drift_defence_factor）
		POR_prism_neutral_charter = {
			allowed = { always = yes }
			removal_cost = -1
			picture = generic_constitutional_guarantees
			modifier = {
				drift_defence_factor = 0.90
			}
		}

		# 战略评估（过渡数值：特工槽 +1、情报网增长 +25%、四系情报各 +10%）
		POR_prism_strategic_assessment = {
			allowed = { always = yes }
			removal_cost = -1
			picture = generic_intel_bonus
			modifier = {
				operative_slot = 1
				intel_network_gain_factor = 0.25
				civilian_intel_factor = 0.10
				army_intel_factor = 0.10
				navy_intel_factor = 0.10
				airforce_intel_factor = 0.10
			}
		}

		# 路线抉择（过渡数值：政治点 +10%、稳定度 +5%）
		POR_prism_route_choice = {
			allowed = { always = yes }
			removal_cost = -1
			picture = generic_political_advisor_europe_1
			modifier = {
				political_power_factor = 0.10
				stability_factor = 0.05
			}
		}

		# 国防白皮书（过渡数值：陆军经验 +10%、计划速度 +10%）
		POR_prism_white_paper = {
			allowed = { always = yes }
			removal_cost = -1
			picture = generic_army_war_college
			modifier = {
				experience_gain_army_factor = 0.10
				planning_speed = 0.10
			}
		}

		# ==================== 军事线 · 左支（长矛） ====================

		# 军工优先（8.6 原值）
		POR_arms_first = {
			allowed = { always = yes }
			removal_cost = -1
			picture = generic_production_bonus
			modifier = {
				industrial_capacity_factory = 0.08
				production_factory_max_efficiency_factor = 0.10
			}
		}

		POR_mobile_warfare = {
			allowed = { always = yes }
			removal_cost = -1
			picture = generic_army_europe_1
			modifier = {
				army_speed_factor = 0.10
				breakthrough_factor = 0.05
			}
		}

		POR_armor_cluster = {
			allowed = { always = yes }
			removal_cost = -1
			picture = generic_armor
			modifier = {
				breakthrough_factor = 0.10
				army_armor_speed_factor = 0.05
			}
		}

		POR_deep_operations = {
			allowed = { always = yes }
			removal_cost = -1
			picture = generic_army_europe_2
			modifier = {
				breakthrough_factor = 0.10
				supply_consumption_factor = -0.10
			}
		}

		# 装甲流水线（8.6 原值：装甲装备造价 -8%、效率上限 +5%）
		POR_armor_line = {
			allowed = { always = yes }
			removal_cost = -1
			picture = generic_production_bonus
			equipment_bonus = {
				armor = {
					build_cost_ic = -0.08
					instant = yes
				}
			}
			modifier = {
				production_factory_max_efficiency_factor = 0.05
			}
		}

		# 闪电战（8.6：全军速度 +15%，稳定度 -10%）
		POR_blitzkrieg = {
			allowed = { always = yes }
			removal_cost = -1
			picture = generic_army_europe_3
			modifier = {
				army_speed_factor = 0.15
				stability_factor = -0.10
			}
		}

		POR_all_out_offensive = {
			allowed = { always = yes }
			removal_cost = -1
			picture = generic_war_preparation
			modifier = {
				army_attack_factor = 0.15
				breakthrough_factor = 0.10
			}
		}

		# ==================== 军事线 · 右支（盾牌） ====================

		# 民转军（8.7 原值）
		POR_civil_to_military = {
			allowed = { always = yes }
			removal_cost = -1
			picture = generic_production_bonus
			modifier = {
				production_speed_buildings_factor = 0.15
				consumer_goods_factor = -0.05
			}
		}

		POR_fortress_doctrine = {
			allowed = { always = yes }
			removal_cost = -1
			picture = generic_army_europe_1
			modifier = {
				army_defence_factor = 0.10
				army_core_defence_factor = 0.15
			}
		}

		POR_defence_in_depth = {
			allowed = { always = yes }
			removal_cost = -1
			picture = generic_army_europe_2
			modifier = {
				army_defence_factor = 0.12
				army_core_defence_factor = 0.10
			}
		}

		POR_prism_nation_in_arms = {
			allowed = { always = yes }
			removal_cost = -1
			picture = generic_manpower_bonus
			modifier = {
				recruitable_population_factor = 0.10
				war_support_factor = 0.05
			}
		}

		# 步兵标准化（8.7 原值：步兵装备造价 -8%、效率上限 +5%）
		POR_infantry_standard = {
			allowed = { always = yes }
			removal_cost = -1
			picture = generic_production_bonus
			equipment_bonus = {
				infantry_equipment = {
					build_cost_ic = -0.08
					instant = yes
				}
			}
			modifier = {
				production_factory_max_efficiency_factor = 0.05
			}
		}

		POR_iron_wall = {
			allowed = { always = yes }
			removal_cost = -1
			picture = generic_army_europe_3
			modifier = {
				army_defence_factor = 0.15
				army_core_defence_factor = 0.20
			}
		}

		POR_absolute_security = {
			allowed = { always = yes }
			removal_cost = -1
			picture = generic_secret_police
			modifier = {
				stability_factor = 0.15
				political_power_factor = 0.10
			}
		}

		# ==================== 临时状态精神 ====================

		# 紧急释宪（3.6.4：90 天稳定度惩罚）
		POR_emergency_interpretation = {
			allowed = { always = yes }
			removal_cost = -1
			picture = generic_constitutional_guarantees
			modifier = {
				stability_factor = -0.15
			}
		}

	}
}
'''
w("common/ideas/PRISM_prism_ideas.txt", IDEAS_PRISM)

# ---------------------------------------------------------------- 七档 + 端点精神
IDEAS_BAND = '''ideas = {

	country = {

		# =====================================================================
		# 七档档位精神（3.7.2）：国家级修正 + 全装备造价；一次挂上、一次摘掉。
		# 陆军：轻坦底盘 / 重坦底盘（中坦恒为 0）；空军：小型机 / 大型机（中型机恒为 0）；
		# 海军：仅端点写 production_cost_max（未限制的船体不写该行）。
		# =====================================================================

		# ---- 左端点 L3（-1.00 ~ -0.75）----
		POR_band_L3 = {
			allowed = { always = yes }
			removal_cost = -1
			picture = generic_war_preparation
			modifier = {
				army_speed_factor = 0.15
				breakthrough_factor = 0.20
				army_attack_factor = 0.10
				supply_consumption_factor = 0.15
				stability_factor = -0.10
				production_cost_max_ship_hull_heavy = 50
				production_cost_max_ship_hull_carrier = 50
			}
			equipment_bonus = {
				light_tank_chassis = { build_cost_ic = -0.30 instant = yes }
				heavy_tank_chassis = { build_cost_ic = 1000000 instant = yes }
				small_plane_airframe = { build_cost_ic = -0.30 instant = yes }
				large_plane_airframe = { build_cost_ic = 1000000 instant = yes }
			}
		}

		# ---- 偏左二 L2（-0.75 ~ -0.50）----
		POR_band_L2 = {
			allowed = { always = yes }
			removal_cost = -1
			picture = generic_war_preparation
			modifier = {
				army_speed_factor = 0.10
				breakthrough_factor = 0.12
				army_attack_factor = 0.06
				supply_consumption_factor = 0.10
			}
			equipment_bonus = {
				light_tank_chassis = { build_cost_ic = -0.20 instant = yes }
				heavy_tank_chassis = { build_cost_ic = 1.20 instant = yes }
				small_plane_airframe = { build_cost_ic = -0.20 instant = yes }
				large_plane_airframe = { build_cost_ic = 1.20 instant = yes }
			}
		}

		# ---- 偏左一 L1（-0.50 ~ -0.25）----
		POR_band_L1 = {
			allowed = { always = yes }
			removal_cost = -1
			picture = generic_war_preparation
			modifier = {
				army_speed_factor = 0.05
				breakthrough_factor = 0.05
			}
			equipment_bonus = {
				light_tank_chassis = { build_cost_ic = -0.10 instant = yes }
				heavy_tank_chassis = { build_cost_ic = 0.60 instant = yes }
				small_plane_airframe = { build_cost_ic = -0.10 instant = yes }
				large_plane_airframe = { build_cost_ic = 0.60 instant = yes }
			}
		}

		# ---- 平衡派 C1（-0.25 ~ 0.25）：两侧 +10% 造价换全方面小幅增强 ----
		POR_band_C1 = {
			allowed = { always = yes }
			removal_cost = -1
			picture = generic_constitutional_guarantees
			modifier = {
				production_speed_buildings_factor = 0.05
				research_speed_factor = 0.02
				army_defence_factor = 0.03
				army_attack_factor = 0.03
				air_agility_factor = 0.03
				air_attack_factor = 0.03
				naval_coordination = 0.05
			}
			equipment_bonus = {
				light_tank_chassis = { build_cost_ic = 0.10 instant = yes }
				heavy_tank_chassis = { build_cost_ic = 0.10 instant = yes }
				small_plane_airframe = { build_cost_ic = 0.10 instant = yes }
				large_plane_airframe = { build_cost_ic = 0.10 instant = yes }
			}
		}

		# ---- 偏右一 R1（0.25 ~ 0.50）----
		POR_band_R1 = {
			allowed = { always = yes }
			removal_cost = -1
			picture = generic_war_preparation
			modifier = {
				army_defence_factor = 0.08
				stability_factor = 0.05
			}
			equipment_bonus = {
				light_tank_chassis = { build_cost_ic = 0.60 instant = yes }
				heavy_tank_chassis = { build_cost_ic = -0.10 instant = yes }
				small_plane_airframe = { build_cost_ic = 0.60 instant = yes }
				large_plane_airframe = { build_cost_ic = -0.10 instant = yes }
			}
		}

		# ---- 偏右二 R2（0.50 ~ 0.75）----
		POR_band_R2 = {
			allowed = { always = yes }
			removal_cost = -1
			picture = generic_war_preparation
			modifier = {
				army_defence_factor = 0.15
				army_armor_defence_factor = 0.10
				stability_factor = 0.15
			}
			equipment_bonus = {
				light_tank_chassis = { build_cost_ic = 1.20 instant = yes }
				heavy_tank_chassis = { build_cost_ic = -0.20 instant = yes }
				small_plane_airframe = { build_cost_ic = 1.20 instant = yes }
				large_plane_airframe = { build_cost_ic = -0.20 instant = yes }
			}
		}

		# ---- 右端点 R3（0.75 ~ 1.00）：宪法冻结全套数值（3.6.1）----
		POR_band_R3 = {
			allowed = { always = yes }
			removal_cost = -1
			picture = generic_war_preparation
			modifier = {
				army_defence_factor = 0.35
				army_armor_defence_factor = 0.20
				stability_factor = 0.35
				army_speed_factor = -0.10
				war_support_factor = -0.10
				recruitable_population_factor = -0.15
				production_cost_max_ship_hull_light = 50
			}
			equipment_bonus = {
				light_tank_chassis = { build_cost_ic = 1000000 instant = yes }
				heavy_tank_chassis = { build_cost_ic = -0.30 instant = yes }
				small_plane_airframe = { build_cost_ic = 1000000 instant = yes }
				large_plane_airframe = { build_cost_ic = -0.30 instant = yes }
			}
		}

		# =====================================================================
		# 端点精神（4.2 / 4.3 / 5.3 / 5.4 / 5.5 / 6.2）
		# 本批只实装海军与潜艇部分（依赖「原版海军重置」VNR 的舰体 / 舰种键）；
		# 陆军端点细项与空军端点细项按第四章、第六章后续批次追加。
		# =====================================================================

		# ---- 左侧端点：长矛（前排压倒）----
		POR_spear_extreme_idea = {
			allowed = { always = yes }
			removal_cost = -1
			picture = generic_navy_europe_1
			equipment_bonus = {

				# 前排：屏护与雷击强化（5.3）
				ship_hull_light = {
					build_cost_ic = -0.30
					naval_speed = 0.15
					torpedo_attack = 0.20
					sub_detection = 0.25
					instant = yes
				}
				ship_hull_cruiser = {
					naval_speed = 0.10
					torpedo_attack = 0.15
					instant = yes
				}

				# 中排主力舰：速度略降（造价封锁由 modifier 与档位精神承担）
				ship_hull_heavy = {
					naval_speed = -0.10
					instant = yes
				}

				# 后排航母：搭载量下降
				ship_hull_carrier = {
					carrier_size = -0.15
					instant = yes
				}

				# 潜艇：破交 + 换战损（5.5）
				submarine = {
					naval_speed = 0.20
					torpedo_attack = 0.25
					max_strength = 0.15
					convoy_raiding_coordination = 0.20
					instant = yes
				}

				# 穿深翻倍：按舰种类型键（screen_ship = 驱逐舰 / 轻巡；capital_ship = 重巡 / 战巡 / 战列舰）
				screen_ship = {
					lg_armor_piercing = 1.0
					instant = yes
				}
				capital_ship = {
					lg_armor_piercing = 1.0
					hg_armor_piercing = 1.0
					instant = yes
				}

				# 轻巡装甲加倍：子单位名作键，只打轻巡
				light_cruiser = {
					armor_value = 1.0
					instant = yes
				}
			}
			modifier = {
				# 核心领土剪刀（3.6.3）：长矛侧本土少两成防御
				army_core_defence_factor = -0.20

				# ---- 海军造价硬上限：配合伦敦海军条约机制（5.3）----
				production_cost_max_ship_hull_heavy = 50
				production_cost_max_ship_hull_carrier = 50
				screening_efficiency = 0.25
				naval_detection = 0.20

				# ---- 命中率与巡逻协同（5.3）----
				naval_hit_chance = 0.10
				naval_light_gun_hit_chance_factor = 150
				naval_heavy_gun_hit_chance_factor = 250
				# 5.3 的鱼雷命中 +0.15 与 5.5 潜艇的 +0.50 合并为同一键（避免同块重复键）
				naval_torpedo_hit_chance_factor = 0.65
				sortie_efficiency = 0.15

				# ---- 阵位钉死 100%（5.3）----
				positioning = 3.5

				# ---- 左侧潜艇：破交 + 换战损（5.5）----
				convoy_raiding_efficiency_factor = 0.50
				naval_torpedo_screen_penetration_factor = 0.15
				naval_torpedo_reveal_chance_factor = -0.20
				sub_retreat_speed = 0.15
			}
		}

		# ---- 右侧端点：盾牌（后排压倒）----
		POR_shield_extreme_idea = {
			allowed = { always = yes }
			removal_cost = -1
			picture = generic_navy_europe_1
			equipment_bonus = {

				# 前排：数值削弱（造价封锁由 modifier 与档位精神承担）（5.4）
				ship_hull_light = {
					torpedo_attack = -0.25
					sub_detection = -0.10
					instant = yes
				}
				ship_hull_cruiser = {
					torpedo_attack = -0.15
					instant = yes
				}

				# 中排主力舰：装甲与耐久全面提升
				ship_hull_heavy = {
					build_cost_ic = -0.25
					armor_value = 0.25
					max_strength = 0.15
					naval_speed = 0.10
					instant = yes
				}

				# 后排航母：装甲、耐久、搭载量全面提升
				ship_hull_carrier = {
					build_cost_ic = -0.30
					armor_value = 0.20
					max_strength = 0.20
					carrier_size = 0.25
					instant = yes
				}

				# 潜艇：护航 + 隐蔽 + 续航（5.5）
				submarine = {
					sub_visibility = -0.20
					naval_range = 0.30
					reliability = 0.20
					build_cost_ic = -0.20
					instant = yes
				}
			}
			modifier = {
				# 核心领土剪刀（3.6.3 冻结档）：本土核心防御 +30%，出镜进攻 -10%
				army_core_defence_factor = 0.30
				army_attack_factor = -0.10

				# ---- 5.4：前排上限、虚空屏卫、省油与重炮 ----
				production_cost_max_ship_hull_light = 50
				screening_efficiency = -0.15
				naval_coordination = 0.15
				screening_without_screens = 0.30
				navy_fuel_consumption_factor = -0.20
				naval_heavy_gun_hit_chance_factor = 0.15
				navy_anti_air_attack_factor = 0.15
				naval_ship_recovery_chance = 0.10
				naval_retreat_chance = 0.10

				# ---- 5.5：右侧潜艇只护航，不负责杀人 ----
				convoy_escort_efficiency = 0.30
			}
		}

	}
}
'''
w("common/ideas/PRISM_band_ideas.txt", IDEAS_BAND)

# ---------------------------------------------------------------- on_actions（修正：必须包在 on_actions = { } 里）
ON_ACTIONS = '''on_actions = {
	# 本文件由 v0.5.2 起不再含任何自动补全逻辑；on_daily_POR（十字路口 / 推条锁）由 v0.3.0 构建步骤写入。
}
'''
w("common/on_actions/PRISM_on_actions.txt", ON_ACTIONS)

# ---------------------------------------------------------------- scripted effects
EFFECTS = '''# 棱镜协议 · 脚本效果

# 国防白皮书完成后，把当前所在档位的档位精神同步挂上（3.7 / 8.5）
POR_prism_sync_band = {
	if = {
		limit = {
			power_balance_value = { id = POR_spear_vs_shield value < -0.75 }
		}
		add_ideas = POR_band_L3
		add_ideas = POR_spear_extreme_idea
	}
	else_if = {
		limit = {
			power_balance_value = { id = POR_spear_vs_shield value < -0.50 }
		}
		add_ideas = POR_band_L2
	}
	else_if = {
		limit = {
			power_balance_value = { id = POR_spear_vs_shield value < -0.25 }
		}
		add_ideas = POR_band_L1
	}
	else_if = {
		limit = {
			power_balance_value = { id = POR_spear_vs_shield value < 0.25 }
		}
		add_ideas = POR_band_C1
	}
	else_if = {
		limit = {
			power_balance_value = { id = POR_spear_vs_shield value < 0.50 }
		}
		add_ideas = POR_band_R1
	}
	else_if = {
		limit = {
			power_balance_value = { id = POR_spear_vs_shield value < 0.75 }
		}
		add_ideas = POR_band_R2
	}
	else = {
		add_ideas = POR_band_R3
		add_ideas = POR_shield_extreme_idea
	}
}
'''
w("common/scripted_effects/PRISM_effects.txt", EFFECTS)

# ---------------------------------------------------------------- gfx 定义
GFX = '''spriteTypes = {

	spriteType = {
		name = "GFX_bop_POR_spear_side"
		texturefile = "gfx/interface/bop/bop_POR_spear_side.dds"
	}
	spriteType = {
		name = "GFX_bop_POR_shield_side"
		texturefile = "gfx/interface/bop/bop_POR_shield_side.dds"
	}
}
'''
w("interface/PRISM_bop.gfx", GFX)

# ---------------------------------------------------------------- 本地化
LOC = '''l_simp_chinese:

 # ===== 决议分类 =====
 POR_prism_category:0 "棱镜协议"
 POR_prism_category_desc:0 "棱镜协议的机会窗口、宪法冻结与紧急释宪。"
 POR_bop_category:0 "路线斗争"
 POR_bop_category_desc:0 "推动「长矛 vs 盾牌」权力平衡条。"

 # ===== 决议 =====
 POR_prism_protocol_trigger:0 "启动棱镜协议窗口"
 POR_prism_protocol_trigger_desc:0 "完成国策「棱镜协议」之后可点（0 政治点、只可一次）：打开棱镜协议窗口并写入旗帜「棱镜协议已解锁」。棱镜协议国策不再需要先点窗口——走完原版「间谍之都」即可点亮它。"
 POR_prism_emergency_interpretation:0 "紧急释宪"
 POR_prism_emergency_interpretation_desc:0 "只在右端点（平衡条 > 0.75）可用：立刻把平衡条强制推回 -0.25，足以跌出冻结档。代价是 150 政治点与 90 天的稳定度惩罚。"
 POR_prism_push_left:0 "推动路线：向左一格"
 POR_prism_push_left_desc:0 "15 政治点。平衡条一出现即可点。每次点击立刻把平衡条向左推 0.10，没有冷却、不用等待，可连续点击直到左端（-1）。"
 POR_prism_push_right:0 "推动路线：向右一格"
 POR_prism_push_right_desc:0 "15 政治点。平衡条一出现即可点。每次点击立刻把平衡条向右推 0.10，没有冷却、不用等待，可连续点击直到右端（+1）。"

 # ===== 阵营 =====
 PRISM_PROTOCOL_FACTION:0 "棱镜协议"
 POR_prism_faction_created_tt:0 "创建阵营「棱镜协议」，并启动「长矛 vs 盾牌」权力平衡条。"

 # ===== 权力平衡条 =====
 POR_spear_vs_shield:0 "棱镜协议：长矛与盾牌"
 POR_bop_spear:0 "长矛侧 · 进攻"
 POR_bop_shield:0 "盾牌侧 · 防守"
 POR_bop_left_extreme:0 "左端点"
 POR_bop_left_two:0 "偏左二"
 POR_bop_left_one:0 "偏左一"
 POR_bop_balanced:0 "平衡派"
 POR_bop_right_one:0 "偏右一"
 POR_bop_right_two:0 "偏右二"
 POR_bop_right_extreme:0 "右端点 · 宪法冻结"

 # ===== 国策：主干 =====
 POR_prism_protocol:0 "棱镜协议"
 POR_prism_protocol_desc:0 "挂在「间谍之都」正下方。完成时创建阵营「棱镜协议」、启动「长矛 vs 盾牌」权力平衡条，并以「棱镜情报核心」替换原版「间谍之都」精神。"
 POR_prism_wiped_clean:0 "棱镜已擦净"
 POR_prism_wiped_clean_desc:0 "把情报积累换成陆军经验：+50 陆军经验，并打开军事线总闸。"
 POR_prism_defence_white_paper:0 "国防白皮书"
 POR_prism_defence_white_paper_desc:0 "分侧装备限制自此刻起生效：平衡条所在档位的造价与封锁精神开始挂载。再往下才是长矛与盾牌。"
 POR_prism_arms_first:0 "军工优先"
 POR_prism_arms_first_desc:0 "军事线左支入口：平衡条须在 -0.20 以下才亮。工厂产出 +8%，生产效率上限 +10%。"
 POR_prism_mobile_warfare:0 "机动战理论"
 POR_prism_mobile_warfare_desc:0 "左支：陆军速度 +10%、突破 +5%，并把平衡条向左推 0.10。"
 POR_prism_armor_cluster:0 "装甲集群"
 POR_prism_armor_cluster_desc:0 "左支：突破 +10%、装甲单位速度 +5%，并把平衡条向左推 0.15。"
 POR_prism_deep_operations:0 "深度作战"
 POR_prism_deep_operations_desc:0 "左支：突破 +10%、补给消耗 -10%，并把平衡条向左推 0.15。"
 POR_prism_armor_line:0 "装甲流水线"
 POR_prism_armor_line_desc:0 "左支生产节点：装甲装备造价 -8%，生产效率上限 +5%。"
 POR_prism_blitzkrieg:0 "闪电战"
 POR_prism_blitzkrieg_desc:0 "左支：全军速度 +15%，稳定度 -10%，并把平衡条向左推 0.20。"
 POR_prism_all_out_offensive:0 "全面进攻"
 POR_prism_all_out_offensive_desc:0 "左支终点：陆军攻击 +15%、突破 +10%，并把平衡条向左推 0.20。"
 POR_prism_civil_to_military:0 "民转军"
 POR_prism_civil_to_military_desc:0 "军事线右支入口：平衡条须在 +0.20 以上才亮。建造速度 +15%，消费品占比 -5%。"
 POR_prism_fortress_doctrine:0 "要塞学说"
 POR_prism_fortress_doctrine_desc:0 "右支：陆军防御 +10%、核心领土防御 +15%，并把平衡条向右推 0.10。"
 POR_prism_defence_in_depth:0 "纵深防御"
 POR_prism_defence_in_depth_desc:0 "右支：陆军防御 +12%、核心领土防御 +10%，并把平衡条向右推 0.15。"
 POR_prism_nation_in_arms:0 "全民皆兵"
 POR_prism_nation_in_arms_desc:0 "右支：可招募人口 +10%、战争支持 +5%，并把平衡条向右推 0.15。"
 POR_prism_infantry_standard:0 "步兵标准化"
 POR_prism_infantry_standard_desc:0 "右支生产节点：步兵装备造价 -8%，生产效率上限 +5%。"
 POR_prism_iron_wall:0 "铁壁"
 POR_prism_iron_wall_desc:0 "右支：陆军防御 +15%、核心领土防御 +20%，并把平衡条向右推 0.20。"
 POR_prism_absolute_security:0 "绝对安全"
 POR_prism_absolute_security_desc:0 "右支终点：稳定度 +15%、政治点获取 +10%，并把平衡条向右推 0.20。"

 # ===== 国策：政治线 =====
 POR_prism_neutral_charter:0 "中立宪章"
 POR_prism_neutral_charter_desc:0 "锁定意识形态漂移：施加极高的 drift_defence_factor，让葡萄牙守住中立路线。"
 POR_prism_strategic_assessment:0 "战略评估"
 POR_prism_strategic_assessment_desc:0 "常态化战略评估：特工槽位 +1、情报网增长速度 +25%、四系情报各 +10%。"
 POR_prism_route_choice:0 "路线抉择"
 POR_prism_route_choice_desc:0 "政治线的收束：为「整体站队 / 自盟」留出决策位置；同时获得 25 政治点。"

 # ===== 精神：政治线 =====
 POR_prism_agency_core:0 "棱镜情报核心"
 POR_prism_agency_core_desc:0 "以棱镜协议接管「间谍之都」：特工位 +2，民事 / 陆军 / 海军 / 空军情报各 +20%，情报网增长 +50%。"
 POR_prism_white_paper:0 "国防白皮书"
 POR_prism_white_paper_desc:0 "陆军经验获取 +10%，计划速度 +10%。"
 POR_emergency_interpretation:0 "紧急释宪"
 POR_emergency_interpretation_desc:0 "宪法冻结被紧急解除的余波：稳定度 -15%，持续 90 天。"

 # ===== 精神：军事线 =====
 POR_arms_first:0 "军工优先"
 POR_arms_first_desc:0 "工厂产出 +8%，生产效率上限 +10%。"
 POR_mobile_warfare:0 "机动战理论"
 POR_mobile_warfare_desc:0 "陆军速度 +10%，突破 +5%。"
 POR_armor_cluster:0 "装甲集群"
 POR_armor_cluster_desc:0 "突破 +10%，装甲单位速度 +5%。"
 POR_deep_operations:0 "深度作战"
 POR_deep_operations_desc:0 "突破 +10%，补给消耗 -10%。"
 POR_armor_line:0 "装甲流水线"
 POR_armor_line_desc:0 "装甲装备造价 -8%，生产效率上限 +5%。"
 POR_blitzkrieg:0 "闪电战"
 POR_blitzkrieg_desc:0 "全军速度 +15%，稳定度 -10%。"
 POR_all_out_offensive:0 "全面进攻"
 POR_all_out_offensive_desc:0 "陆军攻击 +15%，突破 +10%。"
 POR_civil_to_military:0 "民转军"
 POR_civil_to_military_desc:0 "建造速度 +15%，消费品占比 -5%。"
 POR_fortress_doctrine:0 "要塞学说"
 POR_fortress_doctrine_desc:0 "陆军防御 +10%，核心领土防御 +15%。"
 POR_defence_in_depth:0 "纵深防御"
 POR_defence_in_depth_desc:0 "陆军防御 +12%，核心领土防御 +10%。"
 POR_infantry_standard:0 "步兵标准化"
 POR_infantry_standard_desc:0 "步兵装备造价 -8%，生产效率上限 +5%。"
 POR_iron_wall:0 "铁壁"
 POR_iron_wall_desc:0 "陆军防御 +15%，核心领土防御 +20%。"
 POR_absolute_security:0 "绝对安全"
 POR_absolute_security_desc:0 "稳定度 +15%，政治点获取 +10%。"

 # ===== 精神：七档档位 =====
 POR_band_L3:0 "档位：左端点"
 POR_band_L3_desc:0 "轻装最便宜；重型装备与航母不可造（造价写死）。"
 POR_band_L2:0 "档位：偏左二"
 POR_band_L2_desc:0 "轻型装备 -20%；重型装备 +120%。"
 POR_band_L1:0 "档位：偏左一"
 POR_band_L1_desc:0 "轻型装备 -10%；重型装备 +60%。"
 POR_band_C1:0 "档位：平衡派"
 POR_band_C1_desc:0 "两侧装备一律 +10% 造价，换一份全方面的小幅增强。"
 POR_band_R1:0 "档位：偏右一"
 POR_band_R1_desc:0 "重型装备 -10%；轻型装备 +60%。"
 POR_band_R2:0 "档位：偏右二"
 POR_band_R2_desc:0 "重型装备 -20%；轻型装备 +120%。"
 POR_band_R3:0 "档位：右端点"
 POR_band_R3_desc:0 "重型装备最便宜；轻型装备与轻型舰体不可造（造价写死）；宪法冻结生效。"
 POR_spear_extreme_idea:0 "长矛侧 · 前排压倒"
 POR_spear_extreme_idea_desc:0 "前排驱逐舰与轻巡全面强化：降价、提速、雷击与探测、轻炮 / 重炮必中、穿深翻倍、轻巡装甲加倍、阵位钉死；潜艇转为破交与换战损。本土核心防御 -20%。"
 POR_shield_extreme_idea:0 "盾牌侧 · 后排压倒"
 POR_shield_extreme_idea_desc:0 "主力舰与航母装甲、耐久、搭载量全面提升并降价；轻舰体上限 50；虚空屏卫 +30%、省油 20%、重炮命中与舰队防空强化；潜艇转为护航。本土核心防御 +30%、出境进攻 -10%。"
'''
w("localisation/simp_chinese/PRISM_l_simp_chinese.yml", LOC, bom=True, crlf=True)

print("done")
