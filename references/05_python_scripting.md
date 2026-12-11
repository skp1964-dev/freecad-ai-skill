# FreeCAD Python Scripting

> Source: FreeCAD official manual python_scripting/a_gentle_introduction.md

## The Role of Python in FreeCAD

Python is deeply integrated into FreeCAD and can control almost everything:
- Create and modify geometric objects
- Analyze model content
- Create custom GUI controls, tools, and panels
- **Many workbenches are written entirely in Python**

---

## Development Environment

### Python Console

```
View → Panels → Python console
```

- Enter commands line by line, press Enter to execute immediately
- Supports autocompletion (triggered after typing `obj.`)
- **Recommended tip**: Enable "Show script commands in python console"
  - `Edit → Preferences → General → Macro → Show script commands in python console`
  - After that, any operation in the GUI will display the corresponding Python code, which is the best way to learn the API

### Macro Editor

```
Tools → Macros → New Macro (or Edit Macros)
```

- Write and save multi-line scripts (`.FCMacro` files)
- Can be run via `Tools → Macros → Execute Macro`
- Macro file storage path: `FreeCAD.getUserMacroDir()`

### Command-Line Batch Processing (Headless Mode)

```bash
FreeCADCmd myscript.py
```

---

## Core API Modules

```python
import FreeCAD          # Core: documents, objects, vectors, placement, logging
import FreeCADGui        # GUI: view objects, task panels (graphical interface only)
import Part              # Part geometry kernel
import Draft             # Draft workbench
import Arch              # BIM/Arch workbench
import Mesh              # Mesh operations
import Sketcher          # Sketcher workbench

# Qt interface (PySide2, built into FreeCAD)
from PySide2 import QtCore, QtGui, QtWidgets
# Or (older versions)
from PySide import QtCore, QtGui
```

---

## Document Operations

```python
# Get the active document
doc = FreeCAD.ActiveDocument

# Create a new document
doc = FreeCAD.newDocument("MyDoc")

# Open an existing document
doc = FreeCAD.open("/path/to/file.FCStd")

# Save the document
doc.save()
doc.saveAs("/path/to/output.FCStd")

# List all open documents
print(FreeCAD.listDocuments())

# Switch the active document
FreeCAD.setActiveDocument("MyDoc")

# Close the document
FreeCAD.closeDocument("MyDoc")
```

---

## Object Operations

### Adding Objects

```python
doc = FreeCAD.ActiveDocument

# Add built-in Part primitives
box = doc.addObject("Part::Box", "MyBox")
box.Length = 20
box.Width = 10
box.Height = 5

cyl = doc.addObject("Part::Cylinder", "MyCylinder")
cyl.Radius = 5
cyl.Height = 20

sphere = doc.addObject("Part::Sphere", "MySphere")
sphere.Radius = 10

# Add a FeaturePython (custom parametric object)
obj = doc.addObject("Part::FeaturePython", "MyCustomObj")

# Recompute (must be called after modifying properties)
doc.recompute()
```

### Finding Objects

```python
# By internal name (unique, cannot be changed)
obj = doc.getObject("MyBox")
obj = doc.MyBox  # Equivalent shorthand

# By label (Label, can be duplicated, can be modified)
objs = doc.getObjectsByLabel("My Box Label")

# Iterate over all objects
for obj in doc.Objects:
    print(obj.Name, obj.Label, obj.TypeId)

# Filter by specific type
parts = [o for o in doc.Objects if o.isDerivedFrom("Part::Feature")]
```

### Modifying Properties

```python
# Data properties (direct access)
box.Length = 50
box.Width = 30
print(box.Height)  # Read

# View properties (via ViewObject)
box.ViewObject.ShapeColor = (1.0, 0.0, 0.0)  # Red (R,G,B)
box.ViewObject.Transparency = 50              # Semi-transparent
box.ViewObject.Visibility = False             # Hide

# List all properties
print(box.PropertiesList)

# Check whether a property exists
if hasattr(box, "Length"):
    print(box.Length)

# Recompute (update the model after modifying properties)
doc.recompute()
```

### Deleting Objects

```python
doc.removeObject("MyBox")
doc.recompute()
```

---

## Vectors and Placement

### Vectors

