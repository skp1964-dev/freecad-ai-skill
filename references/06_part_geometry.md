# Part 模块：几何创建与操作

> 来源：FreeCAD 官方手册 python_scripting/creating_and_manipulating_geometry.md

## Part 模块概述

Part 模块提供对 **OpenCascade（OCC）** 几何内核的 Python 访问接口，实现精确的 B-rep（边界表示）建模。

**核心概念**：
- `TopoShape` — 所有几何形状的基类
- `Part::Feature` — 承载 Shape 的文档对象
- 几何体可以独立存在（Shape），也可以绑定到文档对象（doc object）

---

## 几何层次结构

```
Vertex（顶点）
   ↓ 组成
Edge（边）← 可由直线/圆弧/曲线定义
   ↓ 组成
Wire（线框）← 边的有序集合，首尾相连
   ↓ 组成
Face（面）← 封闭线框围成的面
   ↓ 组成
Shell（壳体）← 多个面拼合（可不封闭）
   ↓ 组成
Solid（实体）← 封闭的壳体
   ↓ 组成
Compound（复合体）← 多个形状的集合
```

---

## 基础形状创建

```python
import Part, FreeCAD

# === 基础几何体 ===

# 立方体
box = Part.makeBox(length, width, height)
box = Part.makeBox(3, 5, 7)

# 圆柱体
cyl = Part.makeCylinder(radius, height)
cyl = Part.makeCylinder(5, 20)
# 带方向
cyl = Part.makeCylinder(5, 20, FreeCAD.Vector(0,0,0), FreeCAD.Vector(0,0,1), 360)

# 球体
sphere = Part.makeSphere(radius)
sphere = Part.makeSphere(10)

# 圆锥体
cone = Part.makeCone(radius1, radius2, height)
cone = Part.makeCone(5, 2, 10)

# 圆环体
torus = Part.makeTorus(radius1, radius2)
torus = Part.makeTorus(10, 2)

# 直线（Edge）
edge = Part.makeLine(FreeCAD.Vector(0,0,0), FreeCAD.Vector(10,0,0))

# 圆弧（需要3个点：起点、中点、终点）
arc = Part.Arc(
    FreeCAD.Vector(0, 10, 0),    # 起点
    FreeCAD.Vector(-10, 0, 0),   # 中间点
    FreeCAD.Vector(0, -10, 0)    # 终点
)
arc_edge = Part.Edge(arc)

# 圆（完整圆）
circle = Part.makeCircle(radius=10)
circle = Part.makeCircle(10, FreeCAD.Vector(0,0,0), FreeCAD.Vector(0,0,1))

# 面（平面）
face = Part.makePlane(length=10, width=10)
```

---

## 从零构建自定义形状

### 示例：带圆弧两端的拉伸实体

```python
import Part, FreeCAD

# 定义角点
V1 = FreeCAD.Vector(0, 10, 0)
V2 = FreeCAD.Vector(30, 10, 0)
V3 = FreeCAD.Vector(30, -10, 0)
V4 = FreeCAD.Vector(0, -10, 0)

# 创建几何元素
L1 = Part.LineSegment(V1, V2)   # 上边
L2 = Part.LineSegment(V4, V3)   # 下边

# 圆弧（左端）
VC1 = FreeCAD.Vector(-10, 0, 0)  # 圆弧中点
C1 = Part.Arc(V1, VC1, V4)

# 圆弧（右端）
VC2 = FreeCAD.Vector(40, 0, 0)
C2 = Part.Arc(V2, VC2, V3)

# 几何 → 边
E1 = Part.Edge(L1)
E2 = Part.Edge(L2)
E3 = Part.Edge(C1)
E4 = Part.Edge(C2)

# 边 → 线框（注意顺序，确保首尾相连）
W = Part.Wire([E1, E4, E2, E3])
print("线框是否封闭:", W.isClosed())  # 应为 True

# 线框 → 面
F = Part.Face(W)

# 面 → 拉伸实体
solid = F.extrude(FreeCAD.Vector(0, 0, 10))

# 在文档中显示
Part.show(solid)
# 或
doc = FreeCAD.ActiveDocument
obj = doc.addObject("Part::Feature", "MyShape")
obj.Shape = solid
doc.recompute()
```

---

## 布尔运算

```python
import Part

box1 = Part.makeBox(10, 10, 10)
box2 = Part.makeBox(8, 8, 8)
box2.Placement.Base = FreeCAD.Vector(1, 1, 1)  # 内部小盒

# 差集（挖空）
hollow = box1.cut(box2)

# 并集（合并）
union = box1.fuse(box2)

# 交集（取公共部分）
common = box1.common(box2)

# 检查结果有效性
print("是否有效:", hollow.isValid())
print("体积:", hollow.Volume)
Part.show(hollow)
```

