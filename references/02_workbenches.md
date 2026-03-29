# FreeCAD 工作台概览

> 来源：FreeCAD 官方手册 working_with_freecad/all_workbenches_at_a_glance.md

## 内置工作台总览

| 工作台 | 用途 | 核心工具 |
|--------|------|---------|
| **Part** | 基础几何体 + 布尔运算，几何系统核心 | Box/Cylinder/Sphere、Union/Cut/Common、Extrude、Revolve |
| **PartDesign** | 参数化实体建模（推荐主力建模工作台） | Pad、Pocket、Revolution、Fillet、Chamfer、LinearPattern |
| **Sketcher** | 带约束的 2D 草图（PartDesign 基础） | 线段、圆弧、椭圆、水平/垂直/对称/距离/半径约束 |
| **Draft** | 2D CAD 绘图 + 通用操作工具 | 直线、圆、矩形、多边形、阵列、克隆、移动、旋转 |
| **Arch** | 建筑信息模型（BIM），包含全部 Draft 工具 | 墙、结构柱、窗、楼梯、楼层、场地、截面平面 |
| **TechDraw** | 生成 2D 工程图纸 | 投影视图、剖面视图、局部视图、尺寸标注 |
| **Mesh** | 多边形网格处理 | 网格导入/导出、实体 ↔ 网格转换 |
| **Path** | CNC 加工路径（CAM） | 轮廓加工、口袋加工、钻孔、后处理 |
| **Spreadsheet** | 参数电子表格，支持公式驱动模型 | 创建表格、读写属性值 |
| **FEM** | 有限元分析（结构、热、流体） | 网格划分、边界条件、求解器、结果可视化 |

---

## 工作台关系说明

```
Sketcher ──包含于──► PartDesign（实体建模）
Draft    ──包含于──► Arch（建筑BIM）
Part     ◄──被使用── PartDesign（依赖 Part 几何内核）
```

**Part vs PartDesign 选择原则**：
- **Part**：CSG 布尔运算、独立几何体操作、需要自由移动对象
- **PartDesign**：序列化特征建模、零件设计、3D 打印/机加工，**推荐用于大多数产品设计**

---

## Part 工作台

### 基础几何体（Primitives）

| 工具 | Python 等效 |
|------|------------|
| Box（立方体） | `Part.makeBox(l, w, h)` |
| Cylinder（圆柱体） | `Part.makeCylinder(r, h)` |
| Sphere（球体） | `Part.makeSphere(r)` |
| Cone（圆锥体） | `Part.makeCone(r1, r2, h)` |
| Torus（圆环体） | `Part.makeTorus(r1, r2)` |

### 布尔运算

| 运算 | GUI 菜单 | Python |
|------|---------|--------|
| 并集（Union） | Part → Boolean → Union | `Part.fuse(shape1, shape2)` |
| 差集（Cut） | Part → Boolean → Cut | `Part.cut(shape1, shape2)` |
| 交集（Intersection） | Part → Boolean → Intersection | `Part.common(shape1, shape2)` |

### 形状操作

```python
import Part

# 拉伸（Extrude）
face = Part.Face(wire)
solid = face.extrude(FreeCAD.Vector(0, 0, 10))

# 旋转成实体（Revolve）
solid = face.revolve(FreeCAD.Vector(0,0,0), FreeCAD.Vector(0,0,1), 360)

# 倒角（Chamfer）
chamfered = shape.makeChamfer(distance, edges)

# 圆角（Fillet）
filleted = shape.makeFillet(radius, edges)

# 偏移曲面（Offset）
offset = shape.makeOffsetShape(offset_value, tolerance)
```

---

## PartDesign 工作台

### 工作流程

1. 激活 PartDesign 工作台
2. 创建 Body（容器）：`PartDesign → Body`
3. 在 Body 内创建草图（Sketch）
4. 对草图施加特征操作（Pad、Pocket 等）

### 核心特征操作

| 操作 | 说明 | 关键参数 |
|------|------|---------|
| **Pad**（拉伸） | 草图沿法线方向拉伸成实体 | Length（长度）、Symmetric（对称）、Reversed（反向） |
| **Pocket**（切割） | 草图向实体内部切割 | Depth（深度）、Through All（穿透） |
| **Revolution**（旋转） | 草图绕轴旋转成实体 | Angle（角度）、Axis（轴） |
| **Groove**（旋转切割） | 草图绕轴旋转切割 | Angle、Axis |
| **Fillet**（圆角） | 对边进行圆角处理 | Radius（半径） |
| **Chamfer**（倒角） | 对边进行倒角处理 | Size（大小） |
| **Draft**（拔模斜度） | 添加铸造拔模角 | Angle |
| **LinearPattern**（线性阵列） | 线性方向重复特征 | Direction、Length、Occurrences |
| **PolarPattern**（极坐标阵列） | 圆周方向重复特征 | Axis、Angle、Occurrences |

