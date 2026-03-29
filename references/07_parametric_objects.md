# 创建自定义参数化对象

> 来源：FreeCAD 官方手册 python_scripting/creating_parametric_objects.md

## 概述

`Part::FeaturePython` 是创建自定义参数化对象的标准基类。通过给它绑定一个 Python 代理类（Proxy），可以：

- 定义自定义属性
- 控制几何生成逻辑（`execute` 方法）
- 自定义 3D 视图外观（ViewProvider）
- 实现序列化/反序列化（保存/加载 `.FCStd`）

---

## 最小可用模板

```python
import FreeCAD, Part

class MyFeature:
    """自定义参数化对象代理类"""
    
    def __init__(self, obj):
        """初始化：添加属性，绑定代理"""
        obj.Proxy = self  # 关键：绑定代理
        
        # 添加自定义属性（类型, 名称, 分组, 工具提示）
        obj.addProperty("App::PropertyLength", "Length", "Dimensions", "长度")
        obj.addProperty("App::PropertyLength", "Width",  "Dimensions", "宽度")
        
        # 设置默认值
        obj.Length = 50
        obj.Width  = 30
    
    def execute(self, obj):
        """每次属性变化或调用 recompute() 时执行，生成几何"""
        if obj.Length == 0 or obj.Width == 0:
            return  # 防止零值错误
        
        # 生成几何（此处示例为平面矩形）
        v1 = FreeCAD.Vector(0, 0, 0)
        v2 = FreeCAD.Vector(float(obj.Length), 0, 0)
        v3 = FreeCAD.Vector(float(obj.Length), float(obj.Width), 0)
        v4 = FreeCAD.Vector(0, float(obj.Width), 0)
        
        e1 = Part.makeLine(v1, v2)
        e2 = Part.makeLine(v2, v3)
        e3 = Part.makeLine(v3, v4)
        e4 = Part.makeLine(v4, v1)
        
        wire = Part.Wire([e1, e2, e3, e4])
        face = Part.Face(wire)
        face.Placement = obj.Placement
        obj.Shape = face
    
    def onChanged(self, obj, prop):
        """属性值发生变化时调用（可选）"""
        FreeCAD.Console.PrintMessage(f"属性 {prop} 已更改\n")


def makeMyFeature():
    """工厂函数：创建并返回自定义对象"""
    doc = FreeCAD.ActiveDocument or FreeCAD.newDocument()
    obj = doc.addObject("Part::FeaturePython", "MyFeature")
    MyFeature(obj)
    obj.ViewObject.Proxy = 0  # 使用默认视图（无自定义 ViewProvider）
    doc.recompute()
    return obj


# 使用
new_obj = makeMyFeature()
new_obj.Length = 100
new_obj.Width = 60
FreeCAD.ActiveDocument.recompute()
```

---

## 完整的参数化矩形（含 ViewProvider）

```python
import FreeCAD, Part

class ParametricRectangle:
    def __init__(self, obj):
        obj.Proxy = self
        obj.addProperty("App::PropertyFloat", "Length", "Rectangle", "矩形长度（mm）")
        obj.addProperty("App::PropertyFloat", "Width",  "Rectangle", "矩形宽度（mm）")
        obj.Length = 100.0
        obj.Width  = 60.0

    def execute(self, obj):
        import Part, FreeCAD
        if obj.Length == 0 or obj.Width == 0:
            return
        
        v1 = FreeCAD.Vector(0, 0, 0)
        v2 = FreeCAD.Vector(obj.Length, 0, 0)
        v3 = FreeCAD.Vector(obj.Length, obj.Width, 0)
        v4 = FreeCAD.Vector(0, obj.Width, 0)
        
        edges = [
            Part.makeLine(v1, v2),
            Part.makeLine(v2, v3),
            Part.makeLine(v3, v4),
            Part.makeLine(v4, v1),
        ]
        wire = Part.Wire(edges)
        face = Part.Face(wire)
        face.Placement = obj.Placement
        obj.Shape = face

    def onChanged(self, obj, prop):
        pass  # 可在此处理属性变化逻辑

    def __getstate__(self):
        """序列化时调用（保存文件）"""
        return None

    def __setstate__(self, state):
        """反序列化时调用（加载文件）"""
        return None


class RectangleViewProvider:
    """自定义 3D 视图行为"""
    
    def __init__(self, vobj):
        vobj.Proxy = self
    
    def attach(self, vobj):
        """绑定视图对象"""
        self.Object = vobj.Object
    
    def updateData(self, obj, prop):
        """数据对象的属性变化时通知视图"""
        pass
    
    def getDefaultDisplayMode(self):
        return "FlatLines"
    
    def setDisplayMode(self, mode):
        return mode
    
    def onChanged(self, vobj, prop):
        pass
    
    def getIcon(self):
        """返回图标（可以是路径或 XPM 字符串）"""
        return ""
    
    def __getstate__(self):
        return None
    
    def __setstate__(self, state):
        return None


def createRectangle():
    doc = FreeCAD.ActiveDocument or FreeCAD.newDocument()
    obj = doc.addObject("Part::FeaturePython", "Rectangle")
    ParametricRectangle(obj)
    if FreeCAD.GuiUp:
        RectangleViewProvider(obj.ViewObject)
    doc.recompute()
    return obj
```

