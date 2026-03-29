# 创建 FreeCAD GUI 工具与任务面板

> 来源：FreeCAD 官方手册 python_scripting/creating_interface_tools.md  
> **更新（2026-03-29）**：补充 FreeCAD 1.1 / PySide6 兼容层

## ⚠️ PySide 版本说明

| FreeCAD 版本 | Qt 绑定 | 备注 |
|-------------|---------|------|
| 0.x ~ 1.0   | PySide2 | 旧版，枚举无需命名空间 |
| **1.1+（当前）** | **PySide6** | **枚举须完整路径** |

### FreeCAD 1.1 必须使用 PySide6

```python
# ✅ FreeCAD 1.1+
from PySide6 import QtWidgets, QtCore, QtGui
from PySide6.QtCore import Qt, Signal, QThread
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QTextEdit, QLabel, QFileDialog, QDockWidget,
    QDialog, QDialogButtonBox, QFrame, QLineEdit)
```

### Qt6 枚举完整路径对照

```python
# Dock / 方向
Qt.DockWidgetArea.RightDockWidgetArea   # (原 Qt.RightDockWidgetArea)
Qt.DockWidgetArea.LeftDockWidgetArea
Qt.Orientation.Horizontal               # (原 Qt.Horizontal)

# 键盘
Qt.Key.Key_Return                       # (原 Qt.Key_Return)
Qt.Key.Key_Enter
Qt.KeyboardModifier.ControlModifier     # (原 Qt.ControlModifier)

# 文本光标
QTextCursor.MoveOperation.End           # (原 QTextCursor.End)

# 框架样式
QFrame.Shape.HLine                      # (原 QFrame.HLine)
QFrame.Shadow.Sunken                    # (原 QFrame.Sunken)

# 对话框
QDialog.DialogCode.Accepted             # (原 QDialog.Accepted)
QDialogButtonBox.StandardButton.Ok      # (原 QDialogButtonBox.Ok)

# 输入框
QLineEdit.EchoMode.Password             # (原 QLineEdit.Password)

# 大小策略
QSizePolicy.Policy.Expanding            # (原 QSizePolicy.Expanding)

# exec
dlg.exec()                              # (原 dlg.exec_())
```

---



## 概述

FreeCAD 使用 **Qt 框架**（通过 PySide2 绑定）构建 GUI。创建自定义工具有两种主要模式：

1. **TaskPanel（任务面板）** — 在左侧面板区域显示，符合 FreeCAD 标准工作流
2. **独立对话框** — 弹出式窗口，适合简单交互

---

## TaskPanel 模式（推荐）

TaskPanel 是 FreeCAD 的标准 GUI 模式，在左侧"Tasks"面板区域显示，自动添加 OK / Cancel 按钮。

### 基础 TaskPanel 模板

