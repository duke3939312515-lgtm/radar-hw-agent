# Stage 3：Ditto-Pro V2.0 极简黑镜双轴云台外壳 & 亚克力面板指南（Sculta 纯 Rust 实体 CAD）

> **建模引擎**：**Sculta 0.4.6 WASM**（纯 Rust 无头水密多面体 CAD，**未使用 Blender**）  
> **水密性校验**：全部 9 个装配体零件均通过 `--strict` 严苛校验（**`WT=ok`、`NM=0`、`B=0`**，零破面、零非流形边，可直接丢进拓竹 `Bambu Studio` / `OrcaSlicer` 切片）。

---

## 1. 渲染预览与工程图

- **四视图工程预览**：[preview_quad.png](../cad/preview_quad.png)
- **正面 & 等轴测成品渲染**：[preview_front.png](../cad/preview_front.png) / [preview_iso_neutral.png](../cad/preview_iso_neutral.png)
- **抬头 +40° / 低头 -20° 极限姿态渲染**：[preview_tilt_up_40deg.png](../cad/preview_tilt_up_40deg.png) / [preview_tilt_down_20deg.png](../cad/preview_tilt_down_20deg.png)
- **三视图线稿蓝图**：[blueprint_3view.svg](../cad/blueprint_3view.svg)
- **源码与校验脚本**：[ditto_pro_v2_assembly.sculta](../cad/ditto_pro_v2_assembly.sculta) / [verify_gimbal_sweep.py](../cad/verify_gimbal_sweep.py)

---

## 2. 双轴云台全行程零干涉自动校验结果（Rev 2.1 · `systematic-debugging` 根因修复版）

已升级 [verify_gimbal_sweep.py](../cad/verify_gimbal_sweep.py) 对全部 5 组极限姿态执行 Sculta `--strict --critique --scene` 全零件级碰撞检测：

| 姿态 | Pan (水平) | Tilt (俯仰) | 头部最低点净空 (距底座顶面 `Z=56mm`) | `lint` 警告数 | 判定 |
| :--- | :---: | :---: | :---: | :---: | :---: |
| 正中待机 (`neutral`) | `0°` | `0°` | **`15.00 mm`** | **`0`** | **PASS** |
| 最大抬头 (`tilt_up_40deg`) | `0°` | `+40°` | **`15.00 mm`** | **`0`** | **PASS** |
| 最大低头 (`tilt_down_20deg`) | `0°` | `-20°` | **`15.02 mm`** | **`0`** | **PASS** |
| 右转抬头极限 (`diag_right_up`) | `+90°` | `+40°` | **`15.00 mm`** | **`0`** | **PASS** |
| 左转低头极限 (`diag_left_down`) | `-90°` | `-20°` | **`15.02 mm`** | **`0`** | **PASS** |

*关键结构修复：`BASE_H` 增至 **`56.0 mm`**（为 `PCB1` + `44P ESP32-S3` + 顶部 `MG90S` 水平舵机预留完整 `25.3 mm` 净高）；改用**外置下巴圆弧 U 型铰链（Clevis Yoke）**，实现全行程 **0 穿模、0 浮壳、0 非流形边**。*

### 2B. 动态轨迹、动力学抗倾覆与眼-头-电协调性验收（Stage 3B）

已输出单一事实源动作表 [motion_profiles.json](../cad/motion_profiles.json)、联检脚本 [verify_motion_dynamics.py](../cad/verify_motion_dynamics.py)、报告 [motion_dynamics_report.json](../cad/motion_dynamics_report.json) 与 2×3 连环帧 [preview_motion_storyboard.png](../cad/preview_motion_storyboard.png)：

| 动作曲线 (`cosine_min_jerk`) | 峰值水平角速度 | 峰值俯仰角速度 | 舵机扭矩安全系数 (目标 ≥5x) | 抗倾覆安全系数 (目标 ≥4x) | 眼/电协调时序 |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `curious_peek`（好奇歪头看人） | `139.6 °/s` | `59.8 °/s` | **`41.0x`** | **`8.8x`** | **PASS** |
| `nod_happy`（开心连点两下头） | `0.0 °/s` | `228.5 °/s` | **`23.2x`** | **`4.5x`** | **PASS** |
| `music_beat_124bpm`（124 BPM 律动） | `142.8 °/s` | `110.3 °/s` | **`29.6x`** | **`6.1x`** | **PASS** |
| `study_reminder_wake`（`-16°→+30°` 柔和唤醒） | `110.0 °/s` | `133.8 °/s` | **`22.7x`** | **`4.4x`** | **PASS** |
| `full_envelope_sweep`（极限包络扫掠） | `108.7 °/s` | `145.0 °/s` | **`18.2x`** | **`4.6x`** | **PASS** |

