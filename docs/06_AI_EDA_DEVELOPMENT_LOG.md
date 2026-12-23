# AI 接入嘉立创 EDA 专业版全流程开发实录（Ditto-Pro V2）

> **#嘉立创EDA AI生态热身赛** · 可核验过程证据文档  
> **运行环境**：Windows 11 + `嘉立创EDA(专业版) V4.1.105` + `easyeda-agent` + `Google Antigravity`

---

## 1. 接入链路与工程标识

- **工程名称**：`Ditto-Pro-V2`
- **工程 UUID**：`73b7534e4a55fe2f47d15da1236021ad3adc09fcfa67aac7aeda251599a77971`
- **实时原理图页**：`Schematic1`（ID: `83a07edbbd87f19c`）
- **实时 PCB 页**：`PCB1`（ID: `a318f2ccd2aee2ce`）

---

## 2. 5 步真实开发过程记录

### Step 1：结构化规格定义与引脚防冲突校验
- 由 AI Agent 先行生成机器可读规格文件 `eda/ditto_pro_v2_spec.json`：
  - **24 颗器件**、**37 条电气网络**、**10 个显式安全 NC 引脚**；
  - 关键工程决策：采用标准 44P `ESP32-S3-N16R8` + 分离式 18P `OV2640` 防止第三方一体板排针反接；引入 `AO3401A` 高侧 P-MOSFET（`GPIO14` 控制）物理切断 `5V_SERVO` 消除待机舵机电流声；物理隐私开关直接串联翠绿 LED。

### Step 2：实时器件摆放与 116 引脚正交连线
- 通过 `easyeda-agent` 驱动嘉立创 EDA 专业版完成 24 颗器件实时摆放并回读引脚真实坐标；
- 运行自动规划脚本生成 116 引脚正交走线表，写入 `Schematic1` 并绑定全部 11 颗已核验立创商城 `Cxxxxxx` 编号（见 `eda/LCSC_BOM_Import_Ditto_Pro_V2.csv`）；
- 导出实时原理图矢量快照：`eda/ditto_pro_v2_live_sch.svg`。

### Step 3：60×44 mm 圆角布局与规则类自动配置
- 同步原理图至 `PCB1`，将板框从初版压缩 37% 至 `60.0 × 44.0 mm`（`R3.5` 圆角 + `4 × M2.5` 定位孔）；
- 仅保留 8 颗大封装贴片（`NS4168 SOP-8`、`AO3401A SOT-23`、`SS34 SMA`、`0805` 阻容）集中于板中心区域，免 SMT 即可手焊；
- 自动配置 PCB 规则：
  - `PWR_Class`（`5V_IN` / `5V_SERVO` / `3V3`）主干线宽 **`22 mil`**（最小 `10 mil`）；
  - `U1 (NS4168)` 底部散热焊盘打 **`24/12 mil`** 接地导热过孔；
  - 右侧 Wi-Fi 天线区域设置全层禁铜区。

### Step 4：双层布线、双面铺铜与权威 DRC 闭环
- 完成 `37/37` 网络 **100% 布通**（`315` 条走线、`20` 个过孔）与顶底层 `GND` 铺铜（板边内缩 `16 mil`）；
- 执行完整闭环：`pcb pour-rebuild → pcb save → doc reload → pcb drc`；
- 最终权威 DRC 结果：**`passed: true`，`0` 项违规**（0 未连通、0 短路、0 间距违规、0 丝印压焊盘、0 悬空线头、0 天线侵入）；
- 导出布线验证矢量图：`eda/ditto_pro_v2_pcb_routed_verified.svg`。

### Step 5：生产文件交付与板壳协同回归测试
- 直出 14 层官方 `eda/Gerber_Ditto_Pro_V2_60x44mm.zip` 与 `eda/PickAndPlace_Ditto_Pro_V2.csv`；
- 联动纯 Rust 无头参数化 CAD 引擎 `sculta` 输出水密外壳、33 帧动态无穿模验证、1.5 mm 亚克力面罩 DXF 及配套桌面展示底座 `cad/Radar_Display_Dock_20RMB_Free.stl`；
- 全部产物通过 `python tests/run_all_tests.py` 一键回归验证（5/5 PASS）。
