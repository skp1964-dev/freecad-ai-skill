# FreeCAD 基础概念

> 来源：FreeCAD 官方手册 (yorikvanhavre/FreeCAD-manual)

## 什么是 FreeCAD

FreeCAD 是一款开源的**参数化 3D 建模**应用程序，主要用于设计现实世界的物体。

- **跨平台**：Windows / macOS / Linux 行为完全一致
- **开源免费**：基于 LGPL 协议，代码可修改和分发
- **基于 OpenCascade**：工业级几何内核，支持精确 B-rep 建模
- **深度 Python 集成**：几乎所有功能都可通过 Python 访问和控制

**官方网站**：https://freecad.org  
**官方 Wiki**：https://wiki.freecad.org  
**功能列表**：https://wiki.freecad.org/Feature_list

---

## 参数化建模核心概念

### 参数化对象

FreeCAD 采用参数化建模方式：**几何形状由参数（属性）驱动**，而非自由雕刻。

- 例如：圆柱体由 `半径` 和 `高度` 两个参数定义
- 参数可随时修改，模型自动重新计算
- 对象之间可以相互依赖，形成操作链

**操作链示例**：
```
2D 草图 → Pad（拉伸）→ Sketch001（新草图）→ Pocket（切割）→ 最终实体
```
每一步都可以回溯修改，整个链条会自动重新计算。

### 属性（Properties）

所有 FreeCAD 对象都有属性，分为两类：

| 类型 | 位置 | 说明 |
|------|------|------|
| **数据属性（Data）** | 属性面板 > 数据标签 | 影响几何形状，如尺寸、位置 |
| **视图属性（View）** | 属性面板 > 视图标签 | 影响显示，如颜色、透明度 |

常见属性类型：
- `App::PropertyFloat` — 浮点数
- `App::PropertyInteger` — 整数
- `App::PropertyLength` — 长度（带单位）
- `App::PropertyString` — 文本
- `App::PropertyVector` — 三维向量
- `App::PropertyLink` — 引用另一个对象
- `App::PropertyBool` — 布尔值

### 重新计算（Recompute）

- 修改参数后**不会自动重算**，需手动触发
- 快捷键：`Ctrl+R`
- 菜单：`Edit → Refresh`（或 `Edit → Recompute`）
- Python：`doc.recompute()`
- 需要重算的对象，树视图中显示**蓝色图标**

### 循环依赖禁止规则

依赖链必须单向流动，**禁止循环依赖**（A 依赖 B，B 又依赖 A）。

检查方法：菜单 `Tools → Dependency Graph`

---

## FreeCAD 界面结构

FreeCAD 使用 **Qt 框架**构建界面，主要组成：

| 区域 | 功能 |
|------|------|
| **3D 视图** | 中央主窗口，显示和操作三维模型 |
| **模型树（Model Tree）** | 左侧，显示文档内所有对象的层级结构 |
| **属性面板** | 左侧下方，显示选中对象的属性 |
| **任务面板（Tasks）** | 执行工具时出现，输入参数 |
| **Python 控制台** | `视图 → 面板 → Python 控制台`，实时执行脚本 |
| **报告视图** | `视图 → 面板 → 报告视图`，显示日志/错误 |
| **工作台选择器** | 顶部工具栏，切换不同工作台 |

### 工作台（Workbench）核心概念

- **工作台** = 针对特定任务的工具集合
- 不同工作台对应不同的工具栏图标
- 工作台切换不影响已有的文档对象
- 可通过 `工具 → 自定义` 修改键盘快捷键和工具栏布局

---

## FreeCAD 文档结构

每个 FreeCAD 文件（`.FCStd`）包含：
- **文档对象**：所有建模对象（零件、草图、约束等）
- **历史记录**：参数化操作链
- **视图设置**：摄像机位置、显示样式等

### Python 文档操作

```python
# 获取当前活动文档
doc = FreeCAD.ActiveDocument

# 新建文档
doc = FreeCAD.newDocument("DocumentName")

# 打开文件
FreeCAD.open("/path/to/file.FCStd")

# 保存
doc.save()
doc.saveAs("/path/to/new_file.FCStd")

# 列出文档中所有对象
print(doc.Objects)

# 通过名称获取对象
obj = doc.getObject("MyObject")
# 或
obj = doc.MyObject

# 通过标签获取对象
obj = doc.getObjectsByLabel("My Label")[0]
```

---

## 基础几何概念

### 向量（Vector）

```python
# 创建向量
v = FreeCAD.Vector(x, y, z)
v = FreeCAD.Vector(2, 0, 0)

# 向量运算
v1 = FreeCAD.Vector(1, 0, 0)
v2 = FreeCAD.Vector(0, 1, 0)
v3 = v1.add(v2)        # 向量加法 → Vector(1,1,0)
v4 = v1.sub(v2)        # 向量减法
length = v1.Length     # 向量长度
v_norm = v1.normalize() # 单位向量

# 点积和叉积
dot = v1.dot(v2)
cross = v1.cross(v2)
```

### 位置（Placement）

Placement 决定对象在 3D 空间中的**位置**和**方向**：

```python
# 查看对象位置
print(obj.Placement)
print(obj.Placement.Base)      # 位置向量 (x, y, z)
print(obj.Placement.Rotation)  # 旋转（四元数）

# 移动对象
obj.Placement.Base = FreeCAD.Vector(10, 20, 0)

# 创建新 Placement
import FreeCAD
pl = FreeCAD.Placement()
pl.Base = FreeCAD.Vector(5, 5, 0)
pl.Rotation = FreeCAD.Rotation(FreeCAD.Vector(0,0,1), 45)  # 绕Z轴旋转45度
obj.Placement = pl

# 重算以更新视图
doc.recompute()
```

---

## 扩展阅读

- 参数化对象详解：https://wiki.freecad.org/Object_API
- 属性编辑器：https://wiki.freecad.org/Property_editor
- Placement 详解：https://wiki.freecad.org/Placement
- 依赖图工具：https://wiki.freecad.org/Std_DependencyGraph
- Python 入门：https://wiki.freecad.org/Introduction_to_Python
