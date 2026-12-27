# -*- coding: utf-8 -*-
"""Prism Protocol demo mod builder v0.3.0（在 v0.2.0 之上追加第二批：8.13 十字路口 + 8.14 工厂共享）。

流程：
  1. 用 _backup_mod_v010 的原版葡萄牙国策文件覆盖，重跑 _build_mod_v020.py（还原 v0.2 全部内容）
  2. 版本号升到 0.3.0
  3. portugal.txt 追加十字路口 / 工厂共享两枚国策（插在树末注释之前）
  4. 重写决议分类（加 POR_prism_industry / POR_prism_sharing）
  5. 重写 on_actions（加 on_daily_POR）与 scripted_effects（加十字路口稳定度 tick）
  6. 写 8.13 的两条决议、四枚精神、两个事件；修正 v0.2 决议图标名
  7. 追加静态本地化
  8. 调 _gen_pact_sharing.py 生成 8.14 逐 tag 决议 / 精神 / 本地化 / 工厂表
"""
import os
import shutil
import subprocess
import sys

BASE = r"C:\Users\zhaoc\3D Objects\thumb"
MOD = r"C:\Users\zhaoc\Documents\Paradox Interactive\Hearts of Iron IV\mod\prism_protocol"
OUTER = r"C:\Users\zhaoc\Documents\Paradox Interactive\Hearts of Iron IV\mod\prism_protocol.mod"
VER = "0.9.2"


