# FreeCAD AI Copilot Addon Development Reference

> Source: Summary of hands-on development experience (FreeCAD 1.1 + PySide6 + DeepSeek/OpenAI), 2026-03-29

---

## 1. Project Overview

FreeCAD AI Copilot is a FreeCAD addon that embeds into FreeCAD as a right-side dock panel (QDockWidget),
providing natural language chat, AI code generation and execution, file context injection, and other features.

**Entry point**: View → Panels → AI Copilot
**Addon structure**: Standard FreeCAD Addon (not a Workbench), registers the dock panel via `InitGui.py`
**Source location**: `C:\Users\c_wyk\WorkBuddy\20260327161801\FreeCAD-AI-Copilot\`
**Install directory**: `%APPDATA%\FreeCAD\Mod\FreeCAD-AI-Copilot\`

---

## 2. Key Environment Information

| Item | Value |
|------|-----|
| FreeCAD version | 1.1 |
| Python version | 3.11.14 (conda-forge) |
| Qt binding | **PySide6 6.8.3** (not PySide2!) |
| Operating system | Windows 11 |
| AI provider | DeepSeek / OpenAI (configurable) |

---

## 3. Addon Directory Structure

```
FreeCAD-AI-Copilot/
├── InitGui.py          # Addon entry: registers panel, menu
├── package.xml         # Addon metadata
└── core/
    ├── ai_panel.py     # Main panel UI (QDockWidget)
    ├── ai_worker.py    # AI request thread (QThread)
    └── settings.py     # Settings dialog (API Key / model selection)
```

---

## 4. PySide6 Compatibility Layer ⚠️ Critical

Before FreeCAD 1.0, PySide2 was used; **FreeCAD 1.1 switched to PySide6**, and enum paths changed across the board.

### 4.1 Import Changes

```python
# ❌ Old (PySide2)
from PySide2 import QtWidgets, QtCore, QtGui

# ✅ New (PySide6)
from PySide6 import QtWidgets, QtCore, QtGui
from PySide6.QtCore import Qt, QThread, Signal, QTimer
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QTextEdit, QLineEdit, QLabel, QFileDialog,
    QDockWidget, QSizePolicy, QFrame, QDialog, QDialogButtonBox)
```

### 4.2 Qt6 Enum Path Change Reference Table

| PySide2 syntax | PySide6 syntax |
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

### 4.3 `__file__` Is Undefined in exec()

```python
# ❌ Will raise an error in FreeCAD Python Console exec()
sys.path.insert(0, os.path.dirname(__file__))

# ✅ Three-level fallback
try:
    _dir = os.path.dirname(os.path.abspath(__file__))
except NameError:
    try:
        _dir = os.path.dirname(os.path.abspath(__spec__.origin))
    except Exception:
        _dir = r"C:\Users\c_wyk\AppData\Roaming\FreeCAD\Mod\FreeCAD-AI-Copilot"
```

### 4.4 No Chinese Characters Allowed in Source Files

On Windows, FreeCAD reads .py files using GBK encoding. If a file contains Chinese comments/strings,
a UnicodeDecodeError will be thrown on the C++ side in places such as `FreeCADGui.addCommand`.

**Solution**: Add an encoding declaration on the first line of every .py file, and keep comments pure ASCII:
```python
# -*- coding: utf-8 -*-
```
Or use English comments throughout (recommended).

---

## 5. InitGui.py: Registering the Dock Panel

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
    Registered as a Workbench but is actually an Addon;
    only uses the workbench's Initialize hook to add the menu.
    The real panel is a QDockWidget, not workbench content.
    """
    MenuText = "AI Copilot"
    ToolTip  = "AI modeling assistant"

    def Initialize(self):
        # Register the dock panel under the "View -> Panels" menu
        from core.ai_panel import AICopilotPanel
        panel = AICopilotPanel()
        FreeCADGui.getMainWindow().addDockWidget(
            Qt.DockWidgetArea.RightDockWidgetArea, panel
        )
        panel.hide()   # Hidden by default; toggle visibility via the menu

    def GetClassName(self):
        return "Gui::PythonWorkbench"


FreeCADGui.addWorkbench(AICopilotAddon())
```

> **Note**: The "View → Panels" menu entry for the dock panel is generated automatically by Qt (`QDockWidget.toggleViewAction()`),
> so there is no need to call `appendMenu` manually.

---

