# Contributing to FreeCAD Expert Skill

感谢你考虑为本技能包做出贡献！本文档说明如何参与开发。

---

## 目录

- [行为准则](#行为准则)
- [如何贡献](#如何贡献)
- [开发环境](#开发环境)
- [文档规范](#文档规范)
- [脚本规范](#脚本规范)
- [SKILL.md 维护规范](#skillmd-维护规范)
- [PR 提交流程](#pr-提交流程)
- [版本号规则](#版本号规则)

---

## 行为准则

- 保持友善、专业的交流氛围
- 聚焦技术问题，避免无关争论
- 尊重不同的使用场景和开发背景

---

## 如何贡献

### 报告问题

在 Issues 中描述：
1. **FreeCAD 版本**（如 1.1.0）
2. **操作系统**（Windows/macOS/Linux）
3. **Python/PySide 版本**
4. **复现步骤**
5. **期望行为 vs 实际行为**
6. **相关代码/错误信息**

### 建议改进

欢迎以下类型的贡献：

| 类型 | 说明 |
|------|------|
| 📚 参考文档 | 新增工作台参考、补充 API 用法、修正错误 |
| 🔧 脚本模板 | 新增常用建模模板、工具脚本 |
| 🤖 AI Copilot | 改进 system prompt、新增功能模块 |
| 🐛 Bug 修复 | 修复代码错误、更新过时的 API |
| 🌐 兼容性 | 适配新版 FreeCAD 或操作系统 |

---

## 开发环境

### 必需工具

```bash
# 克隆仓库
git clone https://github.com/your-org/workbuddy-skill-freecad.git
cd workbuddy-skill-freecad

# 安装到 WorkBuddy 技能目录（用于本地测试）
# Windows
mklink /D "%USERPROFILE%\.workbuddy\skills\freecad" "%CD%"

# macOS / Linux
ln -s "$(pwd)" ~/.workbuddy/skills/freecad
```

### 测试技能

1. 将技能目录链接或复制到 `~/.workbuddy/skills/freecad/`
2. 重启 WorkBuddy
3. 输入触发词（如"FreeCAD Python"）验证技能加载
4. 测试具体功能（建模代码、插件开发等）

### 测试 AI Copilot 脚本

```python
# 在 FreeCAD Python Console 中验证模板可运行
exec(open(r"path\to\scripts\ai_copilot_template.py", encoding="utf-8").read())
```

---

## 文档规范

### 文件命名

```
NN_topic_name.md
```

- `NN`：两位数字编号（01-99），按主题领域顺序排列
- `topic_name`：小写英文，下划线分隔
- 示例：`11_fem_analysis.md`、`12_path_workbench.md`

### Markdown 格式

```markdown
# 主标题（文件只有一个 H1）

> 来源说明：文档来源、版本、更新日期

## 二级标题

### 三级标题

代码块必须指定语言：
```python
code here
```

表格对齐保持一致。
```

### 代码示例要求

- **所有代码示例必须可运行**（在对应 FreeCAD 版本）
- 注明适用的 FreeCAD / Python / PySide 版本
- FreeCAD 1.1+ 示例必须使用 PySide6
- 提供导入语句，不假设已有全局导入

```python
# ✅ Good — 完整可运行
import FreeCAD
from PySide6.QtWidgets import QWidget

doc = FreeCAD.newDocument("Test")
obj = doc.addObject("Part::Box", "Box")
doc.recompute()

# ❌ Bad — 缺少导入，假设上下文
obj = doc.addObject("Part::Box", "Box")
```

### 版本标注

当代码仅适用于特定版本时，明确标注：

```python
# FreeCAD 1.1+ / PySide6
from PySide6.QtCore import Qt
area = Qt.DockWidgetArea.RightDockWidgetArea

# FreeCAD 0.x ~ 1.0 / PySide2
from PySide2.QtCore import Qt
area = Qt.RightDockWidgetArea
```

---

## 脚本规范

`scripts/` 中的脚本需满足：

### 1. 文件头注释

```python
"""
脚本名称 - 简要描述
========================
用途：说明这个脚本做什么
适用版本：FreeCAD 1.x / Python 3.x / PySide6

用法：
    # 方式1：在 FreeCAD Python Console 直接执行
    exec(open(r"path/to/script.py", encoding="utf-8").read())

    # 方式2：作为宏文件
    # 保存到 FreeCAD 宏目录后，宏菜单中执行
"""
```

### 2. 异常处理

所有几何创建和 API 调用必须有 try/except：

```python
try:
    obj.Shape = Part.makeSphere(radius)
    doc.recompute()
except Exception as e:
    FreeCAD.Console.PrintError(f"Error: {e}\n")
```

### 3. 文档字符串

类和函数必须有 docstring：

```python
class AICopilotPanel(QDockWidget):
    """
    FreeCAD AI Copilot 主面板。
    
    以 QDockWidget 形式停靠在 FreeCAD 主窗口右侧，
    提供与 LLM 对话、代码生成和执行功能。
    
    入口：视图 -> 面板 -> AI Copilot
    """
```

---

## SKILL.md 维护规范

当添加新参考文档或修改工作流时，必须同步更新 `SKILL.md`：

### 添加参考文档

1. 在参考文档索引表添加新行：
   ```markdown
   | 新文档用途描述 | `references/NN_topic.md` |
   ```

2. 在相关工作流中引用新文档

3. 如有新触发词，加入 `description` 的触发词列表

### 更新工作流

工作流格式：
```markdown
### 工作流 N：描述

1. 第一步 → 说明
2. 第二步 → 说明
3. **关键提醒**（重要注意事项）
```

---

## PR 提交流程

### 分支命名

```
feat/add-fem-analysis-ref       # 新功能/新文档
fix/pyside6-enum-correction     # 修复错误
docs/update-readme              # 文档更新
refactor/ai-copilot-template    # 代码重构
```

### PR 模板

```markdown
## 变更类型
- [ ] 新增参考文档
- [ ] 新增/更新脚本模板
- [ ] Bug 修复
- [ ] 文档改进
- [ ] 兼容性更新

## 变更内容
简要描述本次 PR 做了什么

## 测试验证
- [ ] 代码在 FreeCAD X.X 中可运行
- [ ] 已更新 SKILL.md 索引
- [ ] 已更新 CHANGELOG.md

## 相关 Issue
Closes #xxx
```

### PR 检查清单

- [ ] 遵循文档/脚本规范
- [ ] 代码示例已在 FreeCAD 中验证可运行
- [ ] 已在 `CHANGELOG.md` 的 `[Unreleased]` 节添加变更记录
- [ ] `SKILL.md` 索引表和工作流已同步更新
- [ ] 版本标注清晰（适用哪个 FreeCAD 版本）

---

## 版本号规则

遵循 [Semantic Versioning](https://semver.org/)：

| 变更类型 | 版本升级 | 示例 |
|---------|---------|------|
| 新增参考文档、脚本模板 | MINOR（1.X.0） | 1.2.0 → 1.3.0 |
| 修复错误、更新现有内容 | PATCH（1.2.X） | 1.2.0 → 1.2.1 |
| 破坏性变更（文件重命名、结构调整） | MAJOR（X.0.0） | 1.x → 2.0.0 |

发布新版本时：
1. 更新 `SKILL.md` 中的版本号
2. 将 `CHANGELOG.md` 中 `[Unreleased]` 重命名为版本号+日期
3. 新建空的 `[Unreleased]` 节
4. 创建 Git tag（`v1.3.0`）

---

如有疑问，欢迎在 Issues 中讨论。感谢你的贡献！ 🎉
