# 多模型接入与兼容性实测记录

> 对应 **#嘉立创EDA AI生态热身赛**「模型接入与兼容性」要求：使用同一作品版本与同一组自动化测试样例（`python tests/run_all_tests.py`）进行可复现核验。

## 1. 统一复现命令

```bash
python tests/run_all_tests.py
```

### 预期通过标准（5/5 PASS）
1. `test_1_gerber_and_bom_integrity`：14 层 Gerber 文件完整 + 11 颗立创 `Cxxxxxx` 编号合法；
2. `test_2_acrylic_dxf_closed_contour`：DXF 单位 `mm`、闭合 `4 LINE + 4 ARC`、`60.0×42.0 mm R9.0`；
3. `test_3_motion_dynamics_report`：33/33 帧扫掠通过、扭矩安全系数 ≥ 5×、抗倾覆安全系数 ≥ 4×、5V 电流不超限；
4. `test_4_jlc_free_coupon_stls`：免费券双板件 STL 满足 `≤ 2 文件`、`≤ 10×10×10 cm`、水密非空；
5. `test_5_display_dock_stl_and_eda_svgs`：配套桌面展示底座 `Radar_Display_Dock_20RMB_Free.stl`（`92.0×80.0×16.0 mm`）水密合规，且嘉立创 EDA 实时原理图与布线 SVG 完整可核验。

---

## 2. 已实测通过的模型厂商记录

| 厂商 | 模型名称 / 宿主平台 | 验证日期 | 实测命令 | 实测结果 | 备注 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Google** | Gemini（Google Antigravity + `easyeda-agent` + `sculta`） | 2026-12-23 | `python tests/run_all_tests.py` | **5/5 PASS** | 全流程驱动嘉立创 EDA 专业版完成 `DRC=0` 布线、14 层 Gerber 导出、33 帧动力学校验与展示底座参数化建模 |
| **DeepSeek** | *(待后续追加同一测试样例实测)* | — | `python tests/run_all_tests.py` | 待测 | 将在后续 Commit 中追加 DeepSeek API 复跑记录 |
| **Anthropic / OpenAI** | *(待后续追加同一测试样例实测)* | — | `python tests/run_all_tests.py` | 待测 | 将在后续 Commit 中追加跨厂商兼容性验证记录 |
