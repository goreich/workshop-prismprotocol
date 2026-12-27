# -*- coding: utf-8 -*-
"""Prism Protocol-棱镜协议 · 统一构建入口（v0.10.0 模块化重构）。

设计依据：
  - HOI4 Wiki Modding（National focus / Decision / Idea / Balance of power / Localisation / On actions）
  - 本机 1.20.2.1 documentation/{modifiers,triggers,effects}_documentation.md
  - VNR v3.6（原版海军重置）documentation/Modding_Tutorial.md、Guide.md、
    common/defines/VNR_naval_defines.lua 与 common/units/equipment/*.txt

用法：python -m prism_protocol_code.src.build
"""
import os
import re
import shutil
import subprocess
import sys

from .common import MOD, OUTER_MOD, MOD_PATH, GAME, VNR, BASE, VER, w
from .focus import patch_focus, append_focus
from .bop import BOP
from .decisions import DECISIONS, CATS, DEC_INDUSTRY
from .ideas import IDEAS_PRISM, IDEAS_BAND, IDEAS_INDUSTRY, IDEAS_PIDE
from .events import EFFECTS_BASE, EFFECTS_EXTRA, ON_ACTIONS, EVENTS
from .gfx import GFX, FACTIONS
from .loc import LOC_BASE, LOC_ADD, LOC_PIDE

# VNR 3.6 海军端点接口注释（按 VNR_naval_defines.lua 与 Guide.md 校准，数值沿用 v2.15 设计口径）
VNR_NAVY_HEADER = """# ===== VNR 3.6 海军接口依据（v0.10.0 重构注释）=====
# · 舰体键使用 VNR 的 archetype：ship_hull_light / cruiser / heavy / carrier / submarine；
#   VNR 的 role 舰体（ship_hull_light_role_dd 等）以 archetype 继承这些 equipment_bonus 与造价上限。
# · production_cost_max_<NavalEquipment> 为 0 位小数的整数上限（1.20.2.1 modifiers_documentation.md）；
#   VNR 同类修正用 9400~18000 量级，本 mod 的 50 为「实质封锁」而非微调（左端仅封中排（重型舰船造价上限 50）、右端封前排）。
# · VNR_naval_defines.lua：BASE_POSITIONING=0.8、MAX_POSITIONING_PENALTY_FROM_HIGHER_SHIP_RATIO=1.5、
#   MAX_POSITIONING_PENALTY_FOR_NEWLY_JOINED_SHIPS=0.5、MAX_CARRIER_RATIO_POSITIONING_PENALTY_FACTOR=0.15、
#   COMBAT_BASE_HIT_CHANCE=0.08；Guide.md 的屏卫比为 1:2，夜间鱼雷命中 +25%、穿深 +35%。
# · 本 mod 保留设计文档 v2.15 的既定数值（positioning=3.5、轻/重炮命中 150/250、穿深翻倍等），
#   仅按 Wiki 与 VNR 接口规范整理写法与依赖声明。
"""


def clean_old():
    old = [
        "common/decisions/PRISM_demo_decisions.txt",
        "common/decisions/categories/PRISM_demo_categories.txt",
        "common/ideas/PRISM_demo_ideas.txt",
        "common/on_actions/PRISM_demo_on_actions.txt",
        "common/scripted_effects/PRISM_demo_effects.txt",
        "localisation/simp_chinese/PRISM_demo_l_simp_chinese.yml",
    ]
    for rel in old:
        p = os.path.join(MOD, rel)
        if os.path.exists(p):
            os.remove(p)
            print("removed", rel)


