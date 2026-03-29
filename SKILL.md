---
name: freecad
version: 1.2.0
description: >
  This skill should be used whenever the user asks about FreeCAD — including
  3D modeling, parametric design, workbench operations (Part, PartDesign,
  Sketcher, Draft, Arch, TechDraw, FEM, Path), Python scripting/macros,
  file import/export (STEP, IGES, IFC, STL, DXF), building custom FreeCAD
  features, automating FreeCAD workflows, or developing FreeCAD addons and
  extensions. Also covers: AI Copilot plugin development for FreeCAD,
  PySide6 GUI development in FreeCAD 1.1+, LLM integration in desktop CAD
  tools, and reading/writing .md files as AI context.
  Trigger phrases include: "FreeCAD", "freecad", "Part工作台",
  "PartDesign", "草图约束", "FEM分析", "FreeCAD Python", "FreeCAD宏",
  "openscascade", "B-rep建模", "freecad插件开发", "AI Copilot",
  "FreeCAD AI", "PySide6", "QDockWidget".
tags:
  - freecad
  - cad
  - 3d-modeling
  - python-scripting
  - addon-development
  - pyside6
  - ai-copilot
  - llm-integration
license: MIT
homepage: https://github.com/your-org/workbuddy-skill-freecad
requires:
  - freecad: ">=0.20"
  - python: ">=3.8"
tested_with:
  freecad: "1.1"
  python: "3.11.14"
  pyside: "6.8.3"
changelog: CHANGELOG.md
---

# FreeCAD 专家技能

## 概述

FreeCAD 是一款开源参数化 3D 建模软件，基于 OpenCascade 几何内核，使用 Qt 界面框架，深度集成 Python 脚本支持。本技能提供 FreeCAD 完整开发支持，涵盖建模工作流、Python API、插件开发和自动化脚本。

**官方网站**：https://freecad.org  
**官方 Wiki**：https://wiki.freecad.org  
**手册来源**：https://github.com/yorikvanhavre/FreeCAD-manual（FreeCAD 0.16-0.19）

---

## 参考文档索引

根据任务类型，加载对应的参考文档：

| 任务场景 | 加载文档 |
|---------|---------|
| 了解 FreeCAD 基础概念、参数化对象 | `references/01_fundamentals.md` |
| 工作台选型、各工作台功能 | `references/02_workbenches.md` |
| PartDesign / Sketcher 建模 | `references/03_partdesign_modeling.md` |
| 文件导入导出、格式转换 | `references/04_import_export.md` |
| Python 脚本入门、对象操作 | `references/05_python_scripting.md` |
| Part 模块几何创建（TopoShape） | `references/06_part_geometry.md` |
| 创建自定义参数化对象 | `references/07_parametric_objects.md` |
| 创建 GUI 工具、任务面板（含 PySide6）| `references/08_gui_tools.md` |
| 完整 Python 编程手册（推荐首读）| `references/09_python_full_manual.md` |
| **AI Copilot 插件开发、LLM 集成、MD 输入**| `references/10_ai_copilot_dev.md` |
| 插件/宏代码模板 | `scripts/` 目录 |

---

## 核心工作流程

### 工作流 1：建模任务
1. 读取 `references/02_workbenches.md` 确定合适工作台
2. 若为参数化实体建模 → 读取 `references/03_partdesign_modeling.md`
3. 若为 CSG/布尔运算 → 使用 Part 工作台基础操作
4. 若需要导出 → 读取 `references/04_import_export.md`

### 工作流 2：Python 脚本 / 插件开发
1. 先读取 `references/05_python_scripting.md`（基础 API）
2. 若需操作几何体 → 读取 `references/06_part_geometry.md`
3. 若需自定义参数化对象 → 读取 `references/07_parametric_objects.md`
4. 若需 GUI 工具/对话框 → 读取 `references/08_gui_tools.md`
5. 参考 `scripts/` 中的可执行示例

### 工作流 3：功能开发（Addon/Workbench）
1. 读取 `references/07_parametric_objects.md`（FeaturePython 对象模式）
2. 读取 `references/08_gui_tools.md`（TaskPanel 模式）
3. 结合 `references/05_python_scripting.md` 中的文档操作 API
4. 参考 `scripts/addon_template.py` 作为插件起点

### 工作流 4：AI Copilot / LLM 集成插件开发 ⭐ 新增
1. 读取 `references/10_ai_copilot_dev.md`（完整开发参考）
2. 读取 `references/08_gui_tools.md`（QDockWidget + PySide6 细节）
3. 参考 `scripts/ai_copilot_template.py`（可直接运行的骨架代码）
4. **关键点**：FreeCAD 1.1 使用 PySide6，所有枚举需全路径（见下方速查）

