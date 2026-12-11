# Creating FreeCAD GUI Tools and Task Panels

> Source: FreeCAD official manual python_scripting/creating_interface_tools.md  
> **Update (2026-03-29)**: Added FreeCAD 1.1 / PySide6 compatibility layer

## ⚠️ PySide Version Notes

| FreeCAD Version | Qt Binding | Notes |
|-------------|---------|------|
| 0.x ~ 1.0   | PySide2 | Legacy, enums do not require namespaces |
| **1.1+ (current)** | **PySide6** | **Enums must use full paths** |

### FreeCAD 1.1 must use PySide6

```python
# ✅ FreeCAD 1.1+
from PySide6 import QtWidgets, QtCore, QtGui
from PySide6.QtCore import Qt, Signal, QThread
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QTextEdit, QLabel, QFileDialog, QDockWidget,
    QDialog, QDialogButtonBox, QFrame, QLineEdit)
```

### Qt6 enum full-path reference

```python
# Dock / orientation
Qt.DockWidgetArea.RightDockWidgetArea   # (formerly Qt.RightDockWidgetArea)
Qt.DockWidgetArea.LeftDockWidgetArea
Qt.Orientation.Horizontal               # (formerly Qt.Horizontal)

# Keyboard
Qt.Key.Key_Return                       # (formerly Qt.Key_Return)
Qt.Key.Key_Enter
Qt.KeyboardModifier.ControlModifier     # (formerly Qt.ControlModifier)

# Text cursor
QTextCursor.MoveOperation.End           # (formerly QTextCursor.End)

# Frame style
QFrame.Shape.HLine                      # (formerly QFrame.HLine)
QFrame.Shadow.Sunken                    # (formerly QFrame.Sunken)

# Dialog
QDialog.DialogCode.Accepted             # (formerly QDialog.Accepted)
QDialogButtonBox.StandardButton.Ok      # (formerly QDialogButtonBox.Ok)

# Input field
QLineEdit.EchoMode.Password             # (formerly QLineEdit.Password)

# Size policy
QSizePolicy.Policy.Expanding            # (formerly QSizePolicy.Expanding)

# exec
dlg.exec()                              # (formerly dlg.exec_())
```

---



## Overview

FreeCAD uses the **Qt framework** (via PySide2 bindings) to build its GUI. There are two main patterns for creating custom tools:

1. **TaskPanel** — displayed in the left panel area, conforming to the standard FreeCAD workflow
2. **Standalone dialog** — a pop-up window, suitable for simple interactions

---

## TaskPanel pattern (recommended)

The TaskPanel is FreeCAD's standard GUI pattern. It is displayed in the left "Tasks" panel area and automatically adds OK / Cancel buttons.

### Basic TaskPanel template

```python
import FreeCAD, FreeCADGui, Part
from PySide2 import QtWidgets, QtCore

class MyToolPanel:
    """Standard FreeCAD task panel"""
    
    def __init__(self):
        # Method 1: build the interface in code
        self.form = QtWidgets.QWidget()
        self.form.setWindowTitle("My Tool")
        
        layout = QtWidgets.QVBoxLayout(self.form)
        
        # Add a label
        layout.addWidget(QtWidgets.QLabel("Length (mm):"))
        
        # Add an input field
        self.length_input = QtWidgets.QDoubleSpinBox()
        self.length_input.setRange(0.1, 10000)
        self.length_input.setValue(50.0)
        self.length_input.setSuffix(" mm")
        layout.addWidget(self.length_input)
        
        layout.addWidget(QtWidgets.QLabel("Width (mm):"))
        self.width_input = QtWidgets.QDoubleSpinBox()
        self.width_input.setRange(0.1, 10000)
        self.width_input.setValue(30.0)
        self.width_input.setSuffix(" mm")
        layout.addWidget(self.width_input)
        
        layout.addStretch()  # Spacer, pushes the widgets to the top
    
    def accept(self):
        """Called when the user clicks OK"""
        length = self.length_input.value()
        width = self.width_input.value()
        
        if length == 0 or width == 0:
            QtWidgets.QMessageBox.warning(None, "Error", "Values cannot be 0!")
            return
        
        # Perform the operation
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
        
        # Close the panel
        FreeCADGui.Control.closeDialog()
    
    def reject(self):
        """Called when the user clicks Cancel"""
        FreeCADGui.Control.closeDialog()
    
    def getStandardButtons(self):
        """Return the button type (optional, defaults to OK+Cancel)"""
        return int(QtWidgets.QDialogButtonBox.Ok | QtWidgets.QDialogButtonBox.Cancel)


# Show the task panel
def showMyTool():
    panel = MyToolPanel()
    FreeCADGui.Control.showDialog(panel)
```

### Loading the interface from a .ui file (recommended for complex interfaces)

```python
import FreeCAD, FreeCADGui, os
from PySide2 import QtWidgets

class MyToolFromUI:
    def __init__(self):
        # Load a .ui file generated by Qt Designer
        ui_file = os.path.join(os.path.dirname(__file__), "my_tool.ui")
        self.form = FreeCADGui.PySideUic.loadUi(ui_file)
    
    def accept(self):
        # Access by widget name (matching the objectName in the .ui file)
        length = self.form.spinLength.value()
        width  = self.form.spinWidth.value()
        height = self.form.spinHeight.value()
        
        # ... processing logic ...
        FreeCADGui.Control.closeDialog()
    
    def reject(self):
        FreeCADGui.Control.closeDialog()
```

---
## FreeCAD Command Mode

In FreeCAD, toolbar buttons and menu items are all **Commands**. Creating a custom command:

```python
import FreeCAD, FreeCADGui
from PySide2 import QtGui

class MyCommand:
    """Custom FreeCAD command"""
    
    def GetResources(self):
        """Return the command's metadata"""
        return {
            "Pixmap": "path/to/icon.svg",  # or an XPM string
            "MenuText": "My Tool",
            "ToolTip": "Create a custom shape",
            "Accel": "Ctrl+M",  # shortcut key (optional)
        }
    
    def IsActive(self):
        """Control when the command is available"""
        return FreeCAD.ActiveDocument is not None
    
    def Activated(self):
        """Executed when the command is triggered"""
        panel = MyToolPanel()  # create the task panel
        FreeCADGui.Control.showDialog(panel)


# Register the command (required)
FreeCADGui.addCommand("My_Tool", MyCommand())
```

---

## Workbench Structure

The standard structure for creating a custom workbench (Addon):

```
MyWorkbench/
├── Init.py           # Non-GUI initialization (optional)
├── InitGui.py        # GUI initialization (required)
├── MyWorkbench.py    # Workbench class definition
├── commands/         # Command definition files
│   ├── cmd_create.py
│   └── cmd_modify.py
├── icons/            # Icon files
│   └── MyTool.svg
└── ui/               # .ui interface files (optional)
    └── my_tool.ui
```

### InitGui.py Template

```python
import FreeCAD, FreeCADGui

class MyWorkbench(FreeCADGui.Workbench):
    MenuText = "My Workbench"
    ToolTip  = "A custom workbench"
    Icon     = ""  # icon path or XPM
    
    def Initialize(self):
        """Called when the workbench is first activated"""
        import MyCommands  # import the command definition module
        
        # Register commands
        self.list = ["My_Tool_1", "My_Tool_2"]
        
        # Add menu
        self.appendMenu("My Tools", self.list)
        
        # Add toolbar
        self.appendToolbar("My Tools", self.list)
    
    def Activated(self):
        """Called when switching to this workbench"""
        FreeCAD.Console.PrintMessage("My Workbench activated\n")
    
    def Deactivated(self):
        """Called when switching away"""
        pass
    
    def GetClassName(self):
        return "Gui::PythonWorkbench"


# Register the workbench
FreeCADGui.addWorkbench(MyWorkbench())
```

---

## Common Qt Widgets Quick Reference

```python
from PySide2 import QtWidgets, QtCore, QtGui

# Layouts
layout = QtWidgets.QVBoxLayout()   # vertical layout
layout = QtWidgets.QHBoxLayout()   # horizontal layout
layout = QtWidgets.QGridLayout()   # grid layout
layout = QtWidgets.QFormLayout()   # form layout (label + widget pairs)

# Basic widgets
label   = QtWidgets.QLabel("Text")
button  = QtWidgets.QPushButton("Button")
check   = QtWidgets.QCheckBox("Option")
combo   = QtWidgets.QComboBox()
line    = QtWidgets.QLineEdit()           # single-line text
text    = QtWidgets.QTextEdit()           # multi-line text
spinbox = QtWidgets.QSpinBox()            # integer spin box
dspin   = QtWidgets.QDoubleSpinBox()      # floating-point spin box
slider  = QtWidgets.QSlider(QtCore.Qt.Horizontal)

# Containers
groupbox = QtWidgets.QGroupBox("Group Title")
tabs     = QtWidgets.QTabWidget()
splitter = QtWidgets.QSplitter(QtCore.Qt.Vertical)

# Dialogs
msg = QtWidgets.QMessageBox.information(None, "Title", "Content")
warn = QtWidgets.QMessageBox.warning(None, "Warning", "Content")
reply = QtWidgets.QMessageBox.question(None, "Confirm", "Continue?",
    QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No)

# File dialogs
filename, _ = QtWidgets.QFileDialog.getOpenFileName(None, "Select File", "", "STEP (*.step *.stp)")
dirname = QtWidgets.QFileDialog.getExistingDirectory(None, "Select Folder")
```

---

## 3D View Interaction

```python
import FreeCADGui

# Get the 3D view
view = FreeCADGui.ActiveDocument.ActiveView

# Fit the view (show all objects)
view.fitAll()

# Set the view direction
view.viewTop()
view.viewFront()
view.viewRight()
view.viewIsometric()

# Screenshot
view.saveImage("/path/to/screenshot.png", 1920, 1080, "White")

# Get the mouse click position (3D coordinates)
info = view.getPoint(x_screen, y_screen)

# Highlight an object
FreeCADGui.Selection.addSelection(doc.MyObject)
```

---

## Common Pattern: Observer

```python
import FreeCAD

class DocumentObserver:
    """Listen for document events"""
    
    def slotCreatedObject(self, obj):
        FreeCAD.Console.PrintMessage(f"Object created: {obj.Name}\n")
    
    def slotDeletedObject(self, obj):
        FreeCAD.Console.PrintMessage(f"Object deleted: {obj.Name}\n")
    
    def slotChangedObject(self, obj, prop):
        FreeCAD.Console.PrintMessage(f"Object changed: {obj.Name}.{prop}\n")


# Register the observer
observer = DocumentObserver()
FreeCAD.addDocumentObserver(observer)

# Remove the observer
FreeCAD.removeDocumentObserver(observer)
```

---

## Further Reading

- Dialog creation tutorial: https://wiki.freecad.org/Dialog_creation
- PySide6 tutorial: https://wiki.freecad.org/PySide
- Workbench creation guide: https://wiki.freecad.org/Workbench_creation
- Qt6 official documentation: https://doc.qt.io/qt-6/
- FreeCAD Command API: https://wiki.freecad.org/Command_API
- **AI Copilot plugin development (hands-on)**: `references/10_ai_copilot_dev.md`