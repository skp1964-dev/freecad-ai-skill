# FreeCAD Python 脚本编程

> 来源：FreeCAD 官方手册 python_scripting/a_gentle_introduction.md

## Python 在 FreeCAD 中的作用

Python 被深度集成到 FreeCAD 中，几乎可以控制一切：
- 创建和修改几何对象
- 分析模型内容
- 创建自定义 GUI 控件、工具和面板
- **许多工作台完全由 Python 编写**

---

## 开发环境

### Python 控制台

```
视图 → 面板 → Python 控制台
```

- 逐行输入命令，按 Enter 立即执行
- 支持自动补全（输入 `obj.` 后触发）
- **推荐技巧**：开启"在控制台显示脚本命令"
  - `Edit → Preferences → General → Macro → Show script commands in python console`
  - 此后在 GUI 中的任何操作都会显示对应 Python 代码，是学习 API 的最佳方式

### 宏编辑器

```
Tools → Macros → New Macro（或 Edit Macros）
```

- 编写和保存多行脚本（`.FCMacro` 文件）
- 可通过 `Tools → Macros → Execute Macro` 运行
- 宏文件存储路径：`FreeCAD.getUserMacroDir()`

### 命令行批处理（无头模式）

```bash
FreeCADCmd myscript.py
```

---

## 核心 API 模块

```python
import FreeCAD          # 核心：文档、对象、向量、位置、日志
import FreeCADGui        # GUI：视图对象、任务面板（仅图形界面）
import Part              # Part 几何内核
import Draft             # Draft 工作台
import Arch              # BIM/Arch 工作台
import Mesh              # 网格操作
import Sketcher          # Sketcher 工作台

# Qt 界面（PySide2，FreeCAD 内置）
from PySide2 import QtCore, QtGui, QtWidgets
# 或（旧版）
from PySide import QtCore, QtGui
```

---

## 文档操作

```python
# 获取当前文档
doc = FreeCAD.ActiveDocument

# 新建文档
doc = FreeCAD.newDocument("MyDoc")

# 打开现有文档
doc = FreeCAD.open("/path/to/file.FCStd")

# 保存文档
doc.save()
doc.saveAs("/path/to/output.FCStd")

# 列出所有打开的文档
print(FreeCAD.listDocuments())

# 切换活动文档
FreeCAD.setActiveDocument("MyDoc")

# 关闭文档
FreeCAD.closeDocument("MyDoc")
```

---

## 对象操作

### 添加对象

```python
doc = FreeCAD.ActiveDocument

# 添加内置 Part 基础体
box = doc.addObject("Part::Box", "MyBox")
box.Length = 20
box.Width = 10
box.Height = 5

cyl = doc.addObject("Part::Cylinder", "MyCylinder")
cyl.Radius = 5
cyl.Height = 20

sphere = doc.addObject("Part::Sphere", "MySphere")
sphere.Radius = 10

# 添加 FeaturePython（自定义参数化对象）
obj = doc.addObject("Part::FeaturePython", "MyCustomObj")

# 重新计算（修改属性后必须调用）
doc.recompute()
```

### 查找对象

```python
# 通过内部名称（唯一，不可更改）
obj = doc.getObject("MyBox")
obj = doc.MyBox  # 等效简写

# 通过标签（Label，可重复，可修改）
objs = doc.getObjectsByLabel("My Box Label")

# 遍历所有对象
for obj in doc.Objects:
    print(obj.Name, obj.Label, obj.TypeId)

# 过滤特定类型
parts = [o for o in doc.Objects if o.isDerivedFrom("Part::Feature")]
```

### 修改属性

```python
# 数据属性（直接访问）
box.Length = 50
box.Width = 30
print(box.Height)  # 读取

# 视图属性（通过 ViewObject）
box.ViewObject.ShapeColor = (1.0, 0.0, 0.0)  # 红色 (R,G,B)
box.ViewObject.Transparency = 50              # 半透明
box.ViewObject.Visibility = False             # 隐藏

# 列出所有属性
print(box.PropertiesList)

# 检查属性是否存在
if hasattr(box, "Length"):
    print(box.Length)

# 重算（修改属性后更新模型）
doc.recompute()
```

### 删除对象

```python
doc.removeObject("MyBox")
doc.recompute()
```

---

## 向量和位置

### 向量

