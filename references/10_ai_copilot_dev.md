# FreeCAD AI Copilot 插件开发参考

> 来源：实战开发经验总结（FreeCAD 1.1 + PySide6 + DeepSeek/OpenAI），2026-03-29

---

## 一、项目概述

FreeCAD AI Copilot 是一个 FreeCAD 插件（Addon），以右侧停靠面板（QDockWidget）形式嵌入 FreeCAD，
提供自然语言对话、AI 代码生成与执行、文件上下文注入等功能。

**入口**：视图 → 面板 → AI Copilot  
**插件结构**：标准 FreeCAD Addon（非 Workbench），通过 `InitGui.py` 注册停靠面板  
**源码位置**：`C:\Users\c_wyk\WorkBuddy\20260327161801\FreeCAD-AI-Copilot\`  
**安装目录**：`%APPDATA%\FreeCAD\Mod\FreeCAD-AI-Copilot\`

---

## 二、关键环境信息

| 项目 | 值 |
|------|-----|
| FreeCAD 版本 | 1.1 |
| Python 版本 | 3.11.14 (conda-forge) |
| Qt 绑定 | **PySide6 6.8.3**（非 PySide2！） |
| 操作系统 | Windows 11 |
| AI 提供商 | DeepSeek / OpenAI（可配置） |

---

## 三、插件目录结构

```
FreeCAD-AI-Copilot/
├── InitGui.py          # 插件入口：注册面板、菜单
├── package.xml         # 插件元数据
└── core/
    ├── ai_panel.py     # 主面板 UI（QDockWidget）
    ├── ai_worker.py    # AI 请求线程（QThread）
    └── settings.py     # 设置对话框（API Key / 模型选择）
```

---

## 四、PySide6 兼容层 ⚠️ 关键

FreeCAD 1.0 之前使用 PySide2，**FreeCAD 1.1 改用 PySide6**，枚举路径全面变化。

### 4.1 Import 变更

```python
# ❌ 旧 (PySide2)
from PySide2 import QtWidgets, QtCore, QtGui

# ✅ 新 (PySide6)
from PySide6 import QtWidgets, QtCore, QtGui
from PySide6.QtCore import Qt, QThread, Signal, QTimer
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QTextEdit, QLineEdit, QLabel, QFileDialog,
    QDockWidget, QSizePolicy, QFrame, QDialog, QDialogButtonBox)
```

### 4.2 Qt6 枚举路径变更对照表

| PySide2 写法 | PySide6 写法 |
|-------------|-------------|
| `Qt.RightDockWidgetArea` | `Qt.DockWidgetArea.RightDockWidgetArea` |
| `Qt.Key_Return` | `Qt.Key.Key_Return` |
| `Qt.Key_Enter` | `Qt.Key.Key_Enter` |
| `QTextCursor.End` | `QTextCursor.MoveOperation.End` |
| `QFrame.HLine` | `QFrame.Shape.HLine` |
| `QFrame.Sunken` | `QFrame.Shadow.Sunken` |
| `QDialog.Accepted` | `QDialog.DialogCode.Accepted` |
| `QLineEdit.Password` | `QLineEdit.EchoMode.Password` |
| `QSizePolicy.Expanding` | `QSizePolicy.Policy.Expanding` |
| `dlg.exec_()` | `dlg.exec()` |
| `Qt.Horizontal` | `Qt.Orientation.Horizontal` |

### 4.3 `__file__` 在 exec() 中未定义

```python
# ❌ 在 FreeCAD Python Console exec() 中会报错
sys.path.insert(0, os.path.dirname(__file__))

# ✅ 三级 fallback
try:
    _dir = os.path.dirname(os.path.abspath(__file__))
except NameError:
    try:
        _dir = os.path.dirname(os.path.abspath(__spec__.origin))
    except Exception:
        _dir = r"C:\Users\c_wyk\AppData\Roaming\FreeCAD\Mod\FreeCAD-AI-Copilot"