## 6. QDockWidget Panel: ai_panel.py
### Core Skeleton

```python
from PySide6.QtWidgets import QDockWidget, QWidget, QVBoxLayout
from PySide6.QtCore import Qt

class AICopilotPanel(QDockWidget):
    def __init__(self, parent=None):
        super().__init__("AI Copilot", parent)
        self.setObjectName("AICopilotPanel")   # Used for Qt state restoration

        container = QWidget()
        layout = QVBoxLayout(container)

        # ---- Chat display area ----
        self.chat_display = QTextEdit()
        self.chat_display.setReadOnly(True)
        layout.addWidget(self.chat_display)

        # ---- File attachment badge area ----
        self.badge_container = QWidget()
        self.badge_layout = QHBoxLayout(self.badge_container)
        self.badge_layout.setContentsMargins(0,0,0,0)
        layout.addWidget(self.badge_container)

        # ---- Input area ----
        self.input_box = QTextEdit()
        self.input_box.setMaximumHeight(80)
        layout.addWidget(self.input_box)

        # ---- Button row ----
        btn_row = QHBoxLayout()
        self.btn_attach = QPushButton("Attach File")
        self.btn_send   = QPushButton("Send")
        self.btn_stop   = QPushButton("Stop")
        self.btn_clear  = QPushButton("Clear")
        for b in [self.btn_attach, self.btn_stop, self.btn_send]:
            btn_row.addWidget(b)
        layout.addLayout(btn_row)

        self.setWidget(container)

        # Signal connections
        self.btn_attach.clicked.connect(self._on_attach)
        self.btn_send.clicked.connect(self._on_send)
        self.btn_clear.clicked.connect(self._on_clear)
```

### Keyboard Shortcut (Ctrl+Enter to Send)

```python
def keyPressEvent(self, event):
    if (event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter)
            and event.modifiers() == Qt.KeyboardModifier.ControlModifier):
        self._on_send()
    else:
        super().keyPressEvent(event)
```

---

## VII. File Attachment Feature

### 7.1 Implementation Principle

After the user clicks **Attach File**, the content of the selected file is read into memory and injected at the end of the system prompt when Send is pressed:

```
--- Attached file: nozzle_spec.md ---
```markdown
# Nozzle Parameter Specification
...
```
```

### 7.2 FileBadge Component (File Badge)

```python
class FileBadge(QWidget):
    removed = Signal(str)   # Emits the file path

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

### 7.3 File Content Injection

```python
ATTACH_CHAR_LIMIT = 12000   # Per-file character limit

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

### 7.4 Supported File Formats

| Format | Supported | Description |
|------|------|------|
| `.md` | ✅ | Read directly, used as design specification/knowledge document |
| `.txt` | ✅ | Read directly |
| `.py` | ✅ | Read as code context (lets the AI understand existing scripts) |
| `.pdf` | ⚠️ | Requires additional installation of `pdfminer.six` (not integrated) |

---

## VIII. AI Interaction: ai_worker.py (QThread)
### 8.1 Streaming Output Architecture

```python
from PySide6.QtCore import QThread, Signal
import requests, json

class AIWorker(QThread):
    token_received = Signal(str)   # Triggered once per token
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

### 8.2 Receiving Streaming Output on the Panel Side

```python
def _on_send(self):
    text = self.input_box.toPlainText().strip()
    if not text:
        return
    self.input_box.clear()

    messages = self._build_messages(text)

    self._current_response = ""
    self._append_chat("AI", "", "#1565C0")   # Insert an empty bubble first

    self.worker = AIWorker(messages, self.api_key, self.model, self.base_url)
    self.worker.token_received.connect(self._on_token)
    self.worker.finished.connect(self._on_finished)
    self.worker.error.connect(self._on_error)
    self.worker.start()

def _on_token(self, token):
    self._current_response += token
    # Update the content of the last bubble in real time
    cursor = self.chat_display.textCursor()
    cursor.movePosition(QTextCursor.MoveOperation.End)
    cursor.insertText(token)
    self.chat_display.setTextCursor(cursor)
    self.chat_display.ensureCursorVisible()
```

### 8.3 Code Block Detection and Run Button

After the AI finishes responding, scan for ` ```python ... ``` ` code blocks and inject a run button:

```python
import re

CODE_PATTERN = re.compile(r"```python\s*(.*?)```", re.DOTALL)

