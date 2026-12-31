Prism Protocol-棱镜协议 演示 mod　v0.10.5
适用：Hearts of Iron IV 1.20.*（本机已更新到 1.20.2.1）＋ 必装前置「原版海军重置」（Vanilla Navy Rework，下称 VNR，v3.6 声明 1.20.*，与本体对齐）
不依赖 The Fire Rises。

============================================================
交付与说明同步规则（自 v0.9.0 起生效）
============================================================
· 每次更新 mod 后，把 mod 打包为 zip 留在工作空间 C:/Users/zhaoc/3D Objects/thumb；
  命名：Prism Protocol-棱镜协议 v<版本号>.zip（如 v0.9.0）；zip 内含 prism_protocol/ 目录与外层 prism_protocol.mod。
· 同步修改工作空间说明文档中与本次改动对应的部分（workshop/workshop_desc_zh.txt、
  workshop_desc_en.txt、workshop_desc_pt.txt、workshop_title_tags.txt 等），确保描述与实际 mod 一致。

============================================================
mod 名称与版本号规则（自 v0.9.0 起生效）
============================================================
· mod 名称：Prism Protocol-棱镜协议。
· 版本号格式 x.y.z，自 v0.9.0 起：
    x（第一位）：彻底翻新 / 重做时 +1，并把后两位归零（如 0.9.0 → 1.0.0）。
    y（第二位）：大更新（新增路线、系统、成批国策等）时 +1，第三位归零（如 0.9.0 → 0.10.0）。
    z（第三位）：小更新（数值调整、bug 修复、文案/条件微调等）时 +1（如 0.9.0 → 0.9.1）。
· 每次交付都在新版本号下生成/更新，旧版本号不重复使用。

〇、v0.10.5（本次）改动：补齐可释放 tag 的渗透 / 傀儡决议
============================================================
1) v0.10.4 的 281 条释放决议覆盖 232 个可释放 tag，但其中 217 个不在 87 个工业 tag 内，
   没有 POR_share / POR_flip / POR_puppet，释放后无法按既有链转为葡萄牙傀儡。
2) 为这 217 个 tag 生成 开窗 / 换政府 / 傀儡化 三条决议与本地化（不生成工厂协定与收益精神，控制体积）：
   8.14 决议 716 → 1367 条，全 mod 本地化键 2617 → 3919 条；原 87 国完整链不变。
3) 释放仍走 <FROM> = { release = <TAG> }（释放为原宗主傀儡），随后可对 <TAG> 开窗→换政府→POR_puppet_<TAG>。

〇、v0.10.4（本次）改动：渗透链新增「释放可释放 tag」决议
============================================================
1) 保留原有 POR_puppet_<TAG> 直接傀儡机制不变，新增 POR_release_<FROM>_<TAG> 决议（281 条，覆盖 50 个拥有 1936 核心州的目标国）。
2) 条件介于工厂协定与直接傀儡之间：75 政治点，要求对[<FROM>]渗透窗口开启、关系 > 79、全国情报网 > 59、[<FROM>]未处于战争、目标非葡萄牙傀儡、[<TAG>]尚未存在；每条决议 fire_only_once = yes 并写 POR_released_<FROM>_<TAG> 旗标，每次仅释放一个 tag。
3) 效果：在[<FROM>]作用域执行 release = <TAG>，按 1.20.2.1 effects_documentation.md 释放为[<FROM>]的傀儡（原 tag 控制者的傀儡状态）。之后可按既有渗透链对新释放的[<TAG>]开窗、换政府、并用 POR_puppet_<TAG> 把宗主改为葡萄牙。
4) 可释放 tag 由 1936 历史州 owner + add_core_of 推导并与有首都定义的真实 tag 取交集；本地化同步新增 562 条。

〇、v0.10.3（本次）改动：修复 PIDE 师团生成与模板锁定、摩托化炮兵 +2、紧急释宪转正
============================================================
1) PIDE 师团 bug 修复：原 create_unit 在国家作用域执行，日志报 create_unit -- invalid scope state，
   8 个师未刷出；现包入 capital_scope（州作用域，与原版 AFG 用例一致），模板 is_locked 由 yes 改 no，
   使「PIDE Motorized」可训练、可改编制；摩托化炮兵营由 4 个增至 6 个（每师 9 摩托化 + 6 摩托化炮兵）。
2) 紧急释宪（POR_prism_emergency_interpretation）：complete_effect 增加 add_political_power = 50；
   POR_emergency_interpretation 精神 stability_factor 由 -0.15 改为 +0.05（90 天 +5% 稳定度）；
   本地化同步更新。
3) 设计文档同步升至 v2.17；zip 与工作空间说明文档同步。

〇、v0.10.2（本次）改动：权力平衡端点减负与国策描述补充
============================================================
1) 最左侧（左端点）：海战相关 debuff 只保留 `production_cost_max_ship_hull_heavy = 50`（写在 POR_band_L3）；
   删除 `production_cost_max_ship_hull_carrier = 50`（L3 与端点精神两处）、
   `ship_hull_heavy = { naval_speed = -0.10 }`、`ship_hull_carrier = { carrier_size = -0.15 }`。
2) 最右侧（右端点）：删除 BOP 的 `country_lock_all_division_template = yes/no`（取消「不能修改编制、训练部队和改编部队」），
   保留 `set_rule = { can_not_declare_war = yes/no }`；把 POR_band_R3 的 `recruitable_population_factor` 从 -0.15 改为 +0.05（+5% 适役人口）。
3) 工厂共享国策 `POR_prism_factory_sharing_desc` 补充「该国策解锁一个决议『向<目标国>开启渗透窗口』，并解锁决议分类……」。
4) 审计：未知接口键 0、括号 0、重复键 0。

〇、v0.10.1（本次）改动：启动棱镜协议窗口奖励落地
============================================================
1) 一次性决议 POR_prism_protocol_trigger 的 complete_effect 新增：
   · add_political_power = 150（150 政治点）；
   · add_stability = 0.15（+15% 基础稳定度，Wiki Effects：0~1 小数，1.20 原版 0.15 用例）；
   · add_ideas = POR_pide_drive_idea；
   · 定义锁定模板「PIDE Motorized」（9 个 motorized + 4 个 mot_artillery_brigade），
     并用 create_unit 生成 8 个该模板师，start_experience_factor = 1.0（骷髅/满经验）、
     start_equipment_factor = 1.0；模板仅在 has_template = "PIDE Motorized" 为假时创建，避免重复。