```

### 4.4 源文件禁止中文字符

FreeCAD 在 Windows 下以 GBK 编码读取 .py 文件。若文件含中文注释/字符串，
会在 `FreeCADGui.addCommand` 等 C++ 侧抛出 UnicodeDecodeError。

**解决方案**：所有 .py 文件首行加编码声明，且保持纯 ASCII 注释：
```python
# -*- coding: utf-8 -*-
```
或全程使用英文注释（推荐）。

---

## 五、InitGui.py：注册停靠面板

```python
# InitGui.py  — FreeCAD 1.1 / PySide6

import FreeCAD
import FreeCADGui
import os
import sys

try:
    _dir = os.path.dirname(os.path.abspath(__file__))
except NameError:
    try:
        _dir = os.path.dirname(os.path.abspath(__spec__.origin))
    except Exception:
        _dir = r"%APPDATA%\FreeCAD\Mod\FreeCAD-AI-Copilot"

if _dir not in sys.path:
    sys.path.insert(0, _dir)


class AICopilotAddon(FreeCADGui.Workbench):
    """
    注册为 Workbench 但实际是 Addon，
    只用 workbench 的 Initialize 钩子添加菜单，
    真正的面板是 QDockWidget，不是工作台内容。
    """
    MenuText = "AI Copilot"
    ToolTip  = "AI modeling assistant"

    def Initialize(self):
        # 在"视图 -> 面板"菜单下注册停靠面板
        from core.ai_panel import AICopilotPanel
        panel = AICopilotPanel()
        FreeCADGui.getMainWindow().addDockWidget(
            Qt.DockWidgetArea.RightDockWidgetArea, panel
        )
        panel.hide()   # 默认隐藏，通过菜单切换显示

    def GetClassName(self):
        return "Gui::PythonWorkbench"


FreeCADGui.addWorkbench(AICopilotAddon())
```

> **注意**：停靠面板的"视图 → 面板"菜单条目由 Qt 自动生成（`QDockWidget.toggleViewAction()`），
> 不需要手动 `appendMenu`。

---

## 六、QDockWidget 面板：ai_panel.py

### 核心骨架

```python
from PySide6.QtWidgets import QDockWidget, QWidget, QVBoxLayout
from PySide6.QtCore import Qt

class AICopilotPanel(QDockWidget):
    def __init__(self, parent=None):
        super().__init__("AI Copilot", parent)
        self.setObjectName("AICopilotPanel")   # 用于 Qt 状态恢复

        container = QWidget()
        layout = QVBoxLayout(container)

        # ---- 聊天显示区 ----
        self.chat_display = QTextEdit()
        self.chat_display.setReadOnly(True)
        layout.addWidget(self.chat_display)

        # ---- 文件附加徽章区 ----
        self.badge_container = QWidget()
        self.badge_layout = QHBoxLayout(self.badge_container)
        self.badge_layout.setContentsMargins(0,0,0,0)
        layout.addWidget(self.badge_container)

        # ---- 输入区 ----
        self.input_box = QTextEdit()
        self.input_box.setMaximumHeight(80)
        layout.addWidget(self.input_box)

        # ---- 按钮行 ----
        btn_row = QHBoxLayout()
        self.btn_attach = QPushButton("Attach File")
        self.btn_send   = QPushButton("Send")
        self.btn_stop   = QPushButton("Stop")
        self.btn_clear  = QPushButton("Clear")
        for b in [self.btn_attach, self.btn_stop, self.btn_send]:
            btn_row.addWidget(b)
        layout.addLayout(btn_row)

        self.setWidget(container)

        # 信号连接
        self.btn_attach.clicked.connect(self._on_attach)
        self.btn_send.clicked.connect(self._on_send)
        self.btn_clear.clicked.connect(self._on_clear)