### Sketcher 约束类型

| 约束类型 | 说明 |
|---------|------|
| **Fixed（固定）** | 锁定点到坐标原点 |
| **Horizontal（水平）** | 线段水平 |
| **Vertical（垂直）** | 线段垂直 |
| **Coincident（重合）** | 两点重合 |
| **Parallel（平行）** | 两线平行 |
| **Perpendicular（垂直）** | 两线垂直 |
| **Equal（相等）** | 两线长度相等或两圆半径相等 |
| **Symmetric（对称）** | 关于线或点对称 |
| **Lock（尺寸锁定）** | 锁定点坐标 |
| **Distance（距离）** | 两点距离或点到线距离 |
| **Horizontal Distance** | 水平距离 |
| **Vertical Distance** | 垂直距离 |
| **Radius（半径）** | 圆弧半径 |
| **Angle（角度）** | 两线夹角 |

**草图完全约束**：所有几何元素变为绿色，表示约束完整，不会意外移动。

---

## Draft 工作台

### 基础绘图工具

```python
import Draft

# 绘制直线
line = Draft.makeLine(FreeCAD.Vector(0,0,0), FreeCAD.Vector(100,0,0))

# 绘制矩形
rect = Draft.makeRectangle(width=100, height=50)

# 绘制圆
circle = Draft.makeCircle(radius=50)

# 绘制多边形
polygon = Draft.makePolygon(sides=6, radius=50)

# 移动对象
Draft.move(obj, FreeCAD.Vector(10, 0, 0))

# 旋转对象
Draft.rotate(obj, angle=45, center=FreeCAD.Vector(0,0,0))

# 线性阵列
array = Draft.makeArray(obj, FreeCAD.Vector(50,0,0), FreeCAD.Vector(0,50,0), 4, 3)

# 克隆
clone = Draft.clone(obj)
```

---

## TechDraw 工作台

生成符合工程标准的 2D 图纸，支持导出为 SVG、PDF、DXF。

### 基本流程

1. 新建 Page（图纸页）：TechDraw → Insert Default Page
2. 插入视图：TechDraw → Insert View
3. 添加尺寸标注
4. 导出：File → Export → SVG/PDF

---

## FEM 工作台

有限元分析流程：

1. 准备实体几何模型（Part/PartDesign）
2. 切换到 FEM 工作台
3. 新建分析容器：Model → Analysis container
4. 添加材料：Model → Materials
5. 划分网格：Mesh → Create FEM mesh
6. 设置边界条件（固定约束、力、压力、温度等）
7. 运行求解器（CalculiX 或 Elmer）
8. 查看结果（位移、应力、应变）

---

## Path 工作台（CAM）

为 CNC 加工生成 G-code：

1. 导入实体模型
2. 新建 Job：Path → Job
3. 添加加工操作（轮廓、口袋、钻孔等）
4. 设置刀具和进给参数
5. 后处理输出 G-code

---

## 外部工作台（需安装）

通过 `工具 → 插件管理器（Addon Manager）` 安装：

| 工作台 | 用途 |
|--------|------|
| **Assembly4** | 多文件零件装配（推荐） |
| **Assembly3** | 另一种装配方案 |
| **A2Plus** | 简单装配约束 |
| **Fasteners** | 标准螺钉/螺栓/螺母库 |
| **Render** | 连接 Blender/Povray 渲染 |
| **BIM** | Arch 工作台的增强版 |
| **SheetMetal** | 钣金展开设计 |
| **BOLTS** | 标准件库 |

---

## 扩展阅读

- 完整工作台列表：https://wiki.freecad.org/Workbenches
- PartDesign 教程：https://wiki.freecad.org/PartDesign_Workbench
- Sketcher 约束详解：https://wiki.freecad.org/Sketcher_Workbench
- TechDraw 手册：https://wiki.freecad.org/TechDraw_Workbench
- FEM 教程：https://wiki.freecad.org/FEM_tutorial
