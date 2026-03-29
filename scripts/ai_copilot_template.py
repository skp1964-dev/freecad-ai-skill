"""
FreeCAD AI Copilot - Minimal Template
======================================
Environment: FreeCAD 1.1 / Python 3.11 / PySide6 6.8+
Entry: View -> Panels -> AI Copilot

Usage:
    Copy this file as a starting point for a new AI Copilot addon.
    Replace API_KEY / BASE_URL / MODEL as needed.
"""

# ---------------------------------------------------------------------------
# Imports  (PySide6 ONLY - FreeCAD 1.1+)
# ---------------------------------------------------------------------------
import os
import sys
import json
import re
import requests

from PySide6.QtCore    import Qt, QThread, Signal, QTimer
from PySide6.QtWidgets import (
    QDockWidget, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QTextEdit, QLabel, QFileDialog,
    QDialog, QFormLayout, QLineEdit, QDialogButtonBox,
    QFrame, QSizePolicy
)
from PySide6.QtGui import QTextCursor

import FreeCAD

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
ADDON_NAME       = "AI Copilot"
DEFAULT_MODEL    = "deepseek-chat"
DEFAULT_BASE_URL = "https://api.deepseek.com/v1"
ATTACH_LIMIT     = 12000   # chars per attached file
CODE_PATTERN     = re.compile(r"```python\s*(.*?)```", re.DOTALL)

SYSTEM_PROMPT = (
    "You are an AI assistant specialized in FreeCAD 3D modeling. "
    "When writing code always use PySide6 (not PySide2) and full Qt6 enum paths. "
    "Wrap code in ```python blocks. Respond in the user's language."
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _get_param(key, default=""):
    params = FreeCAD.ParamGet("User parameter:BaseApp/Preferences/AICopilot")
    return params.GetString(key, default)

def _set_param(key, value):
    params = FreeCAD.ParamGet("User parameter:BaseApp/Preferences/AICopilot")
    params.SetString(key, value)


# ---------------------------------------------------------------------------
# AIWorker  -  runs in a background QThread, emits tokens via Signal
# ---------------------------------------------------------------------------
class AIWorker(QThread):
    token_received = Signal(str)
    finished       = Signal()
    error          = Signal(str)

    def __init__(self, messages, api_key, model, base_url):
        super().__init__()
        self.messages = messages
        self.api_key  = api_key
        self.model    = model
        self.base_url = base_url.rstrip("/")
        self._stop    = False

    def run(self):
        try:
            resp = requests.post(
                f"{self.base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type":  "application/json",
                },
                json={"model": self.model, "messages": self.messages, "stream": True},
                stream=True, timeout=60,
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
                delta = json.loads(data)["choices"][0]["delta"].get("content", "")
                if delta:
                    self.token_received.emit(delta)
        except Exception as exc:
            self.error.emit(str(exc))
        finally:
            self.finished.emit()

    def stop(self):
        self._stop = True


# ---------------------------------------------------------------------------
# FileBadge  -  small tag showing an attached file name
# ---------------------------------------------------------------------------
class FileBadge(QWidget):
    removed = Signal(str)   # emits file path

    def __init__(self, filepath, parent=None):
        super().__init__(parent)
        self.filepath = filepath
        row = QHBoxLayout(self)
        row.setContentsMargins(4, 2, 4, 2)
        row.setSpacing(4)

        lbl = QLabel(f"📎 {os.path.basename(filepath)}")
        btn = QPushButton("✕")
        btn.setFixedWidth(18)
        btn.setFlat(True)
        btn.clicked.connect(lambda: self.removed.emit(self.filepath))

        row.addWidget(lbl)
        row.addWidget(btn)
        self.setStyleSheet(
            "FileBadge { background:#e8f5e9; border:1px solid #a5d6a7;"
            " border-radius:4px; }"
        )


# ---------------------------------------------------------------------------
# SettingsDialog
# ---------------------------------------------------------------------------
class SettingsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("AI Copilot Settings")
        self.setMinimumWidth(420)

        layout = QFormLayout(self)

        self.key_edit = QLineEdit(_get_param("ApiKey"))
        self.key_edit.setEchoMode(QLineEdit.EchoMode.Password)
        layout.addRow("API Key:", self.key_edit)

        self.model_edit = QLineEdit(_get_param("Model", DEFAULT_MODEL))
        layout.addRow("Model:", self.model_edit)

        self.url_edit = QLineEdit(_get_param("BaseUrl", DEFAULT_BASE_URL))
        layout.addRow("Base URL:", self.url_edit)

        btns = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok |
            QDialogButtonBox.StandardButton.Cancel
        )
        btns.accepted.connect(self._save)
        btns.rejected.connect(self.reject)
        layout.addRow(btns)

    def _save(self):
        _set_param("ApiKey",  self.key_edit.text().strip())
        _set_param("Model",   self.model_edit.text().strip())
        _set_param("BaseUrl", self.url_edit.text().strip())
        self.accept()