---

## 常用属性类型速查

```python
obj.addProperty("App::PropertyFloat",        "Value",    "Group", "浮点数")
obj.addProperty("App::PropertyInteger",       "Count",    "Group", "整数")
obj.addProperty("App::PropertyLength",        "Length",   "Group", "长度（mm，自动单位转换）")
obj.addProperty("App::PropertyAngle",         "Angle",    "Group", "角度（度）")
obj.addProperty("App::PropertyString",        "Name",     "Group", "字符串")
obj.addProperty("App::PropertyBool",          "Flag",     "Group", "布尔值")
obj.addProperty("App::PropertyVector",        "Direction","Group", "三维向量")
obj.addProperty("App::PropertyLink",          "Source",   "Group", "引用另一对象")
obj.addProperty("App::PropertyLinkList",      "Sources",  "Group", "引用对象列表")
obj.addProperty("App::PropertyEnumeration",   "Mode",     "Group", "枚举值")
obj.addProperty("App::PropertyFile",          "FilePath", "Group", "文件路径")
obj.addProperty("App::PropertyFileIncluded",  "DataFile", "Group", "包含文件")
obj.addProperty("App::PropertyPath",          "DirPath",  "Group", "目录路径")

# 枚举设置方式
obj.Mode = ["A", "B", "C"]  # 先设置选项列表
obj.Mode = "A"               # 再设置当前值
```

---

## 保存与加载自定义对象

当文件包含 `FeaturePython` 对象时，FreeCAD 在加载时需要能找到对应的 Python 类。

**确保类可被加载的方法**：

1. **保存为宏文件**，并在 FreeCAD 启动时自动加载：
   ```python
   # 在 FreeCAD 偏好设置中设置：Edit → Preferences → General → Macro
   # 或将模块放到 FreeCAD 模块目录
   ```

2. **作为 Addon/Workbench**，FreeCAD 启动时自动导入

3. **在 `__getstate__`/`__setstate__` 中实现持久化**（传递必要数据）

```python
class MyFeature:
    def __getstate__(self):
        # 返回需要保存的额外数据（可序列化的 Python 对象）
        return {"version": 1}
    
    def __setstate__(self, state):
        # 从保存的数据恢复状态
        pass
```

---

## 实体参数化对象（3D Solid）

```python
import FreeCAD, Part

class ParametricCylinder:
    def __init__(self, obj):
        obj.Proxy = self
        obj.addProperty("App::PropertyLength", "Radius", "Cylinder", "半径")
        obj.addProperty("App::PropertyLength", "Height", "Cylinder", "高度")
        obj.Radius = 10.0
        obj.Height = 20.0

    def execute(self, obj):
        import Part
        if float(obj.Radius) <= 0 or float(obj.Height) <= 0:
            return
        
        # 创建实体圆柱
        shape = Part.makeCylinder(float(obj.Radius), float(obj.Height))
        
        # 应用 Placement
        shape.Placement = obj.Placement
        obj.Shape = shape
    
    def __getstate__(self):
        return None
    
    def __setstate__(self, state):
        return None
```

---

## 依赖其他对象的参数化对象

```python
import FreeCAD, Part

class DependentFeature:
    def __init__(self, obj):
        obj.Proxy = self
        # 链接到另一个对象
        obj.addProperty("App::PropertyLink", "BaseShape", "Input", "基础形状")
        obj.addProperty("App::PropertyLength", "Offset", "Settings", "偏移量")
        obj.Offset = 5.0

    def execute(self, obj):
        import Part
        if not obj.BaseShape:
            return
        if not hasattr(obj.BaseShape, 'Shape'):
            return
        
        base = obj.BaseShape.Shape
        # 对基础形状进行偏移
        try:
            offset_shape = base.makeOffsetShape(float(obj.Offset), 1e-7)
            obj.Shape = offset_shape
        except Exception as e:
            FreeCAD.Console.PrintError(f"偏移失败: {e}\n")
```

---

## 扩展阅读

- Scripted objects 详解：https://wiki.freecad.org/Scripted_objects
- FeaturePython 属性类型：https://wiki.freecad.org/FeaturePython_Custom_Properties
- ViewProvider 开发：https://wiki.freecad.org/Viewprovider
- Addon 开发指南：https://wiki.freecad.org/Workbench_creation
