# FreeCAD 文件导入导出指南

> 来源：FreeCAD 官方手册 discovering_freecad/import_and_export_to_other_filetypes.md

## 访问方式

- **导入**：`File → Import`
- **导出**：`File → Export`
- **格式配置**：`Edit → Preferences → Import/Export`

---

## 格式支持总览

| 格式 | 导入 | 导出 | 类型 | 说明 |
|------|------|------|------|------|
| **FCStd** | ✅ | ✅ | FreeCAD 原生 | 保留完整参数化历史，推荐用于项目文件 |
| **STEP / STP** | ✅ | ✅ | 精确实体 | **最佳交换格式**，保留 B-rep 几何，工业标准 |
| **IGES / IGS** | ✅ | ✅ | 精确实体 | 较旧格式，兼容性好，部分老软件仅支持此格式 |
| **BREP** | ✅ | ✅ | 精确实体 | OpenCascade 原生格式，FreeCAD 间 100% 兼容 |
| **IFC** | ✅ | ✅ | BIM 模型 | 建筑信息模型标准，需要 IfcOpenShell |
| **SVG** | ✅ | ✅ | 2D 矢量 | TechDraw 主要输出，也可导入 2D 草图 |
| **DXF** | ✅ | ✅ | 2D CAD | Autodesk 格式，FreeCAD 处理 2D 数据 |
| **DWG** | ✅ | ✅ | 2D CAD | 专有格式，需安装 Teigha File Converter |
| **OBJ** | ✅ | ✅ | 网格 | 导出时实体→网格转换（精度损失） |
| **DAE / Collada** | ✅ | ✅ | 网格 | 游戏/动画格式，导出时精度损失 |
| **STL** | ✅ | ✅ | 三角网格 | **3D 打印标准**，导出时几何→三角网格 |
| **PLY** | ✅ | ✅ | 三角网格 | 点云/扫描数据格式 |
| **VRML / WRL** | ✅ | ✅ | 网格 | 旧版网络 3D 格式 |
| **GCode / NC** | ✅ | ✅ | CNC 路径 | Path 工作台生成/解析 |
| **CSG** | ✅ | ❌ | OpenSCAD | OpenSCAD 构造实体几何格式 |

---

## 格式选择指南

### 精确几何（保留 B-rep）→ 优先选 STEP

```
精度需求高 → STEP (.step/.stp)
     ↓ 老软件不支持 STEP
IGES (.iges/.igs)
     ↓ FreeCAD 之间交换
BREP (.brep)
```

### 3D 打印 → STL 或 3MF

```python
import Mesh

# 导出 STL（通过 Mesh 工作台）
Mesh.export([obj], "/path/to/output.stl")

# 或通过 Part 工作台，精度更高
import Part
# 先转为网格，再导出
shape = obj.Shape
mesh = FreeCAD.ActiveDocument.addObject("Mesh::Feature", "mesh")
mesh.Mesh = Mesh.Mesh(shape.tessellate(0.1))  # 0.1mm 精度
Mesh.export([mesh], "/path/to/output.stl")
```

### BIM 项目 → IFC

需安装 IfcOpenShell：
```bash
pip install ifcopenshell
```

---

## Python 导入导出 API

### 导入文件

```python
import FreeCAD

# 导入 STEP 文件到当前文档
import Import
Import.insert("/path/to/file.step", FreeCAD.ActiveDocument.Name)

# 或使用 Part 工作台
import Part
Part.insert("/path/to/file.step", FreeCAD.ActiveDocument.Name)

# 导入 DXF（需要 Draft 工作台）
import importDXF
importDXF.insert("/path/to/file.dxf", FreeCAD.ActiveDocument.Name)
```

### 导出文件

```python
import Part, Import

# 导出单个对象为 STEP
objs = [FreeCAD.ActiveDocument.getObject("MyPart")]
Import.export(objs, "/path/to/output.step")

# 导出为 IGES
Import.export(objs, "/path/to/output.iges")

# 导出为 STL
import Mesh
Mesh.export(objs, "/path/to/output.stl")

# 导出为 SVG（TechDraw 页面）
import TechDraw
page = doc.getObject("Page")
TechDraw.writeDXFPage(page, "/path/to/output.dxf")

# 导出选中对象为 OBJ
import importOBJ
importOBJ.export(objs, "/path/to/output.obj")
```

### 批量导出脚本

```python
import FreeCAD, Part, os

def export_all_parts_to_step(doc, output_dir):
    """导出文档中所有 Part 对象为独立 STEP 文件"""
    import Import
    os.makedirs(output_dir, exist_ok=True)
    
    for obj in doc.Objects:
        if hasattr(obj, 'Shape') and obj.Shape.isValid():
            filename = os.path.join(output_dir, f"{obj.Label}.step")
            Import.export([obj], filename)
            print(f"Exported: {filename}")

# 使用
doc = FreeCAD.ActiveDocument
export_all_parts_to_step(doc, "C:/output/step_files")
```

---

## STEP 文件处理最佳实践

```python
import Part

# 读取 STEP 并分析
shape = Part.read("/path/to/file.step")
print(f"实体数量: {len(shape.Solids)}")
print(f"面数量: {len(shape.Faces)}")
print(f"体积: {shape.Volume:.2f} mm³")
print(f"是否有效: {shape.isValid()}")

# 拆分装配体中的各零件
for i, solid in enumerate(shape.Solids):
    Part.show(solid)
    print(f"零件 {i}: 体积={solid.Volume:.2f}")

# 修复几何问题
shape_fixed = shape.fix(1e-7, 1e-7, 1e-7)
```

---

## DXF 文件处理

```python
import Draft, importDXF

# 导入 DXF（得到 Draft 对象）
importDXF.insert("/path/to/file.dxf", FreeCAD.ActiveDocument.Name)
FreeCAD.ActiveDocument.recompute()

# 导出 Draft 对象为 DXF
objs = FreeCAD.ActiveDocument.Objects  # 或选择特定对象
importDXF.export(objs, "/path/to/output.dxf")
```

---

## IFC（BIM）文件处理

```python
import Arch

# 导入 IFC
Arch.importIFC("/path/to/building.ifc", FreeCAD.ActiveDocument.Name)

# 导出 IFC
objs = [doc.getObject("Building")]
Arch.exportIFC(objs, "/path/to/output.ifc")
```

---

## 扩展阅读

- FreeCAD 导入导出格式完整列表：https://wiki.freecad.org/Import_Export
- STEP 详细指南：https://wiki.freecad.org/Import_Export_Preferences
- DXF 处理：https://wiki.freecad.org/Draft_DXF
- IFC 导入：https://wiki.freecad.org/Arch_IFC
