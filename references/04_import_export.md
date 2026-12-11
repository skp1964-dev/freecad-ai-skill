# FreeCAD File Import/Export Guide

> Source: FreeCAD official manual discovering_freecad/import_and_export_to_other_filetypes.md

## Access Methods

- **Import**: `File → Import`
- **Export**: `File → Export`
- **Format configuration**: `Edit → Preferences → Import/Export`

---

## Format Support Overview

| Format | Import | Export | Type | Description |
|------|------|------|------|------|
| **FCStd** | ✅ | ✅ | FreeCAD native | Preserves the complete parametric history, recommended for project files |
| **STEP / STP** | ✅ | ✅ | Exact solids | **Best exchange format**, preserves B-rep geometry, industry standard |
| **IGES / IGS** | ✅ | ✅ | Exact solids | Older format, good compatibility, some legacy software only supports this format |
| **BREP** | ✅ | ✅ | Exact solids | OpenCascade native format, 100% compatible between FreeCAD instances |
| **IFC** | ✅ | ✅ | BIM model | Building information modeling standard, requires IfcOpenShell |
| **SVG** | ✅ | ✅ | 2D vector | Main TechDraw output, can also import 2D sketches |
| **DXF** | ✅ | ✅ | 2D CAD | Autodesk format, FreeCAD handles 2D data |
| **DWG** | ✅ | ✅ | 2D CAD | Proprietary format, requires Teigha File Converter |
| **OBJ** | ✅ | ✅ | Mesh | Solids→mesh conversion on export (loss of precision) |
| **DAE / Collada** | ✅ | ✅ | Mesh | Game/animation format, loss of precision on export |
| **STL** | ✅ | ✅ | Triangle mesh | **3D printing standard**, geometry→triangle mesh on export |
| **PLY** | ✅ | ✅ | Triangle mesh | Point cloud/scan data format |
| **VRML / WRL** | ✅ | ✅ | Mesh | Legacy web 3D format |
| **GCode / NC** | ✅ | ✅ | CNC path | Generated/parsed by the Path workbench |
| **CSG** | ✅ | ❌ | OpenSCAD | OpenSCAD constructive solid geometry format |

---

## Format Selection Guide

### Exact geometry (preserving B-rep) → prefer STEP

```
High precision requirement → STEP (.step/.stp)
     ↓ legacy software does not support STEP
IGES (.iges/.igs)
     ↓ exchange between FreeCAD instances
BREP (.brep)
```

### 3D printing → STL or 3MF

```python
import Mesh

# Export STL (via the Mesh workbench)
Mesh.export([obj], "/path/to/output.stl")

# Or via the Part workbench, with higher precision
import Part
# First convert to a mesh, then export
shape = obj.Shape
mesh = FreeCAD.ActiveDocument.addObject("Mesh::Feature", "mesh")
mesh.Mesh = Mesh.Mesh(shape.tessellate(0.1))  # 0.1mm precision
Mesh.export([mesh], "/path/to/output.stl")
```

### BIM project → IFC

Requires IfcOpenShell:
```bash
pip install ifcopenshell
```

---

## Python Import/Export API

### Importing files

```python
import FreeCAD

# Import a STEP file into the current document
import Import
Import.insert("/path/to/file.step", FreeCAD.ActiveDocument.Name)

# Or use the Part workbench
import Part
Part.insert("/path/to/file.step", FreeCAD.ActiveDocument.Name)

# Import DXF (requires the Draft workbench)
import importDXF
importDXF.insert("/path/to/file.dxf", FreeCAD.ActiveDocument.Name)
```

### Exporting files

```python
import Part, Import

# Export a single object as STEP
objs = [FreeCAD.ActiveDocument.getObject("MyPart")]
Import.export(objs, "/path/to/output.step")

# Export as IGES
Import.export(objs, "/path/to/output.iges")

# Export as STL
import Mesh
Mesh.export(objs, "/path/to/output.stl")

# Export as SVG (TechDraw page)
import TechDraw
page = doc.getObject("Page")
TechDraw.writeDXFPage(page, "/path/to/output.dxf")

# Export selected objects as OBJ
import importOBJ
importOBJ.export(objs, "/path/to/output.obj")
```

### Batch export script

```python
import FreeCAD, Part, os

def export_all_parts_to_step(doc, output_dir):
    """Export all Part objects in the document as separate STEP files"""
    import Import
    os.makedirs(output_dir, exist_ok=True)
    
    for obj in doc.Objects:
        if hasattr(obj, 'Shape') and obj.Shape.isValid():
            filename = os.path.join(output_dir, f"{obj.Label}.step")
            Import.export([obj], filename)
            print(f"Exported: {filename}")

# Usage
doc = FreeCAD.ActiveDocument
export_all_parts_to_step(doc, "C:/output/step_files")
```

---

## STEP File Processing Best Practices

```python
import Part

# Read a STEP file and analyze it
shape = Part.read("/path/to/file.step")
print(f"Number of solids: {len(shape.Solids)}")
print(f"Number of faces: {len(shape.Faces)}")
print(f"Volume: {shape.Volume:.2f} mm³")
print(f"Is valid: {shape.isValid()}")

# Split the individual parts of an assembly
for i, solid in enumerate(shape.Solids):
    Part.show(solid)
    print(f"Part {i}: volume={solid.Volume:.2f}")

# Fix geometry issues
shape_fixed = shape.fix(1e-7, 1e-7, 1e-7)
```

---

## DXF File Processing

```python
import Draft, importDXF

# Import DXF (produces Draft objects)
importDXF.insert("/path/to/file.dxf", FreeCAD.ActiveDocument.Name)
FreeCAD.ActiveDocument.recompute()

# Export Draft objects as DXF
objs = FreeCAD.ActiveDocument.Objects  # or select specific objects
importDXF.export(objs, "/path/to/output.dxf")
```

---

## IFC (BIM) File Processing

```python
import Arch

# Import IFC
Arch.importIFC("/path/to/building.ifc", FreeCAD.ActiveDocument.Name)

# Export IFC
objs = [doc.getObject("Building")]
Arch.exportIFC(objs, "/path/to/output.ifc")
```

---
## Further Reading

- Complete list of FreeCAD import/export formats: https://wiki.freecad.org/Import_Export
- Detailed STEP guide: https://wiki.freecad.org/Import_Export_Preferences
- DXF handling: https://wiki.freecad.org/Draft_DXF
- IFC import: https://wiki.freecad.org/Arch_IFC