---

## 关键概念速查

### FreeCAD 对象类型
- `Part::Box` / `Part::Cylinder` 等 → 基础参数化几何体
- `Part::Feature` → 承载 TopoShape 的通用容器
- `Part::FeaturePython` → 自定义参数化对象的基类（必须实现 `execute(obj)`）
- `App::DocumentObject` → 所有文档对象的基类

### 重要模块
```python
import FreeCAD          # 核心 API：文档、向量、位置、属性
import FreeCADGui        # GUI API：视图对象、任务面板（仅GUI模式可用）
import Part              # Part 几何内核：TopoShape、布尔运算、NURBS
import Draft             # Draft 工作台工具
import Arch              # Arch/BIM 工作台工具
import Sketcher          # Sketcher 工作台工具

# FreeCAD 1.0 及以下:
from PySide2 import QtGui, QtCore, QtWidgets

# FreeCAD 1.1+（当前环境）⚠️ 必须用 PySide6:
from PySide6 import QtGui, QtCore, QtWidgets
from PySide6.QtCore import Qt
```

> ⚠️ **PySide 版本警告**：FreeCAD 1.1 使用 **PySide6**，所有枚举须用完整路径。
> 常见变更：`Qt.RightDockWidgetArea` → `Qt.DockWidgetArea.RightDockWidgetArea`
> 详见 `references/10_ai_copilot_dev.md` 第四节"PySide6 兼容层"。

### 常用操作模式
```python
# 获取/创建文档
doc = FreeCAD.ActiveDocument
doc = FreeCAD.newDocument("MyDoc")

# 添加对象
obj = doc.addObject("Part::FeaturePython", "MyObject")

# 重新计算
doc.recompute()

# 保存
doc.saveAs("/path/to/file.FCStd")
```

---

## 开发 FreeCAD 功能的最佳实践

1. **始终在 `execute(obj)` 中生成几何**，不要在 `__init__` 中生成
2. **属性定义放在 `__init__`**，使用 `obj.addProperty(type, name, group, tooltip)`
3. **视图提供器（ViewProvider）** 用于控制 3D 视图外观，需实现 `attach(vobj)`
4. **宏文件** 保存在 FreeCAD 宏目录（`FreeCAD.getUserMacroDir()`）
5. **插件（Addon）** 结构：`InitGui.py` + `Init.py` + 工作台类
6. **避免循环依赖**：对象 A 不能依赖对象 B 的同时，B 依赖 A
7. **FreeCAD 1.1+ GUI 必须用 PySide6**，枚举全路径，详见参考文档 10

---

## 调试技巧

```python
# 在 Python 控制台打印对象信息
print(obj.PropertiesList)         # 列出所有属性
print(obj.Shape.Volume)           # 实体体积
print(obj.Shape.isValid())        # 检查几何有效性

# 检查依赖图（菜单: Tools → Dependency Graph）
# 报告视图显示错误（菜单: View → Panels → Report View）
```

---

## AI Copilot 插件：已实现的模型交互功能

> 实战成果（FreeCAD 1.1 + DeepSeek API，2026-03-27 ~ 2026-03-29）

### 功能清单

| 功能 | 描述 |
|------|------|
| 自然语言建模 | 描述需求 → AI 生成 FreeCAD Python 代码 |
| 流式输出 | 逐 token 实时显示，类 ChatGPT 体验 |
| 代码预览 | ` ```python ``` ` 块高亮显示 |
| 一键执行 | ▶ Run 按钮直接在 FreeCAD 中执行代码 |
| 多轮对话 | 保留历史，支持追问和增量修改 |
| 文件附加 | .md/.txt/.py 内容注入 system prompt |
| Settings | 对话框配置 API Key / 模型 / Base URL |
| Stop | 中断进行中的请求 |
| Clear | 清空对话 + 附加文件 |

### 面板入口
**视图 → 面板 → AI Copilot**（QDockWidget，与"任务"同在一个菜单组）

### MD 文件作为输入的典型场景

| 附加文件内容 | 输入问题示例 | AI 动作 |
|------------|------------|---------|
| 喷管几何参数.md | "根据附件参数生成建模脚本" | 输出参数化 Python 脚本 |
| 现有 model.py | "优化这个脚本，增加扩张比参数" | 重构代码 |
| API 参考.md | "怎么用 Part.makeLoft 做渐变截面" | 精准回答 API 用法 |

### 快速模板
参见 `scripts/ai_copilot_template.py`（可直接在 FreeCAD Python Console 运行）
