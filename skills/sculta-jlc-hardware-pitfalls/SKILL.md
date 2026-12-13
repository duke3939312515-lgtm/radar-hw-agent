---
name: sculta-jlc-hardware-pitfalls
description: Use when designing or exporting 3D enclosures with sculta (WASM CAD), preparing JLCPCB 3D-printing free-coupon STL packs, ordering black-mirror acrylic faceplates, routing PCBs with easyeda-agent, or assembling/soldering ESP32-S3 hardware on Windows PowerShell 5.1. Captures verified pitfalls and root-cause fixes from Ditto-Pro V2.
---

# Sculta / 嘉立创 3D 打印 / EasyEDA Pro / 硬件装配避坑清单

以下经验均来自 Ditto-Pro V2 实战踩坑与根因修复，遇到对应场景**先对照自检，禁止跳过验证**。

## 1. Sculta (`sculta-3d` WASM) 语法与几何防坑
- **注释语法**：Sculta-Pipe 只认 **`#`** 注释，禁止用 `//` 或在符号位置混入中文全角标点（如 `—`）。
- **导出变量命名**：以 `_` 开头的变量是私有局部变量（如 `_export_part = ...`），**不会被导出**，CLI 会静默导出上一个公开变量导致多个分件文件大小完全相同！导出分件务必用无下划线变量名（如 `export_part = ...`），并校验每个导出文件的字节数是否互不相同。
- **避免 `NMV=1` 非流形顶点**：四边加强筋/定位框角对角恰好点接触会产生 `non-manifold vertex (NMV=1)`。水平筋两端须向外**重叠搭接一个壁厚**（例如加宽 `+2.2~2.4 mm`）。
- **必须开启 `--strict --critique --scene`**：只检查 `WT=ok` 或 `bbox` 高度会漏掉零件间穿模（`PART_INTERSECTION`）与浮壳（`FLOATING_SHELL`）。每次交付前必须保证 **`0 PART_INTERSECTION`、`0 FLOATING_SHELL`、`NM=0`、`B=0`**。
- **必做「背面 / 仰视特写渲染」**：合并水口/连杆后，只看正等轴测图极易漏掉**水平销子穿进内腔或中空孔**的 Bug！必须单独渲染 `rot(180, 0, 0)` 仰视图并用 `read_file` 目视确认 **0 穿出**；连杆两端仅咬进外壁 **`0.8 mm`** 即可。

## 2. 机械装配、连接性与动态协调校验门禁
交付任何可动/可装 3D 外壳前，必须逐项通过 **3 道门禁**：
1. **7 项连接同轴度清单**（缺一项打印出来都装不上）：
   - 底盖沉头孔 ↔ 底座螺柱（避开 PCB 铜柱，禁止同位置重叠）；
   - 底盖 PCB 铜柱 ↔ 实板 `PCB1` 四角安装孔（从真实 `dump.json` 读取坐标核对）；
   - 屏幕亚克力沉台 ↔ 面板尺寸（单边留 `0.2 mm`）；
   - 头壳内壁 **`M2` 后盖螺柱** + 屏幕四边定位框（后盖开了孔，前壳必做对应螺柱）；
   - 底座顶板 **舵机耳孔 (`MG90S` 间距 `27.6 mm`)** + 脖颈底面 **一字舵盘防滑嵌槽**（仅靠光轴圆孔会打滑空转）；
   - 俯仰摇臂 **舵盘咬合槽** + 同轴转轴孔；
   - 侧面 `USB-C` 开孔中心高度须按「`PCB_Z + 板厚 + 叠插开发板高度`」实算，不可凭感觉估。