```python
import FreeCAD, FreeCADGui, Part
from PySide2 import QtWidgets, QtCore

class MyToolPanel:
    """标准 FreeCAD 任务面板"""
    
    def __init__(self):
        # 方式1：用代码构建界面
        self.form = QtWidgets.QWidget()
        self.form.setWindowTitle("我的工具")
        
        layout = QtWidgets.QVBoxLayout(self.form)
        
        # 添加标签
        layout.addWidget(QtWidgets.QLabel("长度 (mm):"))
        
        # 添加输入框
        self.length_input = QtWidgets.QDoubleSpinBox()
        self.length_input.setRange(0.1, 10000)
        self.length_input.setValue(50.0)
        self.length_input.setSuffix(" mm")
        layout.addWidget(self.length_input)
        
        layout.addWidget(QtWidgets.QLabel("宽度 (mm):"))
        self.width_input = QtWidgets.QDoubleSpinBox()
        self.width_input.setRange(0.1, 10000)
        self.width_input.setValue(30.0)
        self.width_input.setSuffix(" mm")
        layout.addWidget(self.width_input)
        
        layout.addStretch()  # 弹簧，将组件推到顶部
    
    def accept(self):
        """用户点击 OK 时调用"""
        length = self.length_input.value()
        width = self.width_input.value()
        
        if length == 0 or width == 0:
            QtWidgets.QMessageBox.warning(None, "错误", "数值不能为 0！")
            return
        
        # 执行操作
        doc = FreeCAD.ActiveDocument or FreeCAD.newDocument()
        obj = doc.addObject("Part::Feature", "MyShape")
        
        face = Part.Face(Part.Wire([
            Part.makeLine(FreeCAD.Vector(0,0,0), FreeCAD.Vector(length,0,0)),
            Part.makeLine(FreeCAD.Vector(length,0,0), FreeCAD.Vector(length,width,0)),
            Part.makeLine(FreeCAD.Vector(length,width,0), FreeCAD.Vector(0,width,0)),
            Part.makeLine(FreeCAD.Vector(0,width,0), FreeCAD.Vector(0,0,0)),
        ]))
        obj.Shape = face
        doc.recompute()
        
        # 关闭面板
        FreeCADGui.Control.closeDialog()
    
    def reject(self):
        """用户点击 Cancel 时调用"""
        FreeCADGui.Control.closeDialog()
    
    def getStandardButtons(self):
        """返回按钮类型（可选，默认 OK+Cancel）"""
        return int(QtWidgets.QDialogButtonBox.Ok | QtWidgets.QDialogButtonBox.Cancel)


# 显示任务面板
def showMyTool():
    panel = MyToolPanel()
    FreeCADGui.Control.showDialog(panel)
```

### 从 .ui 文件加载界面（推荐用于复杂界面）

```python
import FreeCAD, FreeCADGui, os
from PySide2 import QtWidgets

class MyToolFromUI:
    def __init__(self):
        # 加载 Qt Designer 生成的 .ui 文件
        ui_file = os.path.join(os.path.dirname(__file__), "my_tool.ui")
        self.form = FreeCADGui.PySideUic.loadUi(ui_file)
    
    def accept(self):
        # 通过控件名称访问（与 .ui 文件中的 objectName 一致）
        length = self.form.spinLength.value()
        width  = self.form.spinWidth.value()
        height = self.form.spinHeight.value()
        
        # ... 处理逻辑 ...
        FreeCADGui.Control.closeDialog()
    
    def reject(self):
        FreeCADGui.Control.closeDialog()
```

---

## FreeCAD 命令（Command）模式

在 FreeCAD 中，工具栏按钮和菜单项都是 **Command**（命令）。创建自定义命令：

```python
import FreeCAD, FreeCADGui
from PySide2 import QtGui

class MyCommand:
    """自定义 FreeCAD 命令"""
    
    def GetResources(self):
        """返回命令的元数据"""
        return {
            "Pixmap": "path/to/icon.svg",  # 或 XPM 字符串
            "MenuText": "我的工具",
            "ToolTip": "创建一个自定义形状",
            "Accel": "Ctrl+M",  # 快捷键（可选）
        }
    
    def IsActive(self):
        """控制命令何时可用"""
        return FreeCAD.ActiveDocument is not None
    
    def Activated(self):
        """命令被触发时执行"""
        panel = MyToolPanel()  # 创建任务面板
        FreeCADGui.Control.showDialog(panel)


# 注册命令（必须）
FreeCADGui.addCommand("My_Tool", MyCommand())
```

---

## 工作台（Workbench）结构

创建自定义工作台（Addon）的标准结构：

```
MyWorkbench/
├── Init.py           # 无 GUI 初始化（可选）
├── InitGui.py        # GUI 初始化（必须）
├── MyWorkbench.py    # 工作台类定义
├── commands/         # 命令定义文件
│   ├── cmd_create.py
│   └── cmd_modify.py
├── icons/            # 图标文件
│   └── MyTool.svg
└── ui/               # .ui 界面文件（可选）
    └── my_tool.ui
```

### InitGui.py 模板

