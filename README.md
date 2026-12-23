# Radar-HW-Agent

> **#嘉立创EDA AI生态热身赛** · AI Agent 赛道（Agent / Skill / Workflow）  
> 从自然语言需求到 **嘉立创 EDA 专业版自动布线 (`DRC=0`) → Sculta 纯代码水密 3D 外壳 → 33 帧动力学/抗倾覆校验 → 嘉立创 3D 免费券双板件自动打包** 的端到端硬件工程闭环。

![Radar Hero Render](cad/preview_final_hero_iso.png)

## 1. 解决什么痛点？
学生创客与开源硬件开发者做一台完整的 AI 桌面机器人，往往卡在 **EDA、3D 结构、力学验证、免费打样规则** 四段割裂的流程里。本项目把完整工程实践固化为可复用 **Agent Skill + 自动化校验脚本**，并以 **¥65 级极简黑镜双轴 AI 桌面机器人 `Radar`** 作为端到端验收样机。

## 2. 核心架构与能力
- **EDA 自动化层（对接 `lceda-pro` / `easyeda-agent`）**：自动创建 `60.0 × 44.0 mm` 圆角板框、4×`M2.5` 安装孔、`PWR_Class 22mil` 电源规则类、SMD 接地扇孔、官方自动布线、双面 `GND` 铺铜、Wi-Fi 天线净空区、权威 **`DRC = 0` 违规**，直出 14 层可免费打样 Gerber 包。
- **参数化水密 CAD 层（`sculta` 纯 Rust 无头引擎）**：生成极简黑镜外壳与外置下巴圆弧 U 型铰链（Clevis Yoke），通过 `7/7` 机械连接同轴度校验（含 `M2/M2.5` 螺柱、舵机耳孔、一字舵盘防滑嵌槽、`USB-C Z=24.6mm`）。
- **动力学与协调性校验层**：基于 `cad/motion_profiles.json` 执行 5 组余弦缓动动作曲线核算（扭矩安全系数 `≥ 18.2x`、抗倾覆安全系数 `≥ 4.4x`、`5V` 电流预算 `1360 / 2000 mA`）及 **33 帧连续轨迹全零件零穿模扫掠**。
- **嘉立创 3D 打印免费券合规模板**：自动压进 **`≤ 2 文件`、`67.83 cm³ ≤ 70 cm³`、`≤ 10×10×10 cm`、最小壁厚/双头圆锥收腰细颈 `≥ Ø1.55 mm`、零穿腔** 的双板件 STL。
- **可复用经验 Skill**：见 [skills/sculta-jlc-hardware-pitfalls/SKILL.md](skills/sculta-jlc-hardware-pitfalls/SKILL.md)。

## 3. 目标验收清单
- [x] `Gerber_Ditto_Pro_V2_60x44mm.zip` 含完整 14 项生产层与钻孔文件
- [x] `LCSC_BOM_Import_Ditto_Pro_V2.csv` 含 11 个已核验立创 `Cxxxxxx` 官方编号
- [x] `ditto_pro_v2_assembly.sculta` 全 9 件水密流形 (`WT=ok, NM=0, B=0`)、零穿模、零浮壳
- [x] 5 组动作曲线 + 33 帧连续扫掠全绿通过（扭矩/抗倾覆/供电裕度达标）
- [x] 双板件免费券 STL (`JLC_Free_1of2_Base_Lid.stl` + `JLC_Free_2of2_Head_Neck_Btn.stl`) 全指标合规
- [x] 1.5mm 黑镜亚克力面板 DXF (`60.0×42.0 mm, R9.0`) 闭合轮廓校验通过
- [x] 配套桌面展示底座与理线槽 (`cad/Radar_Display_Dock_20RMB_Free.stl`) 水密导出通过
- [x] AI 接入嘉立创 EDA 全流程实录 ([docs/06_AI_EDA_DEVELOPMENT_LOG.md](docs/06_AI_EDA_DEVELOPMENT_LOG.md)) 与多模型兼容验证记录 ([docs/07_MULTI_MODEL_VERIFICATION.md](docs/07_MULTI_MODEL_VERIFICATION.md))
- [ ] 实物焊装测试与演示视频补录（外壳已 3D 打印完成，考完试装机后持续提交更新）

## 4. 一键运行 5 个自动化测试用例

```bash
python tests/run_all_tests.py
```

| 用例 | 检查内容 |
| :--- | :--- |
| `test_1_gerber_and_bom_integrity` | 校验 Gerber ZIP 完整性（GTL/GBL/GTO/GTS/GKO/DRL 等）与 LCSC `Cxxxxxx` BOM 字段合法性 |
| `test_2_acrylic_dxf_closed_contour` | 校验黑镜亚克力 DXF 单位（`mm`）、闭合 `4 LINE + 4 ARC` 实体与 `60×42 mm` 外廓 |
| `test_3_motion_dynamics_report` | 校验 `motion_profiles.json` 与 `motion_dynamics_report.json`（33/33 帧、扭矩/抗倾覆/电流全达标） |
| `test_4_jlc_free_coupon_stls` | 解析二进制 STL 头部三角形数与精确包围盒，断言 `≤2 文件`、`≤10×10×10 cm`、非空水密 |
| `test_5_display_dock_stl_and_eda_svgs` | 校验桌面展示底座 STL (`92×80×16 mm`) 水密几何与嘉立创 EDA 实时原理图/布线 SVG 完整性 |

## 5. 目录结构
- `eda/`：规格网表、Gerber 压缩包、立创 BOM CSV、实时原理图与布线 SVG
- `cad/`：Sculta 源码、校验脚本、动作曲线表、免费券双板件 STL、亚克力 DXF 与渲染图
- `skills/`：沉淀的 AI Agent 硬件工程避坑 Skill
- `tests/`：可一键运行的 4 项自动化回归测试
- `docs/`：PRD/BOM、原理解析、3D 打印与装机指南

## 6. 开源协议
MIT License
