# FreeCAD Basic Concepts

> Source: FreeCAD Official Manual (yorikvanhavre/FreeCAD-manual)

## What Is FreeCAD

FreeCAD is an open-source **parametric 3D modeling** application, primarily used for designing real-world objects.

- **Cross-platform**: Identical behavior on Windows / macOS / Linux
- **Open source and free**: Under the LGPL license; code can be modified and distributed
- **Based on OpenCascade**: Industrial-grade geometry kernel, supporting precise B-rep modeling
- **Deep Python integration**: Almost all functionality is accessible and controllable through Python

**Official website**: https://freecad.org  
**Official Wiki**: https://wiki.freecad.org  
**Feature list**: https://wiki.freecad.org/Feature_list

---

## Core Concepts of Parametric Modeling

### Parametric Objects

FreeCAD uses a parametric modeling approach: **geometry is driven by parameters (properties)**, rather than free-form sculpting.

- For example: a cylinder is defined by two parameters, `Radius` and `Height`
- Parameters can be modified at any time, and the model recalculates automatically
- Objects can depend on each other, forming an operation chain

**Operation chain example**:
```
2D sketch → Pad (extrude) → Sketch001 (new sketch) → Pocket (cut) → final solid
```
Each step can be revisited and modified, and the entire chain recalculates automatically.

### Properties

All FreeCAD objects have properties, divided into two categories:

| Type | Location | Description |
|------|------|------|
| **Data properties (Data)** | Property panel > Data tab | Affect geometry, such as dimensions and position |
| **View properties (View)** | Property panel > View tab | Affect display, such as color and transparency |

Common property types:
- `App::PropertyFloat` — floating-point number
- `App::PropertyInteger` — integer
- `App::PropertyLength` — length (with units)
- `App::PropertyString` — text
- `App::PropertyVector` — 3D vector
- `App::PropertyLink` — reference to another object
- `App::PropertyBool` — boolean value

### Recompute

- After modifying parameters, **no automatic recompute occurs**; it must be triggered manually
- Shortcut: `Ctrl+R`
- Menu: `Edit → Refresh` (or `Edit → Recompute`)
- Python: `doc.recompute()`
- Objects that need recomputing show a **blue icon** in the tree view

### Rule Prohibiting Circular Dependencies

The dependency chain must flow in one direction; **circular dependencies are prohibited** (A depends on B, and B depends on A).

How to check: menu `Tools → Dependency Graph`

---

## FreeCAD Interface Structure

FreeCAD builds its interface using the **Qt framework**. Main components:

| Area | Function |
|------|------|
| **3D view** | Central main window, displays and manipulates the 3D model |
| **Model Tree** | On the left, shows the hierarchy of all objects in the document |
| **Property panel** | Lower left, shows the properties of the selected object |
| **Tasks panel** | Appears when executing a tool, for entering parameters |
| **Python console** | `View → Panels → Python console`, executes scripts in real time |
| **Report view** | `View → Panels → Report view`, shows logs/errors |
| **Workbench selector** | Top toolbar, switches between workbenches |

### Core Concept of Workbenches

- A **workbench** = a set of tools for a specific task
- Different workbenches correspond to different toolbar icons
- Switching workbenches does not affect existing document objects
- Keyboard shortcuts and toolbar layout can be modified via `Tools → Customize`

---

## FreeCAD Document Structure

Each FreeCAD file (`.FCStd`) contains:
- **Document objects**: all modeling objects (parts, sketches, constraints, etc.)
- **History**: the parametric operation chain
- **View settings**: camera position, display style, etc.

### Python Document Operations

```python
# Get the current active document
doc = FreeCAD.ActiveDocument

# Create a new document
doc = FreeCAD.newDocument("DocumentName")

# Open a file
FreeCAD.open("/path/to/file.FCStd")

# Save
doc.save()
doc.saveAs("/path/to/new_file.FCStd")

# List all objects in the document
print(doc.Objects)

# Get an object by name
obj = doc.getObject("MyObject")
# or
obj = doc.MyObject

# Get an object by label
obj = doc.getObjectsByLabel("My Label")[0]
```

---

## Basic Geometry Concepts

### Vector

```python
# Create a vector
v = FreeCAD.Vector(x, y, z)
v = FreeCAD.Vector(2, 0, 0)

# Vector operations
v1 = FreeCAD.Vector(1, 0, 0)
v2 = FreeCAD.Vector(0, 1, 0)
v3 = v1.add(v2)        # Vector addition → Vector(1,1,0)
v4 = v1.sub(v2)        # Vector subtraction
length = v1.Length     # Vector length
v_norm = v1.normalize() # Unit vector

# Dot product and cross product
dot = v1.dot(v2)
cross = v1.cross(v2)
```

### Placement

Placement determines an object's **position** and **orientation** in 3D space:

```python
# View an object's placement
print(obj.Placement)
print(obj.Placement.Base)      # Position vector (x, y, z)
print(obj.Placement.Rotation)  # Rotation (quaternion)

# Move an object
obj.Placement.Base = FreeCAD.Vector(10, 20, 0)

# Create a new Placement
import FreeCAD
pl = FreeCAD.Placement()
pl.Base = FreeCAD.Vector(5, 5, 0)
pl.Rotation = FreeCAD.Rotation(FreeCAD.Vector(0,0,1), 45)  # Rotate 45 degrees around the Z axis
obj.Placement = pl

# Recompute to update the view
doc.recompute()
```

---

## Further Reading

- Parametric objects in detail: https://wiki.freecad.org/Object_API
- Property editor: https://wiki.freecad.org/Property_editor
- Placement in detail: https://wiki.freecad.org/Placement
- Dependency graph tool: https://wiki.freecad.org/Std_DependencyGraph
- Introduction to Python: https://wiki.freecad.org/Introduction_to_Python