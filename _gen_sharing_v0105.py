# -*- coding: utf-8 -*-
"""8.14 工厂共享协定 · 离线生成器（逐 tag 输出两决议四精神 + 本地化 + 工厂表）

数据来源（本机 1.19.3.0 原版文件）：
  common/country_tags/*.txt   → 全部 tag（含 D01~D99 动态 tag）
  history/countries/*.txt     → 各国首都州（换政府决议的情报网门槛用）
  history/states/*.txt        → 各国 1936 开局工厂数（民用 / 军用 / 船坞，排除 1939 日期块）

关键口径（文档 8.14.4 第 1 条「量纲」已查实）：
  industrial_factory_donations / military_factory_donations / dockyard_donations
  在引擎里是 **Flat：捐赠的工厂座数**（+1 即 +1 座），不是百分比。
  v0.8.0 起收益改为 120 天定时精神（POR_gain_<TAG>_fixed / ratio_1 / ratio_2），
  普通 modifier 里的 donations 直接加在葡萄牙身上，替代离岸工厂。
  比例档按目标国 1936 工厂数换算成整数座数逐 tag 写死：
      第一份 = floor(民用×10%), floor(军用×20%), floor(船坞×8%)
      第二份 = floor(民用×6%),  floor(军用×12%), floor(船坞×5%)
  没有 1936 工业数据的 tag（可释放国、D01~D99 动态 tag）兜底：第一份 3/4/0、第二份 1/2/0。

定额档：每次签约给葡萄牙 120 天收益精神（三种工厂各 1 座），
  对方获普通 modifier 代偿：
    第一份：industrial_capacity_factory = -0.05、production_speed_buildings_factor = -0.05
    第二份：stability_factor = -0.10

输出（写进 mod 目录）：
  common/decisions/PRISM_sharing_decisions.txt   决策分类 POR_prism_sharing（逐 tag 4 条决议）
  common/ideas/PRISM_sharing_ideas.txt           逐 tag 4 枚 targeted_modifier 精神
  localisation/simp_chinese/PRISM_sharing_l_simp_chinese.yml
  documentation/POR_pact_factories.csv           审计用唯一数据表
"""
import csv
import os
import re
import glob

G = r"D:\STEAM\steamapps\common\Hearts of Iron IV"
MOD = r"C:\Users\zhaoc\Documents\Paradox Interactive\Hearts of Iron IV\mod\prism_protocol"

# 比例档：份额 → 换算成整数座数（Flat 语义）
# v0.9.0：比例档再下调（第一份 10%/20%/8%；第二份 6%/12%/5%）
RATIO_1_SHARE = (0.10, 0.20, 0.08)
RATIO_2_SHARE = (0.06, 0.12, 0.05)
RATIO_TRADE = 0.75

# 定额档（用户要求：地图外工厂三种各 1 座；第一份与第二份同额）
# 代偿改为统一值（不再按对方工厂数折算）：
#   第一份：工业产出 -5%（industrial_capacity_factory）、建造速度 -5%（production_speed_buildings_factor）
#   第二份：稳定度 -10%（stability_factor）
FIXED_1 = dict(civ=1, mil=1, dock=1, capacity=-0.05, build_speed=-0.05, stability=None)
FIXED_2 = dict(civ=1, mil=1, dock=1, capacity=None, build_speed=None, stability=-0.10)
# 无 1936 工业数据的 tag 的比例档兜底：按「约 40 座工厂的国家」的比例份额换算（与定额档解耦）
RATIO_FALLBACK_1 = (2, 3, 0)
RATIO_FALLBACK_2 = (1, 1, 0)

OFF_TYPES = ("industrial_complex", "arms_factory", "dockyard")


def offsite_lines(counts, indent=4):
    """按座数生成 add_offsite_building 行（0 座跳过）；indent 单位为 tab。"""
    out = ""
    for typ, n in zip(OFF_TYPES, counts):
        if n > 0:
            out += ("\t" * indent) + "add_offsite_building = { type = %s level = %d }\n" % (typ, n)
    return out


def strip_comments(s: str) -> str:
    return "\n".join(line.split("#")[0] for line in s.splitlines())


