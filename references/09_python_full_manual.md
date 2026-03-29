# FreeCAD Python 编程完整手册笔记

> **来源整合**：  
> - FreeCAD 官方手册 `python_scripting/` 章节（[yorikvanhavre/FreeCAD-manual](https://github.com/yorikvanhavre/FreeCAD-manual)）  
> - FreeCAD Wiki [Power Users Hub](https://wiki.freecad.org/Power_users_hub)（高级用户中心）  
> - 整理时间：2026-03-28

---

## 目录

1. [Python 在 FreeCAD 中的作用](#1-python-在-freecad-中的作用)
2. [开发环境：控制台与宏编辑器](#2-开发环境控制台与宏编辑器)
3. [操作 FreeCAD 对象](#3-操作-freecad-对象)
4. [向量（Vector）与位置（Placement）](#4-向量vector与位置placement)
5. [创建与操作几何体](#5-创建与操作几何体)
6. [几何体的层级结构](#6-几何体的层级结构)
7. [从零手工构建复杂形体](#7-从零手工构建复杂形体)
8. [创建参数化对象](#8-创建参数化对象)
9. [创建 GUI 界面工具](#9-创建-gui-界面工具)
10. [Power Users Hub 知识图谱](#10-power-users-hub-知识图谱)
11. [常用 API 速查表](#11-常用-api-速查表)
12. [开发实践建议](#12-开发实践建议)

---

## 1. Python 在 FreeCAD 中的作用

Python 是 FreeCAD 的核心脚本语言，深度嵌入在软件各层。理解这一点，是成为 FreeCAD 高级开发者的起点。

### 1.1 能做什么

| 能力 | 说明 |
|------|------|
| **对象创建** | 用代码批量创建几何体、文档对象 |
| **属性修改** | 动态修改对象尺寸、颜色、位置等所有属性 |
| **形体分析** | 计算体积、面积、质心，检测拓扑结构 |
| **界面定制** | 创建自定义工具栏、任务面板、对话框 |
| **自动化流程** | 编写宏批量处理设计文件 |
| **Addon 开发** | 用 Python 编写完整的工作台插件 |

> 💡 FreeCAD 中几乎所有工具栏操作都对应一段 Python 代码。打开 **View → Panels → Python Console**，操作界面时可实时看到对应的 Python 代码——这是学习 API 的最佳方式。

### 1.2 核心模块

```python
import FreeCAD          # 核心 API：文档、向量、位置、属性系统
import FreeCADGui        # GUI API：视图对象、任务面板（仅 GUI 模式可用）
import Part              # 几何内核：TopoShape、布尔运算、NURBS 曲线
import Draft             # Draft 工作台（2D/3D 绘图工具）
import Arch              # BIM/建筑工作台
import Sketcher          # 草图工作台
from PySide2 import QtGui, QtCore, QtWidgets  # Qt GUI 组件
```

---

## 2. 开发环境：控制台与宏编辑器

### 2.1 Python 控制台

打开方式：菜单 **View → Panels → Python Console**

特点：
- 逐行执行，立即反馈
- 操作 FreeCAD 界面时，对应 Python 代码同步输出
- 支持自动补全（输入 `FreeCAD.` 后弹出候选列表，每项附带说明）

```python
# 在控制台中输入这行，按 Enter 执行
doc = FreeCAD.newDocument()
```

### 2.2 宏编辑器

打开方式：菜单 **Tools → Macros → New**

特点：
- 编写多行脚本
- 保存为 `.FCMacro` 文件（注意：Python `import` 不识别此扩展名，需改为 `.py`）
- 可绑定到工具栏按钮

### 2.3 外部编辑器模式

将脚本保存为 `.py` 放在宏目录（`FreeCAD.getUserMacroDir(True)` 获取路径），在控制台用 `import` 载入：

```python
import sys
sys.path.append("D:/my_freecad_scripts")
import my_module
```

---

## 3. 操作 FreeCAD 对象

### 3.1 文档操作

```python
# 创建新文档
doc = FreeCAD.newDocument("MyProject")

# 获取当前活动文档
doc = FreeCAD.ActiveDocument

# 查看文档所有对象
print(doc.Objects)

# 保存文档
doc.saveAs("C:/path/to/file.FCStd")

# 重新计算（更新所有待刷新对象）
doc.recompute()
```

### 3.2 添加对象

```python
# 添加基础参数化对象
box = doc.addObject("Part::Box", "myBox")
cyl = doc.addObject("Part::Cylinder", "myCylinder")
sph = doc.addObject("Part::Sphere", "mySphere")

# 查看所有支持的对象类型
print(doc.supportedTypes())
```

### 3.3 访问和修改属性

```python
# Data 属性（几何参数）直接访问
print(box.Height)   # 读取高度
box.Height = 20     # 修改高度
box.Length = 50
box.Width = 30

# View 属性（外观）通过 ViewObject 访问
box.ViewObject.LineColor          # 线条颜色
box.ViewObject.ShapeColor = (1.0, 0.0, 0.0)  # 设置为红色 (R,G,B)
box.ViewObject.Transparency = 50  # 透明度 0-100

# 列出对象所有属性
print(box.PropertiesList)
```

### 3.4 对象选择与查找

```python
# 通过名称查找对象
obj = doc.getObject("myBox")

# 获取当前选中的对象
sel = FreeCADGui.Selection.getSelection()
for s in sel:
    print(s.Name, s.TypeId)
```

---

## 4. 向量（Vector）与位置（Placement）

### 4.1 向量基础

```python
import FreeCAD

# 创建向量
v1 = FreeCAD.Vector(2, 0, 0)
v2 = FreeCAD.Vector(0, 3, 0)

# 向量运算
sum_v  = v1.add(v2)          # 加法 → Vector(2, 3, 0)
diff_v = v1.sub(v2)          # 减法
dot    = v1.dot(v2)          # 点积
cross  = v1.cross(v2)        # 叉积
length = v1.Length            # 向量长度
norm   = v1.normalize()       # 单位化

# 向量分量访问
print(v1.x, v1.y, v1.z)
```

### 4.2 Placement（位置+旋转）

```python
# 读取和修改对象位置
print(box.Placement)
print(box.Placement.Base)     # 位置（Vector）
print(box.Placement.Rotation) # 旋转（Rotation）

# 移动对象
box.Placement.Base = FreeCAD.Vector(10, 20, 0)

# 创建新的 Placement 并赋值
new_pla = FreeCAD.Placement()
new_pla.Base = FreeCAD.Vector(5, 5, 0)
box.Placement = new_pla
```

### 4.3 带旋转的 Placement

```python
# 方式一：Euler 角（Yaw, Pitch, Roll）
pos    = FreeCAD.Vector(0, 0, 0)
rot    = FreeCAD.Rotation(45, 0, 0)   # 绕 Z 轴旋转 45°
center = FreeCAD.Vector(0, 0, 0)
pla = FreeCAD.Placement(pos, rot, center)
box.Placement = pla

# 方式二：轴角
axis  = FreeCAD.Vector(0, 0, 1)   # 旋转轴（Z 轴）
angle = 90                         # 旋转角度（度）
rot   = FreeCAD.Rotation(axis, angle)
box.Placement = FreeCAD.Placement(FreeCAD.Vector(0,0,0), rot)

# 叠加变换（Placement 乘法）
pitch_rot = FreeCAD.Rotation(0, 30, 0)
combined  = FreeCAD.Placement(pos, pitch_rot, center).multiply(pla)
box.Placement = combined
```

---

## 5. 创建与操作几何体

### 5.1 Shape 与 Document Object 的区别

这是 FreeCAD 几何编程最关键的概念：

| 概念 | 说明 | 类型 |
|------|------|------|
| **Shape（形状）** | 纯几何数据，包含顶点、边、面等拓扑信息 | `Part.Shape` |
| **Document Object（文档对象）** | FreeCAD 文档中的容器，承载 Shape | `Part::Feature` 等 |

```python
import Part

# 创建一个 Shape（不会自动显示在视图中）
box_shape = Part.makeBox(10, 20, 30)
print(type(box_shape))   # <class 'Part.TopoShape'>

# 必须将 Shape 绑定到文档对象才能显示
doc = FreeCAD.ActiveDocument
obj = doc.addObject("Part::Feature", "MyBox")
obj.Shape = box_shape
doc.recompute()
```

### 5.2 常用基础形体

```python
import Part

# 长方体：makeBox(length, width, height)
box    = Part.makeBox(10, 20, 30)

# 球体：makeSphere(radius)
sphere = Part.makeSphere(5)

# 圆柱：makeCylinder(radius, height)
cyl    = Part.makeCylinder(5, 20)

# 圆锥：makeCone(radius1, radius2, height)
cone   = Part.makeCone(5, 3, 15)

# 圆环：makeTorus(radius1, radius2)
torus  = Part.makeTorus(10, 2)

# 直接显示（自动创建文档对象）
Part.show(box)
```

### 5.3 布尔运算

```python
import Part

box1 = Part.makeBox(20, 20, 20)
box2 = Part.makeBox(10, 10, 10, FreeCAD.Vector(5, 5, 5))

union    = box1.fuse(box2)         # 合并（并集）
cut      = box1.cut(box2)          # 差集（挖孔）
intersect = box1.common(box2)      # 交集

Part.show(cut)
```

### 5.4 形体信息查询

```python
box_shape = Part.makeBox(10, 20, 30)

# 拓扑组成
print("顶点数:", len(box_shape.Vertexes))
print("边数  :", len(box_shape.Edges))
print("面数  :", len(box_shape.Faces))

# 几何测量
print("体积  :", box_shape.Volume)
print("面积  :", box_shape.Area)
print("质心  :", box_shape.CenterOfMass)
print("边界框:", box_shape.BoundBox)

# 检查有效性
print("有效  :", box_shape.isValid())
print("类型  :", box_shape.ShapeType)  # 'Solid'

# 遍历所有面并打印面积
for i, face in enumerate(box_shape.Faces):
    print(f"面 {i}: 面积={face.Area:.2f}, 类型={face.ShapeType}")
```

---

## 6. 几何体的层级结构

FreeCAD 几何遵循严格的 **由低到高** 构建层级：

```
Vertex（顶点）
  └──> Edge（边）= Curve + Vertices
        └──> Wire（线框）= 有序首尾相连的 Edges（需封闭才能生成 Face）
              └──> Face（面）= 封闭 Wire（+ 可选孔洞 Wires）
                    └──> Shell（壳）= 相连的 Faces
                          └──> Solid（实体）= 封闭 Shell
                                └──> Compound（复合体）= 任意形状的集合
```

### 访问层级元素

```python
box = Part.makeBox(5, 5, 5)

# 顶点 → 坐标
for v in box.Vertexes:
    print("顶点:", v.Point)

# 边 → 起点/终点
for e in box.Edges:
    print("边:", e.Vertexes[0].Point, "→", e.Vertexes[-1].Point)
    print("  曲线类型:", e.Curve.__class__.__name__)

# 面 → 面积/法向量
for f in box.Faces:
    print("面积:", f.Area)
    # 面的法向量（在参数空间中点 u=0.5, v=0.5）
    normal = f.normalAt(0.5, 0.5)
    print("法向量:", normal)
```

---

## 7. 从零手工构建复杂形体

下面是一个完整示例：用线段和圆弧构造异形截面，再拉伸为实体。

```python
import Part, FreeCAD

# Step 1：定义关键点（Vector）
V1 = FreeCAD.Vector(0,  10, 0)
V2 = FreeCAD.Vector(30, 10, 0)
V3 = FreeCAD.Vector(30,-10, 0)
V4 = FreeCAD.Vector(0, -10, 0)

# Step 2：创建基础几何曲线
# 直线段（LineSegment，不是 Edge）
L1 = Part.LineSegment(V1, V2)
L2 = Part.LineSegment(V4, V3)

# 圆弧（Arc，需要起点、中间点、终点）
VC1 = FreeCAD.Vector(-10, 0, 0)
VC2 = FreeCAD.Vector(40,  0, 0)
C1  = Part.Arc(V1, VC1, V4)    # 左侧圆弧
C2  = Part.Arc(V2, VC2, V3)    # 右侧圆弧

# Step 3：曲线 → Edge
E1 = Part.Edge(L1)
E2 = Part.Edge(L2)
E3 = Part.Edge(C1)
E4 = Part.Edge(C2)

# Step 4：Edge → Wire（必须按顺序首尾相连）
W = Part.Wire([E1, E4, E2, E3])
print("Wire 是否封闭:", W.isClosed())  # 应为 True

# Step 5：Wire → Face
F = Part.Face(W)

# Step 6：Face → Solid（拉伸）
solid = F.extrude(FreeCAD.Vector(0, 0, 10))
print("形体类型:", solid.ShapeType)    # 'Solid'

# Step 7：显示
Part.show(solid)
FreeCAD.ActiveDocument.recompute()
```

> ⚠️ **注意**：如果拉伸的是 `Wire`（而非 `Face`），得到的是 `Shell`（无顶/底面）。

---

## 8. 创建参数化对象

参数化对象的核心：当任意属性改变时，FreeCAD 自动调用 `execute()` 重新计算几何形状。

### 8.1 基本结构模板

```python
class MyParametricObject:

    def __init__(self, obj):
        """初始化：定义属性，绑定代理"""
        obj.Proxy = self            # 关键！将 Python 类绑定到文档对象
        
        # 添加自定义属性（类型, 名称, 分组, 提示）
        obj.addProperty("App::PropertyFloat",  "Length", "Dimensions", "矩形长度")
        obj.addProperty("App::PropertyFloat",  "Width",  "Dimensions", "矩形宽度")
        obj.addProperty("App::PropertyString", "Label2", "Info",       "备注")
        
        # 设置默认值
        obj.Length = 10.0
        obj.Width  = 5.0

    def execute(self, obj):
        """重计算：属性变化时自动调用，在此生成 Shape"""
        import Part, FreeCAD
        
        if obj.Length == 0 or obj.Width == 0:
            return  # 防止零值错误
        
        # 构建几何
        v1 = FreeCAD.Vector(0,          0,         0)
        v2 = FreeCAD.Vector(obj.Length, 0,         0)
        v3 = FreeCAD.Vector(obj.Length, obj.Width, 0)
        v4 = FreeCAD.Vector(0,          obj.Width, 0)
        
        e1 = Part.makeLine(v1, v2)
        e2 = Part.makeLine(v2, v3)
        e3 = Part.makeLine(v3, v4)
        e4 = Part.makeLine(v4, v1)
        
        wire  = Part.Wire([e1, e2, e3, e4])
        face  = Part.Face(wire)
        
        # 应用用户设置的 Placement（位置/旋转）
        face.Placement = obj.Placement
        
        # 赋给文档对象的 Shape 属性（关键！）
        obj.Shape = face
```

### 8.2 支持的属性类型

```python
# 查看所有支持的属性类型
FreeCAD.ActiveDocument.addObject("Part::FeaturePython","dummy").supportedProperties()

# 常用类型：
# App::PropertyFloat      浮点数
# App::PropertyInteger    整数
# App::PropertyString     字符串
# App::PropertyBool       布尔值
# App::PropertyLength     长度（带单位）
# App::PropertyAngle      角度（带单位）
# App::PropertyVector     三维向量
# App::PropertyPlacement  位置+旋转
# App::PropertyFile       文件路径
# App::PropertyColor      颜色
# App::PropertyEnumeration 枚举选项
```

### 8.3 实例化参数化对象

```python
# 方式一：直接在控制台使用
import ParamRectangle  # 导入保存了上述类的 .py 文件

doc   = FreeCAD.ActiveDocument
myObj = doc.addObject("Part::FeaturePython", "Rectangle")  # 注意：FeaturePython
ParamRectangle.ParametricRectangle(myObj)

myObj.ViewObject.Proxy = 0  # 必须设置，除非自定义了 ViewProvider
doc.recompute()

# 修改属性后自动重算
myObj.Length = 30
myObj.Width  = 20
doc.recompute()
```

### 8.4 ViewProvider（视图提供器，可选）

```python
class MyViewProvider:

    def __init__(self, vobj):
        vobj.Proxy = self

    def attach(self, vobj):
        """绑定到视图对象时调用"""
        pass

    def updateData(self, fp, prop):
        """当数据属性改变时调用"""
        pass

    def getDisplayModes(self, obj):
        """返回可选的显示模式"""
        return ["Flat Lines"]

    def getDefaultDisplayMode(self):
        return "Flat Lines"

    def onChanged(self, vp, prop):
        """视图属性改变时调用"""
        pass

    def getIcon(self):
        """返回对象图标（SVG字符串或文件路径）"""
        return """
        <svg viewBox="0 0 16 16" xmlns="http://www.w3.org/2000/svg">
          <rect x="2" y="2" width="12" height="12" fill="blue"/>
        </svg>
        """

# 在实例化时绑定
MyViewProvider(myObj.ViewObject)
```

### 8.5 重要注意事项

> ⚠️ **代码不存储在 FCStd 文件中！**  
> FreeCAD 文件（`.FCStd`）出于安全考虑不存储 Python 脚本代码。  
> 分发包含自定义参数化对象的文件时，接收方必须也拥有对应的 `.py` 脚本文件。  
> **推荐方案**：将脚本发布到 [FreeCAD 宏库](https://wiki.freecad.org/Macros_recipes)，或随文件一起分发。

---

## 9. 创建 GUI 界面工具

### 9.1 TaskPanel（任务面板）模式

这是 FreeCAD 插件开发的标准 GUI 模式，将自定义对话框嵌入到 FreeCAD 左侧任务面板中。

#### 方式一：纯代码创建 UI

```python
import FreeCAD, FreeCADGui, Part
from PySide2 import QtWidgets, QtCore

class BoxTaskPanel:
    
    def __init__(self):
        # 用代码构建 UI（无需 .ui 文件）
        self.form = QtWidgets.QWidget()
        self.form.setWindowTitle("创建立方体")
        
        layout = QtWidgets.QFormLayout(self.form)
        
        self.length_spin = QtWidgets.QDoubleSpinBox()
        self.length_spin.setValue(10.0)
        self.length_spin.setSuffix(" mm")
        
        self.width_spin = QtWidgets.QDoubleSpinBox()
        self.width_spin.setValue(10.0)
        self.width_spin.setSuffix(" mm")
        
        self.height_spin = QtWidgets.QDoubleSpinBox()
        self.height_spin.setValue(10.0)
        self.height_spin.setSuffix(" mm")
        
        layout.addRow("长度:", self.length_spin)
        layout.addRow("宽度:", self.width_spin)
        layout.addRow("高度:", self.height_spin)
    
    def accept(self):
        """点击 OK 按钮时调用"""
        length = self.length_spin.value()
        width  = self.width_spin.value()
        height = self.height_spin.value()
        
        if length == 0 or width == 0 or height == 0:
            FreeCAD.Console.PrintError("错误：尺寸不能为 0！\n")
            return
        
        box = Part.makeBox(length, width, height)
        Part.show(box)
        FreeCADGui.Control.closeDialog()
    
    def reject(self):
        """点击 Cancel 按钮时调用"""
        FreeCADGui.Control.closeDialog()

# 显示任务面板
panel = BoxTaskPanel()
FreeCADGui.Control.showDialog(panel)
```

#### 方式二：加载 Qt Designer .ui 文件

```python
import FreeCAD, FreeCADGui, Part

# 使用 Qt Designer 设计 .ui 文件，控件命名如：BoxLength, BoxWidth, BoxHeight
path_to_ui = "C:/path/to/dialog.ui"

class BoxTaskPanel:
    def __init__(self):
        # 加载 .ui 文件自动生成 Qt 部件
        self.form = FreeCADGui.PySideUic.loadUi(path_to_ui)
    
    def accept(self):
        length = self.form.BoxLength.value()
        width  = self.form.BoxWidth.value()
        height = self.form.BoxHeight.value()
        
        if length == 0 or width == 0 or height == 0:
            print("错误！尺寸不能为 0！")
            return
        
        box = Part.makeBox(length, width, height)
        Part.show(box)
        FreeCADGui.Control.closeDialog()

panel = BoxTaskPanel()
FreeCADGui.Control.showDialog(panel)
```

### 9.2 Command（命令）模式

标准 FreeCAD 工具栏命令的实现方式：

```python
import FreeCAD, FreeCADGui

class MyCommand:
    """标准命令类"""
    
    def GetResources(self):
        return {
            "MenuText": "我的工具",
            "ToolTip": "这是一个示例工具",
            "Pixmap": "path/to/icon.svg"  # 可选
        }
    
    def IsActive(self):
        """控制工具是否可用"""
        return FreeCAD.ActiveDocument is not None
    
    def Activated(self):
        """点击工具栏按钮时执行"""
        panel = BoxTaskPanel()
        FreeCADGui.Control.showDialog(panel)

# 注册命令
FreeCADGui.addCommand("My_Command", MyCommand())
```

### 9.3 独立对话框（测试用）

```python
# 不嵌入任务面板，作为独立对话框显示（适合调试）
w = FreeCADGui.PySideUic.loadUi("C:/path/to/dialog.ui")
w.show()

# 仍可在控制台访问控件的值
print(w.BoxHeight.value())
```

---

## 10. Power Users Hub 知识图谱

基于 FreeCAD Wiki [Power Users Hub](https://wiki.freecad.org/Power_users_hub) 的内容整理：

### 10.1 Python 脚本学习路径

```
1. Introduction to Python             Python 语言入门
   https://wiki.freecad.org/Introduction_to_Python

2. Python Scripting Tutorial          FreeCAD Python 脚本教程
   https://wiki.freecad.org/Python_scripting_tutorial

3. FreeCAD Scripting Basics          FreeCAD 脚本基础（文档/对象/属性）
   https://wiki.freecad.org/FreeCAD_Scripting_Basics

4. Topological Data Scripting        Part 拓扑几何脚本
   https://wiki.freecad.org/Topological_data_scripting

5. Scripted Objects                  参数化对象（FeaturePython）
   https://wiki.freecad.org/Scripted_objects

6. Workbench Creation                创建自定义工作台
   https://wiki.freecad.org/Workbench_creation

7. PySide                            Qt GUI 编程（PySide2）
   https://wiki.freecad.org/PySide

8. Dialog Creation                   创建自定义对话框
   https://wiki.freecad.org/Dialog_creation
```

### 10.2 专项 API 参考

| 主题 | Wiki 链接 |
|------|-----------|
| Part 几何内核 | https://wiki.freecad.org/Part_Workbench |
| Mesh 网格操作 | https://wiki.freecad.org/Mesh_Scripting |
| Draft 工具脚本 | https://wiki.freecad.org/Draft_API |
| Arch/BIM 脚本 | https://wiki.freecad.org/Arch_API |
| FEM 分析脚本 | https://wiki.freecad.org/FEM_Scripting |
| TechDraw 脚本 | https://wiki.freecad.org/TechDraw_API |
| 测量/材料API | https://wiki.freecad.org/Quantity |

### 10.3 宏库与代码资源

| 资源 | 链接 |
|------|------|
| FreeCAD 宏库 | https://wiki.freecad.org/Macros_recipes |
| 源代码 FeaturePython 示例 | https://github.com/FreeCAD/FreeCAD/blob/master/src/Mod/TemplatePyMod/FeaturePython.py |
| Addon Manager | https://wiki.freecad.org/Addon_Manager |
| FreeCAD GitHub | https://github.com/FreeCAD/FreeCAD |

---

## 11. 常用 API 速查表

### 11.1 FreeCAD 核心 API

```python
# === 文档操作 ===
FreeCAD.newDocument("name")         # 创建文档
FreeCAD.ActiveDocument              # 当前文档
doc.saveAs("/path/file.FCStd")      # 保存
doc.recompute()                     # 重算
doc.Objects                         # 所有对象列表
doc.getObject("name")               # 按名查找

# === 对象操作 ===
obj = doc.addObject("Part::FeaturePython", "name")
doc.removeObject("name")
obj.Label                           # 显示标签
obj.Name                            # 内部名称（只读）

# === 属性操作 ===
obj.addProperty("App::PropertyFloat", "MyProp", "Group", "Tooltip")
obj.removeProperty("MyProp")
obj.PropertiesList                  # 列出所有属性

# === 控制台输出 ===
FreeCAD.Console.PrintMessage("信息\n")
FreeCAD.Console.PrintWarning("警告\n")
FreeCAD.Console.PrintError("错误\n")

# === 路径 ===
FreeCAD.getUserAppDataDir()         # 用户数据目录
FreeCAD.getUserMacroDir(True)       # 宏目录
FreeCAD.getResourceDir()            # 资源目录
```

### 11.2 Part 几何 API

```python
import Part

# === 基础形体 ===
Part.makeBox(l, w, h)
Part.makeBox(l, w, h, pnt, dir)     # 带起点和方向
Part.makeSphere(radius)
Part.makeCylinder(radius, height)
Part.makeCylinder(r, h, pnt, dir, angle)
Part.makeCone(r1, r2, h)
Part.makeTorus(r1, r2)
Part.makeWedge(...)

# === 曲线/边 ===
Part.LineSegment(V1, V2)            # 直线段
Part.Arc(V1, Vmid, V2)              # 三点圆弧
Part.Circle(center, normal, radius) # 整圆
Part.BSplineCurve()                 # B 样条曲线
Part.Edge(curve)                    # 曲线 → Edge

# === 拓扑操作 ===
Part.Wire([e1, e2, e3])             # 边 → 线框
Part.Face(wire)                     # 线框 → 面
face.extrude(vec)                   # 拉伸
wire.extrude(vec)                   # 拉伸（得到 Shell）
shape.revolve(center, axis, angle)  # 旋转体

# === 布尔运算 ===
shape1.fuse(shape2)                 # 并集
shape1.cut(shape2)                  # 差集
shape1.common(shape2)               # 交集

# === 形体变换 ===
shape.translate(vec)                # 平移
shape.rotate(center, axis, angle)   # 旋转
shape.scale(factor)                 # 缩放
shape.copy()                        # 复制

# === 显示 ===
Part.show(shape)                    # 快速显示
```

### 11.3 FreeCADGui API

```python
import FreeCADGui

# === 选择 ===
FreeCADGui.Selection.getSelection()       # 获取选中对象
FreeCADGui.Selection.addSelection(obj)    # 添加到选择集
FreeCADGui.Selection.clearSelection()     # 清除选择

# === 视图 ===
FreeCADGui.ActiveDocument.ActiveView      # 当前激活视图
view = FreeCADGui.ActiveDocument.ActiveView
view.fitAll()                             # 适应全部
view.viewTop()                            # 俯视图
view.viewFront()                          # 正视图

# === 任务面板 ===
FreeCADGui.Control.showDialog(panel)      # 显示任务面板
FreeCADGui.Control.closeDialog()          # 关闭任务面板

# === 命令 ===
FreeCADGui.addCommand("CmdName", cmd_obj) # 注册命令
FreeCADGui.runCommand("Std_New")          # 执行命令

# === UI 文件加载 ===
FreeCADGui.PySideUic.loadUi("path/to/file.ui")
```

---

## 12. 开发实践建议

### 12.1 参数化对象开发规范

```python
# ✅ 正确：在 execute() 中生成几何，不在 __init__ 中
def execute(self, obj):
    # 在这里生成 obj.Shape

# ❌ 错误：在 __init__ 中生成几何
def __init__(self, obj):
    obj.Shape = Part.makeBox(1,1,1)  # 不要这样做！
```

```python
# ✅ 总是检查属性有效性
def execute(self, obj):
    if obj.Length <= 0 or obj.Width <= 0:
        return

# ✅ 在 execute 内部导入模块（确保非 GUI 模式也能工作）
def execute(self, obj):
    import Part, FreeCAD

# ✅ 将 Placement 应用到最终形状
def execute(self, obj):
    ...
    shape.Placement = obj.Placement
    obj.Shape = shape
```

### 12.2 调试技巧

```python
# 打印对象完整信息
def debug_object(obj):
    print("=== 对象信息 ===")
    print("Name      :", obj.Name)
    print("TypeId    :", obj.TypeId)
    print("Properties:", obj.PropertiesList)
    if hasattr(obj, 'Shape'):
        s = obj.Shape
        print("ShapeType :", s.ShapeType)
        print("Valid     :", s.isValid())
        print("Volume    :", s.Volume)
        print("Vertices  :", len(s.Vertexes))
        print("Edges     :", len(s.Edges))
        print("Faces     :", len(s.Faces))

# 检查依赖图
# 菜单：Tools → Dependency Graph

# 查看错误日志
# 菜单：View → Panels → Report View

# 重置有问题的代理
myObj.ViewObject.Proxy = 0
```

### 12.3 性能优化

```python
# 批量操作时，推迟 recompute
doc = FreeCAD.ActiveDocument
for i in range(100):
    obj = doc.addObject("Part::Box", f"Box_{i}")
    obj.Length = i * 10
# 所有对象添加完毕后，只 recompute 一次
doc.recompute()

# 大型形体操作：使用 Shape 缓存
def execute(self, obj):
    import Part
    # 检查是否需要重算（通过自定义标志）
    if not self._needs_update:
        return
    # ...
    self._needs_update = False
```

### 12.4 插件开发结构

标准的 FreeCAD Addon 目录结构：

```
MyAddon/
├── Init.py              # 非 GUI 初始化（可选）
├── InitGui.py           # GUI 初始化，注册工作台
├── MyWorkbench.py       # 工作台类定义
├── commands/
│   ├── __init__.py
│   ├── MyCommand1.py    # 各命令类
│   └── MyCommand2.py
├── features/
│   ├── __init__.py
│   └── MyFeature.py     # 参数化对象类
├── ui/
│   └── dialog.ui        # Qt Designer UI 文件
├── resources/
│   └── icons/
│       └── MyIcon.svg
├── README.md
└── package.xml          # Addon Manager 元数据
```

`InitGui.py` 最小示例：

```python
import FreeCAD, FreeCADGui

class MyWorkbench(FreeCADGui.Workbench):
    MenuText = "My Workbench"
    ToolTip  = "我的工作台"
    Icon     = "path/to/icon.svg"
    
    def Initialize(self):
        import MyCommand1
        self.list = ["My_Command1"]
        self.appendToolbar("My Tools", self.list)
        self.appendMenu("My Menu", self.list)
    
    def GetClassName(self):
        return "Gui::PythonWorkbench"

FreeCADGui.addWorkbench(MyWorkbench())
```

---

## 附录：参考资源

| 类型 | 资源 | 链接 |
|------|------|------|
| 官方手册 | FreeCAD Manual (Python Scripting) | https://github.com/yorikvanhavre/FreeCAD-manual |
| Wiki 中心 | Power Users Hub | https://wiki.freecad.org/Power_users_hub |
| Wiki 中文 | Power Users Hub/zh-cn | https://wiki.freecad.org/Power_users_hub/zh-cn |
| Python 入门 | Introduction to Python | https://wiki.freecad.org/Introduction_to_Python |
| 脚本教程 | Python Scripting Tutorial | https://wiki.freecad.org/Python_scripting_tutorial |
| 拓扑脚本 | Topological Data Scripting | https://wiki.freecad.org/Topological_data_scripting |
| 参数化对象 | Scripted Objects | https://wiki.freecad.org/Scripted_objects |
| 宏库 | Macros Recipes | https://wiki.freecad.org/Macros_recipes |
| PySide | PySide Tutorial | https://wiki.freecad.org/PySide |
| 对话框 | Dialog Creation | https://wiki.freecad.org/Dialog_creation |
| 工作台 | Workbench Creation | https://wiki.freecad.org/Workbench_creation |
| FreeCAD API | Python API Docs | https://freecad.github.io/SourceDoc/ |

---

*本文档整合自 FreeCAD 官方手册 Python 编程章节及 FreeCAD Wiki Power Users Hub，内容经过中文化重构和补充说明，适合 FreeCAD Python 开发者参考使用。*