def _on_finished(self):
    # Record history
    self.history.append({"role": "assistant", "content": self._current_response})

    # Detect code blocks
    for match in CODE_PATTERN.finditer(self._current_response):
        code = match.group(1).strip()
        self._inject_run_button(code)

def _inject_run_button(self, code):
    btn = QPushButton("▶ Run in FreeCAD")
    btn.clicked.connect(lambda: self._execute_code(code))
    # Insert at the end of the chat display area (using setWidget)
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

## 9. System Prompt Design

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

## 10. Settings Dialog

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
        # Save to FreeCAD parameters (persisted across sessions)
        params = FreeCAD.ParamGet("User parameter:BaseApp/Preferences/AICopilot")
        params.SetString("ApiKey",  self.api_key_edit.text())
        params.SetString("Model",   self.model_edit.text())
        params.SetString("BaseUrl", self.base_url_edit.text())
        super().accept()
```

> **FreeCAD parameter persistence**: Use `FreeCAD.ParamGet()` to read and write; data is stored in `user.cfg` and retained after restart.

---

## 11. Summary of Model Interaction Features
### Currently Implemented Features

| Feature | Description |
|------|------|
| **Natural language modeling** | Enter a description, AI generates FreeCAD Python code |
| **Streaming output** | AI responses displayed token by token, ChatGPT-like effect |
| **Code preview** | Code blocks returned by AI are highlighted |
| **One-click execution** | Click ▶ Run to execute AI-generated code directly in FreeCAD |
| **Multi-turn conversation** | Preserves conversation history, supports follow-up questions and modifications |
| **File attachment** | Supports .md/.txt/.py context injection (design specs, existing scripts) |
| **Settings** | Configure API Key / model / Base URL via dialog |
| **Stop** | Interrupt an ongoing AI request |
| **Clear** | Clear conversation history and attached files |

### Typical Workflow

```
1. Open AI Copilot (View → Panels → AI Copilot)
2. [Optional] Attach File → select design spec .md file
3. Enter: "Model based on the nozzle parameters in the attachment, generate a FreeCAD Python script"
4. Ctrl+Enter to send
5. AI generates code (streaming output)
6. Click ▶ Run → model appears in the FreeCAD 3D view
7. Continue the conversation: "Change the throat diameter to 2.5mm and regenerate"
```

### Use Cases for MD Files as Input

| Scenario | File Content | AI Action |
|------|---------|---------|
| Parametric modeling | Nozzle geometry parameter table | Generate parametric modeling script |
| Code optimization | Existing .py modeling script | Refactor/add parameters |
| Knowledge assistance | API reference documentation | Answer API usage questions |
| Batch modeling | CSV parameter list (converted to md) | Generate batch loop script |

---

## 12. Installation and Deployment

```powershell
# One-click install (overwrite update)
$src = "C:\Users\c_wyk\WorkBuddy\20260327161801\FreeCAD-AI-Copilot"
$dst = "$env:APPDATA\FreeCAD\Mod\FreeCAD-AI-Copilot"
if (Test-Path $dst) { Remove-Item $dst -Recurse -Force }
Copy-Item $src $dst -Recurse
Write-Host "Installed. Restart FreeCAD."
```

```powershell
# Diagnostic script (execute in FreeCAD Python Console)
exec(open(r"C:\Users\c_wyk\AppData\Roaming\FreeCAD\Mod\FreeCAD-AI-Copilot\diagnose.py", encoding="utf-8").read())
```

---

## 13. Common Issues and Solutions

| Issue | Cause | Solution |
|------|------|---------|
| `ImportError: No module named PySide2` | FreeCAD 1.1 switched to PySide6 | Change all to `from PySide6 import ...` |
| `AttributeError: module 'Qt' has no attribute 'RightDockWidgetArea'` | Qt6 enum path changed | Change to `Qt.DockWidgetArea.RightDockWidgetArea` |
| `NameError: name '__file__' is not defined` | `exec()` context has no `__file__` | Use `__spec__.origin` or hardcode the path |
| `UnicodeDecodeError: 'gbk' codec can't decode` | .py file contains Chinese, Windows GBK reading | Add `# -*- coding: utf-8 -*-` declaration, or switch to English comments |
| Panel not in menu | Workbench not registered correctly | Check `InitGui.py`, restart FreeCAD |
| API request timeout | Network issue or wrong Base URL | Check Base URL in Settings, confirm API Key is valid |