- **33 帧连续轨迹全零件扫掠**：**`33 / 33 PASS`**（`0 PART_INTERSECTION`，`0 FLOATING_SHELL`）
- **5V 供电裕度**：双舵机同时堵转 + ESP32-S3/屏/功放 = **`1360 mA / 2000 mA`**（**PASS**）
- **默认协调时序**（直接供 Stage 4 固件复用）：眼神提前 **`80 ms`** 引导视线 → `GPIO14 (AO3401A)` 提前 **`30 ms`** 上电建立力矩 → 余弦缓动执行 → 到位后保持 **`420 ms`** 再物理断电静音。

---

## 3. 7/7 部件机械连接性核查（Rev 2.2 · 全部 PASS）

| # | 连接接口 | 状态 | 实测几何结构 |
| :-: | :--- | :---: | :--- |
| 1 | `base_body` ↔ `base_bottom_lid` | **PASS** | 四角 `(±32.5, ±25.5)` `M2.5` 沉头孔与底座螺柱同轴对齐 |
| 2 | `base_bottom_lid` ↔ `PCB1` | **PASS** | 4 根铜柱 `(±26.5, ±18.5)` 与 `PCB1` 安装孔 `0.00 mm` 同轴 |
| 3 | `head_front_shell` ↔ 黑镜亚克力 | **PASS** | `60.0×42.0×1.5 mm` 齐平嵌入 `60.4×42.4×1.6 mm` 沉台 |
| 4 | `head_front_shell` ↔ `head_back_cover` & 屏幕 | **PASS** | 头壳内补齐 **2 根同轴 M2 后盖螺柱** (`±22.0, Z=106.5`) + **`1.69" ST7789` 四边定位框**（`39.8×32.2 mm`） |
| 5 | `base_body` ↔ 水平 `MG90S` ↔ 脖颈 | **PASS** | 底座顶板补齐 **2×M2 沉头舵机耳孔** (`±13.8 mm`)；脖颈底面补齐 **`15.0×4.4 mm` 一字舵盘防滑嵌槽** |
| 6 | `gimbal_neck_yoke` ↔ 俯仰 `MG90S` ↔ 头部 | **PASS** | U 型右臂外侧补齐 **`4.4×10.5 mm` 舵盘防滑咬合槽** + 同轴 `Ø3.2 mm` 转轴孔 |
| 7 | `base_body` ↔ `PCB1` 侧面 `USB-C` | **PASS** | 对齐到 **`Z = 24.6 mm`** + 外扩 `16.5×11.0×1.8 mm` 阶梯沉槽，兼容市面粗头 Type-C 线 |

---

## 4. 嘉立创 3D 打印直接上传包 & 最终高清效果图

- **最终效果图**：[preview_final_hero_iso.png](../cad/preview_final_hero_iso.png) · [preview_final_quad.png](../cad/preview_final_quad.png) · [preview_front.png](../cad/preview_front.png) · [preview_back.png](../cad/preview_back.png) · [preview_motion_storyboard.png](../cad/preview_motion_storyboard.png)
- **嘉立创 3D 打印直接上传包（含全部 6 个已放平水密分件）**：
  - **推荐 `.STL` 压缩包（最通用）**：[JLC_3DPrint_Ditto_Pro_V2_STL_Pack.zip](../cad/JLC_3DPrint_Ditto_Pro_V2_STL_Pack.zip)（`82 KB`，6 件水密 `.stl`）
  - **工程 `.STEP` 压缩包（CNC/精密打样）**：[JLC_3DPrint_Ditto_Pro_V2_STEP_Pack.zip](../cad/JLC_3DPrint_Ditto_Pro_V2_STEP_Pack.zip)（`158 KB`，6 件 `.step`）
- **嘉立创 3D 打印推荐下单参数**：
  - 工艺材质：**光固化 SLA 9000R 树脂（白/黑，打磨细腻省事）** 或 **尼龙 PA12 / 黑色 HP-MJF（耐磨耐摔首选）**；自行拓竹打印选 **哑光炭黑 PLA Matte**（`0.20 mm` 层高、`15%` Gyroid 填充）。
  - 单位选择：**毫米 (`mm`)**，直接上传解压后的 6 个文件即可。

### 整机总装（用于查看结构 / 投递 MakerWorld）
- **`.3MF`（拓竹直开推荐）**：[ditto_pro_v2_full_assembly.3mf](../cad/ditto_pro_v2_full_assembly.3mf)
- **`.STEP`（CAD 二次修改）**：[ditto_pro_v2_full_assembly.step](../cad/ditto_pro_v2_full_assembly.step)
- **`.GLB`（网页 / 展示预览）**：[ditto_pro_v2_full_assembly.glb](../cad/ditto_pro_v2_full_assembly.glb)

### 分件清单（`cad/parts/`，导入切片软件无需旋转）