def remove_dated_blocks(s: str) -> str:
    """删掉形如 1939.1.1 = { ... } 的带日期历史块：它们只在 1939 局生效，1936 局不计。"""
    out, i = [], 0
    while True:
        m = re.search(r"\b\d{4}\.\d{1,2}\.\d{1,2}\s*=\s*\{", s[i:])
        if not m:
            out.append(s[i:])
            break
        st = i + m.start()
        out.append(s[i:st])
        j = i + m.end() - 1
        depth = 0
        while j < len(s):
            if s[j] == "{":
                depth += 1
            elif s[j] == "}":
                depth -= 1
                if depth == 0:
                    break
            j += 1
        i = j + 1
    return "".join(out)


def load_tags():
    tags = []
    for f in ("00_countries.txt", "zz_dynamic_countries.txt"):
        p = os.path.join(G, "common/country_tags", f)
        for line in open(p, encoding="utf-8-sig"):
            line = line.split("#")[0]
            m = re.match(r"^\s*([A-Z0-9]{3})\s*=", line)
            if m:
                tags.append(m.group(1))
    seen, out = set(), []
    for t in tags:
        if t not in seen:
            seen.add(t)
            out.append(t)
    return out


def load_capitals():
    caps = {}
    for p in glob.glob(os.path.join(G, "history/countries/*.txt")):
        tag = os.path.basename(p).split(" ")[0].strip()
        s = open(p, encoding="utf-8-sig", errors="ignore").read()
        m = re.search(r"(?m)^\s*capital\s*=\s*(\d+)", s)
        if m:
            caps[tag] = int(m.group(1))
    return caps


def load_state_factories():
    fac = {}
    keys = ("industrial_complex", "arms_factory", "dockyard")
    for p in glob.glob(os.path.join(G, "history/states/*.txt")):
        s = remove_dated_blocks(strip_comments(open(p, encoding="utf-8-sig", errors="ignore").read()))
        mo = re.search(r"owner\s*=\s*([A-Z0-9]{3})", s)
        if not mo:
            continue
        owner = mo.group(1)
        tot = {k: 0 for k in keys}
        for mb in re.finditer(r"buildings\s*=\s*\{", s):
            i = mb.end() - 1
            depth, j = 0, i
            while j < len(s):
                if s[j] == "{":
                    depth += 1
                elif s[j] == "}":
                    depth -= 1
                    if depth == 0:
                        break
                j += 1
            body = s[i + 1: j]
            depth, cur = 0, []
            for ch in body:
                if ch == "{":
                    depth += 1
                    continue
                if ch == "}":
                    depth -= 1
                    continue
                if depth == 0:
                    cur.append(ch)
            flat = "".join(cur)
            for k in keys:
                tot[k] += sum(int(v) for v in re.findall(k + r"\s*=\s*(\d+)", flat))
        d = fac.setdefault(owner, {k: 0 for k in keys})
        for k in keys:
            d[k] += tot[k]
    return fac


def load_releasable(caps):
    """1936 历史状态下，各 tag 拥有其核心州、且可释放的其他真实 tag（有首都定义）。"""
    from collections import defaultdict
    out = defaultdict(set)
    for p in glob.glob(os.path.join(G, "history/states", "*.txt")):
        st = remove_dated_blocks(strip_comments(open(p, encoding="utf-8-sig", errors="ignore").read()))
        mo = re.search(r"(?m)^\s*owner\s*=\s*([A-Z0-9]{3})", st)
        if not mo:
            continue
        owner = mo.group(1)
        for c in re.findall(r"(?m)^\s*add_core_of\s*=\s*([A-Z0-9]{3})", st):
            if c != owner and c in caps:
                out[owner].add(c)
    return {k: sorted(v) for k, v in out.items()}


def pct(x: float) -> str:
    return f"{x * 100:.1f}%"


