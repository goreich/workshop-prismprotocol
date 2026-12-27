棱镜协议 Demo（Prism Protocol Demo） v0.1.0-demo
适用：Hearts of Iron IV 1.19.*（本机 1.19.3.0）原版；不依赖 The Fire Rises。

为什么不对接 TFR
  TFR 的葡萄牙是 2020 年现代设定（总统马塞洛·雷贝洛·德索萨），没有萨拉查，
  也没有原版葡萄牙国策树；《棱镜协议》的前提（1936 年萨拉查政权、间谍之都）在 TFR 下不成立。
  本 demo 只借用 TFR: 旭日东升 的目录与写法（descriptor / 国策 / 决议 / 效果 / 本地化分层）。

安装（二选一）
A) 直接把 prism_protocol_demo 文件夹放进：
   %USERPROFILE%\Documents\Paradox Interactive\Hearts of Iron IV\mod\
   （也可连同 prism_protocol_demo.mod 一起放进去）
B) 解压 prism_protocol_demo.zip 到 mod 目录，启动器里勾选「Prism Protocol Demo（棱镜协议 演示）」。

演示内容
1. common/national_focus/portugal.txt = 原版 1.19 葡萄牙树 + 末尾插入 3 个演示国策：
   - PRISM_demo_protocol    挂在 POR_the_capital_of_espionage 正下方（x=0,y=1）
   - PRISM_demo_crossroads  +150 政治点 + 90 天工业爆发
   - PRISM_demo_shield      核心领土防御 +30% / 进攻 -10%
2. 决议分类「棱镜协议 · 演示」里有一个决议「启动棱镜协议窗口」：
   1936.2.1 之前、萨拉查执政、已有情报机构时可点（只可一次）。
3. common/on_actions/PRISM_demo_on_actions.txt：每月检查，若已点窗口决议且已完成
   「新国家体制」，调用 PRISM_demo_fast_forward 用 complete_national_focus 依次补全：
   支持西班牙国民军 -> 葡萄牙军团 -> 巩固政权 -> 间谍之都。
4. 补全后，跨越「间谍之都」的 prerequisite 即可点亮「棱镜协议（演示）」。

自测建议
- 新开局选葡萄牙，1 月内建情报机构 -> 点决议 -> 点「新国家体制」。
- 下个月初日志应出现 PRISM demo auto complete，原版四个前置国策被点亮。
- 若没有生效：查看 error.log，确认没有 common/national_focus/portugal.txt 的重复加载错误。
