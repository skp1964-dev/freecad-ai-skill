# Changelog

All notable changes to the **FreeCAD Expert Skill** are documented in this file.

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
versioning follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased]

### Planned
- PDF file attachment support (requires `pdfminer.six`)
- FEM analysis workflow reference (`11_fem_analysis.md`)
- Path workbench (CNC) scripting reference
- Multi-language code comment support

---

## [1.2.0] — 2026-03-29

### Added
- **`references/10_ai_copilot_dev.md`** — FreeCAD AI Copilot 插件完整开发参考（13节）
  - PySide6 完整兼容层：枚举路径对照表、`__file__` 问题、GBK 编码陷阱
  - InitGui.py 停靠面板注册模板
  - QDockWidget 面板骨架（含 Ctrl+Enter 快捷键、流式输出）
  - 文件附加功能设计（FileBadge 组件、ATTACH_LIMIT、内容注入）
  - AIWorker QThread 流式响应架构
  - System Prompt 设计规范
  - Settings 对话框（FreeCAD.ParamGet 持久化）
  - 模型交互功能完整总结表与典型工作流
  - 13 条常见问题与解决方案
- **`scripts/ai_copilot_template.py`** — AI Copilot 最小可运行模板
  - 包含 `AIWorker`、`FileBadge`、`SettingsDialog`、`AICopilotPanel` 四个完整类
  - 支持直接在 FreeCAD Python Console 执行（`exec(open(...).read())`）
- **`README.md`** — GitHub 发布标准主文档（本次新增）
- **`CHANGELOG.md`** — 版本历史（本次新增）
- **`CONTRIBUTING.md`** — 贡献指南（本次新增）
- **`LICENSE`** — MIT 许可证（本次新增）

### Changed
- **`SKILL.md`**
  - 新增工作流 4：AI Copilot / LLM 集成插件开发
  - 参考文档索引表加入第 10 行
  - 关键概念速查补充 PySide6 版本警告块
  - 最佳实践新增第 7 条（PySide6 全路径枚举）
  - 新增"AI Copilot 插件：已实现的模型交互功能"章节
  - description 触发词加入 `AI Copilot`、`PySide6`、`QDockWidget`
- **`references/08_gui_tools.md`**
  - 开头加入 PySide6 版本说明和完整枚举路径对照表（20+ 条目）
  - 扩展阅读 Qt 文档链接升级为 Qt6（https://doc.qt.io/qt-6/）
  - 新增对 `10_ai_copilot_dev.md` 的交叉引用

### Fixed
- `SKILL.md` 中 `from PySide2 import` 示例补充 PySide6 对应版本

---

## [1.1.0] — 2026-03-28

### Added
- **`references/09_python_full_manual.md`** — FreeCAD Python 完整编程手册（29 KB）
  - 整合来源：FreeCAD 官方手册 `python_scripting/` + wiki.freecad.org/Power_users_hub
  - 13 章节：Python 入门、文档操作、向量/Placement、几何体创建、拓扑层级、
    参数化对象、GUI TaskPanel、Addon 结构、API 速查表

### Changed
- **`SKILL.md`** 参考文档索引表更新为 9 个文档

### Fixed
- 适配 FreeCAD 1.1：将 `references/08_gui_tools.md` 中部分示例从 PySide2 标注迁移说明

---

## [1.0.0] — 2026-03-27

### Added
- 技能包初始发布
- **`SKILL.md`** — WorkBuddy 技能定义文件
- **`references/01_fundamentals.md`** — FreeCAD 基础概念、参数化对象模型
- **`references/02_workbenches.md`** — 全工作台功能对比指南
- **`references/03_partdesign_modeling.md`** — PartDesign 参数化建模完整流程
- **`references/04_import_export.md`** — 文件导入导出（STEP/IGES/STL/DXF/IFC）
- **`references/05_python_scripting.md`** — Python API 入门与对象操作
- **`references/06_part_geometry.md`** — Part 模块 TopoShape 几何创建
- **`references/07_parametric_objects.md`** — FeaturePython 自定义参数化对象
- **`references/08_gui_tools.md`** — GUI 工具、TaskPanel、Qt 控件速查
- **`scripts/addon_template.py`** — FreeCAD Addon/Workbench 完整骨架模板
- **`scripts/batch_tools.py`** — 批量几何操作与文件处理工具集

---

[Unreleased]: https://github.com/your-org/workbuddy-skill-freecad/compare/v1.2.0...HEAD
[1.2.0]: https://github.com/your-org/workbuddy-skill-freecad/compare/v1.1.0...v1.2.0
[1.1.0]: https://github.com/your-org/workbuddy-skill-freecad/compare/v1.0.0...v1.1.0
[1.0.0]: https://github.com/your-org/workbuddy-skill-freecad/releases/tag/v1.0.0