def w(rel, text, bom=False, crlf=False):
    path = os.path.join(MOD, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    text = text.replace("\r\n", "\n")
    if crlf:
        text = text.replace("\n", "\r\n")
    with open(path, "wb") as f:
        f.write(text.encode("utf-8-sig" if bom else "utf-8"))
    print("written", rel, len(text))


# ------------------------------------------------------------------ 1) 重跑 v0.2
# 国策树基线优先取「当前安装的游戏」的原版文件（换游戏版本后重跑即自动对齐），
# 取不到才回落到 _backup_mod_v010 的 1.19 备份。
GAME_FOCUS = r"D://STEAM//steamapps//common//Hearts of Iron IV//common//national_focus//portugal.txt"
BASE_FOCUS = GAME_FOCUS if os.path.exists(GAME_FOCUS) else os.path.join(
    BASE, "_backup_mod_v010", "common", "national_focus", "portugal.txt")
print("vanilla focus base:", BASE_FOCUS)
shutil.copy(BASE_FOCUS, os.path.join(MOD, "common", "national_focus", "portugal.txt"))
subprocess.check_call([sys.executable, os.path.join(BASE, "_build_mod_v020.py")])

# ------------------------------------------------------------------ 2) 版本号
for p in (os.path.join(MOD, "descriptor.mod"), OUTER):
    s = open(p, encoding="utf-8").read()
    s = s.replace('version="0.2.0"', f'version="{VER}"')
    open(p, "wb").write(s.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8"))
print("version ->", VER)

# ------------------------------------------------------------------ 3) 两枚国策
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

# ------------------------------------------------------------------ 4) 决议分类
CATS = '''POR_prism_category = {
	icon = GFX_decision_category_generic_political_actions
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

# 8.13 十字路口：完成十字路口国策后可见
POR_prism_industry = {
	icon = GFX_decision_category_generic_industry
	priority = 4
	allowed = { original_tag = POR }
	visible = {
		original_tag = POR
		has_country_flag = POR_crossroads_ready
	}
}

# 8.14 工厂共享协定：完成工厂共享国策后可见
POR_prism_sharing = {
	icon = GFX_decision_category_generic_economy
	priority = 3
	allowed = { original_tag = POR }
	visible = {
		original_tag = POR
		has_country_flag = POR_factory_sharing_ready
	}
}
'''
w("common/decisions/categories/PRISM_categories.txt", CATS)

# ------------------------------------------------------------------ 5) on_actions / effects
ON_ACTIONS = '''on_actions = {

	# 8.13 十字路口：每日稳定度曲线（爆发期只加不减、顶到 100%；其余三态线性推进；触发器用 has_stability）
	on_daily_POR = {
		effect = {
			POR_crossroads_stability_tick = yes
		}
	}
}
'''
w("common/on_actions/PRISM_on_actions.txt", ON_ACTIONS)

eff_path = os.path.join(MOD, "common", "scripted_effects", "PRISM_effects.txt")
eff = open(eff_path, encoding="utf-8").read()
eff += '''


# 推条统一实现（v0.9.0：即时 ±0.10，无锁、无冷却、无每日 tick）
POR_prism_push_left_effect = {
	add_power_balance_value = {
		id = POR_spear_vs_shield
		value = -0.10
		tooltip_side = POR_bop_spear
	}
}

POR_prism_push_right_effect = {
	add_power_balance_value = {
		id = POR_spear_vs_shield
		value = 0.10
		tooltip_side = POR_bop_shield
	}
}

# 8.13 十字路口：四态每日稳定度（爆发期只加不减，上限 100%）
POR_crossroads_stability_tick = {
	if = {
		limit = {
			has_idea = POR_crossroads_boom
			has_stability < 1.0
		}
		add_stability = 0.03
	}
	else_if = {
		limit = { has_idea = POR_crossroads_aftermath }
		add_stability = -0.005
	}
	else_if = {
		limit = { has_idea = POR_crossroads_bust }
		add_stability = -0.010
	}
	else_if = {
		limit = { has_idea = POR_crossroads_recovery }
		add_stability = 0.004
	}
}
'''
w("common/scripted_effects/PRISM_effects.txt", eff)

# ------------------------------------------------------------------ 6) 8.13 决议 / 精神 / 事件
DEC_INDUSTRY = '''# 棱镜协议 · 8.13 十字路口（工业循环）
# 一轮 135 天 = 90 天主状态 + 45 天后续状态：
#   A 环 POR_crossroads_cash_out（cost 0，立刻 +150 政治点）→ 90 天重罚 bust → 45 天回血 recovery
#   B 环 POR_crossroads_burst   （cost 200）                → 90 天爆发 boom → 45 天反噬 aftermath
# 互斥用「四枚状态精神任一在身即可不可点」实现，days_re_enable = 135 堵「精神到期、冷却未到」的边界；
# 不要加永久旗标（跨轮可重选）。到点由 POR_crossroads.1 / .2 两个延迟事件接力挂下一段精神。

POR_prism_industry = {

	POR_crossroads_cash_out = {
		icon = generic_construction
		cost = 0
		days_re_enable = 135
		visible = { has_country_flag = POR_crossroads_ready }
		available = {
			has_country_flag = POR_crossroads_ready
			NOT = { has_idea = POR_crossroads_boom }
			NOT = { has_idea = POR_crossroads_aftermath }
			NOT = { has_idea = POR_crossroads_bust }
			NOT = { has_idea = POR_crossroads_recovery }
		}
		complete_effect = {
			add_political_power = 150
			add_timed_idea = { idea = POR_crossroads_bust days = 90 }
			country_event = { id = POR_crossroads.2 days = 90 }
		}
		ai_will_do = { base = 0 }
	}

	POR_crossroads_burst = {
		icon = generic_industry
		cost = 200
		days_re_enable = 135
		visible = { has_country_flag = POR_crossroads_ready }
		available = {
			has_country_flag = POR_crossroads_ready
			NOT = { has_idea = POR_crossroads_boom }
			NOT = { has_idea = POR_crossroads_aftermath }
			NOT = { has_idea = POR_crossroads_bust }
			NOT = { has_idea = POR_crossroads_recovery }
		}
		complete_effect = {
			add_timed_idea = { idea = POR_crossroads_boom days = 90 }
			country_event = { id = POR_crossroads.1 days = 90 }
		}
		ai_will_do = { base = 0 }
	}
}
'''
w("common/decisions/PRISM_industry_decisions.txt", DEC_INDUSTRY)

IDEAS_INDUSTRY = '''ideas = {

	country = {

		# ==================== 8.13 十字路口 · 四态精神 ====================

		# B 环：爆发 90 天
		POR_crossroads_boom = {
			allowed = { always = yes }
			removal_cost = -1
			picture = generic_production_bonus
			modifier = {
				production_factory_max_efficiency_factor = 0.30
				industrial_capacity_factory = 0.25
				industrial_capacity_dockyard = 0.25
				production_speed_buildings_factor = 0.40
				equipment_conversion_speed = 0.50
				consumer_goods_factor = -0.80
				max_fuel_factor = 0.40
				country_resource_steel = 20
				country_resource_aluminium = 10
			}
		}

		# B 环：反噬 45 天（爆发 × 0.2）
		POR_crossroads_aftermath = {
			allowed = { always = yes }
			removal_cost = -1
			picture = generic_goods_red_bonus
			modifier = {
				production_factory_max_efficiency_factor = -0.06
				industrial_capacity_factory = -0.05
				industrial_capacity_dockyard = -0.05
				production_speed_buildings_factor = -0.08
				equipment_conversion_speed = -0.10
				consumer_goods_factor = 0.16
				max_fuel_factor = -0.08
			}
		}

		# A 环：重罚 90 天
		POR_crossroads_bust = {
			allowed = { always = yes }
			removal_cost = -1
			picture = generic_war_preparation
			modifier = {
				production_factory_max_efficiency_factor = -0.20
				industrial_capacity_factory = -0.15
				industrial_capacity_dockyard = -0.15
				production_speed_buildings_factor = -0.20
				equipment_conversion_speed = -0.25
				consumer_goods_factor = 0.60
				max_fuel_factor = -0.25
			}
		}

		# A 环：回血 45 天（重罚 × 0.4）
		POR_crossroads_recovery = {
			allowed = { always = yes }
			removal_cost = -1
			picture = generic_research_bonus
			modifier = {
				production_factory_max_efficiency_factor = 0.08
				industrial_capacity_factory = 0.06
				industrial_capacity_dockyard = 0.06
				production_speed_buildings_factor = 0.08
				equipment_conversion_speed = 0.10
				consumer_goods_factor = -0.24
				max_fuel_factor = 0.10
			}
		}

	}
}
'''
w("common/ideas/PRISM_industry_ideas.txt", IDEAS_INDUSTRY)

EVENTS = '''add_namespace = POR_crossroads

# 8.13 十字路口：B 环爆发到期（决定后 90 天）→ 挂 45 天反噬
country_event = {
	id = POR_crossroads.1
	title = POR_crossroads.1.t
	desc = POR_crossroads.1.d
	picture = GFX_report_event_generic_construction_site
	is_triggered_only = yes

	option = {
		name = POR_crossroads.1.a
		add_timed_idea = { idea = POR_crossroads_aftermath days = 45 }
	}
}

# 8.13 十字路口：A 环重罚到期（决定后 90 天）→ 挂 45 天回血
country_event = {
	id = POR_crossroads.2
	title = POR_crossroads.2.t
	desc = POR_crossroads.2.d
	picture = GFX_report_event_generic_construction_site
	is_triggered_only = yes

	option = {
		name = POR_crossroads.2.a
		add_timed_idea = { idea = POR_crossroads_recovery days = 45 }
	}
}
'''
w("events/PRISM_crossroads_events.txt", EVENTS)

# v0.2 决议的图标名改成真实存在的 decision 图标（generic_political_actions 只是分类图标）
dec_v2 = os.path.join(MOD, "common", "decisions", "PRISM_decisions.txt")
s = open(dec_v2, encoding="utf-8").read()
s = s.replace("icon = generic_political_actions", "icon = generic_political_discourse")
w("common/decisions/PRISM_decisions.txt", s)

# ------------------------------------------------------------------ 7) 本地化追加
LOC_ADD = '''
 # ===== 8.13 十字路口（工业循环） =====
 POR_prism_crossroads:0 "十字路口"
 POR_prism_crossroads_desc:0 "14 天：立刻获得 200 政治点，并在决议分类「十字路口 · 工业循环」解锁 A / B 两环。一轮 135 天，同一轮二选一，跨轮可重选，也可以不点。"
 POR_prism_factory_sharing:0 "工厂共享"
 POR_prism_factory_sharing_desc:0 "35 天：解锁决议分类「工厂共享协定」——开窗（50 政治点，365 天）、换政府、签约（定额 25 政治点 / 冷却 120 天 / 可续签循环，比例 50 政治点 / 冷却 120 天 / 可续签循环）、傀儡化（苛刻条件，不要求先签协定）。"
 POR_prism_industry:0 "十字路口 · 工业循环"
 POR_prism_industry_desc:0 "A 环套现（+150 政治点，90 天重罚 + 45 天回血）与 B 环爆发（-200 政治点，90 天爆发 + 45 天反噬）；四枚精神任一在身时两条都不可点，135 天后同时重新亮起。"
 POR_crossroads_cash_out:0 "A 环 · 套现：立刻拿 150 政治点"
 POR_crossroads_cash_out_desc:0 "0 政治点。立刻 +150 政治点，随后 90 天工业重罚（产能与建造被压低、消费品占比 +60%），再 45 天回血。本轮内 B 环不可点；135 天后两环重新可点。"
 POR_crossroads_burst:0 "B 环 · 爆发：200 政治点买 90 天工业爆发"
 POR_crossroads_burst_desc:0 "200 政治点。90 天工业爆发（生产效率上限 +30%、工厂与船坞产出 +25%、建造速度 +40%、改装 +50%、消费品占比 -80%、燃油储量 +40%、钢 +20、铝 +10、每日稳定度 +3%），随后 45 天反噬（约为爆发的两成）。本轮内 A 环不可点；135 天后两环重新可点。"
 POR_crossroads_boom:0 "十字路口 · 工业爆发"
 POR_crossroads_boom_desc:0 "生产效率上限 +30%，工厂与船坞产出 +25%，建造速度 +40%，改装速度 +50%，消费品占比 -80%，燃油储量 +40%，钢材 +20、铝 +10；每日稳定度 +3%（上限 100%）。持续 90 天。"
 POR_crossroads_aftermath:0 "十字路口 · 爆发反噬"
 POR_crossroads_aftermath_desc:0 "生产效率上限 -6%，工厂与船坞产出 -5%，建造速度 -8%，改装速度 -10%，消费品占比 +16%，燃油储量 -8%；每日稳定度 -0.5%。持续 45 天。"
 POR_crossroads_bust:0 "十字路口 · 工业重罚"
 POR_crossroads_bust_desc:0 "生产效率上限 -20%，工厂与船坞产出 -15%，建造速度 -20%，改装速度 -25%，消费品占比 +60%，燃油储量 -25%；每日稳定度 -1.0%。持续 90 天。"
 POR_crossroads_recovery:0 "十字路口 · 重罚回血"
 POR_crossroads_recovery_desc:0 "生产效率上限 +8%，工厂与船坞产出 +6%，建造速度 +8%，改装速度 +10%，消费品占比 -24%，燃油储量 +10%；每日稳定度 +0.4%。持续 45 天。"
 POR_crossroads.1.t:0 "十字路口 · 爆发结束"
 POR_crossroads.1.d:0 "九十天的满负荷运转到了尽头。机器需要检修，账本需要平账——接下来的四十五天，工业产出要被反噬吞掉一截。"
 POR_crossroads.1.a:0 "合上账本。"
 POR_crossroads.2.t:0 "十字路口 · 重罚结束"
 POR_crossroads.2.d:0 "压在工厂上的那副重担终于卸下。接下来的四十五天，产能会小幅回血——这是重罚换来的最后一点补偿。"
 POR_crossroads.2.a:0 "喘口气。"
 POR_prism_sharing:0 "工厂共享协定"
 POR_prism_sharing_desc:0 "开窗（50 政治点、365 天，关系 > 39）并改善关系后分两条路：① 续签循环：签订「定额 / 比例」工厂协定（各 25 / 50 政治点，冷却 120 天可反复续签，不封顶）；每次续签获得 120 天「协定收益」——定额 三种工厂各 1 座、比例 按对方 1936 工业 10%/20%/8%（第二份 6%/12%/5%）的捐赠工厂；对方获代偿（第一份 产出 -5%/建造 -5%，第二份起追加 稳定度 -10%）。「换政府」75 政治点（全国情报网 > 49；对方若已同意识形态则自动跳过）。② 傀儡化：100 政治点，要求同意识形态 + 非主要国家 + 无阵营 + 和平 + 世界紧张度 > 50% + 全国情报网 > 69 + 关系 > 79 + 全国傀儡 < 3。"
'''
locp = os.path.join(MOD, "localisation", "simp_chinese", "PRISM_l_simp_chinese.yml")
raw = open(locp, "rb").read()
if not raw.endswith(b"\n"):
    raw += b"\r\n"
raw += LOC_ADD.replace("\r\n", "\n").strip("\n").replace("\n", "\r\n").encode("utf-8") + b"\r\n"
open(locp, "wb").write(raw)
print("loc appended; size", len(raw))

# ------------------------------------------------------------------ 7.5) 覆写原版「间谍之都」精神（v0.9.0）
# 直接从当前安装的原版 common/ideas/portugal.txt 复制，只把 intelligence_agency_defense 从 -0.25 改为 +0.5。
GAME_IDEAS_PT = r"D://STEAM//steamapps//common//Hearts of Iron IV//common//ideas//portugal.txt"
if os.path.exists(GAME_IDEAS_PT):
    idea_src = open(GAME_IDEAS_PT, encoding="utf-8-sig").read()
    old_line = "\t\t\t\tintelligence_agency_defense = -0.25"
    new_line = "\t\t\t\tintelligence_agency_defense = 0.5"
    assert idea_src.count(old_line) == 1, "espionage idea line"
    idea_src = idea_src.replace(old_line, new_line, 1)
    w("common/ideas/portugal.txt", idea_src)
    print("vanilla portugal ideas overridden: intelligence_agency_defense -0.25 -> +0.5")
else:
    print("WARN: vanilla ideas/portugal.txt not found, skip override")

# ------------------------------------------------------------------ 8) 8.14 生成器
subprocess.check_call([sys.executable, os.path.join(BASE, "_gen_pact_sharing.py")])
print("v0.3.0 build done")