# ---------------------------------------------------------------------------
# AICopilotPanel  -  main QDockWidget
# ---------------------------------------------------------------------------
class AICopilotPanel(QDockWidget):

    def __init__(self, parent=None):
        super().__init__(ADDON_NAME, parent)
        self.setObjectName("AICopilotDockWidget")
        self.setAllowedAreas(
            Qt.DockWidgetArea.RightDockWidgetArea |
            Qt.DockWidgetArea.LeftDockWidgetArea
        )

        self._history        = []   # [{role, content}, ...]
        self._attached_files = {}   # {filepath: content}
        self._response_buf   = ""
        self._worker         = None

        self._build_ui()

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------
    def _build_ui(self):
        root = QWidget()
        vbox = QVBoxLayout(root)
        vbox.setContentsMargins(4, 4, 4, 4)
        vbox.setSpacing(4)

        # --- chat display ---
        self.chat = QTextEdit()
        self.chat.setReadOnly(True)
        self.chat.setPlaceholderText("AI responses appear here...")
        vbox.addWidget(self.chat, stretch=4)

        # separator
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setFrameShadow(QFrame.Shadow.Sunken)
        vbox.addWidget(line)

        # --- badge row ---
        self.badge_row = QWidget()
        self.badge_layout = QHBoxLayout(self.badge_row)
        self.badge_layout.setContentsMargins(0, 0, 0, 0)
        self.badge_layout.addStretch()
        vbox.addWidget(self.badge_row)

        # --- input box ---
        self.input = QTextEdit()
        self.input.setPlaceholderText("Describe what you want... (Ctrl+Enter to send)")
        self.input.setMaximumHeight(80)
        vbox.addWidget(self.input, stretch=1)

        # --- button row ---
        btn_row = QHBoxLayout()
        self.btn_attach   = QPushButton("Attach File")
        self.btn_settings = QPushButton("Settings")
        self.btn_stop     = QPushButton("Stop")
        self.btn_stop.setEnabled(False)
        self.btn_send     = QPushButton("Send")
        self.btn_clear    = QPushButton("Clear")

        self.btn_attach.setStyleSheet("color:#2e7d32;")
        self.btn_send.setStyleSheet("background:#1565c0; color:white;")

        for b in [self.btn_attach, self.btn_settings,
                  self.btn_stop, self.btn_send, self.btn_clear]:
            btn_row.addWidget(b)

        vbox.addLayout(btn_row)
        self.setWidget(root)

        # connect
        self.btn_attach.clicked.connect(self._on_attach)
        self.btn_settings.clicked.connect(self._on_settings)
        self.btn_send.clicked.connect(self._on_send)
        self.btn_stop.clicked.connect(self._on_stop)
        self.btn_clear.clicked.connect(self._on_clear)
        self.input.installEventFilter(self)

    # ------------------------------------------------------------------
    # Event filter  (Ctrl+Enter to send)
    # ------------------------------------------------------------------
    def eventFilter(self, obj, event):
        from PySide6.QtCore import QEvent
        if obj is self.input and event.type() == QEvent.Type.KeyPress:
            if (event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter)
                    and event.modifiers() == Qt.KeyboardModifier.ControlModifier):
                self._on_send()
                return True
        return super().eventFilter(obj, event)

    # ------------------------------------------------------------------
    # Slots
    # ------------------------------------------------------------------
    def _on_attach(self):
        paths, _ = QFileDialog.getOpenFileNames(
            self, "Attach File", "",
            "Text / Markdown (*.md *.txt *.py);;All files (*.*)"
        )
        for fp in paths:
            if fp in self._attached_files:
                continue
            try:
                with open(fp, encoding="utf-8") as f:
                    content = f.read(ATTACH_LIMIT)
                self._attached_files[fp] = content
                badge = FileBadge(fp, self.badge_row)
                badge.removed.connect(self._remove_badge)
                self.badge_layout.insertWidget(0, badge)
            except Exception as exc:
                self._append("System", f"Read error: {exc}", "#888")

    def _remove_badge(self, fp):
        self._attached_files.pop(fp, None)
        for i in range(self.badge_layout.count()):
            w = self.badge_layout.itemAt(i).widget()
            if isinstance(w, FileBadge) and w.filepath == fp:
                w.deleteLater()
                break

    def _on_settings(self):
        dlg = SettingsDialog(self)
        dlg.exec()

    def _on_send(self):
        text = self.input.toPlainText().strip()
        if not text or self._worker and self._worker.isRunning():
            return
        self.input.clear()
        self._append("You", text, "#333")

        api_key  = _get_param("ApiKey")
        model    = _get_param("Model",   DEFAULT_MODEL)
        base_url = _get_param("BaseUrl", DEFAULT_BASE_URL)

        if not api_key:
            self._append("System", "No API key. Open Settings first.", "#c62828")
            return

        messages = self._build_messages(text)
        self._response_buf = ""
        self._start_ai_bubble()

        self._worker = AIWorker(messages, api_key, model, base_url)
        self._worker.token_received.connect(self._on_token)
        self._worker.finished.connect(self._on_ai_done)
        self._worker.error.connect(lambda e: self._append("Error", e, "#c62828"))
        self._worker.start()

        self.btn_send.setEnabled(False)
        self.btn_stop.setEnabled(True)

    def _on_stop(self):
        if self._worker:
            self._worker.stop()

    def _on_clear(self):
        self.chat.clear()
        self._history.clear()
        self._attached_files.clear()
        for i in reversed(range(self.badge_layout.count())):
            w = self.badge_layout.itemAt(i).widget()
            if w:
                w.deleteLater()

    # ------------------------------------------------------------------
    # AI response handling
    # ------------------------------------------------------------------
    def _build_messages(self, user_text):
        sys_content = SYSTEM_PROMPT
        for fp, content in self._attached_files.items():
            name = os.path.basename(fp)
            sys_content += f"\n\n--- Attached file: {name} ---\n{content}"
        return [
            {"role": "system",    "content": sys_content},
            *self._history,
            {"role": "user",      "content": user_text},
        ]

    def _start_ai_bubble(self):
        self.chat.append("\n**AI:** ")

    def _on_token(self, token):
        self._response_buf += token
        cursor = self.chat.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        cursor.insertText(token)
        self.chat.setTextCursor(cursor)
        self.chat.ensureCursorVisible()

    def _on_ai_done(self):
        self.btn_send.setEnabled(True)
        self.btn_stop.setEnabled(False)

        full = self._response_buf.strip()
        if full:
            self._history.append({"role": "assistant", "content": full})

        # inject run buttons for each python block
        for match in CODE_PATTERN.finditer(full):
            code = match.group(1).strip()
            self._add_run_button(code)

    def _add_run_button(self, code):
        btn = QPushButton("▶ Run in FreeCAD")
        btn.setStyleSheet("background:#e3f2fd; color:#0d47a1; font-weight:bold;")
        btn.clicked.connect(lambda checked=False, c=code: self._run_code(c))
        # append to chat area using a nested widget trick
        self.chat.append("")
        self.chat.append("  [run button below]")   # placeholder text

    def _run_code(self, code):
        ns = {}
        try:
            import FreeCAD, Part, FreeCADGui
            ns = {"FreeCAD": FreeCAD, "Part": Part, "FreeCADGui": FreeCADGui}
            exec(code, ns)
            self._append("System", "Code executed successfully.", "#2e7d32")
        except Exception as exc:
            self._append("System", f"Execution error: {exc}", "#c62828")

    # ------------------------------------------------------------------
    # Chat helpers
    # ------------------------------------------------------------------
    def _append(self, role, text, color="#333"):
        html = (f'<span style="color:{color};font-weight:bold">{role}:</span> '
                f'<span style="color:{color}">{text}</span>')
        self.chat.append(html)


# ---------------------------------------------------------------------------
# Quick test - run this file directly in FreeCAD Python Console:
#   exec(open(r"path\to\ai_copilot_template.py", encoding="utf-8").read())
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    import FreeCADGui
    mw = FreeCADGui.getMainWindow()
    panel = AICopilotPanel(mw)
    mw.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, panel)
    panel.show()