def descriptor():
    d = f'''version="{VER}"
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
    w("descriptor.mod", d)
    o = d + f'path="{MOD_PATH}"\n'
    with open(OUTER_MOD, "wb") as f:
        f.write(o.replace("\n", "\r\n").encode("utf-8"))
    print("written outer mod", OUTER_MOD)


def main():
    clean_old()
    descriptor()

    # 1) 国策树（以当前安装的 1.20.2.1 原版 portugal.txt 为基线）
    GAME_FOCUS = os.path.join(GAME, "common", "national_focus", "portugal.txt")
    BASE_FOCUS = GAME_FOCUS if os.path.exists(GAME_FOCUS) else os.path.join(
        BASE, "_backup_mod_v010", "common", "national_focus", "portugal.txt")
    print("vanilla focus base:", BASE_FOCUS)
    shutil.copy(BASE_FOCUS, os.path.join(MOD, "common", "national_focus", "portugal.txt"))
    patch_focus()
    append_focus()

    # 2) BOP / 决议 / 分类
    w("common/bop/POR_spear_vs_shield.txt", BOP)
    # v0.3.0 图标修正：generic_political_actions 只是分类图标，决策需真实存在的 generic_political_discourse
    w("common/decisions/PRISM_decisions.txt",
      DECISIONS.replace("icon = generic_political_actions", "icon = generic_political_discourse"))
    w("common/decisions/PRISM_industry_decisions.txt", DEC_INDUSTRY)
    w("common/decisions/categories/PRISM_categories.txt", CATS)

    # 3) 精神（含 VNR 海军接口注释）
    w("common/ideas/PRISM_prism_ideas.txt", IDEAS_PRISM)
    w("common/ideas/PRISM_band_ideas.txt", VNR_NAVY_HEADER + "\n" + IDEAS_BAND)
    w("common/ideas/PRISM_industry_ideas.txt", IDEAS_INDUSTRY)
    w("common/ideas/PRISM_window_ideas.txt", IDEAS_PIDE)

    # 4) 原版「间谍之都」精神覆写（同路径覆写，避免重复 idea ID）
    #    Wiki Idea modding：modifier 为普通国家修正；intelligence_agency_defense 为 Flat 反间谍值。
    GAME_IDEAS_PT = os.path.join(GAME, "common", "ideas", "portugal.txt")
    if os.path.exists(GAME_IDEAS_PT):
        idea_src = open(GAME_IDEAS_PT, encoding="utf-8-sig").read()
        old_line = "\t\t\t\tintelligence_agency_defense = -0.25"
        new_line = "\t\t\t\tintelligence_agency_defense = 0.5"
        assert idea_src.count(old_line) == 1, "espionage idea line"
        idea_src = idea_src.replace(old_line, new_line, 1)
        w("common/ideas/portugal.txt", idea_src)
        print("vanilla portugal ideas overridden: intelligence_agency_defense -0.25 -> +0.5")

    # 5) 事件 / on_actions / 脚本效果 / GFX / 阵营模板 / 本地化
    w("common/on_actions/PRISM_on_actions.txt", ON_ACTIONS)
    w("common/scripted_effects/PRISM_effects.txt", EFFECTS_BASE.rstrip() + "\n\n" + EFFECTS_EXTRA.lstrip())
    w("events/PRISM_crossroads_events.txt", EVENTS)
    w("interface/PRISM_bop.gfx", GFX)
    w("common/factions/templates/PRISM_factions.txt", FACTIONS)
    w("localisation/simp_chinese/PRISM_l_simp_chinese.yml",
      LOC_BASE.rstrip() + "\n\n" + LOC_ADD.lstrip() + "\n\n" + LOC_PIDE.lstrip(), bom=True, crlf=True)

    # 6) 8.14 工厂共享（唯一规范生成器，87 国，已取消全局两份封顶）
    sharing = os.path.join(BASE, "prism_protocol_code", "src", "sharing.py")
    subprocess.check_call([sys.executable, sharing])
    # 同步 mod 内工具副本，杜绝旧生成器回退（v0.9.1 教训）
    tool_dir = os.path.join(MOD, "tools")
    os.makedirs(tool_dir, exist_ok=True)
    shutil.copyfile(sharing, os.path.join(tool_dir, "gen_pact_sharing.py"))

    from .audit import validate
    validate()
    print(f"v{VER} modular build done")


if __name__ == "__main__":
    main()
