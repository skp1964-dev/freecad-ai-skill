"""
FreeCAD Addon 工作台模板
========================
复制此目录作为新 Addon 的起点。

目录结构:
  MyAddon/
  ├── Init.py          (无头初始化)
  ├── InitGui.py       (GUI 初始化，本文件)
  ├── commands.py      (命令定义)
  └── icons/
      └── tool_icon.svg

用法:
  将 MyAddon 目录放入 FreeCAD 的 Mod 目录:
    Windows: %APPDATA%/FreeCAD/Mod/
    Linux:   ~/.local/share/FreeCAD/Mod/
    macOS:   ~/Library/Application Support/FreeCAD/Mod/
  重启 FreeCAD 后工作台自动出现。
"""

# ============================================================
# Init.py  —— 无头模式初始化（可以在命令行 FreeCADCmd 中运行）
# ============================================================
INIT_PY = '''
# Init.py
import FreeCAD

FreeCAD.Console.PrintLog("MyAddon Init.py loaded\\n")
'''

# ============================================================
# InitGui.py  —— GUI 模式初始化
# ============================================================
INIT_GUI_PY = '''
# InitGui.py
import FreeCAD, FreeCADGui

class MyAddonWorkbench(FreeCADGui.Workbench):
    """自定义工作台"""
    
    MenuText = "My Addon"
    ToolTip  = "A custom FreeCAD workbench"
    Icon     = ""  # 替换为 SVG 图标路径
    
    def Initialize(self):
        """工作台首次激活时加载命令"""
        # 导入命令定义（会自动注册）
        import MyAddon_commands as commands  # noqa: F401
        
        # 命令名列表（与 FreeCADGui.addCommand 中的名称一致）
        self.cmdList = [
            "MyAddon_CreateBox",
            "MyAddon_ExportSTEP",
        ]
        
        # 添加菜单
        self.appendMenu("My Addon", self.cmdList)
        
        # 添加工具栏
        self.appendToolbar("My Addon Tools", self.cmdList)
        
        FreeCAD.Console.PrintLog("MyAddon workbench initialized\\n")
    
    def Activated(self):
        pass
    
    def Deactivated(self):
        pass
    
    def GetClassName(self):
        return "Gui::PythonWorkbench"


FreeCADGui.addWorkbench(MyAddonWorkbench())
'''

# ============================================================
# MyAddon_commands.py  —— 命令定义
# ============================================================
COMMANDS_PY = '''
# MyAddon_commands.py
import FreeCAD, FreeCADGui, Part

# ---- 命令 1：创建立方体 ----

class CreateBoxPanel:
    """任务面板：通过 GUI 输入参数创建立方体"""
    
    def __init__(self):
        from PySide2 import QtWidgets
        
        self.form = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(self.form)
        
        form_layout = QtWidgets.QFormLayout()
        
        self.spin_l = QtWidgets.QDoubleSpinBox()
        self.spin_l.setRange(0.1, 10000); self.spin_l.setValue(20); self.spin_l.setSuffix(" mm")
        
        self.spin_w = QtWidgets.QDoubleSpinBox()
        self.spin_w.setRange(0.1, 10000); self.spin_w.setValue(15); self.spin_w.setSuffix(" mm")
        
        self.spin_h = QtWidgets.QDoubleSpinBox()
        self.spin_h.setRange(0.1, 10000); self.spin_h.setValue(10); self.spin_h.setSuffix(" mm")
        
        form_layout.addRow("长度:", self.spin_l)
        form_layout.addRow("宽度:", self.spin_w)
        form_layout.addRow("高度:", self.spin_h)
        layout.addLayout(form_layout)
        layout.addStretch()
    
    def accept(self):
        l, w, h = self.spin_l.value(), self.spin_w.value(), self.spin_h.value()
        doc = FreeCAD.ActiveDocument or FreeCAD.newDocument()
        obj = doc.addObject("Part::Box", "MyBox")
        obj.Length, obj.Width, obj.Height = l, w, h
        doc.recompute()
        FreeCADGui.Control.closeDialog()
    
    def reject(self):
        FreeCADGui.Control.closeDialog()


class CreateBoxCommand:
    def GetResources(self):
        return {"MenuText": "创建立方体", "ToolTip": "通过参数创建立方体"}
    
    def IsActive(self):
        return True
    
    def Activated(self):
        FreeCADGui.Control.showDialog(CreateBoxPanel())


FreeCADGui.addCommand("MyAddon_CreateBox", CreateBoxCommand())


# ---- 命令 2：导出选中对象为 STEP ----

class ExportSTEPCommand:
    def GetResources(self):
        return {"MenuText": "导出为 STEP", "ToolTip": "将选中对象导出为 STEP 文件"}
    
    def IsActive(self):
        return bool(FreeCADGui.Selection.getSelection())
    
    def Activated(self):
        from PySide2 import QtWidgets
        import Import
        
        objs = FreeCADGui.Selection.getSelection()
        if not objs:
            QtWidgets.QMessageBox.warning(None, "提示", "请先选择要导出的对象")
            return
        
        path, _ = QtWidgets.QFileDialog.getSaveFileName(
            None, "导出为 STEP", "", "STEP Files (*.step *.stp)"
        )
        if path:
            Import.export(objs, path)
            QtWidgets.QMessageBox.information(None, "完成", f"已导出到:\\n{path}")


FreeCADGui.addCommand("MyAddon_ExportSTEP", ExportSTEPCommand())
'''

# ============================================================
# 工具函数：生成 Addon 文件
# ============================================================
import os

def generate_addon(addon_name: str, output_dir: str):
    """
    生成 FreeCAD Addon 模板目录
    
    参数:
        addon_name: Addon 名称（用于类名前缀和目录名）
        output_dir: 输出目录
    """
    addon_dir = os.path.join(output_dir, addon_name)
    os.makedirs(addon_dir, exist_ok=True)
    os.makedirs(os.path.join(addon_dir, "icons"), exist_ok=True)
    
    # 写入 Init.py
    with open(os.path.join(addon_dir, "Init.py"), "w", encoding="utf-8") as f:
        f.write(f'# Init.py\nimport FreeCAD\nFreeCAD.Console.PrintLog("{addon_name} loaded\\n")\n')
    
    # 写入 InitGui.py
    gui_content = INIT_GUI_PY.replace("MyAddon", addon_name)
    with open(os.path.join(addon_dir, "InitGui.py"), "w", encoding="utf-8") as f:
        f.write(gui_content)
    
    # 写入命令文件
    cmd_content = COMMANDS_PY.replace("MyAddon", addon_name)
    with open(os.path.join(addon_dir, f"{addon_name}_commands.py"), "w", encoding="utf-8") as f:
        f.write(cmd_content)
    
    print(f"Addon 模板已生成: {addon_dir}")
    print(f"安装路径: %APPDATA%\\FreeCAD\\Mod\\{addon_name}")


if __name__ == "__main__":
    import sys
    name = sys.argv[1] if len(sys.argv) > 1 else "MyAddon"
    out  = sys.argv[2] if len(sys.argv) > 2 else "."
    generate_addon(name, out)
