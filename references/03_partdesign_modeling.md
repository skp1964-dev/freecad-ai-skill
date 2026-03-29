# PartDesign 建模详解：LEGO 积木案例

> 来源：FreeCAD 官方手册 working_with_freecad/modeling_for_product_design.md

## 核心原则

- **PartDesign 专为制造设计**：3D 打印、数控加工、注塑成型
- **始终保持实体性**：模型必须是封闭实体，制造设备才能识别内外
- **特征序列化**：每步操作基于上一步，形成历史记录链
- **草图优先**：所有 PartDesign 操作均从 2D 草图开始

---

## 完整建模流程：LEGO 积木

### 第 1 步：创建基础立方体

**目标**：建立 47.7mm × 23.7mm × 14.4mm 的基础块

1. 切换到 **PartDesign 工作台**
2. 创建 Body：`PartDesign → Body`
3. 新建草图：`Sketcher → New Sketch`，选择 **XY 平面**
4. 绘制矩形，添加约束：
   - 宽度 = 47.7 mm
   - 高度 = 23.7 mm
   - 锚定到坐标原点（Corner Coincident with Origin）
5. 关闭草图
6. 执行 **Pad**（拉伸）：长度 = 14.4 mm

### 第 2 步：内部挖空

**目标**：在积木底部创建 1.8mm 壁厚的空腔

1. 选择立方体**底面**，新建草图
2. 使用 **External Geometry** 工具引用底面四条边
3. 绘制内矩形，设置偏移约束：与边线距离 = 1.8 mm
4. 关闭草图
5. 执行 **Pocket**：深度 = 12.6 mm

### 第 3 步：顶部凸点

**目标**：创建 4 列凸点（积木顶部圆柱突起）

1. 选择顶面，新建草图
2. 绘制 **2 个圆**，半径 = 3.6 mm
3. 添加约束：
   - 圆心距左边 = 6 mm
   - 圆心距上边 = 6 mm
   - 两圆心水平距离 = 11.85 mm
4. 关闭草图
5. 执行 **Pad**：长度 = 2.7 mm
6. 执行 **LinearPattern（线性阵列）**：
   - 方向：X 轴
   - 总长度 = 36 mm
   - 重复次数 = 4

### 第 4 步：底部支撑柱

**目标**：3 根支撑圆柱（内部空心）

1. 在挖空后的内底面新建草图
2. 绘制 1 个圆：半径 = 4.8825 mm
3. 约束圆心位置（距边线）
4. 关闭草图，执行 **Pad**：12.6 mm
5. 执行 **LinearPattern**：
   - 方向 X 轴，3 列，间距
6. 在圆柱顶面绘制同心圆，半径 = 3.6 mm
7. 执行 **Pocket**：12.6 mm（贯穿圆柱）

---

## 特征编辑与历史管理

### 回溯修改任意步骤

- 在模型树中双击任意特征（如 Sketch、Pad）即可重新编辑
- 修改后所有后续特征自动重新计算
- 这是参数化建模的核心优势

### 创建简化副本（去除历史）

```python
import Part

# 方法 1：通过 Part 工作台
# 菜单：Part → Create Simple Copy
obj_copy = doc.addObject("Part::Feature", "SimpleCopy")
obj_copy.Shape = original_obj.Shape.copy()
doc.recompute()

# 方法 2：导出 STEP 后重新导入
# 导出
Part.export([obj], "/path/to/file.step")
# 重新导入
Part.insert("/path/to/file.step", doc.Name)
```

---

## Sketcher 约束实战

### 完全约束草图的步骤

1. 先绘制所有几何元素（线段、圆、圆弧）
2. 添加几何约束（垂直/水平/重合/平行）
3. 添加尺寸约束（长度/半径/角度/距离）
4. 确保所有线段变为**绿色**（完全约束状态）
5. 未约束部分显示为白色，过约束显示为红色

### External Geometry（引用外部几何）

在草图中引用已有的实体边线，用于定位约束：

```
Sketcher → Sketcher geometries → External Geometry
```

引用的边线显示为**橙色**，不可编辑，但可以为新元素提供约束参考。

---

## 装配（Assembly）

### 使用 Assembly4 工作台

1. 安装 Assembly4（通过插件管理器）
2. 创建主装配文件
3. `Assembly4 → Insert External Part` 导入零件文件
4. 使用局部坐标系（LCS）定义连接关系
5. 通过属性调整相对位置

### 简单定位（无约束方式）

```python
import Draft

# 移动到指定位置
Draft.move(part_obj, FreeCAD.Vector(47.7, 0, 0))

# 旋转
Draft.rotate(part_obj, angle=90, center=FreeCAD.Vector(0,0,0), axis=FreeCAD.Vector(0,0,1))
```

---

## 常见问题与解决

| 问题 | 原因 | 解决方法 |
|------|------|---------|
| Pad 操作失败 | 草图不封闭或有交叉 | 检查草图，确保轮廓封闭 |
| 特征显示红色 | 需要重算或参数冲突 | 按 Ctrl+R 重新计算 |
| 模型历史混乱 | 特征依赖关系断裂 | 检查依赖图（Tools → Dependency Graph） |
| 导出 STL 有错误 | 模型几何不合法 | 用 Part → Check Geometry 检查 |
| 草图约束过约束 | 添加了冗余约束 | 删除多余约束，恢复绿色状态 |

---

## 扩展阅读

- PartDesign 完整教程：https://wiki.freecad.org/PartDesign_tutorial
- Sketcher 约束参考：https://wiki.freecad.org/Sketcher_Workbench
- Assembly4 文档：https://github.com/Zolko-123/FreeCAD_Assembly4
- 参考模型文件：https://github.com/yorikvanhavre/FreeCAD-manual/blob/master/files/lego.FCStd