```python
# Create a vector
v = FreeCAD.Vector(1, 2, 3)

# Basic operations
v1 = FreeCAD.Vector(1, 0, 0)
v2 = FreeCAD.Vector(0, 1, 0)
v3 = v1.add(v2)          # Addition
v4 = v1.sub(v2)          # Subtraction
v5 = v1.multiply(2.0)    # Scalar multiplication
length = v1.Length        # Magnitude
v_norm = v1.normalize()   # Unit vector
dot = v1.dot(v2)          # Dot product
cross = v1.cross(v2)      # Cross product
dist = v1.distanceToPoint(v2)  # Distance between two points
```
### Placement

```python
# Read placement
pl = obj.Placement
pos = pl.Base      # position vector
rot = pl.Rotation  # rotation (quaternion)

# Move object
obj.Placement.Base = FreeCAD.Vector(10, 20, 30)

# Rotate object (45 degrees around Z axis)
import FreeCAD
rot = FreeCAD.Rotation(FreeCAD.Vector(0, 0, 1), 45)
obj.Placement = FreeCAD.Placement(
    FreeCAD.Vector(0, 0, 0),  # position
    rot                        # rotation
)

# Get rotation angles
yaw, pitch, roll = obj.Placement.Rotation.toEuler()

# Combine Placements (chained transformation)
pl1 = FreeCAD.Placement(FreeCAD.Vector(10,0,0), FreeCAD.Rotation())
pl2 = FreeCAD.Placement(FreeCAD.Vector(0,10,0), FreeCAD.Rotation(FreeCAD.Vector(0,0,1), 45))
pl_combined = pl1.multiply(pl2)

doc.recompute()
```

---

## Selected Object Operations (GUI Mode)

```python
import FreeCADGui

# Get currently selected objects
selection = FreeCADGui.Selection.getSelection()
for obj in selection:
    print(obj.Name)

# Get selected sub-elements (faces/edges/vertices)
sel_ex = FreeCADGui.Selection.getSelectionEx()
for s in sel_ex:
    print(s.Object.Name, s.SubElementNames)

# Select objects programmatically
FreeCADGui.Selection.clearSelection()
FreeCADGui.Selection.addSelection(doc.MyBox)
```

---

## Property System In Depth

### Adding Custom Properties

```python
obj = doc.addObject("Part::FeaturePython", "MyObj")

# Add properties of various types
obj.addProperty("App::PropertyFloat", "MyFloat", "MyGroup", "Tooltip text")
obj.addProperty("App::PropertyInteger", "MyInt", "MyGroup", "Integer property")
obj.addProperty("App::PropertyString", "MyStr", "MyGroup", "String property")
obj.addProperty("App::PropertyLength", "MyLength", "MyGroup", "Length (with units)")
obj.addProperty("App::PropertyAngle", "MyAngle", "MyGroup", "Angle")
obj.addProperty("App::PropertyVector", "MyVec", "MyGroup", "Vector")
obj.addProperty("App::PropertyBool", "MyBool", "MyGroup", "Boolean value")
obj.addProperty("App::PropertyLink", "MyLink", "MyGroup", "Link to another object")
obj.addProperty("App::PropertyLinkList", "MyLinks", "MyGroup", "Link list")
obj.addProperty("App::PropertyEnumeration", "MyEnum", "MyGroup", "Enumeration")

# Set enumeration options
obj.MyEnum = ["Option1", "Option2", "Option3"]
obj.MyEnum = "Option1"

# Set default values
obj.MyFloat = 10.0
obj.MyLength = 50  # mm
```

---

## Logging and Debugging

```python
# Print to the report view
FreeCAD.Console.PrintMessage("This is a message\n")
FreeCAD.Console.PrintWarning("This is a warning\n")
FreeCAD.Console.PrintError("This is an error\n")

# Python standard print (also shown in the console)
print("Debug info:", obj.Label)

# Check object type
print(obj.TypeId)                    # e.g. "Part::Box"
print(obj.isDerivedFrom("Part::Feature"))  # type check
```

---

## Further Reading

- Python scripting tutorial: https://wiki.freecad.org/Python_scripting_tutorial
- Complete FreeCAD API documentation: https://wiki.freecad.org/Power_users_hub
- Macro recording and usage: https://wiki.freecad.org/Macros
- Python official website: https://www.python.org/