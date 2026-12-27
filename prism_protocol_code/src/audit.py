# -*- coding: utf-8 -*-
"""按 1.20.2.1 官方 documentation/*.md、HOI4 Wiki 与 VNR v3.6 审计生成物。"""
import collections
import glob
import os
import re
from pathlib import Path

from .common import MOD, GAME, VNR

DOC = Path(GAME) / "documentation"
SYNTAX = set("""
id icon cost name desc title text picture allowed removal_cost ai_will_do base modifier targeted_modifier
equipment_bonus search_filters prerequisite relative_position_id x y completion_reward available visible
bypass complete_effect cancel_effect remove_effect fire_only_once days_remove days_re_enable days
level type tag target value limit if else else_if OR AND NOT random weight tooltip_side trigger
custom_effect_tooltip show_ideas_tooltip original_tag category categories priority random_events
events on_daily_POR on_monthly_POR on_startup effect is_triggered_only option options
allow multiple_by_tag can_be_produced portrait_path long_name size expire select_effect
capital_scope capital_scope relation producer will_lead_to_war_with transfer_troops
landing_craft_speed_factor limit_to_border limit_to_naval_base all_provinces continuous_focus_position
initial_value left_side right_side decision_category side range min max on_activate on_deactivate
set_default manifest can_leader_join_other_factions goals ruling_party elections_allowed
fire_only_once max_fuel_factor
character ruling_only autonomy_state faction_template_prism_protocol template
light_tank_chassis heavy_tank_chassis small_plane_airframe large_plane_airframe infantry_equipment
production_cost_max_ship_hull_light country_resource_steel country_resource_aluminium
democratic_drift fascism_drift communism_drift communism_acceptance neutrality_drift
political_advisor_cost_factor production_speed_industrial_complex_factor convoy
aircraft_manufacturer designer ogma light_air traits naval_manufacturer arsenal_alfeite
materiel_manufacturer fnmal infantry_weapons fabrica_material_guerra ogme motorized_equipment
fma artillery industrial_concern companhia_uniao_fabril industry focus_tree focus
infrastructure grand_doctrine communism capital democratic attack_skill defense_skill
planning_skill logistics_skill maneuvering_skill coordination_skill fascism neutrality
country_leader add_namespace regiments support is_locked division_names_group owner count prioritize_location allow_spawning_on_enemy_provs motorized mot_artillery_brigade division original_tag_to_check collection
""".split())


def parse_doc(name, dynamic=False):
    lines = (DOC / name).read_text(encoding="utf-8", errors="ignore").splitlines()
    names, dyn, cur = set(), {}, None
    for l in lines:
        m = re.match(r"^##\s+(\S+)", l)
        if m:
            cur = m.group(1)
            if cur.startswith(("##", "Triggers", "Effects", "Modifiers")):
                cur = None
                continue
            names.add(cur)
            dyn[cur] = []
            continue
        if cur and dynamic and l.startswith("* **Modified types**:"):
            dyn[cur] = [x.strip() for x in l.split(":", 1)[1].split(",") if x.strip()]
    if dynamic:
        for k, types in dyn.items():
            if "<" in k and types:
                base, suffix = k.split("<", 1)
                for t in types:
                    names.add(base + t + suffix.rstrip(">"))
    return names


def validate():
    mods = parse_doc("modifiers_documentation.md", True)
    trigs = parse_doc("triggers_documentation.md")
    effs = parse_doc("effects_documentation.md")
    known = mods | trigs | effs
    vnr_txt = "\n".join(
        Path(p).read_text(encoding="utf-8-sig", errors="ignore")
        for p in glob.glob(os.path.join(VNR, "common", "**", "*.txt"), recursive=True))
    vnr_keys = set(re.findall(r"(?m)^\s*([a-z][a-z0-9_]+)\s*=", vnr_txt))
    # 原版与 VNR 的 scripted_effects / scripted_triggers 顶层自定义名
    for root in (GAME, VNR):
        for p2 in glob.glob(os.path.join(root, "common", "scripted_effects", "*.txt")) + \
                  glob.glob(os.path.join(root, "common", "scripted_triggers", "*.txt")):
            known |= set(re.findall(r"(?m)^([a-z][a-z0-9_]+)\s*=\s*\{",
                                    Path(p2).read_text(encoding="utf-8-sig", errors="ignore")))

    unknown = collections.defaultdict(list)
    braces = []
    for p in sorted(glob.glob(os.path.join(MOD, "common", "**", "*.txt"), recursive=True) +
                    glob.glob(os.path.join(MOD, "events", "*.txt"))):
        rel = Path(p).relative_to(MOD).as_posix()
        s = Path(p).read_text(encoding="utf-8", errors="ignore")
        # 括号平衡（忽略注释与引号内 #）
        q, stripped = False, []
        for line in s.splitlines():
            r = ""
            for ch in line:
                if ch == '"':
                    q = not q
                if ch == "#" and not q:
                    break
                r += ch
            stripped.append(r)
        t = "\n".join(stripped)
        if t.count("{") != t.count("}"):
            braces.append((rel, t.count("{") - t.count("}")))
        for ln, line in enumerate(t.splitlines(), 1):
            m = re.match(r"^\s*([a-z][a-z0-9_]*)\s*(?:=|>|<|>=|<=)", line)
            if m and m.group(1) not in SYNTAX and m.group(1) not in known and m.group(1) not in vnr_keys:
                unknown[m.group(1)].append((rel, ln))

    loc_keys = []
    for p in glob.glob(os.path.join(MOD, "localisation", "simp_chinese", "*.yml")):
        raw = Path(p).read_bytes()
        assert raw.startswith(b"\xef\xbb\xbf"), p
        assert b"\r\n" in raw, p
        for l in raw.decode("utf-8-sig").splitlines():
            m = re.match(r'^ ([A-Za-z0-9_\.]+):\d* "', l)
            if m:
                loc_keys.append(m.group(1))
    dup_loc = [k for k, v in collections.Counter(loc_keys).items() if v > 1]
    ideas = "\n".join(Path(p).read_text(encoding="utf-8", errors="ignore")
                      for p in glob.glob(os.path.join(MOD, "common", "ideas", "PRISM_*.txt")))
    idea_ids = re.findall(r"(?m)^\t\t(POR_\w+) = \{", ideas)
    dup_idea = [k for k, v in collections.Counter(idea_ids).items() if v > 1]

    print("AUDIT modifiers/triggers/effects:", len(mods), len(trigs), len(effs), "| VNR keys:", len(vnr_keys))
    print("AUDIT unknown interface keys:", len(unknown), dict(list(unknown.items())[:10]))
    print("AUDIT brace imbalance:", braces)
    print("AUDIT loc keys:", len(loc_keys), "dups:", len(dup_loc), "| PRISM ideas:", len(idea_ids), "dups:", len(dup_idea))
    assert not unknown, unknown
    assert not braces, braces
    assert not dup_loc and not dup_idea, (dup_loc[:5], dup_idea[:5])