---

## 形状分析

```python
import Part

shape = Part.makeBox(3, 5, 7)

# 基本信息
print("顶点数:", len(shape.Vertexes))
print("边数:", len(shape.Edges))
print("线框数:", len(shape.Wires))
print("面数:", len(shape.Faces))
print("壳数:", len(shape.Shells))
print("实体数:", len(shape.Solids))

# 几何属性
print("体积:", shape.Volume)
print("面积:", shape.Area)
print("边界框:", shape.BoundBox)
bb = shape.BoundBox
print(f"  X: {bb.XMin:.2f} ~ {bb.XMax:.2f}, 宽度={bb.XLength:.2f}")
print(f"  Y: {bb.YMin:.2f} ~ {bb.YMax:.2f}, 高度={bb.YLength:.2f}")

# 遍历所有面，计算面积
for i, face in enumerate(shape.Faces):
    print(f"面 {i}: 面积 = {face.Area:.2f}")

# 遍历所有边，获取端点
for i, edge in enumerate(shape.Edges):
    v_list = edge.Vertexes
    if len(v_list) >= 2:
        print(f"边 {i}: {v_list[0].Point} → {v_list[1].Point}")

# 检查几何合法性
print("形状有效:", shape.isValid())

# 重心
print("重心:", shape.CenterOfMass)
```

---

## 形状变换

```python
import Part, FreeCAD

box = Part.makeBox(10, 10, 10)

# 平移
translated = box.translated(FreeCAD.Vector(20, 0, 0))

# 旋转（绕 Z 轴旋转 45 度）
rotated = box.rotated(FreeCAD.Vector(0,0,0), FreeCAD.Vector(0,0,1), 45)

# 镜像（关于 XZ 平面）
mirrored = box.mirror(FreeCAD.Vector(0,0,0), FreeCAD.Vector(0,1,0))

# 缩放
scaled = box.scaled(2.0)  # 等比缩放

# 通用变换矩阵
import FreeCAD
mat = FreeCAD.Matrix()
mat.scale(1, 2, 1)  # Y 方向拉伸 2 倍
transformed = box.transformGeometry(mat)
```

---

## 曲线与曲面

```python
import Part, FreeCAD

# B 样条曲线
pts = [
    FreeCAD.Vector(0, 0, 0),
    FreeCAD.Vector(10, 10, 0),
    FreeCAD.Vector(20, 0, 0),
    FreeCAD.Vector(30, 10, 0),
]
bspline = Part.BSplineCurve()
bspline.interpolate(pts)
edge = bspline.toShape()

# 拉伸曲面（Extrude face）
wire = Part.Wire([edge])
# 若曲线不封闭，可用 makeFilledFace 或 makeOffset2D

# 偏移曲面
offset_shape = shape.makeOffsetShape(2.0, 1e-7)

# 法线方向（用于最近点查询）
face = shape.Faces[0]
u, v = face.Surface.parameter(FreeCAD.Vector(5,5,5))
normal = face.normalAt(u, v)
```

---

## 拓扑修复

```python
import Part

# 检查并修复形状
shape = Part.read("/path/to/imported.step")

if not shape.isValid():
    print("形状无效，尝试修复...")
    shape = shape.fix(1e-7, 1e-7, 1e-7)
    
    if shape.isValid():
        print("修复成功")
    else:
        print("修复失败，可能需要手动处理")

# 缝合（将多个面合并为壳/实体）
shell = Part.makeShell(list_of_faces)
solid = Part.makeSolid(shell)
```

---

## 将 Shape 保存到文档

```python
import Part, FreeCAD

doc = FreeCAD.ActiveDocument or FreeCAD.newDocument()

# 方法 1：Part.show（快捷方式，自动创建对象）
shape = Part.makeBox(10, 10, 10)
Part.show(shape)

# 方法 2：手动创建 Part::Feature 对象
obj = doc.addObject("Part::Feature", "MyShape")
obj.Shape = shape
obj.Label = "我的形状"

# 设置视觉属性
obj.ViewObject.ShapeColor = (0.2, 0.6, 1.0)  # 蓝色
obj.ViewObject.Transparency = 30

doc.recompute()
```

---

## 扩展阅读

- Part 脚本详解：https://wiki.freecad.org/Part_scripting
- Topological Data Scripting：https://wiki.freecad.org/Topological_data_scripting
- OpenCascade 几何内核：https://wiki.freecad.org/OpenCASCADE
- 形状操作 API：https://wiki.freecad.org/Shape_API