def main():
    tags = [t for t in load_tags() if t != "POR"]
    caps = load_capitals()
    fac = load_state_factories()

    # v0.9.1 性能收缩：只为 1936 年有工业数据的 tag 生成决议/精神/本地化（87 国）。
    # 全 438 tag 的加载与决议遍历开销过高；无工业数据的可释放国 / 动态 tag 本就没有工厂可共享。
    tags = [
        t for t in tags
        if sum(fac.get(t, {"industrial_complex": 0, "arms_factory": 0, "dockyard": 0}).values()) > 0
    ]

    releasable = load_releasable(caps)
    rows = []
    for t in tags:
        f = fac.get(t, {"industrial_complex": 0, "arms_factory": 0, "dockyard": 0})
        civ, mil, dock = f["industrial_complex"], f["arms_factory"], f["dockyard"]
        total = civ + mil + dock
        fallback = total == 0
        if fallback:
            r1 = RATIO_FALLBACK_1
            r2 = RATIO_FALLBACK_2
        else:
            r1 = (int(civ * RATIO_1_SHARE[0]), int(mil * RATIO_1_SHARE[1]), int(dock * RATIO_1_SHARE[2]))
            r2 = (int(civ * RATIO_2_SHARE[0]), int(mil * RATIO_2_SHARE[1]), int(dock * RATIO_2_SHARE[2]))
        rows.append(dict(tag=t, civ=civ, mil=mil, dock=dock, total=total,
                         cap=caps.get(t), fallback=fallback, r1=r1, r2=r2))

    # v0.10.5：可被释放、但不在 87 个工业 tag 内的目标，也要有开窗 / 换政府 / 傀儡化三条决议，
    # 否则「释放后按既有决议傀儡化」对 213/232 个可释放 tag 无决议可用。
    core_tags = {r["tag"] for r in rows}
    release_targets = sorted({rt for lst in releasable.values() for rt in lst
                              if rt not in core_tags and rt != "POR"})

    def share_flip_puppet(t):
        return f"""\t# ==================== {t}（可释放 tag · 仅渗透/傀儡链） ====================
\tPOR_share_{t} = {{
\t\ticon = generic_intelligence_operation
\t\tcost = 50
\t\tdays_remove = 365
\t\tdays_re_enable = 365
\t\tvisible = {{ country_exists = {t} }}
\t\tavailable = {{
\t\t\tNOT = {{ {t} = {{ is_subject_of = ROOT }} }}
\t\t\t{t} = {{ has_opinion = {{ target = ROOT value > 39 }} }}
\t\t}}
\t\tmodifier = {{
\t\t\toperation_outcome = 0.25
\t\t\toperation_cost = -0.20
\t\t}}
\t\tai_will_do = {{ base = 0 }}
\t}}

\tPOR_flip_{t} = {{
\t\ticon = generic_political_discourse
\t\tcost = 75
\t\tvisible = {{
\t\t\tcountry_exists = {t}
\t\t\thas_decision = POR_share_{t}
\t\t\tNOT = {{ {t} = {{ has_government = ROOT }} }}
\t\t}}
\t\tavailable = {{
\t\t\thas_decision = POR_share_{t}
\t\t\tnetwork_strength = {{
\t\t\t\ttarget = {t}
\t\t\t\tvalue > 49
\t\t\t}}
\t\t\tNOT = {{ {t} = {{ is_subject_of = ROOT }} }}
\t\t\tNOT = {{ {t} = {{ has_government = ROOT }} }}
\t\t}}
\t\tcomplete_effect = {{
\t\t\t{t} = {{
\t\t\t\tset_politics = {{
\t\t\t\t\truling_party = ROOT
\t\t\t\t\telections_allowed = no
\t\t\t\t}}
\t\t\t}}
\t\t}}
\t\tai_will_do = {{ base = 0 }}
\t}}

\tPOR_puppet_{t} = {{
\t\ticon = generic_form_nation
\t\tcost = 100
\t\tvisible = {{
\t\t\tcountry_exists = {t}
\t\t\thas_decision = POR_share_{t}
\t\t}}
\t\tavailable = {{
\t\t\thas_decision = POR_share_{t}
\t\t\tNOT = {{ {t} = {{ is_subject_of = ROOT }} }}
\t\t\t{t} = {{ has_government = ROOT }}
\t\t\t{t} = {{ is_major = no }}
\t\t\t{t} = {{ is_in_faction = no }}
\t\t\t{t} = {{ has_war = no }}
\t\t\tthreat > 0.49
\t\t\tnetwork_strength = {{
\t\t\t\ttarget = {t}
\t\t\t\tvalue > 69
\t\t\t}}
\t\t\t{t} = {{ has_opinion = {{ target = ROOT value > 79 }} }}
\t\t\tcheck_variable = {{ POR_puppet_count < 3 }}
\t\t}}
\t\tcomplete_effect = {{
\t\t\tset_autonomy = {{
\t\t\t\ttarget = {t}
\t\t\t\tautonomy_state = autonomy_puppet
\t\t\t}}
\t\t\tadd_to_variable = {{ POR_puppet_count = 1 }}
\t\t}}
\t\tai_will_do = {{ base = 0 }}
\t}}

"""

    def share_flip_puppet_loc(t):
        return (f' POR_share_{t}:0 "向[{t}.GetNameDef]开启渗透窗口"\n'
                f' POR_share_{t}_desc:0 "50 政治点。365 天内对该国改变意识形态的行动成功率 +25%、行动消耗 -20%。要求[{t}.GetNameDef]存在、不是你的傀儡、关系 > 39。冷却 365 天。"\n'
                f' POR_flip_{t}:0 "策动[{t}.GetNameDef]政权更迭"\n'
                f' POR_flip_{t}_desc:0 "75 政治点。要求渗透窗口开启中、全国情报网达到 50 以上（不限定州）、对方不是你的傀儡。把[{t}.GetNameDef]的执政党直接换成你的意识形态，并取消选举。\\n若对方政体本已与葡萄牙同意识形态则不显示（自动跳过）；若之后其意识形态改变会重新出现。"\n'
                f' POR_puppet_{t}:0 "将[{t}.GetNameDef]傀儡化"\n'
                f' POR_puppet_{t}_desc:0 "100 政治点，收尾一步：要求渗透窗口开启中、[{t}.GetNameDef]不是你的傀儡、政体与葡萄牙同意识形态（先完成「换政府」）、非主要国家、不属任何阵营、未处于战争；世界紧张度 > 50%；全国情报网 ≥ 70；双方关系 > 79；全国傀儡总数 < 3。把[{t}.GetNameDef]变为葡萄牙的傀儡（自治度：傀儡）。"\n')

    # ------------------------------------------------------------ decisions
    dec = []
    dec.append("""# 棱镜协议 · 8.14 工厂共享协定（由 tools/gen_pact_sharing.py 生成，勿手改）
# v0.10.5：另为可被释放但无 1936 工业数据的 213 个 tag 生成 开窗/换政府/傀儡化 三决议（release→傀儡链可用）
# v0.8.0 两条路：
#   ① 续签循环：开窗 POR_share_<TAG>（50 PP，365 天，行动成功率 +25% / 消耗 -20%）→ 换政府 POR_flip_<TAG>
#     （75 PP；同意识形态时隐藏、政体改变后重现）→ 反复签约（定额 25 PP，关系 > 59，总工厂 > 39 / 比例 50 PP，关系 > 79；
#     冷却 120 天，不封顶；每次给葡萄牙 120 天收益精神 POR_gain_<TAG>_*）。
#   ② 傀儡化 POR_puppet_<TAG>（100 PP；苛刻条件，但不再要求签满 2 份）。
# 生成器相对文档骨架修正的接口：
#   has_active_decision → has_decision（1.19.3 的触发器名）
#   targeted_modifier 内直接平铺修正键（不套 modifier = { }）
#   比例档 donations 字段是 Flat 座数：按目标 1936 工厂数换算后逐 tag 写死（见生成器抬头）

POR_prism_sharing = {
""")
    for r in rows:
        t = r["tag"]
        if False:  # v0.6.0：换政府一律按全国情报网判定，不再按首都州
            net = f"""			network_strength = {{
				state = {r['cap']}
				value > 49
			}}"""
        else:
            net = f"""			network_strength = {{
				target = {t}
				value > 49
			}}"""
        dec.append(f"""	# ==================== {t} ====================
	POR_share_{t} = {{
		icon = generic_intelligence_operation
		cost = 50
		days_remove = 365
		days_re_enable = 365
		visible = {{ country_exists = {t} }}
		available = {{
			NOT = {{ {t} = {{ is_subject_of = ROOT }} }}
			{t} = {{ has_opinion = {{ target = ROOT value > 39 }} }}
		}}
		modifier = {{
			operation_outcome = 0.25
			operation_cost = -0.20
		}}
		ai_will_do = {{ base = 0 }}
	}}

	POR_flip_{t} = {{
		icon = generic_political_discourse
		cost = 75
		visible = {{
			country_exists = {t}
			has_decision = POR_share_{t}
			NOT = {{ {t} = {{ has_government = ROOT }} }}
		}}
		available = {{
			has_decision = POR_share_{t}
{net}
			NOT = {{ {t} = {{ is_subject_of = ROOT }} }}
			NOT = {{ {t} = {{ has_government = ROOT }} }}
		}}
		complete_effect = {{
			{t} = {{
				set_politics = {{
					ruling_party = ROOT
					elections_allowed = no
				}}
			}}
		}}
		ai_will_do = {{ base = 0 }}
	}}

	# 收尾：傀儡化（v0.8.0 起不再要求签满 2 份）——窗口开启 + 非傀儡 + 同意识形态 + 非主要国家 + 无阵营 + 和平 + 紧张度 > 50% + 全国情报网 > 69 + 关系 > 79 + 全国傀儡 < 3
	POR_puppet_{t} = {{
		icon = generic_form_nation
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
			check_variable = {{ POR_puppet_count < 3 }}
		}}
		complete_effect = {{
			set_autonomy = {{
				target = {t}
				autonomy_state = autonomy_puppet
			}}
			add_to_variable = {{ POR_puppet_count = 1 }}
		}}
		ai_will_do = {{ base = 0 }}
	}}

	POR_pact_fixed_{t} = {{
		icon = generic_construction
		cost = 25
		days_re_enable = 120
		visible = {{
			country_exists = {t}
			has_decision = POR_share_{t}
		}}
		available = {{
			has_decision = POR_share_{t}
			NOT = {{ {t} = {{ is_subject_of = ROOT }} }}
			{t} = {{ has_opinion = {{ target = ROOT value > 59 }} }}
			{t} = {{ num_of_factories > 39 }}
		}}
		complete_effect = {{
			if = {{
				limit = {{ has_variable = POR_pactn_{t} }}
				{t} = {{ add_ideas = POR_pact_{t}_fixed_2 }}
			}}
			else = {{
				{t} = {{ add_ideas = POR_pact_{t}_fixed_1 }}
			}}
			add_timed_idea = {{ idea = POR_gain_{t}_fixed days = 120 }}
			set_variable = {{ POR_pactn_{t} = 1 }}
		}}
		ai_will_do = {{ base = 0 }}
	}}

	POR_pact_ratio_{t} = {{
		icon = generic_industry
		cost = 50
		days_re_enable = 120
		visible = {{
			country_exists = {t}
			has_decision = POR_share_{t}
		}}
		available = {{
			has_decision = POR_share_{t}
			NOT = {{ {t} = {{ is_subject_of = ROOT }} }}
			{t} = {{ has_opinion = {{ target = ROOT value > 79 }} }}
		}}
		complete_effect = {{
			if = {{
				limit = {{ has_variable = POR_pactn_{t} }}
				add_timed_idea = {{ idea = POR_gain_{t}_ratio_2 days = 120 }}
			}}
			else = {{
				add_timed_idea = {{ idea = POR_gain_{t}_ratio_1 days = 120 }}
			}}
			add_ideas = POR_pact_{t}_ratio_1
			set_variable = {{ POR_pactn_{t} = 1 }}
		}}
		ai_will_do = {{ base = 0 }}
	}}

""")
        # v0.10.4：促使目标国释放一个可释放 tag（释放后自动成为原 tag 的傀儡）
        for rtag in releasable.get(t, []):
            dec.append(f"""	POR_release_{t}_{rtag} = {{
		icon = generic_form_nation
		cost = 75
		fire_only_once = yes
		visible = {{
			country_exists = {t}
			has_decision = POR_share_{t}
			NOT = {{ country_exists = {rtag} }}
			NOT = {{ has_country_flag = POR_released_{t}_{rtag} }}
		}}
		available = {{
			has_decision = POR_share_{t}
			NOT = {{ {t} = {{ is_subject_of = ROOT }} }}
			NOT = {{ country_exists = {rtag} }}
			{t} = {{ has_opinion = {{ target = ROOT value > 79 }} }}
			network_strength = {{
				target = {t}
				value > 59
			}}
			{t} = {{ has_war = no }}
			NOT = {{ has_country_flag = POR_released_{t}_{rtag} }}
		}}
		complete_effect = {{
			{t} = {{ release = {rtag} }}
			set_country_flag = POR_released_{t}_{rtag}
		}}
		ai_will_do = {{ base = 0 }}
	}}

""")
    for t in release_targets:
        dec.append(share_flip_puppet(t))
    dec.append("}\n")

    # ------------------------------------------------------------ ideas
    ideas = ["""# 棱镜协议 · 8.14 工厂共享协定 · 逐 tag 精神（由 tools/gen_pact_sharing.py 生成，勿手改）
# 每 tag 五枚：
#   ratio_1            比例档贸易优惠：只带 targeted_modifier 的 extra_trade_to_target_factor。
#   gain_fixed / gain_ratio_1 / gain_ratio_2  收益精神（120 天定时）：普通 modifier 里的 donations（Flat 座数），
#                      挂在葡萄牙身上直接增加工厂总数（v0.8.0 起，替代离岸工厂）。
#   fixed_1 / fixed_2  定额档的代偿：挂在「目标国」身上（决议里 TAG = { add_ideas }），普通 modifier。
ideas = {

	country = {

"""]
    for r in rows:
        t = r["tag"]
        r1, r2 = r["r1"], r["r2"]
        ideas.append(f"""		# ---- {t} ----
		POR_pact_{t}_ratio_1 = {{
			allowed = {{ always = yes }}
			removal_cost = -1
			picture = generic_foreign_capital
			targeted_modifier = {{
				tag = {t}
				extra_trade_to_target_factor = {RATIO_TRADE}
			}}
		}}

		POR_gain_{t}_fixed = {{
			allowed = {{ always = yes }}
			removal_cost = -1
			picture = generic_production_bonus
			modifier = {{
				industrial_factory_donations = {FIXED_1['civ']}
				military_factory_donations = {FIXED_1['mil']}
				dockyard_donations = {FIXED_1['dock']}
			}}
		}}

		POR_gain_{t}_ratio_1 = {{
			allowed = {{ always = yes }}
			removal_cost = -1
			picture = generic_foreign_capital
			modifier = {{
				industrial_factory_donations = {r1[0]}
				military_factory_donations = {r1[1]}
				dockyard_donations = {r1[2]}
			}}
		}}

		POR_gain_{t}_ratio_2 = {{
			allowed = {{ always = yes }}
			removal_cost = -1
			picture = generic_foreign_capital
			modifier = {{
				industrial_factory_donations = {r2[0]}
				military_factory_donations = {r2[1]}
				dockyard_donations = {r2[2]}
			}}
		}}

		POR_pact_{t}_fixed_1 = {{
			allowed = {{ always = yes }}
			removal_cost = -1
			picture = generic_production_bonus
			modifier = {{
				industrial_capacity_factory = {FIXED_1['capacity']}
				production_speed_buildings_factor = {FIXED_1['build_speed']}
			}}
		}}

		POR_pact_{t}_fixed_2 = {{
			allowed = {{ always = yes }}
			removal_cost = -1
			picture = generic_production_bonus
			modifier = {{
				stability_factor = {FIXED_2['stability']}
			}}
		}}

""")
    ideas.append("\t}\n}\n")

    # ------------------------------------------------------------ loc
    loc = ["l_simp_chinese:\n", " # ===== 8.14 工厂共享协定（生成） =====\n"]
    for r in rows:
        t = r["tag"]
        r1, r2 = r["r1"], r["r2"]
        if r["fallback"]:
            ratio_desc = (f"50 政治点。要求窗口开启中、关系 > 79。\\n"
                          f"每次签约你获得 120 天「比例协定收益」：来自[{t}.GetNameDef]的民用工厂 {r1[0]} 座、军用 {r1[1]} 座、船坞 {r1[2]} 座（第二份起 {r2[0]} / {r2[1]} / {r2[2]}），"
                          f"作为捐赠工厂直接计入你的工厂总数，120 天后失效、可续签刷新；并永久获得对[{t}.GetNameDef]的额外贸易 +75%。\\n该目标没有 1936 工业基数，座数按低额兜底；冷却 120 天，可循环续签，不封顶。")
            i1 = f"对[{t}.GetNameDef]的额外贸易 +75%（比例工厂协定，永久）。"
            i2 = i1
        else:
            ratio_desc = (f"50 政治点。要求窗口开启中、关系 > 79。\\n"
                          f"每次签约你获得 120 天「比例协定收益」：来自[{t}.GetNameDef]的民用工厂 {r1[0]} 座、军用 {r1[1]} 座、船坞 {r1[2]} 座（按其 1936 工业 10% / 20% / 8% 折算；第二份起 {r2[0]} / {r2[1]} / {r2[2]}，即 6% / 12% / 5%），"
                          f"作为捐赠工厂直接计入你的工厂总数，120 天后失效、可续签刷新；并永久获得对[{t}.GetNameDef]的额外贸易 +75%。\\n冷却 120 天：可反复续签循环，不封顶。")
            i1 = f"对[{t}.GetNameDef]的额外贸易 +75%（比例工厂协定，永久）。"
            i2 = i1
        loc.append(f''' POR_share_{t}:0 "向[{t}.GetNameDef]开启渗透窗口"
 POR_share_{t}_desc:0 "50 政治点。365 天内对该国改变意识形态的行动成功率 +25%、行动消耗 -20%。要求[{t}.GetNameDef]存在、不是你的傀儡、关系 > 39。冷却 365 天。"
 POR_flip_{t}:0 "策动[{t}.GetNameDef]政权更迭"
 POR_flip_{t}_desc:0 "75 政治点。要求渗透窗口开启中、全国情报网达到 50 以上（不限定州）、对方不是你的傀儡。把[{t}.GetNameDef]的执政党直接换成你的意识形态，并取消选举。\\n若对方政体本已与葡萄牙同意识形态则不显示（自动跳过）；若之后其意识形态改变会重新出现。"
 POR_puppet_{t}:0 "将[{t}.GetNameDef]傀儡化"
 POR_puppet_{t}_desc:0 "100 政治点，收尾一步：要求渗透窗口开启中、[{t}.GetNameDef]不是你的傀儡、政体与葡萄牙同意识形态（先完成「换政府」）、非主要国家、不属任何阵营、未处于战争；世界紧张度 > 50%；全国情报网 ≥ 70；双方关系 > 79；全国傀儡总数 < 3。把[{t}.GetNameDef]变为葡萄牙的傀儡（自治度：傀儡）。"
 POR_pact_fixed_{t}:0 "与[{t}.GetNameDef]签订定额工厂协定（可续签）"
 POR_pact_fixed_{t}_desc:0 "25 政治点。要求窗口开启中、关系 > 59、[{t}.GetNameDef]的总工厂 > 39。\\n每次签约你获得 120 天「定额协定收益」：来自[{t}.GetNameDef]的三种工厂各 1 座（作为捐赠工厂直接计入你的工厂总数，120 天后失效、可续签刷新）。\\n[{t}.GetNameDef]同时获得代偿：第一份 工业产出 -5%、建造速度 -5%；第二份起追加 稳定度 -10%。\\n冷却 120 天：两份协定签完后可每 120 天续签一次循环，不封顶。"
 POR_pact_ratio_{t}:0 "与[{t}.GetNameDef]签订比例工厂协定"
 POR_pact_ratio_{t}_desc:0 "{ratio_desc}"
 POR_pact_{t}_ratio_1:0 "[{t}.GetNameDef] · 比例协定贸易优惠"
 POR_pact_{t}_ratio_1_desc:0 "{i1}"
 POR_gain_{t}_fixed:0 "定额协定收益（三种工厂各 1 座）"
 POR_gain_{t}_fixed_desc:0 "来自[{t}.GetNameDef]的定额工厂协定：民用工厂 +1、军用工厂 +1、船坞 +1（作为捐赠工厂计入总数）。120 天后失效，可续签刷新。"
 POR_gain_{t}_ratio_1:0 "比例协定收益（第一份）"
 POR_gain_{t}_ratio_1_desc:0 "来自[{t}.GetNameDef]的比例工厂协定：民用工厂 +{r1[0]}、军用工厂 +{r1[1]}、船坞 +{r1[2]}（捐赠工厂）。120 天后失效，可续签刷新。"
 POR_gain_{t}_ratio_2:0 "比例协定收益（第二份）"
 POR_gain_{t}_ratio_2_desc:0 "来自[{t}.GetNameDef]的比例工厂协定：民用工厂 +{r2[0]}、军用工厂 +{r2[1]}、船坞 +{r2[2]}（捐赠工厂）。120 天后失效，可续签刷新。"
 POR_pact_{t}_fixed_1:0 "定额工厂协定 · 代偿（第一份）"
 POR_pact_{t}_fixed_1_desc:0 "与葡萄牙的定额工厂协定：工业产出 -5%、建造速度 -5%。"
 POR_pact_{t}_fixed_2:0 "定额工厂协定 · 代偿（第二份）"
 POR_pact_{t}_fixed_2_desc:0 "与葡萄牙的第二份定额工厂协定：稳定度 -10%。"
''')
        for rtag in releasable.get(t, []):
            loc.append(f' POR_release_{t}_{rtag}:0 "促使[{t}.GetNameDef]释放[{rtag}.GetNameDef]"\n'
                       f' POR_release_{t}_{rtag}_desc:0 "75 政治点。要求对[{t}.GetNameDef]的渗透窗口开启、关系 > 79、全国情报网 > 59、[{t}.GetNameDef]未处于战争，且[{rtag}.GetNameDef]尚未存在。让[{t}.GetNameDef]释放其拥有核心州的[{rtag}.GetNameDef]；释放出的[{rtag}.GetNameDef]自动成为[{t}.GetNameDef]的傀儡。之后可对其开窗、换政府并按既有决议转为葡萄牙的傀儡。每次仅释放一个 tag。"\n')
    for t in release_targets:
        loc.append(share_flip_puppet_loc(t))
    loc_txt = "".join(loc)

    # ------------------------------------------------------------ write
    with open(os.path.join(MOD, "common/decisions/PRISM_sharing_decisions.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("".join(dec))
    with open(os.path.join(MOD, "common/ideas/PRISM_sharing_ideas.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("".join(ideas))
    with open(os.path.join(MOD, "localisation/simp_chinese/PRISM_sharing_l_simp_chinese.yml"), "wb") as f:
        f.write(loc_txt.replace("\n", "\r\n").encode("utf-8-sig"))

    os.makedirs(os.path.join(MOD, "documentation"), exist_ok=True)
    with open(os.path.join(MOD, "documentation/POR_pact_factories.csv"), "w", encoding="utf-8-sig", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["tag", "civ", "mil", "dock", "total", "capital_state",
                     "ratio1_civ", "ratio1_mil", "ratio1_dock",
                     "ratio2_civ", "ratio2_mil", "ratio2_dock", "fallback"])
        for r in rows:
            wr.writerow([r["tag"], r["civ"], r["mil"], r["dock"], r["total"], r["cap"] or "",
                         *r["r1"], *r["r2"], "yes" if r["fallback"] else ""])

    # 自检摘要
    print("tags (excl. POR):", len(rows))
    print("  with factories:", sum(1 for r in rows if not r["fallback"]),
          "| fallback:", sum(1 for r in rows if r["fallback"]))
    for t in ("ENG", "BRA", "ITA", "USA", "GER"):
        r = next(x for x in rows if x["tag"] == t)
        print(f"  {t}: {r['civ']}/{r['mil']}/{r['dock']} total={r['total']} "
              f"| ratio1={r['r1']} ratio2={r['r2']} cap={r['cap']}")
    print("decisions lines:", sum(1 for _ in open(os.path.join(MOD, "common/decisions/PRISM_sharing_decisions.txt"), encoding="utf-8")))
    print("ideas lines:", sum(1 for _ in open(os.path.join(MOD, "common/ideas/PRISM_sharing_ideas.txt"), encoding="utf-8")))
    print("loc lines:", len(loc) - 2)


if __name__ == "__main__":
    main()