```

### 键盘快捷键（Ctrl+Enter 发送）

```python
def keyPressEvent(self, event):
    if (event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter)
            and event.modifiers() == Qt.KeyboardModifier.ControlModifier):
        self._on_send()
    else:
        super().keyPressEvent(event)
```

---

## 七、文件附加功能

### 7.1 实现原理

用户点击 **Attach File** 后，选择的文件内容被读入内存，Send 时注入到 system prompt 末尾：

```
--- Attached file: nozzle_spec.md ---
```markdown
# 喷管参数规格
...
```
```

### 7.2 FileBadge 组件（文件徽章）

```python
class FileBadge(QWidget):
    removed = Signal(str)   # 发射文件路径

    def __init__(self, filepath, parent=None):
        super().__init__(parent)
        self.filepath = filepath
        layout = QHBoxLayout(self)
        layout.setContentsMargins(4, 2, 4, 2)

        name = os.path.basename(filepath)
        lbl  = QLabel(f"📎 {name}")
        btn  = QPushButton("✕")
        btn.setFixedWidth(20)
        btn.setFlat(True)
        btn.clicked.connect(lambda: self.removed.emit(self.filepath))

        layout.addWidget(lbl)
        layout.addWidget(btn)
        self.setStyleSheet("background:#e8f5e9; border-radius:4px;")
```

### 7.3 文件内容注入

```python
ATTACH_CHAR_LIMIT = 12000   # 单文件字符上限

def _build_messages(self, user_text):
    system_content = self.system_prompt
    for fp, content in self._attached_files.items():
        name = os.path.basename(fp)
        system_content += f"\n\n--- Attached file: {name} ---\n{content}"

    return [
        {"role": "system",  "content": system_content},
        *self.history,
        {"role": "user",    "content": user_text},
    ]

def _on_attach(self):
    paths, _ = QFileDialog.getOpenFileNames(
        self, "Attach File", "",
        "Text files (*.md *.txt *.py);;All files (*.*)"
    )
    for fp in paths:
        try:
            with open(fp, encoding="utf-8") as f:
                content = f.read(ATTACH_CHAR_LIMIT)
            self._attached_files[fp] = content
            badge = FileBadge(fp, self.badge_container)
            badge.removed.connect(self._remove_badge)
            self.badge_layout.addWidget(badge)
        except Exception as e:
            self._append_chat("System", f"Failed to read {fp}: {e}", "#888")
```

### 7.4 支持的文件格式

| 格式 | 支持 | 说明 |
|------|------|------|
| `.md` | ✅ | 直接读取，作为设计规格/知识文档 |
| `.txt` | ✅ | 直接读取 |
| `.py` | ✅ | 读取作为代码上下文（让 AI 理解现有脚本） |
| `.pdf` | ⚠️ | 需额外安装 `pdfminer.six`（未集成） |

---

## 八、AI 交互：ai_worker.py（QThread）

### 8.1 流式输出架构

```python
from PySide6.QtCore import QThread, Signal
import requests, json

class AIWorker(QThread):
    token_received = Signal(str)   # 每个 token 触发一次
    finished       = Signal()
    error          = Signal(str)

    def __init__(self, messages, api_key, model, base_url):
        super().__init__()
        self.messages = messages
        self.api_key  = api_key
        self.model    = model
        self.base_url = base_url
        self._stop    = False

    def run(self):
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            }
            payload = {
                "model":    self.model,
                "messages": self.messages,
                "stream":   True,
            }
            resp = requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers, json=payload, stream=True, timeout=60
            )
            resp.raise_for_status()

            for line in resp.iter_lines():
                if self._stop:
                    break
                if not line or not line.startswith(b"data: "):
                    continue
                data = line[6:]
                if data == b"[DONE]":
                    break
                chunk = json.loads(data)
                delta = chunk["choices"][0]["delta"].get("content", "")
                if delta:
                    self.token_received.emit(delta)

        except Exception as e:
            self.error.emit(str(e))
        finally:
            self.finished.emit()

    def stop(self):
        self._stop = True