2) 新增国家精神 POR_pide_drive_idea「推动PIDE行动」（common/ideas/PRISM_window_ideas.txt）：
   stability_factor = 0.10、political_power_factor = 0.15、political_power_gain = 0.5、
   operative_slot = 1、intel_network_gain_factor = 0.25、
   own_operative_capture_chance_factor = -0.25、intelligence_agency_defense = 2。
3) 本地化同步新增 POR_pide_drive_idea / _desc；审计：未知接口键 0、括号 0、重复键 0。

〇、v0.10.0（本次）改动：按 Wiki / 1.20.2.1 官方接口文档 / VNR v3.6 大规模重构
============================================================
1) 接口基准：HOI4 Wiki Modding（National focus / Decision / Idea / Balance of power / Localisation / On actions）、
   本机 1.20.2.1 documentation/{modifiers,triggers,effects}_documentation.md、VNR v3.6
   documentation/Modding_Tutorial.md、Guide.md、VNR_naval_defines.lua 与 common/units/equipment/*。
2) 构建链重构：把单片的 _build_mod_v020 / _build_mod_v030 / _gen_pact_sharing 拆为
   prism_protocol_code/src/ 模块化源码（common/focus/bop/decisions/ideas/events/gfx/loc/sharing/audit/build），
   由 python -m prism_protocol_code.src.build 统一生成；构建时自动同步 mod/tools/gen_pact_sharing.py，
   从机制上杜绝 v0.9.1 的旧生成器回退。
3) 海军（VNR 3.6 口径）：端点精神显式标注 VNR archetype 继承关系（ship_hull_light/cruiser/heavy/carrier，
   role 舰体通过 archetype 继承 equipment_bonus 与 production_cost_max 上限）、VNR_naval_defines.lua 的
   BASE_POSITIONING=0.8 与阵位惩罚上限（1.5+0.5+0.15）、屏卫比 1:2、夜间鱼雷 +25%/+35%；
   按官方 modifiers_documentation.md 核对 production_cost_max_<NavalEquipment> 为 0 位小数整数。
   玩法数值沿用设计文档 v2.15，未改动平衡。
4) 内置审计：构建末尾调用 src/audit.py，对 881 条 modifier、597 条 trigger、554 条 effect、
   2417 个 VNR 自定义键、原版/VNR scripted_effects 与脚本资产做全量校验；
   本版结果：未知接口键 0、括号失衡 0、本地化重复 0、精神重复 0。
5) 基线更新：从当前安装的 1.20.2.1 原版 portugal.txt（国策与精神）重新取基线，
   同步吸收原版 12 月 26 日更新的触发器写法（any_country / is_in_faction_with / is_owned_by 等）。

〇、v0.9.2（本次）改动：修复多国签约被全局两份封顶卡死
============================================================
1) 根因：v0.9.1 的生成器实际是旧版（v0.7.0）逻辑，定额 / 比例决议里仍带
   `check_variable = { POR_pact_count < 2 }` 全局两份封顶，并且 `add_to_variable = { POR_pact_count = 1 }`；
   因此与第一个国家签满两份后，全局计数器到 2，所有其他国家的签约决议全部灰掉（即便条件满足）。
   同时 v0.9.1 产物还回退到了离岸工厂交割与 15%/30%/10% 旧份额。
2) 修复：把 v0.9.0 的正确规则与 v0.9.1 的 87 国性能收缩合并到同一份生成器
   （thumb/_gen_pact_sharing.py，并同步覆盖 mod/tools/gen_pact_sharing.py）：
   · 取消全局两份封顶，去掉 POR_pact_count 判定与累加；
   · 每国独立用 has_variable = POR_pactn_<TAG> 判定首签/续签，set_variable 记录；
   · 恢复 120 天冷却 + 120 天定时收益精神（POR_gain_<TAG>_*，donations 写普通 modifier），
     不再用 add_offsite_building；
   · 恢复比例份额 10%/20%/8%（第一份）、6%/12%/5%（第二份）与兜底 (2,3,0)/(1,1,0)；
   · 保留 87 个 1936 有工业数据的 tag 范围（435 条决议、522 枚精神），避免加载膨胀。
3) 校验：生成结果中 POR_pact_count < 2 与 add_offsite_building 均为 0 条。

============================================================
〇、v0.9.1（本次）改动：工厂共享逐 tag 生成物性能收缩
============================================================
1) 生成器 tools/gen_pact_sharing.py 的 tag 范围由「全部 438 个 tag（含 75 个 D01~D99 动态 tag 与
   大量无工业微型国）」收缩为「1936 年有工业数据的 87 国」；覆盖全部主要国家、区域强国与有
   工业基础的中小国家，无工业数据的可释放国 / 动态国本就无工厂可供共享。
2) 生成物规模变化：
   · PRISM_sharing_decisions.txt：2190 条 → 435 条（1.42 MB → 314 KB）
   · PRISM_sharing_ideas.txt：1752 枚 → 348 枚（587 KB → 72 KB）
   · PRISM_sharing_l_simp_chinese.yml：9638 行 → 1568 行（1.58 MB → 250 KB）
   · 合计约 3.5 MB → 636 KB（−82%），目标：缩短启动加载时间。
3) 规则、数值、条件与接口一律未改；「同意识形态隐藏换政府」逻辑保持原样（它不是卡顿/闪退根因，
   原版 AI 的 deploy_air_wing_command 刷屏才是运行期主因，见 error.log）。

============================================================
============================================================
〇、v0.9.0 改动：间谍之都反间谍转正 + 推条无冷却 + 比例份额再下调
============================================================
1) 国策「间谍之都」：覆写原版 common/ideas/portugal.txt，把 POR_the_capital_of_espionage 的
   intelligence_agency_defense 由 -0.25 改为 +0.5（其余精神数值不变）。
2) 权力平衡「向左一格 / 向右一格」：改为即时可重复决议——移除 days_remove / days_re_enable /
   锁旗标与每日解锁 tick；点一次立刻 ±0.10，按钮不再消失、可连续点击，直到左端 -1 / 右端 +1。
3) 比例工厂协定份额再下调（仍按对方 1936 工业折算为捐赠工厂座数）：
   第一份 15% / 30% / 10% → 10% / 20% / 8%；
   第二份 9% / 18% / 6% → 6% / 12% / 5%；
   无 1936 工业数据的 tag 兜底：第一份 3/4/0 → 2/3/0，第二份 1/2/0 → 1/1/0。
   例：GER 第一份 3 民 / 5 军 / 0 坞，第二份 2 / 3 / 0；ENG 第一份 3 / 2 / 1，第二份 1 / 1 / 0。

============================================================
〇、v0.8.0（本次）改动：窗口改挂国策 + 推条收口 + 换政府自动跳过 + 工厂共享拆两条路
============================================================
1) 启动窗口条件：不再看日期（原 date > 1937.1.1），改为「已完成国策『棱镜协议』」。
   · 根国策 POR_prism_protocol 去掉先看旗帜 POR_prism_unlocked 的门槛，走完原版「间谍之都」即可点亮；
     完成国策时自行写入 POR_prism_unlocked。
   · 决议 POR_prism_protocol_trigger 的 available 改为 has_completed_focus = POR_prism_protocol（仍为 0 政治点、一次性）。
   · 平衡条在根国策完成时出现，推条随旗帜立即可用。
2) 推条收口：删除主决议面板里的第二入口（POR_prism_push_left_alt / POR_prism_push_right_alt 及其本地化、
   互锁），只保留「路线斗争（BOP）」分类里的「向左一格 / 向右一格」，15 天冷却与共用锁不变。
3) 换政府 POR_flip_<TAG>：visible 与 available 均加入 NOT = { <TAG> = { has_government = ROOT } }，
   对方已与葡萄牙同意识形态时自动隐藏（视为跳过）；去掉 fire_only_once，若其之后改变意识形态可重新出现。
4) 工厂共享协定拆成两条路（避免相互阻塞）：
   路一 · 续签循环：开窗 → 改善关系 →（换政府）→ 反复签订「定额 / 比例」协定。
     · 取消全局两份封顶（POR_pact_count < 2 已移除）；两种协定均 days_re_enable = 120，可每 120 天续签一次、不封顶。
     · 收益改为 120 天定时精神挂在葡萄牙：每次签约 add_timed_idea POR_gain_<TAG>_fixed / ratio_1 / ratio_2，
       精神内为普通 modifier 的 industrial/military/dockyard_factory_donations（Flat 座数，直接增加工厂总数）。
       首签给第一份档位，第二次起给第二份档位（逐国变量 POR_pactn_<TAG> 判定）。不再用 add_offsite_building 交割工厂。
     · 对方代偿不变：第一份 工业产出 -5% / 建造速度 -5%；第二份起追加 稳定度 -10%（固定值）。
   路二 · 直接傀儡化：POR_puppet_<TAG> 去掉「与该国签满 2 份」条件（不再看 POR_pactn > 1），
     其余苛刻条件保留：窗口开启、非傀儡、同意识形态、非主要国家、无阵营、和平、紧张度 > 50%、
     全国情报网 > 69、关系 > 79、全国傀儡 < 3；100 政治点。
   · 换政府仍是独立决议（75 政治点，全国情报网 > 49），在两条路之前按需执行；同意识形态时自动跳过并隐藏。

============================================================
〇、v0.7.0（本次）改动：修「条件满足没生效」+ 比例下调 + 傀儡化加限制
============================================================
1) 「条件满足但没有生效」的根因：targeted_modifier 只能承载 vanilla 的 against 类修正
   （全量原版 553 处 targeted_modifier 里没有一处是 industrial_capacity_factory / stability_factor /
    production_speed_buildings_factor / factory_donations 这类普通国家修正），所以写在
    targeted_modifier 里的「代偿」和「份额」实际不生效。改法：
   · 定额档代偿 → 决议里直接给目标国加精神：<TAG> = { add_ideas = POR_pact_<TAG>_fixed_1/2 }，
     精神内是普通 modifier（第一份 工业产出 -5% + 建造速度 -5%；第二份 稳定度 -10%）。
   · 比例档 → 不再用 donations；份额按目标 1936 工业换算成离岸工厂，直接
     add_offsite_building 给葡萄牙（与定额档同一套、保证生效）；额外贸易
     （extra_trade_to_target_factor，vanilla 支持的 targeted 类）保留在 idea 的 targeted_modifier 里。
   · 离岸产能交付（定额 1/1/1）本来就走 add_offsite_building，不变。
2) 比例档下调：第一份 15% / 30% / 10%（原 35% / 65% / 25%）；第二份 9% / 18% / 6%（60%）。
   例：GER 第一份 5 民 / 8 军 / 1 船坞，第二份 3 / 5 / 0；ENG 第一份 4 / 4 / 1。
   无 1936 工业数据的 tag 兜底：第一份 3 / 4 / 0、第二份 1 / 2 / 0。
3) 傀儡化（POR_puppet_<TAG>）加限制并涨价：
   · 政治点 50 → 100；
   · 新增：目标不是主要国家（is_major = no）、不属于任何阵营（is_in_faction = no）、
     未处于战争（has_war = no）、世界紧张度 > 50%（threat > 0.49）；
   · 必须与该目标签满 2 份工厂协定（逐国计数 POR_pactn_<TAG>，每次签约 +1），
     不再用全局 POR_pact_count > 1；
   · 全国傀儡总数 < 3（POR_puppet_count，傀儡成功 +1）。
   · 注意：全局「两份封顶」（POR_pact_count < 2）没动，所以「同一目标签满 2 份」= 用光全部额度，
     实际全局最多傀儡 1 个国家（要更多傀儡，把 POR_pact_count < 2 的上限调大即可）。
   · 既有条件保持：窗口开启、非傀儡、同意识形态（has_government = ROOT）、全国情报网 > 69、关系 > 79。
4) 「第一次开窗拿工厂后 AI 会改善关系」：不是本 mod 的效果（决议只改 行动成功率/消耗、离岸工厂、
   代偿精神、额外贸易），是原版 AI 的外交「改善关系」行为；新傀儡条件已不再只靠好感一项。

============================================================
〇、v0.6.0 改动：渗透行动补上「傀儡化」收尾，换政府门槛放宽为全国情报网
============================================================
1) 新增决策「将<国>傀儡化」POR_puppet_<TAG>（×438 个 tag，图标 generic_form_nation，50 政治点）：
   · 出现在「工厂共享协定」分类（开窗后可见）；available：
       窗口开启中（has_decision = POR_share_<TAG>）
       目标不是你的傀儡（NOT is_subject_of ROOT）
       政体与葡萄牙同意识形态（has_government = ROOT，即先完成「换政府」）
       全国情报网 ≥ 70（network_strength = { target = <TAG> value > 69 }）
       双方关系 > 79（has_opinion > 79）
       已签满 2 份工厂协定（POR_pact_count > 1）
   · 效果：set_autonomy = { target = <TAG> autonomy_state = autonomy_puppet }（变为傀儡）；
     傀儡化后，签约入口自动灰掉（签约要求目标不是傀儡）——傀儡化是链末收尾。
2) 「换政府」POR_flip_<TAG> 的情报网门槛：由「首都州 ≥ 50」改为「全国 ≥ 50」
   （network_strength = { target = <TAG> value > 49 }，不限定州）。
3) 现在整条链的顺序（与你的口径一致，可按需跳步/回头）：
     ① 开窗（50 PP，365 天；关系 > 39）
     ② 改善关系 → 签约（定额 25 PP 关系>59 且总工厂>39 / 比例 50 PP 关系>79；先拿第一份）
     ③ 换政府（75 PP，全国情报网 > 49，一次；把对方执政党换成你的意识形态、取消选举）
     ④ 再签约（第二份用第二档：定额 5/6/2 或比例 21%/39%/15%；两份封顶）
     ⑤ 傀儡化（50 PP，条件见上）收尾
   —— 傀儡化放在最后一步（用户确认），签约仍要求目标非傀儡。
4) 构建脚本与生成器路径改到本目录 mod\prism_protocol（纯 ASCII，本地测试用）；
   descriptor / 外层 prism_protocol.mod 版本 0.6.0、名称「Prism Protocol 本地测试」。
   创意工坊副本仍是 0.5.3，需要重新上传才会更新。
5) 闪退排查（20:33 那次）结论：无崩溃转储、无 WER 应用错误记录；error.log 22 MB 中
   242,710 条是引擎的 AI deploy_air_wing_command 刷屏（与 mod 无关），0 条 POR_/PRISM_ 报错。

============================================================
〇、v0.5.3 改动：启动窗口日期改为 1937.1.1 之后
============================================================
· 决议「启动棱镜协议窗口」的 available 由 date > 1939.1.1 改为 date > 1937.1.1；
  其余条件（已建成情报机构、萨拉查执政、fire_only_once 只可一次）不变；
  国策跳过的删除保持 v0.5.2 的状态（决议只写旗帜，不碰任何原版国策）。
· 决议说明文案同步改写为「1937 年 1 月 1 日之后……」。
· 其他一律未动（1.20 基线、VNR 依赖、22 枚国策、BOP、十字路口、工厂共享、推条、军事互斥）。

============================================================
〇、v0.5.2 改动（窗口日期已由 v0.5.3 再改为 1937.1.1）：删除国策跳过
============================================================
1) 决议「启动棱镜协议窗口」（POR_prism_protocol_trigger）的 available：
   把 v0.5.1 误改的 has_completed_focus = POR_the_capital_of_espionage 换回日期条件，
   并翻转为 date > 1939.1.1（原 date < 1936.2.1）。
   其余条件保持：已建成情报机构、萨拉查执政、fire_only_once（只可一次）。
2) 删除国策跳过逻辑（三处一起删干净）：
   · 决议 complete_effect 里调用 POR_prism_fast_forward 的 if 块；
   · on_actions 里的 on_monthly_POR 月度兜底（整个块删掉，本文件只剩 on_daily_POR 的两条 tick）；
   · scripted_effects 里的 POR_prism_fast_forward（含 4 次 complete_national_focus）。
   现在点窗口只写旗帜 POR_prism_unlocked，不碰任何原版国策；要走到「棱镜协议」必须自己完成
   「间谍之都」（其 available 要求：持有里斯本、和平、有大国与 ENG 或 GER 交战——1.20 用
   any_collection_element = game:all_majors 判定，即通常在大战爆发后）。
3) 决议文案改写：「1939 年 1 月 1 日之后、萨拉查执政且已建成情报机构时可点……不再自动补全任何原版国策」。
4) 其余一律未动（国策树、BOP、十字路口、工厂共享、推条、1.20 基线、VNR 依赖）。

============================================================
〇、v0.5.1 改动（作废，被 v0.5.2 取代）：启动窗口曾改为「已完成间谍之都」
============================================================
1) 决议「启动棱镜协议窗口」（POR_prism_protocol_trigger）的 available：
   去掉 date < 1936.2.1，改为 has_completed_focus = POR_the_capital_of_espionage。
   其余条件不变：已建成情报机构、萨拉查执政；仍然 fire_only_once（只可一次）。
2) 连带后果（请确认这是你要的节奏）：
   · 「间谍之都」自身要求：持有里斯本、葡萄牙处于和平、且有大国正在与英国或德国交战
     （1.20 原文用 any_collection_element = game:all_majors 判定）。正常流程下要到大战爆发后才点得出来，
     也就是棱镜协议的解锁时点从「1936 年 1 月」推到了「1939 年之后」。
   · 原先靠窗口决议 / on_monthly_POR 自动补全原版前置链（POR_prism_fast_forward）的逻辑，
     在新条件下永远不会触发（旗帜只会在间谍之都完成后才写入），属于死代码；本版保留未删，
     需要的话我可以清掉。
3) 决议说明文案已改写，并在游戏内提示了上面这条时点变化。
4) 如果你想保留「1936 年初就能开窗」的早期路线，有两条改法可选：
   · 条件写成 OR：已完成间谍之都 或 date < 1936.2.1（早期窗口与后期窗口并存）；
   · 或者保留自动补全链：窗口条件放宽为「已完成新国家体制」，由脚本把原版链补到间谍之都。

============================================================
〇、v0.5.0 改动：兼容 1.20
============================================================
1) 游戏本体已更新到 1.20.2.1；本 mod 的 supported_version 由 1.19.* 改为 1.20.*，
   descriptor 与外层 .mod 同步。
2) 国策树基线换成 1.20.2.1 的原版 common/national_focus/portugal.txt：
   · 构建脚本不再用冻结的 1.19 备份，改为直接取当前安装的游戏文件（取不到才回落备份），
     换游戏版本后重跑 _build_mod_v030.py 即自动对齐；
   · 1.20 与 1.19 的葡萄牙树 focus id 完全一致，差异只在原版触发器写法
     （any_country → any_allied_country / any_subject_country / any_country_of /
      any_country_with_original_tag / any_collection_element + collection = game:all_majors），
     这些是 1.20 才有的触发器，旧的 1.19 副本在 1.20 上会报错——所以必须换基线；
   · 锚点位置未变：「间谍之都」仍在绝对格 (49,4)，棱镜树仍占列 43~51、行 11~20，与原版零重叠。
3) 对着 1.20.2.1 复核了全部外部引用，均存在：
   精神 POR_the_capital_of_espionage、角色 POR_antonio_de_oliveira_salazar、
   22 枚国策图标、决议 / 分类 / 事件 / 阵营图标、阵营 manifest 与 goals、
   on_daily_POR / on_monthly_POR 钩子、has_dlc = "La Resistance"；
   本 mod 自定义 id 与 1.20 原版零冲突。
4) 修掉一个 1.20 上才暴露的图标问题：比例档精神用的 picture = generic_trade 在 1.20 没有对应
   idea 精灵（只有 GFX_goal_generic_trade 与分类图标）→ 改为 generic_foreign_capital。
5) 修正项 / 触发器复核：production_cost_max_<NavalEquipment> 族、country_resource_steel / _aluminium、
   max_fuel_factor、has_stability、has_decision、network_strength、num_of_factories 等在 1.20 文档或
   原版用例中均在；VNR v3.6 本就声明 1.20.*，海军键与 v3.6 文件一致。
6) 8.14 生成器改读 1.20 的 country_tags / history（438 个 tag，1936 工厂数与 1.19.3 实测相同：
   ENG 32/14/19、GER 35/28/10、USA 129/10/22、ITA 21/20/15、BRA 17/3/2、POR 12/2/3）。

============================================================
〇、v0.4.2 改动：定额代偿统一为固定值
============================================================
1) 第一份定额协定，对方永久承受：工业产出 -5%（industrial_capacity_factory = -0.05）、
   建造速度 -5%（production_speed_buildings_factor = -0.05）。
2) 第二份定额协定，对方永久承受：稳定度 -10%（stability_factor = -0.10）。
3) 不再按对方 1936 工厂数折算代偿——所有 tag 的两档代偿完全一致（生成器里 FIXED_1 / FIXED_2 两行常量，
   改数值只需改这两行再重跑 tools/gen_pact_sharing.py）。
4) 审计表 documentation/POR_pact_factories.csv 去掉代偿列（已无逐 tag 差异），
   本地化文案改为「第一份工业产出 -5%、建造速度 -5%；第二份稳定度 -10%」。
5) 离岸产能交付不变：每次签约仍是三种工厂各 1 座；比例档不变。

============================================================
〇、v0.4.1 改动（上一版）：定额协定拿到的地图外工厂减到三种各 1 座
============================================================
1) 定额签约的离岸产能：三种工厂各 1 座（民用 1 / 军用 1 / 船坞 1），
   第一份与第二份同额（原来第一份 8 / 10 / 3、第二份 5 / 6 / 2）。
2) 代偿同步按新当量重算：当量 = 1 + 1 + 0.8×1 = 2.8，
   industrial_capacity_factory = -(2.8 ÷ 对方总工厂数)；建造速度惩罚按当量同比缩放为 -1%
   （原 20.4 当量配 -8%）。例：GER（73 座）→ 产出 -3.8%；USA（161 座）→ -1.7%；BRA（22 座）→ -7.0%。
3) 代偿基数加了下限：1936 工业不足 40 座的 tag 一律按 40 座折算（定额档本来就要对方 > 39 座才能签），
   避免「1936 只有 1 座工厂、后来长大再签约」时背上 2.8÷1 = 280% 的离谱代偿。
4) 比例档不变（仍是按对方 1936 工业换算的座数：35% / 65% / 25%，第二份 21% / 39% / 15%）。
5) 审计表 documentation/POR_pact_factories.csv 与本地化文案同步更新（决议描述写明「三种工厂各 1 座」）。

============================================================
〇、v0.4.0 改动（上一版）
============================================================
1) 平衡条一出现就能调：推条决议的 available 不再要求 POR_prism_unlocked 旗标，
   只要求平衡条存在（power_balance_value 触发器）。旗标只留在 visible 里
   （正常流程里它在平衡条出现之前必然已写入）。
2) 推条改成「定时决议」：days_remove = 15 + days_re_enable = 15，没有 fire_only_once。
   · 点击后按钮保持可见并显示 15 天倒计时（不再像纯冷却那样被引擎直接隐藏）；
   · 到期自动结束，可以再次点击；
   · 取消不解锁：cancel_effect 留空，防止提前取消绕过 15 天。
3) 不再依赖单一触发框架 / 单一入口：
   · 框架：定时（days_remove）与冷却（days_re_enable）两套并用，都对齐到 15 天；
   · 锁：POR_prism_push_locked 旗标 + POR_prism_push_days_left 计数器，由两条路径清除——
     定时决议到期时的 remove_effect（引擎保证）与 on_daily_POR 的每日递减（兜底）；
   · 入口：平衡条窗口（POR_bop_category）与主决议面板（POR_prism_category）各有一对推条决议，
     用 has_decision 互锁并共享同一把 15 天锁，不会重复推；
   · 实现：四个决议共用脚本效果 POR_prism_push_left_effect / POR_prism_push_right_effect。
4) 军事左右支互斥（14 枚国策）：
   · 军工优先 ↔ 民转军 两枚入口互相 mutually_exclusive（界面上出一对红叉）；
   · 左支 7 枚全部加 available 守卫 NOT = { has_completed_focus = POR_prism_civil_to_military }，
     右支 7 枚全部加 NOT = { has_completed_focus = POR_prism_arms_first }；
   · 任一侧完成入口后，另一侧整条线永久不可点——即使之后把平衡条推过中线也不再解锁；
   · 两侧入口原有的条值门槛（≤ -0.20 / ≥ +0.20）与「入口之后不再判条」保持不变。
5) 自测要点：点一次推条 → 按钮变成带倒计时的进行中决议；第 16 天可再点；
   同一时间另一个入口与另一个方向都不可点；走完左支任一国策后，右支 7 枚全灰且入口带红叉。

============================================================
〇、v0.3.1 修复（上一版）
============================================================
1) 推条决议冷却 30 天 → 15 天，消耗 25 → 15 政治点（v0.3.0 本来就不是一次性的：
   没有 fire_only_once，complete_effect 每次点都会执行；只是 30 天冷却 + 25 点消耗
   叠加「不稳定共和国」-50% 政治点获取，短局里看起来像只能点一次）。
2) 修复 error.log 实报的两个失效项（你 22:08 那局的日志）：
   · fuel_capacity_factor 不是合法修正项（1.19.3 与 1.20.2.1 都没有）→ 改为 max_fuel_factor
     （原版 _economic.txt 用例；十字路口四枚精神的「燃油储量」行之前被引擎静默丢弃）。
   · stability < 1.0 不是合法触发器 → 改为 has_stability < 1.0
     （文档 has_stability；原版 BOP/ETH 先例；此前每日稳定度 tick 的 if-limit 永远为假，
      8.13 的每日稳定度曲线完全没跑）。

============================================================
一、必装前置：原版海军重置（VNR）
============================================================
本 mod 的海军设定完全建立在 VNR 上，descriptor 里已写死：
    dependencies = { "原版海军重置" }
不装 VNR 时，请勿启用本 mod：阵营、国策、平衡条、工业决议仍能跑，但端点精神里的
ship_hull_* / screen_ship / capital_ship / light_cruiser / submarine 键在
原版舰体框架下会落空或部分失效，长矛侧 / 盾牌侧的海军分流不成立。

已核（对照本机 VNR v3.6「The Longest Day」、workshop 2993772482）：
  · 五大舰体 archetype 原名保留：ship_hull_light / cruiser / heavy / carrier / submarine
  · 舰种键：type = screen_ship / capital_ship / carrier / submarine
  · alias：ship_hull_light → destroyer，ship_hull_cruiser → light_cruiser
  · VNR 自己的学说里就用 light_cruiser、screen_ship、submarine 作 equipment_bonus 键
  · 用到的全部国家级修正项都能在 1.20.2.1 修正项文档或 VNR 文件里找到用例
    （唯一例外 production_cost_max_ship_hull_light，只有修正项族
     production_cost_max_<NavalEquipment> 的文档口径，属实测项，见下）

两条环境提醒（实测前请先看）：
  1) 版本已对齐：本机游戏现在是 1.20.2.1（Operation Postern v1.20.2.1），VNR v3.6 声明 1.20.*，
     本 mod 的 supported_version 也改成了 1.20.*。若把游戏退回 1.19.x，本 mod 不能用
     （国策树基线取自 1.20 原版文件，用到 any_country_of / any_collection_element 等 1.20 才有的触发器）。
     VNR 的 .mod 还声明了 RT56 / Last Stand 等依赖，启动器提示缺失依赖时需要一并勾上。
  2) VNR v3.6 的 defines（common/defines/VNR_naval_defines.lua）与文档 5.2 引用的
     v3.5 数值有漂移：BASE_POSITIONING = 0.8（v3.5 记的是 0.70），
     MAX_POSITIONING_PENALTY_FROM_HIGHER_SHIP_RATIO = 1.5（记的是 2.0），
     MAX_POSITIONING_PENALTY_FOR_NEWLY_JOINED_SHIPS = 0.5（记的是 1.0）。
     长矛侧 positioning = 3.5 是按最坏情况反推的，v3.6 下需要约 0.2+1.5+0.15+0.5=2.35
     即可补满，3.5 仍然够用（是否会被引擎先封顶再相加，需战斗界面的阵位显示实测）。

============================================================
二、v0.3.0 做了什么（在 v0.2.0 之上加第二批：8.13 十字路口 + 8.14 工厂共享）
============================================================
1) 国策树从 20 枚加到 22 枚
   新增（8.1 工业线）：
     十字路口   POR_prism_crossroads        14 天 / cost 2，挂在「棱镜协议」左下（绝对格 43,12）
                完成：立刻 +200 政治点，写入 POR_crossroads_ready
     工厂共享   POR_prism_factory_sharing   35 天 / cost 5，挂在「十字路口」正下方（绝对格 43,13）
                完成：写入 POR_factory_sharing_ready，并把变量 POR_pact_count 置 0
   位置：整棵树现在占绝对列 43~51、行 11~20，仍与原版树（行 0~9）零重叠。
   未实装：渗透巴西、伊比利亚的七色光芒、七色光的终点（槽位已预留：列 53 / 55）。

2) 8.13 十字路口的选择（工业循环）
   · 决议分类「十字路口 · 工业循环」（POR_prism_industry，十字路口完成后可见），两条决议：
       A 环 POR_crossroads_cash_out   cost 0    → 立刻 +150 政治点，90 天重罚 bust，之后 45 天回血 recovery
       B 环 POR_crossroads_burst      cost 200  → 90 天爆发 boom，之后 45 天反噬 aftermath
   · 四枚状态精神（数值照 8.13 表 30 原值）：
       boom      生产效率上限 +30%／工厂与船坞产出 +25%／建造 +40%／改装 +50%／消费品 -80%／燃油储量 +40%／钢 +20 铝 +10
       aftermath 生产效率上限 -6%／产出 -5%／建造 -8%／改装 -10%／消费品 +16%／燃油 -8%
       bust      生产效率上限 -20%／产出 -15%／建造 -20%／改装 -25%／消费品 +60%／燃油 -25%
       recovery  生产效率上限 +8%／产出 +6%／建造 +8%／改装 +10%／消费品 -24%／燃油 +10%
   · 时间链：决议挂 90 天定时精神 + 延迟 90 天的国家事件（POR_crossroads.1 / .2），
     事件到点再挂 45 天的后续精神，到第 135 天四枚全摘、days_re_enable = 135 同时到期。
   · 互斥：available 要求四枚精神都不在身（本轮二选一 + 防连点），没有永久旗标，跨轮可重选。
   · 每日稳定度（on_daily_POR → POR_crossroads_stability_tick）：
       boom 每日 +3%（稳定度 < 100% 时）／aftermath -0.5%／bust -1.0%／recovery +0.4%。
   · 事件文件：events/PRISM_crossroads_events.txt（namespace POR_crossroads）。
   · ai_will_do 暂为 0（AI 尚无这套系统的计划表，见第九章）。

3) 8.14 工厂共享协定（逐 tag 生成）
   · 决议分类「工厂共享协定」（POR_prism_sharing，工厂共享完成后可见）。
   · 生成器 tools/gen_pact_sharing.py 读本机 1.20.2.1 的 country_tags / history，
     对 438 个 tag（全部静态国 + D01~D99 动态 tag，排除 POR）各生成 4 条决议 + 4 枚精神：
       POR_share_<TAG>       开窗：50 政治点，持续 365 天（days_remove），冷却 365 天；
                             期间挂决策修正 operation_outcome +0.25 / operation_cost -0.20；
                             可用：目标存在、不是你的傀儡、关系 > 39
       POR_flip_<TAG>        换政府：75 政治点，每目标一次；需窗口开启中（has_decision）、
                             情报网在该国 ≥ 50（有首都的国家按首都州判，无首都数据的按全国判）、
                             目标不是你的傀儡
                             效果：目标 set_politics = { ruling_party = ROOT elections_allowed = no }
       POR_pact_fixed_<TAG>  定额签约：25 政治点；需窗口、关系 > 59、目标 num_of_factories > 39、
                             POR_pact_count < 2
                             每签一份：三种工厂各 1 座离岸工厂（民用 1 / 军用 1 / 船坞 1，
                             add_offsite_building level = 1 各一次；v0.4.1 起，原为 8 / 10 / 3 与第二份 5 / 6 / 2），
                             并给目标挂代偿精神（v0.4.2 起统一：第一份工业产出 -5% + 建造速度 -5%，第二份稳定度 -10%）；永久不可撤
       POR_pact_ratio_<TAG>  比例签约：50 政治点；需窗口、关系 > 79、POR_pact_count < 2
                             挂精神直接拿工厂座数（见下「口径修正」），并对目标额外贸易 +75%
   · 逐 tag 精神（common/ideas/PRISM_sharing_ideas.txt）全部是 targeted_modifier = { tag = <TAG> … }。
   · 本地化：localisation/simp_chinese/PRISM_sharing_l_simp_chinese.yml（7010 条，标题里带
     [<TAG>.GetNameDef]，定额决议文案写明「三种工厂各 1 座」与两档代偿）。
   · 审计数据表：documentation/POR_pact_factories.csv
     （tag、1936 民/军/船坞、合计、首都州、比例档两份座数、是否兜底）。
     1936 数据取自 history/states（排除 1939.1.1 日期块）：POR 12/2/3、ENG 32/14/19、
     GER 35/28/10、USA 129/10/22、ITA 21/20/15、BRA 17/3/2、FRA 35/8/11、JAP 26/16/15。

4) 接口核验（文档 8.14.4 的四件事，对照本机 1.20.2.1 原版文件）
   ① 量纲：三个 donations 修正是 **Flat 座数**（HOI4 Wiki 修正项表：
      「industrial_factory_donations / Amount of civilian factories donated / Flat」，
      论坛实证 +1 即真实 +1 座工厂），不是百分比也不是小数。
      → 比例档不能写 35/65/25，也不能写 0.35；已按目标 1936 工厂数换算成整数座数逐 tag 写死：
        第一份 floor(民×35%) / floor(军×65%) / floor(船坞×25%)；
        第二份 floor(民×21%) / floor(军×39%) / floor(船坞×15%)。
        例：ENG → 11/9/4，第二份 6/5/2；GER → 12/18/2；USA → 45/6/5。
        没有 1936 工业数据的 351 个 tag（可释放国 / D01~D99）按定额第一份 8/10/3 当量兜底。
        副作用：座数是死数，对方后来扩张不会变多——与文档 8.14.2「按对方工业实时结算」不同，
        需要改文档表述（见第六节）。
   ② extra_trade_to_target_factor：存在、Percentual（0.75 = +75%），按文档写在葡萄牙的
      targeted_modifier 里指向目标。方向若反了（只给对方加贸易），表现为该字段无效，实测时留意。
   ③ set_politics = { ruling_party = ROOT } 原版有直接先例（chile.txt:6813、italy.txt:21884），
      按文档原样使用，不再退化成按意识形态分支。
   ④ add_offsite_building 存在且 level > 1 可用（原版 WUW_Hungary 用 level = 2），
      num_of_factories 触发器存在（「可用工厂数」）→ 定额档不需要降级为百分比写法。
   另外三处对文档骨架的修正：
     · has_active_decision 不存在（1.19.3 与 1.20.2.1 的触发器文档与全文检索都没有），
       改成 has_decision（原版 ETH/BUL/ENG 大量用例，语义为「该国正在执行该决议」）。
     · targeted_modifier 的语法是平铺：targeted_modifier = { tag = ENG 键 = 值 … }，
       文档骨架里嵌套的 modifier = { … } 会被当成未知键；已按原版 indonesia.txt / GER.txt 写法平铺。
     · 决议图标：v0.2 的决议用了 generic_political_actions（那是分类图标名）；
       v0.3 全部换成真实存在的 decision 图标（generic_operation / generic_political_discourse /
       generic_intelligence_operation / generic_construction / generic_industry 等），
       两个新分类用 GFX_decision_category_generic_industry / _generic_economy。

5) v0.2.0 的内容保持原样（国策树前 20 枚、七档权力平衡条、两枚端点海军精神、VNR 依赖等），
   详见下节与代码注释。

============================================================
三、v0.2.0 既有内容摘要
============================================================
· 国策树主干 3：棱镜协议 → 棱镜已擦净 → 国防白皮书；政治线 3：中立宪章 → 战略评估 → 路线抉择；
  军事左支 7：军工优先 → 机动战理论 → 装甲集群 → 深度作战 → 装甲流水线 → 闪电战 → 全面进攻；
  军事右支 7：民转军 → 要塞学说 → 纵深防御 → 全民皆兵 → 步兵标准化 → 铁壁 → 绝对安全。
· 权力平衡条 POR_spear_vs_shield（七档）＋档位精神 POR_band_L3…R3；装备造价与封锁自
  「国防白皮书」起生效；右端点带编制冻结 + 宣战封锁，配「紧急释宪」。
· 两条推条决议（v0.4.0 起：定时 15 天、15 政治点；平衡条窗口与主决议面板各有一对入口，共享 15 天锁）；端点海军 / 潜艇设定在
  POR_spear_extreme_idea / POR_shield_extreme_idea 里（VNR 键）。
· 修复 v0.1 的 on_actions 缺外壳报错（"Unexpected token: on_monthly_POR"）。

============================================================
四、本版仍为过渡数值 / 未验证的部分
============================================================
· 8.13：数值全按文档；ai_will_do = 0（文档给过 8 / 15，但 AI 尚无此系统的计划表）；
  四条决议的精神互斥与 days_re_enable 的边界依赖引擎对「定时精神 + 冷却」的处理，
  实测时重点看：第 90 天事件是否准点挂出 aftermath / recovery、第 135 天后两条是否同时重新可点。
· 8.14：定额代偿为统一值（第一份产出 -5% + 建造 -5%，第二份稳定度 -10%，v0.4.2 起）；比例档座数仍由 1936 工业算死；
  动态 tag 与无工业 tag 按 N = 40 兜底，比例档按 8/10/3 兜底。
  窗口决议的 modifier（operation_outcome / operation_cost）是否在 days_remove 期间持续生效需实测。
  换政府的情报网门槛：有首都数据的按首都州（state = <capital>），无首都数据的按全国
  （network_strength = { target = <TAG> value > 49 }）；文档原例是 ENG 的 state 126。
  两个 tracked 变量：POR_pact_count（0/1/2），在「工厂共享」国策完成时初始化为 0。
· v0.2 的过渡数值（政治线 / 军事中间节点精神、推条决议摩擦与 AI 权重）保持原样，见 README 旧版记录：
  中立宪章 drift_defence_factor 0.90；战略评估 特工槽 +1 / 情报网增长 +25% / 四系情报各 +10%；
  路线抉择 政治点 +10% / 稳定度 +5%；国防白皮书 陆军经验 +10% / 计划速度 +10%；
  军工优先、装甲流水线、闪电战、民转军、步兵标准化按 8.6 / 8.7 原值，其余为临时值；
  绝对安全 暂未做政变免疫 / 极端档解锁；推条决议固定 15 政治点 / 定时 15 天（v0.4.0 起；v0.3.1 为 15 点 / 15 天冷却，v0.3.0 为 25 点 / 30 天冷却）。

============================================================
五、自测流程（新开局选葡萄牙）
============================================================
A. 前置（同 v0.2）
1. 1937 年 1 月 1 日之后、建成情报机构且萨拉查执政时，点决议「启动棱镜协议窗口」
   （只可一次；不再自动补全任何原版国策）。
2. 自行走完原版链：新国家体制 → 支持西班牙国民军 → 葡萄牙军团 → 巩固政权 → 间谍之都
   （「间谍之都」自身要求：持有里斯本、处于和平、且有大国正在与英国或德国交战）。
   「间谍之都」完成后，「棱镜协议」国策才会亮起（其 prerequisite 指向间谍之都）。
3. 「棱镜协议」完成：建阵营、平衡条出现、「棱镜情报核心」替换「间谍之都」。
4. 「棱镜已擦净」→「国防白皮书」；推条决议把平衡条推到 ±0.20 以外，军事支线入口亮。
B. 8.13 十字路口
5. 点「十字路口」：立刻 +200 政治点，决议分类「十字路口 · 工业循环」出现。
6. 点 B 环（cost 200）：精神栏出现「十字路口 · 工业爆发」，两条决议同时消失。
   第 90 天应弹事件「十字路口 · 爆发结束」，换成「爆发反噬」45 天；第 135 天两条决议重新亮起。
7. 再点 A 环（cost 0，+150 政治点）：出现「工业重罚」90 天 → 事件「重罚结束」→「回血」45 天。
   中途想验证互斥：任一时点两条都应是灰的 / 不可点。
C. 8.14 工厂共享
8. 点「工厂共享」：决议分类「工厂共享协定」出现（默认只列当前存在的约 70 个国家）。
9. 对某个关系 > 39 的国家点「开启渗透窗口」（50 政治点）：该国多出 3 条决议
   （策动政权更迭 / 定额 / 比例），窗口持续 365 天。
10. 把关系拉到 > 59 且对方总工厂 > 39 → 可点「定额签约」：立刻多出离岸工厂
    （看生产界面工厂总数或建筑列表），对方精神栏出现「定额代偿」，你的精神栏出现
    对方的「定额代偿（第一份）」条目。
11. 关系 > 79 → 可点「比例签约」：精神栏出现「<国> · 工厂共享（比例）」，工厂数增加对应座数。
12. 签满两份后（POR_pact_count = 2）两类签约决议都变灰。
排查：error.log 里搜 POR_ / PRISM / POR_crossroads / POR_pact；若决议图标空白，
说明用到了不存在的 decision 图标名；若比例签约后工厂没变，优先量纲口径（见二.4 ①）。

============================================================
六、下一批与待改文档项
============================================================
· 文档待改（v2.11 候选）：
  ① 8.14.2 的「比例档实时结算」在引擎语义（Flat 座数）下不成立，应改为「按 1936 工业折算写死座数」，
     并删掉 8.14.4 第 1 条的百分比截图文案；打平点表（表 33）随 1.20.2.1 工厂数重算。
  ② 8.14.1 骨架里的 has_active_decision → has_decision；targeted_modifier 去嵌套。
  ③ 新增依赖声明：游玩棱镜协议需安装「原版海军重置」。
  ④ 1.20.2.1 的葡萄牙 1936 工业为 12 民 / 2 军 / 3 船坞（文档按 1.17 写的 14/8/2）。
· 下一批：渗透巴西（8.9）；再后：伊比利亚的七色光芒（8.10）与七色光的终点（8.15）；
  陆军 / 空军端点细项（4.2 / 4.3 / 6.2 / 6.3）；5.7 大后期（需覆盖 VNR 模块文件，放最后）。

============================================================
七、安装
============================================================
A) 直接把 prism_protocol_demo 文件夹放进：
   %USERPROFILE%\Documents\Paradox Interactive\Hearts of Iron IV\mod\
   （连同 prism_protocol_demo.mod 一起放进去）
B) 解压 prism_protocol_demo_v0.7.0.zip 到 mod 目录，启动器里勾选「Prism Protocol（棱镜协议 · 演示）」，
   并同时勾选「原版海军重置」以及它自己声明的依赖。
重新生成 8.14 的逐 tag 文本：在 mod 的上一级不需要动，直接跑 tools/gen_pact_sharing.py
（脚本顶部 G / MOD 两个路径按本机写死，换机器改这两行）。

军事线互斥（本轮新增）
- 两个入口国策「军工优先」(POR_prism_arms_first) 与「民转军」(POR_prism_civil_to_military) 二选一。
- 完成任一入口即置旗标：左支 POR_prism_route_spear / 右支 POR_prism_route_shield；
  另一侧入口的 available 立刻因 NOT 对应旗标 而失效，且不可再触发。
- 平衡条仍可继续推（决议照常生效），但不再能开启另一条军事线。
- 冲突兜底（控制台/旧存档把两条旗标同时写进来时）：左支优先，
  POR_prism_lock_military_route 会清掉右支旗标与右支七个精神，月度检查与入口完成时各调用一次。