| 编号 | 零件名称 | `.STL` 文件 | `.STEP` 文件 | 用途说明 |
| :---: | :--- | :--- | :--- | :--- |
| `01` | 底座主壳 | [01_base_body.stl](../cad/parts/01_base_body.stl) | [01_base_body.step](../cad/parts/01_base_body.step) | 极简圆角机身，含 +20° 镜头口、绿灯孔、PTT 键孔、背部喇叭格栅、侧面 USB-C 与隐私开关孔 |
| `02` | 底座可拆底盖 | [02_base_bottom_lid.stl](../cad/parts/02_base_bottom_lid.stl) | [02_base_bottom_lid.step](../cad/parts/02_base_bottom_lid.step) | 集成 4 根 `M2.5` 主板铜柱位（`60×44 mm` `PCB1` 直锁）、4 个沉头螺丝孔与硅胶脚垫槽 |
| `03` | 中空隐线云台脖颈 | [03_gimbal_neck_yoke.stl](../cad/parts/03_gimbal_neck_yoke.stl) | [03_gimbal_neck_yoke.step](../cad/parts/03_gimbal_neck_yoke.step) | `OD 19 / ID 10 mm` 中空走线管 + 上方 U 型俯仰摇臂（仅穿 `30AWG` 软线） |
| `04` | 头部前壳 | [04_head_front_shell.stl](../cad/parts/04_head_front_shell.stl) | [04_head_front_shell.step](../cad/parts/04_head_front_shell.step) | `64×46×26 mm` 圆角胶囊头，正面带 `1.6 mm` 深齐平亚克力沉台与底部俯仰槽 |
| `05` | 头部后盖 | [05_head_back_cover.stl](../cad/parts/05_head_back_cover.stl) | [05_head_back_cover.step](../cad/parts/05_head_back_cover.step) | 极简背面盖板，带散热微缝与双 `M2` 螺丝孔 |
| `06` | 长辈友好 PTT 按键帽 | [06_ptt_button_cap.stl](../cad/parts/06_ptt_button_cap.stl) | [06_ptt_button_cap.step](../cad/parts/06_ptt_button_cap.step) | `Ø17.6 mm` 大圆防脱按键帽，长辈盲按零门槛 |

---

## 4. `1.5 mm` 黑镜亚克力面板图纸（配合嘉立创面板券免费/低价定制）

- **CNC / 激光切割 DXF（直接上传）**：[acrylic_black_mirror_faceplate_60x42_R9.dxf](../cad/acrylic_black_mirror_faceplate_60x42_R9.dxf)（AutoCAD R12，单位 `mm`，单一闭合轮廓：`4 LINE + 4 ARC`）
- **1:1 尺寸核对图**：[acrylic_black_mirror_faceplate_60x42_R9.svg](../cad/acrylic_black_mirror_faceplate_60x42_R9.svg)
- **下单参数**：
  - 外形尺寸：**`60.0 × 42.0 mm`，四角圆角 `R9.0 mm`**
  - 材质厚度：**`1.5 mm` 黑色半透 / 茶黑亚克力**（无内孔，息屏呈一体黑镜质感，亮屏时 `1.69" ST7789` 矢量眼神直接透出！）
  - 安装方式：背贴 4 小条 `0.1 mm` 透明双面胶或一圈 UV 胶压入头部前壳 `1.6 mm` 沉台，表面完全齐平。

---

## 5. 拓竹 FDM 切片与装配建议

1. **耗材与参数**：推荐 **哑光炭黑 PLA Matte / PETG**，层高 **`0.20 mm`**，壁厚 **3 圈**，填充 **`15%` 螺旋二十四面体 (Gyroid)**，整套净耗材约 **`34~38 g`**（单台打印约 2 小时，3D 农场代打 5 套约 ¥35~42）。
2. **支撑建议**：`01_base_body`、`02_base_bottom_lid`、`04_head_front_shell`、`05_head_back_cover`、`06_ptt_button_cap` 均已优化贴床面，**基本免支撑或仅在悬空孔洞开极少树状支撑**（外观面零支撑疤痕）。
3. **装机避坑顺序**：
   - 先把 **2 颗 `MG90S` 金属齿舵机** 接测试代码归中到 `90°`，再拧舵机摆臂；
   - `30AWG` 软线先穿过 `03_gimbal_neck_yoke` 中空脖颈再焊/插屏幕排针，确保头部旋转 `±90°` 不扯线；
   - 最后把已焊好的 `60×44 mm` `PCB1` 锁在 `02_base_bottom_lid` 四根铜柱上，合盖拧紧 4 颗 `M2.5` 沉头螺丝即可！

---

## 6. 下一步：Stage 4

确认外观满意后，即可进入最后一步 **Stage 4：ESP32-S3 完整固件**（60FPS 风格 C 弹簧阻尼矢量眼神 + `MG90S` 余弦缓动与 `GPIO14` 物理静音断电 + FFT 音乐律动 + DeepSeek/Gemini API 语音对话 + `115200 bps` WebSerial 同步控制端）。