```

### 8.2 面板端接收流式输出

```python
def _on_send(self):
    text = self.input_box.toPlainText().strip()
    if not text:
        return
    self.input_box.clear()

    messages = self._build_messages(text)

    self._current_response = ""
    self._append_chat("AI", "", "#1565C0")   # 先插入空气泡

    self.worker = AIWorker(messages, self.api_key, self.model, self.base_url)
    self.worker.token_received.connect(self._on_token)
    self.worker.finished.connect(self._on_finished)
    self.worker.error.connect(self._on_error)
    self.worker.start()

def _on_token(self, token):
    self._current_response += token
    # 实时更新最后一个气泡的内容
    cursor = self.chat_display.textCursor()
    cursor.movePosition(QTextCursor.MoveOperation.End)
    cursor.insertText(token)
    self.chat_display.setTextCursor(cursor)
    self.chat_display.ensureCursorVisible()
```

### 8.3 代码块检测与执行按钮

AI 返回完毕后，扫描 ` ```python ... ``` ` 代码块，注入执行按钮：

```python
import re

CODE_PATTERN = re.compile(r"```python\s*(.*?)```", re.DOTALL)

def _on_finished(self):
    # 记录历史
    self.history.append({"role": "assistant", "content": self._current_response})

    # 检测代码块
    for match in CODE_PATTERN.finditer(self._current_response):
        code = match.group(1).strip()
        self._inject_run_button(code)

def _inject_run_button(self, code):
    btn = QPushButton("▶ Run in FreeCAD")
    btn.clicked.connect(lambda: self._execute_code(code))
    # 插入到聊天显示区末尾（用 setWidget 的方式）
    ...

def _execute_code(self, code):
    try:
        exec(code, {"FreeCAD": __import__("FreeCAD"),
                    "Part":    __import__("Part"),
                    "FreeCADGui": __import__("FreeCADGui")})
    except Exception as e:
        self._append_chat("System", f"Execution error: {e}", "#c62828")
```

---

## 九、System Prompt 设计

```python
SYSTEM_PROMPT = """You are an AI assistant specialized in FreeCAD 3D modeling.
You help users create, modify, and analyze 3D models using FreeCAD's Python API.

Environment:
- FreeCAD 1.1
- Python 3.11
- PySide6 (NOT PySide2)

When writing code:
1. Always use PySide6 imports (from PySide6 import ...)
2. Use full Qt6 enum paths (e.g. Qt.DockWidgetArea.RightDockWidgetArea)
3. Check if FreeCAD.ActiveDocument exists before using it
4. Call doc.recompute() after modifying objects
5. Wrap geometry creation in try/except for robustness

Respond in the same language as the user.
When providing code, use ```python code blocks.
"""
```

---

## 十、Settings 对话框

```python
from PySide6.QtWidgets import QDialog, QFormLayout, QLineEdit, QDialogButtonBox
from PySide6.QtCore import Qt

class SettingsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("AI Copilot Settings")

        layout = QFormLayout(self)

        self.api_key_edit = QLineEdit()
        self.api_key_edit.setEchoMode(QLineEdit.EchoMode.Password)
        layout.addRow("API Key:", self.api_key_edit)

        self.model_edit = QLineEdit()
        self.model_edit.setPlaceholderText("deepseek-chat")
        layout.addRow("Model:", self.model_edit)

        self.base_url_edit = QLineEdit()
        self.base_url_edit.setPlaceholderText("https://api.deepseek.com/v1")
        layout.addRow("Base URL:", self.base_url_edit)

        btns = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok |
            QDialogButtonBox.StandardButton.Cancel
        )
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        layout.addRow(btns)

    def accept(self):
        # 保存到 FreeCAD 参数（跨会话持久化）
        params = FreeCAD.ParamGet("User parameter:BaseApp/Preferences/AICopilot")
        params.SetString("ApiKey",  self.api_key_edit.text())
        params.SetString("Model",   self.model_edit.text())
        params.SetString("BaseUrl", self.base_url_edit.text())
        super().accept()