2. **内部叠高数学核算**：先算清 `底盖 + 铜柱 + PCB + 叠插模块最高点 + 舵机本体高度 + 余量`，再定 `BASE_H`（例如 `PCB_Z=12 + 44P S3` 叠高后约 `28.1 mm`，留给水平 `MG90S` 至少需 `≥21 mm` → `BASE_H ≥ 56 mm`）。
3. **动态扫掠 + 动力学 + 协调时序**：
   - 双轴云台推荐**外置下巴圆弧铰链（Clevis Yoke）**，旋转铰耳做圆弧鼻端（`cyl` 居中于转轴），避免方形底角扫撞叉臂底板；
   - 用连续轨迹（30+ 中间帧）跑 `sculta --strict --critique --scene`，并核算 `MG90S` 扭矩裕度（≥5x）、硅胶脚垫支撑面**抗倾覆安全系数（≥4x）**、`5V` 双堵转电流预算；
   - 动作时序默认：眼神提前 `80 ms` 引导 → `AO3401A` (`GPIO14`) 提前 `30 ms` 上电建立力矩 → 余弦缓动 → 到位保持 **`420 ms`** 再物理断电静音。

## 3. 嘉立创 3D 打印免费券（X树脂）4 条硬规则 & 面罩避坑
免费券自动审核同时卡以下 4 条，打包前用脚本强制断言：
1. **文件数 ≤ 2 个**（用高达板件式细水口合并成 2 个单一闭合水密 `.stl`，确保 `0 FLOATING_SHELL`）；
2. **总体积 ≤ 70.0 cm³**（留余量目标 `≤ 68.5 cm³`；为 SLA 单独生成轻量版，将壳壁从 `2.6 mm` 调至 `1.8 mm`、头壳 `1.65 mm`，保留原厚壁 FDM 版）；
3. **单文件外包尺寸 ≤ 10.0 × 10.0 × 10.0 cm**（留余量目标 `≤ 9.8 cm`；平铺超宽时改用**垂直叠放** + 4 根角落细杆，底盖在下、底座在上，空隙留 `5.5~7.0 mm` 方便剪）；
4. **最小壁厚 / 连杆直径 ≥ 1.5 mm**：
   - 取消 `< 1.2 mm` 的浅沉槽/斜边薄唇/薄底膜（如 USB-C 薄唇、沉头孔、脚垫凹槽、斜角镜头环）；
   - 圆锥收腰徒手可掰断水口（`Ø2.5 mm` 刚性中杆 → 两端锥形收细）**最细脖子须 ≥ `Ø1.55 mm`**（水平圆销 `≥ Ø1.60 mm`），否则会被嘉立创判为「薄壁结构」拒券！
- **光学面罩禁区**：**绝不要用 3D 打印做屏幕透明前面罩**（`X树脂` 不透明，透明树脂也有层纹像毛玻璃）。必须用 **`1.5 mm` 茶黑/深灰半透亚克力**（嘉立创面板打印免费券传 `.dxf`，或淘宝直接按尺寸切割）。

## 4. EasyEDA Pro (`easyeda-agent`)、PowerShell 5.1 & 焊接避坑
- **PowerShell 5.1**：禁用 `&&` / `||`；一律用 **`npm.cmd`**；禁用 `>` 重定向存 JSON（会写入 UTF-16 BOM，改用 Python `encoding='utf-8'`）；CLI 内联 JSON 改用 `--patch-file` 或 Python `subprocess.run`。
- **`easyeda.exe` CLI 参数要点**：
  - `pcb move` 用 `--ids id1,id2`（不是 `--refs`）；
  - `pcb via` 用 `--diameter 24 --hole 12`（不是 `--outer`）；
  - `pcb drc` 的权威结论在 `result.passed` / `result.violations`；每次改铜或规则后必须走 **`pcb pour-rebuild → pcb save → doc reload → pcb drc`** 闭环。
- **热风枪 + 焊锡膏焊接避坑**：
  - 中间贴片（`NS4168`、`AO3401A`、`SS34`、`0805` 阻容）：正面点锡膏，热风枪 `280~300°C` 扫吹约 40 秒自动归位；
  - 黑色塑料排针/排母 & `PH2.0` 座：**严禁从正面拿热风枪直吹塑料底座**！翻到背面挤一条细锡膏线，用刀头/马蹄头电烙铁一划拖焊（8~10 秒一排），未用的 `NC` 空脚免焊。
