"""
FreeCAD 批量操作工具脚本
========================
常用批处理操作，可在 FreeCAD Python 控制台或命令行中运行。

用法（FreeCAD 内）:
    exec(open("batch_tools.py").read())

用法（命令行）:
    FreeCADCmd batch_tools.py
"""

import os
import sys


# ============================================================
# 1. 批量导出：将目录中所有 .FCStd 转换为 STEP
# ============================================================
def batch_export_to_step(input_dir: str, output_dir: str):
    """
    将目录中所有 FreeCAD 文件批量导出为 STEP 格式
    
    参数:
        input_dir:  包含 .FCStd 文件的目录
        output_dir: STEP 文件输出目录
    """
    import FreeCAD, Import
    
    os.makedirs(output_dir, exist_ok=True)
    
    fcstd_files = [f for f in os.listdir(input_dir) if f.endswith(".FCStd")]
    print(f"找到 {len(fcstd_files)} 个文件")
    
    for filename in fcstd_files:
        filepath = os.path.join(input_dir, filename)
        basename = os.path.splitext(filename)[0]
        out_path = os.path.join(output_dir, basename + ".step")
        
        try:
            doc = FreeCAD.open(filepath)
            objs = [o for o in doc.Objects if hasattr(o, 'Shape') and o.Shape.isValid()]
            
            if objs:
                Import.export(objs, out_path)
                print(f"✓ {filename} → {basename}.step ({len(objs)} 对象)")
            else:
                print(f"⚠ {filename}: 无有效几何对象")
            
            FreeCAD.closeDocument(doc.Name)
        except Exception as e:
            print(f"✗ {filename}: {e}")


# ============================================================
# 2. 批量导出 STL（用于 3D 打印）
# ============================================================
def batch_export_to_stl(input_dir: str, output_dir: str, deflection: float = 0.1):
    """
    批量导出为 STL 格式（3D 打印）
    
    参数:
        deflection: 网格精度（mm），越小越精细，文件越大
    """
    import FreeCAD, Mesh
    
    os.makedirs(output_dir, exist_ok=True)
    
    for filename in os.listdir(input_dir):
        if not filename.endswith(".FCStd"):
            continue
        
        filepath = os.path.join(input_dir, filename)
        basename = os.path.splitext(filename)[0]
        out_path = os.path.join(output_dir, basename + ".stl")
        
        try:
            doc = FreeCAD.open(filepath)
            objs = [o for o in doc.Objects if hasattr(o, 'Shape') and o.Shape.isValid()]
            
            if objs:
                Mesh.export(objs, out_path)
                print(f"✓ {filename} → {basename}.stl")
            
            FreeCAD.closeDocument(doc.Name)
        except Exception as e:
            print(f"✗ {filename}: {e}")


# ============================================================
# 3. 检查文档中所有对象的几何合法性
# ============================================================
def check_geometry(doc=None):
    """检查当前文档（或指定文档）中所有几何对象的合法性"""
    import FreeCAD
    
    if doc is None:
        doc = FreeCAD.ActiveDocument
    
    issues = []
    
    for obj in doc.Objects:
        if not hasattr(obj, 'Shape'):
            continue
        
        shape = obj.Shape
        if shape.isNull():
            issues.append(f"  ✗ {obj.Label}: 形状为空（null）")
            continue
        
        if not shape.isValid():
            issues.append(f"  ✗ {obj.Label}: 形状无效")
            continue
        
        # 检查体积（实体应有正体积）
        if shape.Solids:
            vol = shape.Volume
            if vol <= 0:
                issues.append(f"  ⚠ {obj.Label}: 体积为 {vol:.3f}（可能有问题）")
    
    if issues:
        print(f"发现 {len(issues)} 个问题:")
        for issue in issues:
            print(issue)
    else:
        print(f"✓ 文档 '{doc.Name}' 中所有 {len(doc.Objects)} 个对象均有效")
    
    return issues


# ============================================================
# 4. 打印文档对象摘要
# ============================================================
def print_document_summary(doc=None):
    """打印文档中所有对象的摘要信息"""
    import FreeCAD
    
    if doc is None:
        doc = FreeCAD.ActiveDocument
    
    print(f"\n=== 文档: {doc.Name} ===")
    print(f"文件: {doc.FileName}")
    print(f"对象总数: {len(doc.Objects)}\n")
    
    for obj in doc.Objects:
        info = f"  [{obj.TypeId:30s}] {obj.Label}"
        if hasattr(obj, 'Shape') and not obj.Shape.isNull():
            shape = obj.Shape
            info += f" | 体积={shape.Volume:.1f} 面数={len(shape.Faces)}"
        print(info)


# ============================================================
# 5. 快速创建参数化对象（宏用途）
# ============================================================
def quick_box(l=10, w=10, h=10, name="Box"):
    """快速创建立方体并添加到当前文档"""
    import FreeCAD
    doc = FreeCAD.ActiveDocument or FreeCAD.newDocument()
    obj = doc.addObject("Part::Box", name)
    obj.Length, obj.Width, obj.Height = l, w, h
    doc.recompute()
    return obj


def quick_cylinder(r=5, h=20, name="Cylinder"):
    """快速创建圆柱体"""
    import FreeCAD
    doc = FreeCAD.ActiveDocument or FreeCAD.newDocument()
    obj = doc.addObject("Part::Cylinder", name)
    obj.Radius, obj.Height = r, h
    doc.recompute()
    return obj


def quick_boolean_cut(base_obj, tool_obj, name="Cut"):
    """快速执行布尔差集"""
    import FreeCAD
    doc = FreeCAD.ActiveDocument
    cut = doc.addObject("Part::Cut", name)
    cut.Base, cut.Tool = base_obj, tool_obj
    doc.recompute()
    return cut


# ============================================================
# 6. 导出文档截图
# ============================================================
def save_screenshot(output_path: str, width: int = 1920, height: int = 1080):
    """保存当前 3D 视图的截图（仅 GUI 模式）"""
    try:
        import FreeCADGui
        view = FreeCADGui.ActiveDocument.ActiveView
        view.fitAll()
        view.saveImage(output_path, width, height, "White")
        print(f"截图已保存: {output_path}")
    except Exception as e:
        print(f"截图失败: {e}")


# ============================================================
# 命令行入口
# ============================================================
if __name__ == "__main__":
    print("FreeCAD 批量工具已加载")
    print("可用函数:")
    print("  batch_export_to_step(input_dir, output_dir)")
    print("  batch_export_to_stl(input_dir, output_dir)")
    print("  check_geometry(doc=None)")
    print("  print_document_summary(doc=None)")
    print("  quick_box(l, w, h, name)")
    print("  quick_cylinder(r, h, name)")
