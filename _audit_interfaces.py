# -*- coding: utf-8 -*-
"""按官方 1.20.2.1 documentation/*.md + HOI4 Wiki 口径审计 mod 脚本接口。"""
import os, re, glob, collections
from pathlib import Path

GAME = Path(r"D:/STEAM/steamapps/common/Hearts of Iron IV")
VNR = Path(r"D:/STEAM/steamapps/workshop/content/394360/2993772482")
MOD = Path(r"C:/Users/zhaoc/Documents/Paradox Interactive/Hearts of Iron IV/mod/prism_protocol")
DOC = GAME / "documentation"

def parse_doc(name, dynamic=False):
    lines = (DOC / name).read_text(encoding="utf-8", errors="ignore").splitlines()
    names, dyn = set(), {}
    cur = None
    for l in lines:
        m = re.match(r"^##\s+(\S+)", l)
        if m:
            cur = m.group(1)
            if cur.startswith("##") or cur.startswith("Triggers") or cur.startswith("Effects") or cur.startswith("Modifiers"):
                cur = None
                continue
            names.add(cur)
            dyn[cur] = []
            continue
        if cur and dynamic and l.startswith("* **Modified types**:"):
            dyn[cur] = [x.strip() for x in l.split(":", 1)[1].split(",") if x.strip()]
    if dynamic:
        expanded = set()
        for k, types in dyn.items():
            if "<" in k and types:
                base, suffix = k.split("<", 1)
                suffix = suffix.rstrip(">")
                for t in types:
                    expanded.add(base + t + ("" if suffix == "" else suffix))
        names |= expanded
    return names

MODIFIERS = parse_doc("modifiers_documentation.md", True)
TRIGGERS = parse_doc("triggers_documentation.md")
EFFECTS = parse_doc("effects_documentation.md")
ALL = MODIFIERS | TRIGGERS | EFFECTS

# VNR 自定义键（仅作为白名单，海军设计以 VNR 为准）
vnr_text = ""
for p in glob.glob(str(VNR / "common" / "**" / "*.txt"), recursive=True):
    try: vnr_text += "\n" + Path(p).read_text(encoding="utf-8-sig", errors="ignore")
    except: pass
vnr_keys = set(re.findall(r"(?m)^\s*([a-z][a-z0-9_]+)\s*=", vnr_text))

# 收集 mod 脚本中所有 key = / key > / key < 形式
SYNTAX = set("""
id icon cost name desc title text picture allowed removal_cost ai_will_do base modifier targeted_modifier
equipment_bonus search_filters prerequisite relative_position_id x y completion_reward available visible
bypass complete_effect cancel_effect remove_effect fire_only_once days_remove days_re_enable days
level type tag target value limit if else else_if OR AND NOT random weight tooltip_side trigger
custom_effect_tooltip show_ideas_tooltip original_tag category categories priority random_events
events on_daily_POR on_monthly_POR on_startup effect is_triggered_only option options
allow multiple_by_tag can_be_produced personality traits faction_template_prism_protocol
template goals add_faction_initiative set_autonomy autonomy_state name_def
""".split())

used = collections.defaultdict(list)
for p in sorted(glob.glob(str(MOD / "common" / "**" / "*.txt"), recursive=True) +
                sorted(glob.glob(str(MOD / "events" / "*.txt")))):
    rel = Path(p).relative_to(MOD).as_posix()
    if rel.startswith("common/ideas/PRISM_sharing_ideas") or rel.startswith("common/decisions/PRISM_sharing_decisions"):
        # 只抽样例，避免 5000 行重复
        pass
    for ln, line in enumerate(Path(p).read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
        s = line.strip()
        if s.startswith("#") or s.startswith("//"):
            continue
        m = re.match(r"^([a-z][a-z0-9_]*)\s*(?:=|>|<|>=|<=)", s)
        if m:
            k = m.group(1)
            if k not in SYNTAX:
                used[k].append((rel, ln))

unknown = {}
for k, locs in sorted(used.items()):
    if k not in ALL and k not in vnr_keys:
        unknown[k] = locs
print("official modifiers:", len(MODIFIERS), "triggers:", len(TRIGGERS), "effects:", len(EFFECTS), "vnr keys:", len(vnr_keys))
print("mod keys used:", len(used), "| unknown:", len(unknown))
for k, locs in unknown.items():
    print(" UNKNOWN", k, "x", len(locs), locs[:2])