```

> **FreeCAD 参数持久化**：用 `FreeCAD.ParamGet()` 读写，数据存储在 `user.cfg`，重启后保留。

---

## 十一、模型交互功能总结

### 当前已实现功能

| 功能 | 描述 |
|------|------|
| **自然语言建模** | 输入描述，AI 生成 FreeCAD Python 代码 |
| **流式输出** | AI 响应逐 token 显示，类 ChatGPT 效果 |
| **代码预览** | AI 返回的代码块高亮显示 |
| **一键执行** | 点击 ▶ Run 直接在 FreeCAD 中执行 AI 生成代码 |
| **多轮对话** | 保留对话历史，支持追问和修改 |
| **文件附加** | 支持 .md/.txt/.py 上下文注入（设计规格、已有脚本） |
| **Settings** | 通过对话框配置 API Key / 模型 / Base URL |
| **Stop** | 中断正在进行的 AI 请求 |
| **Clear** | 清空对话历史和附加文件 |

### 典型工作流

```
1. 打开 AI Copilot（视图 → 面板 → AI Copilot）
2. [可选] Attach File → 选择设计规格 .md 文件
3. 输入："根据附件中的喷管参数建模，生成 FreeCAD Python 脚本"
4. Ctrl+Enter 发送
5. AI 生成代码（流式输出）
6. 点击 ▶ Run → 模型在 FreeCAD 3D 视图中出现
7. 继续对话："修改喉径为 2.5mm 并重新生成"
```

### MD 文件作为输入的使用场景

| 场景 | 文件内容 | AI 动作 |
|------|---------|---------|
| 参数化建模 | 喷管几何参数表 | 生成参数化建模脚本 |
| 代码优化 | 现有 .py 建模脚本 | 重构/增加参数 |
| 知识辅助 | API 参考文档 | 回答 API 用法问题 |
| 批量建模 | CSV 参数列表（转 md） | 生成批量循环脚本 |

---

## 十二、安装与部署

```powershell
# 一键安装（覆盖式更新）
$src = "C:\Users\c_wyk\WorkBuddy\20260327161801\FreeCAD-AI-Copilot"
$dst = "$env:APPDATA\FreeCAD\Mod\FreeCAD-AI-Copilot"
if (Test-Path $dst) { Remove-Item $dst -Recurse -Force }
Copy-Item $src $dst -Recurse
Write-Host "Installed. Restart FreeCAD."
```

```powershell
# 诊断脚本（在 FreeCAD Python Console 执行）
exec(open(r"C:\Users\c_wyk\AppData\Roaming\FreeCAD\Mod\FreeCAD-AI-Copilot\diagnose.py", encoding="utf-8").read())
```

---

## 十三、常见问题与解决方案

| 问题 | 原因 | 解决方案 |
|------|------|---------|
| `ImportError: No module named PySide2` | FreeCAD 1.1 改用 PySide6 | 全部改为 `from PySide6 import ...` |
| `AttributeError: module 'Qt' has no attribute 'RightDockWidgetArea'` | Qt6 枚举路径变更 | 改用 `Qt.DockWidgetArea.RightDockWidgetArea` |
| `NameError: name '__file__' is not defined` | `exec()` 上下文无 `__file__` | 用 `__spec__.origin` 或硬编码路径 |
| `UnicodeDecodeError: 'gbk' codec can't decode` | .py 文件含中文，Windows GBK 读取 | 加 `# -*- coding: utf-8 -*-` 声明，或改用英文注释 |
| 面板不在菜单里 | Workbench 未正确注册 | 检查 `InitGui.py`，重启 FreeCAD |
| API 请求超时 | 网络问题或 Base URL 错误 | 检查 Settings 中 Base URL，确认 API Key 有效 |