```python
# 创建向量
v = FreeCAD.Vector(1, 2, 3)

# 基本运算
v1 = FreeCAD.Vector(1, 0, 0)
v2 = FreeCAD.Vector(0, 1, 0)
v3 = v1.add(v2)          # 加法
v4 = v1.sub(v2)          # 减法
v5 = v1.multiply(2.0)    # 数乘
length = v1.Length        # 模长
v_norm = v1.normalize()   # 单位向量
dot = v1.dot(v2)          # 点积
cross = v1.cross(v2)      # 叉积
dist = v1.distanceToPoint(v2)  # 两点距离
```

### 位置（Placement）

```python
# 读取位置
pl = obj.Placement
pos = pl.Base      # 位置向量
rot = pl.Rotation  # 旋转（四元数）

# 移动对象
obj.Placement.Base = FreeCAD.Vector(10, 20, 30)

# 旋转对象（绕 Z 轴旋转 45 度）
import FreeCAD
rot = FreeCAD.Rotation(FreeCAD.Vector(0, 0, 1), 45)
obj.Placement = FreeCAD.Placement(
    FreeCAD.Vector(0, 0, 0),  # 位置
    rot                        # 旋转
)

# 获取旋转角度
yaw, pitch, roll = obj.Placement.Rotation.toEuler()

# 组合 Placement（链式变换）
pl1 = FreeCAD.Placement(FreeCAD.Vector(10,0,0), FreeCAD.Rotation())
pl2 = FreeCAD.Placement(FreeCAD.Vector(0,10,0), FreeCAD.Rotation(FreeCAD.Vector(0,0,1), 45))
pl_combined = pl1.multiply(pl2)

doc.recompute()
```

---

## 选中对象操作（GUI 模式）

```python
import FreeCADGui

# 获取当前选中的对象
selection = FreeCADGui.Selection.getSelection()
for obj in selection:
    print(obj.Name)

# 获取选中的子元素（面/边/顶点）
sel_ex = FreeCADGui.Selection.getSelectionEx()
for s in sel_ex:
    print(s.Object.Name, s.SubElementNames)

# 以编程方式选中对象
FreeCADGui.Selection.clearSelection()
FreeCADGui.Selection.addSelection(doc.MyBox)
```

---

## 属性系统深入

### 添加自定义属性

```python
obj = doc.addObject("Part::FeaturePython", "MyObj")

# 添加各种类型的属性
obj.addProperty("App::PropertyFloat", "MyFloat", "MyGroup", "工具提示文字")
obj.addProperty("App::PropertyInteger", "MyInt", "MyGroup", "整数属性")
obj.addProperty("App::PropertyString", "MyStr", "MyGroup", "字符串属性")
obj.addProperty("App::PropertyLength", "MyLength", "MyGroup", "长度（带单位）")
obj.addProperty("App::PropertyAngle", "MyAngle", "MyGroup", "角度")
obj.addProperty("App::PropertyVector", "MyVec", "MyGroup", "向量")
obj.addProperty("App::PropertyBool", "MyBool", "MyGroup", "布尔值")
obj.addProperty("App::PropertyLink", "MyLink", "MyGroup", "链接到其他对象")
obj.addProperty("App::PropertyLinkList", "MyLinks", "MyGroup", "链接列表")
obj.addProperty("App::PropertyEnumeration", "MyEnum", "MyGroup", "枚举")

# 设置枚举选项
obj.MyEnum = ["Option1", "Option2", "Option3"]
obj.MyEnum = "Option1"

# 设置默认值
obj.MyFloat = 10.0
obj.MyLength = 50  # mm
```

---

## 日志与调试

```python
# 打印到报告视图
FreeCAD.Console.PrintMessage("这是一条消息\n")
FreeCAD.Console.PrintWarning("这是一条警告\n")
FreeCAD.Console.PrintError("这是一条错误\n")

# Python 标准 print（也会显示在控制台）
print("调试信息:", obj.Label)

# 检查对象类型
print(obj.TypeId)                    # 如 "Part::Box"
print(obj.isDerivedFrom("Part::Feature"))  # 类型检查
```

---

## 扩展阅读

- Python 脚本教程：https://wiki.freecad.org/Python_scripting_tutorial
- FreeCAD API 完整文档：https://wiki.freecad.org/Power_users_hub
- 宏录制与使用：https://wiki.freecad.org/Macros
- Python 官网：https://www.python.org/
