# -*- coding: utf-8 -*-
"""8.1 国策树：以 1.20.2.1 原版 portugal.txt 为基线，追加 22 枚 PRISM 国策。
接口依据：Wiki National focus modding；relative_position_id / prerequisite / available / completion_reward。
"""
import os, re
from .common import MOD, GAME, w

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

def patch_focus():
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


FOCUS_ADD = '''	focus = {
		id = POR_prism_crossroads
		icon = GFX_focus_generic_road_investment
		cost = 2
		prerequisite = { focus = POR_prism_protocol }
		relative_position_id = POR_prism_protocol
		x = -6
		y = 1
		completion_reward = {
			add_political_power = 200
			set_country_flag = POR_crossroads_ready
		}
		search_filters = { FOCUS_FILTER_INDUSTRY FOCUS_FILTER_POLITICAL }
	}

	focus = {
		id = POR_prism_factory_sharing
		icon = GFX_focus_generic_license_production
		cost = 5
		prerequisite = { focus = POR_prism_crossroads }
		relative_position_id = POR_prism_crossroads
		x = 0
		y = 1
		completion_reward = {
			set_country_flag = POR_factory_sharing_ready
		}
		search_filters = { FOCUS_FILTER_INDUSTRY FOCUS_FILTER_POLITICAL }
	}
'''

def append_focus():
    pt = os.path.join(MOD, "common", "national_focus", "portugal.txt")
    src = open(pt, encoding="utf-8").read()
    anchor = "\n\t# ===============================================================================================\n\n}\n"
    assert anchor in src
    src = src.replace(anchor, "\n" + FOCUS_ADD + anchor, 1)
    src = src.replace("国策树 · 第一批（mod v0.2.0）", "国策树（mod v0.3.0）")
    src = src.replace(
        "\t# 本批：主干 3 + 政治线 3 + 军事线左右支 14 = 20 枚；十字路口 / 工厂共享 / 渗透巴西 /\n"
        "\t# 伊比利亚的七色光芒 / 七色光的终点 留待后续批次，其槽位（行 12~13·列 43/53/55 等）在本布局中已预留。\n",
        "\t# 已实装（v0.3.0）：主干 3 + 政治线 3 + 军事线左右支 14 + 工业线 2（十字路口、工厂共享）= 22 枚。\n"
        "\t# 未实装：渗透巴西、伊比利亚的七色光芒、七色光的终点（列 53 / 55、行 12~13 等槽位已预留）。\n",
    )
    open(pt, "w", encoding="utf-8", newline="\n").write(src)
    print("portugal.txt focuses:", src.count("id = POR_prism_"))