```python
import FreeCAD, FreeCADGui

class MyWorkbench(FreeCADGui.Workbench):
    MenuText = "My Workbench"
    ToolTip  = "A custom workbench"
    Icon     = ""  # 图标路径或 XPM
    
    def Initialize(self):
        """工作台首次激活时调用"""
        import MyCommands  # 导入命令定义模块
        
        # 注册命令
        self.list = ["My_Tool_1", "My_Tool_2"]
        
        # 添加菜单
        self.appendMenu("My Tools", self.list)
        
        # 添加工具栏
        self.appendToolbar("My Tools", self.list)
    
    def Activated(self):
        """切换到此工作台时调用"""
        FreeCAD.Console.PrintMessage("My Workbench activated\n")
    
    def Deactivated(self):
        """切换离开时调用"""
        pass
    
    def GetClassName(self):
        return "Gui::PythonWorkbench"


# 注册工作台
FreeCADGui.addWorkbench(MyWorkbench())
```

---

## Qt 常用控件速查

```python
from PySide2 import QtWidgets, QtCore, QtGui

# 布局
layout = QtWidgets.QVBoxLayout()   # 垂直布局
layout = QtWidgets.QHBoxLayout()   # 水平布局
layout = QtWidgets.QGridLayout()   # 网格布局
layout = QtWidgets.QFormLayout()   # 表单布局（标签+控件对）

# 基础控件
label   = QtWidgets.QLabel("文本")
button  = QtWidgets.QPushButton("按钮")
check   = QtWidgets.QCheckBox("选项")
combo   = QtWidgets.QComboBox()
line    = QtWidgets.QLineEdit()           # 单行文本
text    = QtWidgets.QTextEdit()           # 多行文本
spinbox = QtWidgets.QSpinBox()            # 整数微调框
dspin   = QtWidgets.QDoubleSpinBox()      # 浮点数微调框
slider  = QtWidgets.QSlider(QtCore.Qt.Horizontal)

# 容器
groupbox = QtWidgets.QGroupBox("分组标题")
tabs     = QtWidgets.QTabWidget()
splitter = QtWidgets.QSplitter(QtCore.Qt.Vertical)

# 对话框
msg = QtWidgets.QMessageBox.information(None, "标题", "内容")
warn = QtWidgets.QMessageBox.warning(None, "警告", "内容")
reply = QtWidgets.QMessageBox.question(None, "确认", "是否继续？",
    QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No)

# 文件对话框
filename, _ = QtWidgets.QFileDialog.getOpenFileName(None, "选择文件", "", "STEP (*.step *.stp)")
dirname = QtWidgets.QFileDialog.getExistingDirectory(None, "选择文件夹")
```

---

## 3D 视图交互

```python
import FreeCADGui

# 获取 3D 视图
view = FreeCADGui.ActiveDocument.ActiveView

# 适应视图（显示所有对象）
view.fitAll()

# 设置视图方向
view.viewTop()
view.viewFront()
view.viewRight()
view.viewIsometric()

# 截图
view.saveImage("/path/to/screenshot.png", 1920, 1080, "White")

# 获取鼠标点击位置（3D 坐标）
info = view.getPoint(x_screen, y_screen)

# 高亮对象
FreeCADGui.Selection.addSelection(doc.MyObject)
```

---

## 常见模式：观察者（Observer）

```python
import FreeCAD

class DocumentObserver:
    """监听文档事件"""
    
    def slotCreatedObject(self, obj):
        FreeCAD.Console.PrintMessage(f"对象创建: {obj.Name}\n")
    
    def slotDeletedObject(self, obj):
        FreeCAD.Console.PrintMessage(f"对象删除: {obj.Name}\n")
    
    def slotChangedObject(self, obj, prop):
        FreeCAD.Console.PrintMessage(f"对象变化: {obj.Name}.{prop}\n")


# 注册观察者
observer = DocumentObserver()
FreeCAD.addDocumentObserver(observer)

# 移除观察者
FreeCAD.removeDocumentObserver(observer)
```

---

## 扩展阅读

- 对话框创建教程：https://wiki.freecad.org/Dialog_creation
- PySide6 教程：https://wiki.freecad.org/PySide
- 工作台创建指南：https://wiki.freecad.org/Workbench_creation
- Qt6 官方文档：https://doc.qt.io/qt-6/
- FreeCAD 命令 API：https://wiki.freecad.org/Command_API
- **AI Copilot 插件开发（实战）**：`references/10_ai_copilot_dev.md`
