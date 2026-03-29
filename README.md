# FreeCAD Expert Skill for WorkBuddy

[![Version](https://img.shields.io/badge/version-1.2.0-blue.svg)](CHANGELOG.md)
[![FreeCAD](https://img.shields.io/badge/FreeCAD-1.1%2B-orange.svg)](https://freecad.org)
[![PySide](https://img.shields.io/badge/PySide-6.x-green.svg)](https://doc.qt.io/qtforpython-6/)
[![License](https://img.shields.io/badge/license-MIT-lightgrey.svg)](LICENSE)
[![WorkBuddy Skill](https://img.shields.io/badge/WorkBuddy-Skill-purple.svg)](https://www.codebuddy.cn/docs/workbuddy/Overview)

> **WorkBuddy 技能包** · FreeCAD 全栈开发专家助手  
> 覆盖 3D 建模 · Python 脚本 · 插件开发 · AI Copilot 集成

---

## 目录

- [功能概览](#功能概览)
- [快速开始](#快速开始)
- [技能内容](#技能内容)
  - [参考文档](#参考文档)
  - [可执行脚本](#可执行脚本)
- [使用场景](#使用场景)
- [AI Copilot 插件](#ai-copilot-插件)
- [环境要求](#环境要求)
- [目录结构](#目录结构)
- [版本历史](#版本历史)
- [贡献指南](#贡献指南)
- [许可证](#许可证)

---

## 功能概览

本技能包让 WorkBuddy AI 成为 FreeCAD 全栈开发专家，能够：

| 能力领域 | 具体内容 |
|---------|---------|
| 🏗️ **3D 建模** | PartDesign、Part、Sketcher 参数化建模，CSG 布尔运算 |
| 🐍 **Python 脚本** | FreeCAD API 完整操作，文档/对象/几何体编程 |
| 🔌 **插件开发** | Addon 结构、Workbench 注册、命令系统、参数持久化 |
| 🖼️ **GUI 开发** | PySide6 QDockWidget / TaskPanel / Dialog，Qt6 枚举全路径 |
| 🤖 **AI Copilot** | 在 FreeCAD 中集成 LLM，实现自然语言建模，流式输出，代码执行 |
| 📄 **文档 I/O** | MD/TXT/PY 文件注入 AI 上下文，以规格文档驱动建模 |
| 📦 **格式转换** | STEP / IGES / STL / DXF / IFC 导入导出 |

---

## 快速开始

### 安装技能

将本技能包放入 WorkBuddy 用户技能目录：

```
~/.workbuddy/skills/freecad/
```

重启 WorkBuddy 后，遇到以下触发词时技能自动激活：

```
FreeCAD  freecad  PartDesign  Part工作台  FreeCAD Python  FreeCAD宏
freecad插件开发  AI Copilot  PySide6  QDockWidget  B-rep建模
```

### 验证安装

在 WorkBuddy 中输入：

```
帮我在 FreeCAD 中创建一个参数化圆柱体，半径 50mm，高度 100mm
```

技能激活后，AI 会直接给出可运行的 FreeCAD Python 代码。

---

## 技能内容

### 参考文档

`references/` 目录包含 10 份结构化参考文档，AI 按需加载：

| 文件 | 内容 | 适用场景 |
|------|------|---------|
| `01_fundamentals.md` | FreeCAD 基础概念、参数化对象模型、文档结构 | 入门、概念理解 |
| `02_workbenches.md` | 全工作台功能对比（Part/PartDesign/Sketcher/Draft/Arch/FEM/Path） | 工作台选型 |
| `03_partdesign_modeling.md` | PartDesign 参数化建模完整流程，草图约束，特征操作 | 实体建模 |
| `04_import_export.md` | STEP/IGES/STL/DXF/IFC 导入导出，格式转换最佳实践 | 文件交换 |
| `05_python_scripting.md` | Python API 入门，文档操作，对象属性，向量/矩阵 | 脚本开发 |
| `06_part_geometry.md` | TopoShape、边/面/体操作，NURBS 曲线/曲面，布尔运算 | 几何编程 |
| `07_parametric_objects.md` | FeaturePython 自定义参数化对象，ViewProvider | 插件对象 |
| `08_gui_tools.md` | PySide6 GUI，QDockWidget，TaskPanel，**PySide2→6 完整迁移指南** | GUI 开发 |
| `09_python_full_manual.md` | FreeCAD Python 完整编程手册（13 章，含 API 速查表） | 深度参考 |
| `10_ai_copilot_dev.md` | **AI Copilot 插件完整开发参考**（13 节，含 LLM 集成、MD 输入、流式输出） | AI 集成 |

### 可执行脚本

`scripts/` 目录包含 3 个可直接使用的模板：

| 文件 | 用途 | 运行方式 |
|------|------|---------|
| `addon_template.py` | FreeCAD Addon/Workbench 完整骨架 | 复制目录，修改名称 |
| `batch_tools.py` | 批量几何操作、文件处理工具集 | 宏文件或 Python Console |
| `ai_copilot_template.py` | AI Copilot 最小可运行模板（含 QThread 流式输出） | Python Console `exec()` |

---

## 使用场景

### 场景 1：参数化建模

```
用户: 用 FreeCAD Python 创建一个带法兰的管道，外径 50mm，壁厚 5mm，长度 200mm，
      法兰厚度 10mm，法兰外径 80mm
```

AI 给出完整的参数化建模代码，可直接粘贴到 FreeCAD Python Console 运行。

---

### 场景 2：以 MD 规格文档驱动建模

```
用户: [附加 nozzle_spec.md]
      根据附件中的喷管几何参数建模
```

AI 读取附加文件中的参数表，生成对应的建模脚本。

**nozzle_spec.md 示例：**
```markdown
## 喷管参数
- 入口直径：12.0 mm
- 喉部直径：2.3 mm
- 出口直径：5.1 mm
- 收缩半角：30°
- 扩张半角：15°
```

---

### 场景 3：插件开发

```
用户: 帮我写一个 FreeCAD 插件，在工具栏添加一个按钮，
      点击后弹出对话框让用户输入参数生成螺旋弹簧
```

AI 给出完整的 Addon 目录结构 + `InitGui.py` + 命令类 + TaskPanel 代码。

---

### 场景 4：调试和迁移

```
用户: 我的插件在 FreeCAD 1.1 报错：
      AttributeError: module 'Qt' has no attribute 'RightDockWidgetArea'
```

AI 立即识别这是 PySide2 → PySide6 迁移问题，给出完整修复方案。

---

## AI Copilot 插件

本技能包附带一个完整的 FreeCAD AI Copilot 插件开发参考（`references/10_ai_copilot_dev.md`），以及可运行的最小模板（`scripts/ai_copilot_template.py`）。

### 插件架构

```
FreeCAD AI Copilot
│
├── InitGui.py              ← 插件入口，注册 QDockWidget
└── core/
    ├── ai_panel.py         ← 主面板（QDockWidget）
    │   ├── 聊天显示区（QTextEdit）
    │   ├── 文件附加徽章（FileBadge）
    │   ├── 输入框（Ctrl+Enter 发送）
    │   └── 按钮栏（Attach / Settings / Stop / Send / Clear）
    ├── ai_worker.py        ← AI 请求（QThread + requests streaming）
    └── settings.py         ← API 配置（FreeCAD.ParamGet 持久化）
```

### 功能特性

- **自然语言 → FreeCAD 代码**：描述需求，AI 生成可运行的 Python 建模代码
- **流式输出**：逐 token 实时显示，无需等待完整响应
- **一键执行**：代码块旁 ▶ Run 按钮，直接在 FreeCAD 执行
- **多轮对话**：保留上下文，支持增量修改
- **文件附加**：上传 `.md` / `.txt` / `.py` 作为 AI 参考上下文
- **多模型支持**：DeepSeek / OpenAI / 任何兼容 OpenAI API 的服务

### 使用入口

```
FreeCAD → 视图 → 面板 → AI Copilot
```

### 快速部署

```powershell
# Windows
$src = "path\to\FreeCAD-AI-Copilot"
$dst = "$env:APPDATA\FreeCAD\Mod\FreeCAD-AI-Copilot"
Copy-Item $src $dst -Recurse
```

---

## 环境要求

| 组件 | 最低版本 | 推荐版本 | 备注 |
|------|---------|---------|------|
| FreeCAD | 0.20 | **1.1** | 1.1 使用 PySide6 |
| Python | 3.8 | 3.11 | FreeCAD 内置 |
| PySide | 2.x | **6.x** | FreeCAD 1.1+ 必须用 PySide6 |
| requests | 2.x | 最新 | 仅 AI Copilot 功能需要 |
| WorkBuddy | 最新 | 最新 | 技能加载宿主 |

> ⚠️ **PySide 版本重要提示**  
> FreeCAD 1.1 将 Qt 绑定从 PySide2 升级到 PySide6，所有枚举路径发生变化。  
> 详见 [`references/08_gui_tools.md`](references/08_gui_tools.md) 的完整迁移对照表。

---

## 目录结构

```
freecad/                          # 技能包根目录
│
├── README.md                     # 本文档（GitHub 发布主页）
├── SKILL.md                      # WorkBuddy 技能定义（AI 加载入口）
├── CHANGELOG.md                  # 版本历史
├── CONTRIBUTING.md               # 贡献指南
├── LICENSE                       # MIT 许可证
│
├── references/                   # 参考知识库（按需加载）
│   ├── 01_fundamentals.md        # FreeCAD 基础概念
│   ├── 02_workbenches.md         # 工作台功能指南
│   ├── 03_partdesign_modeling.md # PartDesign 建模
│   ├── 04_import_export.md       # 文件导入导出
│   ├── 05_python_scripting.md    # Python API 入门
│   ├── 06_part_geometry.md       # Part 几何操作
│   ├── 07_parametric_objects.md  # 自定义参数化对象
│   ├── 08_gui_tools.md           # GUI 工具 + PySide6 迁移
│   ├── 09_python_full_manual.md  # Python 完整手册（13章）
│   └── 10_ai_copilot_dev.md      # AI Copilot 开发参考（13节）★
│
├── scripts/                      # 可执行模板
│   ├── addon_template.py         # Addon/Workbench 骨架
│   ├── batch_tools.py            # 批量操作工具
│   └── ai_copilot_template.py    # AI Copilot 最小模板 ★
│
└── assets/                       # 静态资源
    └── screenshots/              # 截图（文档引用）
```

---

## 版本历史

详见 [CHANGELOG.md](CHANGELOG.md)

| 版本 | 日期 | 主要变更 |
|------|------|---------|
| v1.2.0 | 2026-03-29 | 新增 AI Copilot 插件开发参考（`10_ai_copilot_dev.md`）、文件附加功能、`ai_copilot_template.py`；PySide6 完整迁移指南 |
| v1.1.0 | 2026-03-28 | 新增完整 Python 编程手册（`09_python_full_manual.md`）；FreeCAD 1.1 PySide6 适配 |
| v1.0.0 | 2026-03-27 | 初始发布，10份参考文档 + 2个脚本模板 |

---

## 贡献指南

见 [CONTRIBUTING.md](CONTRIBUTING.md)

简要规则：
1. 每个 PR 针对一个具体改进
2. 参考文档遵循现有编号规范（`NN_topic_name.md`）
3. 脚本模板必须可在 FreeCAD Python Console 直接运行
4. 更新 `SKILL.md` 参考文档索引表和工作流

---

## 许可证

[MIT License](LICENSE) © 2026

本技能包的知识内容部分来源于：
- [FreeCAD Official Manual](https://github.com/yorikvanhavre/FreeCAD-manual)（CC BY 3.0）
- [FreeCAD Wiki](https://wiki.freecad.org)（CC BY 3.0）
- 实战开发经验总结（原创，MIT）

---

## 相关资源

| 资源 | 链接 |
|------|------|
| FreeCAD 官网 | https://freecad.org |
| FreeCAD Wiki | https://wiki.freecad.org |
| FreeCAD Python API | https://wiki.freecad.org/Power_users_hub |
| PySide6 文档 | https://doc.qt.io/qtforpython-6/ |
| Qt6 文档 | https://doc.qt.io/qt-6/ |
| WorkBuddy 文档 | https://www.codebuddy.cn/docs/workbuddy/Overview |
| OpenCASCADE 内核 | https://dev.opencascade.org/ |
