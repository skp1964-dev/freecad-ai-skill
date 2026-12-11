# FreeCAD Python Programming Complete Manual Notes

> **Source integration**:
> - FreeCAD official manual `python_scripting/` chapters ([yorikvanhavre/FreeCAD-manual](https://github.com/yorikvanhavre/FreeCAD-manual))
> - FreeCAD Wiki [Power Users Hub](https://wiki.freecad.org/Power_users_hub) (Power Users Hub)
> - Compiled: 2026-03-28

---

## Table of Contents

1. [The Role of Python in FreeCAD](#1-the-role-of-python-in-freecad)
2. [Development Environment: Console and Macro Editor](#2-development-environment-console-and-macro-editor)
3. [Manipulating FreeCAD Objects](#3-manipulating-freecad-objects)
4. [Vectors and Placement](#4-vectors-and-placement)
5. [Creating and Manipulating Geometry](#5-creating-and-manipulating-geometry)
6. [The Hierarchical Structure of Geometry](#6-the-hierarchical-structure-of-geometry)
7. [Manually Building Complex Shapes from Scratch](#7-manually-building-complex-shapes-from-scratch)
8. [Creating Parametric Objects](#8-creating-parametric-objects)
9. [Creating GUI Interface Tools](#9-creating-gui-interface-tools)
10. [Power Users Hub Knowledge Map](#10-power-users-hub-knowledge-map)
11. [Common API Quick Reference](#11-common-api-quick-reference)
12. [Development Best Practices](#12-development-best-practices)

---

## 1. The Role of Python in FreeCAD

Python is FreeCAD's core scripting language, deeply embedded in every layer of the software. Understanding this is the starting point for becoming an advanced FreeCAD developer.

### 1.1 What You Can Do

| Capability | Description |
|------|------|
| **Object creation** | Create geometry and document objects in bulk with code |
| **Property modification** | Dynamically modify all properties such as object dimensions, colors, positions |
| **Shape analysis** | Compute volume, area, center of mass; inspect topology |
| **Interface customization** | Create custom toolbars, task panels, dialogs |
| **Automation workflows** | Write macros to batch-process design files |
| **Addon development** | Write complete workbench plugins in Python |

> 💡 Almost every toolbar operation in FreeCAD corresponds to a piece of Python code. Open **View → Panels → Python Console** and you can see the corresponding Python code in real time as you operate the interface—this is the best way to learn the API.

### 1.2 Core Modules

```python
import FreeCAD          # Core API: documents, vectors, placement, property system
import FreeCADGui        # GUI API: view objects, task panels (only available in GUI mode)
import Part              # Geometry kernel: TopoShape, boolean operations, NURBS curves
import Draft             # Draft workbench (2D/3D drawing tools)
import Arch              # BIM/Architecture workbench
import Sketcher          # Sketcher workbench
from PySide2 import QtGui, QtCore, QtWidgets  # Qt GUI components
```

---

## 2. Development Environment: Console and Macro Editor

### 2.1 Python Console

How to open: menu **View → Panels → Python Console**

Features:
- Line-by-line execution with immediate feedback
- When you operate the FreeCAD interface, the corresponding Python code is output synchronously
- Supports autocompletion (type `FreeCAD.` to pop up a candidate list, each item with a description)

```python
# Type this line in the console and press Enter to execute
doc = FreeCAD.newDocument()
```

### 2.2 Macro Editor

How to open: menu **Tools → Macros → New**

Features:
- Write multi-line scripts
- Saved as `.FCMacro` files (note: Python `import` does not recognize this extension; change it to `.py`)
- Can be bound to toolbar buttons

### 2.3 External Editor Mode

Save the script as `.py` in the macro directory (get the path with `FreeCAD.getUserMacroDir(True)`), and load it in the console with `import`:

```python
import sys
sys.path.append("D:/my_freecad_scripts")
import my_module
```

---

## 3. Manipulating FreeCAD Objects

### 3.1 Document Operations

```python
# Create a new document
doc = FreeCAD.newDocument("MyProject")

# Get the current active document
doc = FreeCAD.ActiveDocument

# View all objects in the document
print(doc.Objects)

# Save the document
doc.saveAs("C:/path/to/file.FCStd")

# Recompute (update all objects pending refresh)
doc.recompute()
```

### 3.2 Adding Objects

```python
# Add basic parametric objects
box = doc.addObject("Part::Box", "myBox")
cyl = doc.addObject("Part::Cylinder", "myCylinder")
sph = doc.addObject("Part::Sphere", "mySphere")

# View all supported object types
print(doc.supportedTypes())
```

### 3.3 Accessing and Modifying Properties

```python
# Data properties (geometric parameters) are accessed directly
print(box.Height)   # Read height
box.Height = 20     # Modify height
box.Length = 50
box.Width = 30

# View properties (appearance) are accessed through ViewObject
box.ViewObject.LineColor          # Line color
box.ViewObject.ShapeColor = (1.0, 0.0, 0.0)  # Set to red (R,G,B)
box.ViewObject.Transparency = 50  # Transparency 0-100

# List all properties of an object
print(box.PropertiesList)
```

### 3.4 Object Selection and Lookup

```python
# Find an object by name
obj = doc.getObject("myBox")

# Get the currently selected objects
sel = FreeCADGui.Selection.getSelection()
for s in sel:
    print(s.Name, s.TypeId)
```

---

## 4. Vectors and Placement

### 4.1 Vector Basics

```python
import FreeCAD

# Create vectors
v1 = FreeCAD.Vector(2, 0, 0)
v2 = FreeCAD.Vector(0, 3, 0)

# Vector operations
sum_v  = v1.add(v2)          # Addition → Vector(2, 3, 0)
diff_v = v1.sub(v2)          # Subtraction
dot    = v1.dot(v2)          # Dot product
cross  = v1.cross(v2)        # Cross product
length = v1.Length            # Vector length
norm   = v1.normalize()       # Normalize

# Access vector components
print(v1.x, v1.y, v1.z)
```

### 4.2 Placement (Position + Rotation)

```python
# Read and modify object placement
print(box.Placement)
print(box.Placement.Base)     # Position (Vector)
print(box.Placement.Rotation) # Rotation (Rotation)

# Move the object
box.Placement.Base = FreeCAD.Vector(10, 20, 0)

# Create a new Placement and assign it
new_pla = FreeCAD.Placement()
new_pla.Base = FreeCAD.Vector(5, 5, 0)
box.Placement = new_pla
```
### 4.3 Placement with Rotation

```python
# Method 1: Euler angles (Yaw, Pitch, Roll)
pos    = FreeCAD.Vector(0, 0, 0)
rot    = FreeCAD.Rotation(45, 0, 0)   # Rotate 45° about the Z axis
center = FreeCAD.Vector(0, 0, 0)
pla = FreeCAD.Placement(pos, rot, center)
box.Placement = pla

# Method 2: Axis-angle
axis  = FreeCAD.Vector(0, 0, 1)   # Rotation axis (Z axis)
angle = 90                         # Rotation angle (degrees)
rot   = FreeCAD.Rotation(axis, angle)
box.Placement = FreeCAD.Placement(FreeCAD.Vector(0,0,0), rot)

# Compose transforms (Placement multiplication)
pitch_rot = FreeCAD.Rotation(0, 30, 0)
combined  = FreeCAD.Placement(pos, pitch_rot, center).multiply(pla)
box.Placement = combined
```

---

## 5. Creating and Manipulating Geometry

### 5.1 The Difference Between Shape and Document Object

This is the most critical concept in FreeCAD geometry programming:

| Concept | Description | Type |
|------|------|------|
| **Shape** | Pure geometric data, containing topological information such as vertices, edges, and faces | `Part.Shape` |
| **Document Object** | A container in the FreeCAD document that carries a Shape | `Part::Feature`, etc. |

```python
import Part

# Create a Shape (it will not automatically appear in the view)
box_shape = Part.makeBox(10, 20, 30)
print(type(box_shape))   # <class 'Part.TopoShape'>

# A Shape must be bound to a document object in order to be displayed
doc = FreeCAD.ActiveDocument
obj = doc.addObject("Part::Feature", "MyBox")
obj.Shape = box_shape
doc.recompute()
```

### 5.2 Common Primitive Shapes

```python
import Part

# Box: makeBox(length, width, height)
box    = Part.makeBox(10, 20, 30)

# Sphere: makeSphere(radius)
sphere = Part.makeSphere(5)

# Cylinder: makeCylinder(radius, height)
cyl    = Part.makeCylinder(5, 20)

# Cone: makeCone(radius1, radius2, height)
cone   = Part.makeCone(5, 3, 15)

# Torus: makeTorus(radius1, radius2)
torus  = Part.makeTorus(10, 2)

# Display directly (automatically creates a document object)
Part.show(box)
```

### 5.3 Boolean Operations

```python
import Part

box1 = Part.makeBox(20, 20, 20)
box2 = Part.makeBox(10, 10, 10, FreeCAD.Vector(5, 5, 5))

union    = box1.fuse(box2)         # Merge (union)
cut      = box1.cut(box2)          # Difference (cut a hole)
intersect = box1.common(box2)      # Intersection

Part.show(cut)
```

### 5.4 Querying Shape Information

```python
box_shape = Part.makeBox(10, 20, 30)

# Topological composition
print("Vertex count:", len(box_shape.Vertexes))
print("Edge count  :", len(box_shape.Edges))
print("Face count  :", len(box_shape.Faces))

# Geometric measurements
print("Volume      :", box_shape.Volume)
print("Area        :", box_shape.Area)
print("Center of mass:", box_shape.CenterOfMass)
print("Bounding box:", box_shape.BoundBox)

# Check validity
print("Valid       :", box_shape.isValid())
print("Type        :", box_shape.ShapeType)  # 'Solid'

# Iterate over all faces and print their areas
for i, face in enumerate(box_shape.Faces):
    print(f"Face {i}: area={face.Area:.2f}, type={face.ShapeType}")
```

---

## 6. Hierarchical Structure of Geometry

FreeCAD geometry follows a strict **low-to-high** construction hierarchy:

```
Vertex
  └──> Edge = Curve + Vertices
        └──> Wire = ordered, end-to-end connected Edges (must be closed to generate a Face)
              └──> Face = closed Wire (+ optional hole Wires)
                    └──> Shell = connected Faces
                          └──> Solid = closed Shell
                                └──> Compound = a collection of arbitrary shapes
```

### Accessing Hierarchical Elements

```python
box = Part.makeBox(5, 5, 5)

# Vertex → coordinates
for v in box.Vertexes:
    print("Vertex:", v.Point)

# Edge → start/end points
for e in box.Edges:
    print("Edge:", e.Vertexes[0].Point, "→", e.Vertexes[-1].Point)
    print("  Curve type:", e.Curve.__class__.__name__)

# Face → area/normal vector
for f in box.Faces:
    print("Area:", f.Area)
    # Normal vector of the face (at parameter-space point u=0.5, v=0.5)
    normal = f.normalAt(0.5, 0.5)
    print("Normal:", normal)
```

---
## 7. Building Complex Shapes Manually from Scratch

Below is a complete example: constructing a profile from line segments and arcs, then extruding it into a solid.

```python
import Part, FreeCAD

# Step 1: define key points (Vector)
V1 = FreeCAD.Vector(0,  10, 0)
V2 = FreeCAD.Vector(30, 10, 0)
V3 = FreeCAD.Vector(30,-10, 0)
V4 = FreeCAD.Vector(0, -10, 0)

# Step 2: create base geometric curves
# Line segments (LineSegment, not Edge)
L1 = Part.LineSegment(V1, V2)
L2 = Part.LineSegment(V4, V3)

# Arcs (Arc, requires start point, mid point, end point)
VC1 = FreeCAD.Vector(-10, 0, 0)
VC2 = FreeCAD.Vector(40,  0, 0)
C1  = Part.Arc(V1, VC1, V4)    # left arc
C2  = Part.Arc(V2, VC2, V3)    # right arc

# Step 3: curves → Edge
E1 = Part.Edge(L1)
E2 = Part.Edge(L2)
E3 = Part.Edge(C1)
E4 = Part.Edge(C2)

# Step 4: Edge → Wire (must be connected end-to-end in order)
W = Part.Wire([E1, E4, E2, E3])
print("Is the Wire closed:", W.isClosed())  # should be True

# Step 5: Wire → Face
F = Part.Face(W)

# Step 6: Face → Solid (extrude)
solid = F.extrude(FreeCAD.Vector(0, 0, 10))
print("Shape type:", solid.ShapeType)    # 'Solid'

# Step 7: display
Part.show(solid)
FreeCAD.ActiveDocument.recompute()
```

> ⚠️ **Note**: if you extrude a `Wire` (rather than a `Face`), you get a `Shell` (no top/bottom faces).

---

## 8. Creating Parametric Objects

The core of a parametric object: when any property changes, FreeCAD automatically calls `execute()` to recompute the geometry.

### 8.1 Basic Structure Template

```python
class MyParametricObject:

    def __init__(self, obj):
        """Initialization: define properties, bind the proxy"""
        obj.Proxy = self            # key! binds the Python class to the document object
        
        # Add custom properties (type, name, group, tooltip)
        obj.addProperty("App::PropertyFloat",  "Length", "Dimensions", "Rectangle length")
        obj.addProperty("App::PropertyFloat",  "Width",  "Dimensions", "Rectangle width")
        obj.addProperty("App::PropertyString", "Label2", "Info",       "Remarks")
        
        # Set default values
        obj.Length = 10.0
        obj.Width  = 5.0

    def execute(self, obj):
        """Recompute: called automatically when properties change; generate the Shape here"""
        import Part, FreeCAD
        
        if obj.Length == 0 or obj.Width == 0:
            return  # guard against zero values
        
        # Build the geometry
        v1 = FreeCAD.Vector(0,          0,         0)
        v2 = FreeCAD.Vector(obj.Length, 0,         0)
        v3 = FreeCAD.Vector(obj.Length, obj.Width, 0)
        v4 = FreeCAD.Vector(0,          obj.Width, 0)
        
        e1 = Part.makeLine(v1, v2)
        e2 = Part.makeLine(v2, v3)
        e3 = Part.makeLine(v3, v4)
        e4 = Part.makeLine(v4, v1)
        
        wire  = Part.Wire([e1, e2, e3, e4])
        face  = Part.Face(wire)
        
        # Apply the user-set Placement (position/rotation)
        face.Placement = obj.Placement
        
        # Assign to the document object's Shape property (key!)
        obj.Shape = face
```

### 8.2 Supported Property Types

```python
# List all supported property types
FreeCAD.ActiveDocument.addObject("Part::FeaturePython","dummy").supportedProperties()

# Common types:
# App::PropertyFloat      floating-point number
# App::PropertyInteger    integer
# App::PropertyString     string
# App::PropertyBool       boolean
# App::PropertyLength     length (with units)
# App::PropertyAngle      angle (with units)
# App::PropertyVector     3D vector
# App::PropertyPlacement  position + rotation
# App::PropertyFile       file path
# App::PropertyColor      color
# App::PropertyEnumeration enumeration options
```

### 8.3 Instantiating a Parametric Object

```python
# Option one: use directly in the console
import ParamRectangle  # import the .py file containing the class above

doc   = FreeCAD.ActiveDocument
myObj = doc.addObject("Part::FeaturePython", "Rectangle")  # note: FeaturePython
ParamRectangle.ParametricRectangle(myObj)

myObj.ViewObject.Proxy = 0  # must be set unless a custom ViewProvider is defined
doc.recompute()

# Automatically recomputed after changing properties
myObj.Length = 30
myObj.Width  = 20
doc.recompute()
```

### 8.4 ViewProvider (optional)

```python
class MyViewProvider:

    def __init__(self, vobj):
        vobj.Proxy = self

    def attach(self, vobj):
        """Called when bound to the view object"""
        pass

    def updateData(self, fp, prop):
        """Called when a data property changes"""
        pass

    def getDisplayModes(self, obj):
        """Return the available display modes"""
        return ["Flat Lines"]

    def getDefaultDisplayMode(self):
        return "Flat Lines"

    def onChanged(self, vp, prop):
        """Called when a view property changes"""
        pass

    def getIcon(self):
        """Return the object icon (SVG string or file path)"""
        return """
        <svg viewBox="0 0 16 16" xmlns="http://www.w3.org/2000/svg">
          <rect x="2" y="2" width="12" height="12" fill="blue"/>
        </svg>
        """

# Bind at instantiation time
MyViewProvider(myObj.ViewObject)
```

### 8.5 Important Notes

> ⚠️ **Code is not stored in FCStd files!**  
> For security reasons, FreeCAD files (`.FCStd`) do not store Python script code.  
> When distributing a file that contains custom parametric objects, the recipient must also have the corresponding `.py` script file.  
> **Recommended approach**: publish the script to the [FreeCAD macros repository](https://wiki.freecad.org/Macros_recipes), or distribute it together with the file.

---

## 9. Creating GUI Interface Tools
### 9.1 TaskPanel Mode

This is the standard GUI pattern for FreeCAD addon development, embedding a custom dialog into FreeCAD's left-side task panel.

#### Approach 1: Creating the UI purely in code

```python
import FreeCAD, FreeCADGui, Part
from PySide2 import QtWidgets, QtCore

class BoxTaskPanel:
    
    def __init__(self):
        # Build the UI in code (no .ui file needed)
        self.form = QtWidgets.QWidget()
        self.form.setWindowTitle("Create Cube")
        
        layout = QtWidgets.QFormLayout(self.form)
        
        self.length_spin = QtWidgets.QDoubleSpinBox()
        self.length_spin.setValue(10.0)
        self.length_spin.setSuffix(" mm")
        
        self.width_spin = QtWidgets.QDoubleSpinBox()
        self.width_spin.setValue(10.0)
        self.width_spin.setSuffix(" mm")
        
        self.height_spin = QtWidgets.QDoubleSpinBox()
        self.height_spin.setValue(10.0)
        self.height_spin.setSuffix(" mm")
        
        layout.addRow("Length:", self.length_spin)
        layout.addRow("Width:", self.width_spin)
        layout.addRow("Height:", self.height_spin)
    
    def accept(self):
        """Called when the OK button is clicked"""
        length = self.length_spin.value()
        width  = self.width_spin.value()
        height = self.height_spin.value()
        
        if length == 0 or width == 0 or height == 0:
            FreeCAD.Console.PrintError("Error: dimensions cannot be 0!\n")
            return
        
        box = Part.makeBox(length, width, height)
        Part.show(box)
        FreeCADGui.Control.closeDialog()
    
    def reject(self):
        """Called when the Cancel button is clicked"""
        FreeCADGui.Control.closeDialog()

# Show the task panel
panel = BoxTaskPanel()
FreeCADGui.Control.showDialog(panel)
```

#### Approach 2: Loading a Qt Designer .ui file

```python
import FreeCAD, FreeCADGui, Part

# Design the .ui file with Qt Designer, naming widgets such as: BoxLength, BoxWidth, BoxHeight
path_to_ui = "C:/path/to/dialog.ui"

class BoxTaskPanel:
    def __init__(self):
        # Load the .ui file to auto-generate the Qt widgets
        self.form = FreeCADGui.PySideUic.loadUi(path_to_ui)
    
    def accept(self):
        length = self.form.BoxLength.value()
        width  = self.form.BoxWidth.value()
        height = self.form.BoxHeight.value()
        
        if length == 0 or width == 0 or height == 0:
            print("Error! Dimensions cannot be 0!")
            return
        
        box = Part.makeBox(length, width, height)
        Part.show(box)
        FreeCADGui.Control.closeDialog()

panel = BoxTaskPanel()
FreeCADGui.Control.showDialog(panel)
```

### 9.2 Command Mode

The standard way to implement a FreeCAD toolbar command:

```python
import FreeCAD, FreeCADGui

class MyCommand:
    """Standard command class"""
    
    def GetResources(self):
        return {
            "MenuText": "My Tool",
            "ToolTip": "This is an example tool",
            "Pixmap": "path/to/icon.svg"  # optional
        }
    
    def IsActive(self):
        """Controls whether the tool is available"""
        return FreeCAD.ActiveDocument is not None
    
    def Activated(self):
        """Executed when the toolbar button is clicked"""
        panel = BoxTaskPanel()
        FreeCADGui.Control.showDialog(panel)

# Register the command
FreeCADGui.addCommand("My_Command", MyCommand())
```

### 9.3 Standalone Dialog (for testing)

```python
# Display as a standalone dialog instead of embedding in the task panel (good for debugging)
w = FreeCADGui.PySideUic.loadUi("C:/path/to/dialog.ui")
w.show()

# Widget values can still be accessed from the console
print(w.BoxHeight.value())
```

---

## 10. Power Users Hub Knowledge Map

Compiled from the content of the FreeCAD Wiki [Power Users Hub](https://wiki.freecad.org/Power_users_hub):

### 10.1 Python Scripting Learning Path

```
1. Introduction to Python             Introduction to the Python language
   https://wiki.freecad.org/Introduction_to_Python

2. Python Scripting Tutorial          FreeCAD Python scripting tutorial
   https://wiki.freecad.org/Python_scripting_tutorial

3. FreeCAD Scripting Basics          FreeCAD scripting basics (document/objects/properties)
   https://wiki.freecad.org/FreeCAD_Scripting_Basics

4. Topological Data Scripting        Part topological geometry scripting
   https://wiki.freecad.org/Topological_data_scripting

5. Scripted Objects                  Parametric objects (FeaturePython)
   https://wiki.freecad.org/Scripted_objects

6. Workbench Creation                Creating custom workbenches
   https://wiki.freecad.org/Workbench_creation

7. PySide                            Qt GUI programming (PySide2)
   https://wiki.freecad.org/PySide

8. Dialog Creation                   Creating custom dialogs
   https://wiki.freecad.org/Dialog_creation
```

### 10.2 Specialized API Reference

| Topic | Wiki Link |
|------|-----------|
| Part geometry kernel | https://wiki.freecad.org/Part_Workbench |
| Mesh operations | https://wiki.freecad.org/Mesh_Scripting |
| Draft tool scripting | https://wiki.freecad.org/Draft_API |
| Arch/BIM scripting | https://wiki.freecad.org/Arch_API |
| FEM analysis scripting | https://wiki.freecad.org/FEM_Scripting |
| TechDraw scripting | https://wiki.freecad.org/TechDraw_API |
| Measurement/Material API | https://wiki.freecad.org/Quantity |

### 10.3 Macro Library and Code Resources

| Resource | Link |
|------|------|
| FreeCAD macro library | https://wiki.freecad.org/Macros_recipes |
| Source code FeaturePython example | https://github.com/FreeCAD/FreeCAD/blob/master/src/Mod/TemplatePyMod/FeaturePython.py |
| Addon Manager | https://wiki.freecad.org/Addon_Manager |
| FreeCAD GitHub | https://github.com/FreeCAD/FreeCAD |

---

## 11. Common API Quick Reference
### 11.1 FreeCAD Core API

```python
# === Document operations ===
FreeCAD.newDocument("name")         # Create a document
FreeCAD.ActiveDocument              # Current document
doc.saveAs("/path/file.FCStd")      # Save
doc.recompute()                     # Recompute
doc.Objects                         # List of all objects
doc.getObject("name")               # Find by name

# === Object operations ===
obj = doc.addObject("Part::FeaturePython", "name")
doc.removeObject("name")
obj.Label                           # Display label
obj.Name                            # Internal name (read-only)

# === Property operations ===
obj.addProperty("App::PropertyFloat", "MyProp", "Group", "Tooltip")
obj.removeProperty("MyProp")
obj.PropertiesList                  # List all properties

# === Console output ===
FreeCAD.Console.PrintMessage("info\n")
FreeCAD.Console.PrintWarning("warning\n")
FreeCAD.Console.PrintError("error\n")

# === Paths ===
FreeCAD.getUserAppDataDir()         # User data directory
FreeCAD.getUserMacroDir(True)       # Macro directory
FreeCAD.getResourceDir()            # Resource directory
```

### 11.2 Part Geometry API

```python
import Part

# === Basic shapes ===
Part.makeBox(l, w, h)
Part.makeBox(l, w, h, pnt, dir)     # With start point and direction
Part.makeSphere(radius)
Part.makeCylinder(radius, height)
Part.makeCylinder(r, h, pnt, dir, angle)
Part.makeCone(r1, r2, h)
Part.makeTorus(r1, r2)
Part.makeWedge(...)

# === Curves/edges ===
Part.LineSegment(V1, V2)            # Line segment
Part.Arc(V1, Vmid, V2)              # Three-point arc
Part.Circle(center, normal, radius) # Full circle
Part.BSplineCurve()                 # B-spline curve
Part.Edge(curve)                    # Curve → Edge

# === Topological operations ===
Part.Wire([e1, e2, e3])             # Edges → wire
Part.Face(wire)                     # Wire → face
face.extrude(vec)                   # Extrude
wire.extrude(vec)                   # Extrude (produces a Shell)
shape.revolve(center, axis, angle)  # Revolution

# === Boolean operations ===
shape1.fuse(shape2)                 # Union
shape1.cut(shape2)                  # Difference
shape1.common(shape2)               # Intersection

# === Shape transformations ===
shape.translate(vec)                # Translate
shape.rotate(center, axis, angle)   # Rotate
shape.scale(factor)                 # Scale
shape.copy()                        # Copy

# === Display ===
Part.show(shape)                    # Quick display
```

### 11.3 FreeCADGui API

```python
import FreeCADGui

# === Selection ===
FreeCADGui.Selection.getSelection()       # Get selected objects
FreeCADGui.Selection.addSelection(obj)    # Add to selection
FreeCADGui.Selection.clearSelection()     # Clear selection

# === View ===
FreeCADGui.ActiveDocument.ActiveView      # Currently active view
view = FreeCADGui.ActiveDocument.ActiveView
view.fitAll()                             # Fit all
view.viewTop()                            # Top view
view.viewFront()                          # Front view

# === Task panel ===
FreeCADGui.Control.showDialog(panel)      # Show task panel
FreeCADGui.Control.closeDialog()          # Close task panel

# === Commands ===
FreeCADGui.addCommand("CmdName", cmd_obj) # Register command
FreeCADGui.runCommand("Std_New")          # Execute command

# === UI file loading ===
FreeCADGui.PySideUic.loadUi("path/to/file.ui")
```

---

## 12. Development Practice Recommendations

### 12.1 Parametric Object Development Guidelines

```python
# ✅ Correct: generate geometry in execute(), not in __init__
def execute(self, obj):
    # Generate obj.Shape here

# ❌ Wrong: generate geometry in __init__
def __init__(self, obj):
    obj.Shape = Part.makeBox(1,1,1)  # Don't do this!
```

```python
# ✅ Always check property validity
def execute(self, obj):
    if obj.Length <= 0 or obj.Width <= 0:
        return

# ✅ Import modules inside execute (ensures it works in non-GUI mode)
def execute(self, obj):
    import Part, FreeCAD

# ✅ Apply Placement to the final shape
def execute(self, obj):
    ...
    shape.Placement = obj.Placement
    obj.Shape = shape
```

### 12.2 Debugging Tips

```python
# Print full object information
def debug_object(obj):
    print("=== Object info ===")
    print("Name      :", obj.Name)
    print("TypeId    :", obj.TypeId)
    print("Properties:", obj.PropertiesList)
    if hasattr(obj, 'Shape'):
        s = obj.Shape
        print("ShapeType :", s.ShapeType)
        print("Valid     :", s.isValid())
        print("Volume    :", s.Volume)
        print("Vertices  :", len(s.Vertexes))
        print("Edges     :", len(s.Edges))
        print("Faces     :", len(s.Faces))

# Check the dependency graph
# Menu: Tools → Dependency Graph

# View the error log
# Menu: View → Panels → Report View

# Reset a problematic proxy
myObj.ViewObject.Proxy = 0
```

### 12.3 Performance Optimization

```python
# For batch operations, defer recompute
doc = FreeCAD.ActiveDocument
for i in range(100):
    obj = doc.addObject("Part::Box", f"Box_{i}")
    obj.Length = i * 10
# After all objects are added, recompute only once
doc.recompute()

# Large shape operations: use Shape caching
def execute(self, obj):
    import Part
    # Check whether recomputation is needed (via a custom flag)
    if not self._needs_update:
        return
    # ...
    self._needs_update = False
```
### 12.4 Addon Development Structure

Standard FreeCAD Addon directory structure:

```
MyAddon/
├── Init.py              # Non-GUI initialization (optional)
├── InitGui.py           # GUI initialization, registers the workbench
├── MyWorkbench.py       # Workbench class definition
├── commands/
│   ├── __init__.py
│   ├── MyCommand1.py    # Individual command classes
│   └── MyCommand2.py
├── features/
│   ├── __init__.py
│   └── MyFeature.py     # Parametric object classes
├── ui/
│   └── dialog.ui        # Qt Designer UI file
├── resources/
│   └── icons/
│       └── MyIcon.svg
├── README.md
└── package.xml          # Addon Manager metadata
```

Minimal example of `InitGui.py`:

```python
import FreeCAD, FreeCADGui

class MyWorkbench(FreeCADGui.Workbench):
    MenuText = "My Workbench"
    ToolTip  = "My workbench"
    Icon     = "path/to/icon.svg"
    
    def Initialize(self):
        import MyCommand1
        self.list = ["My_Command1"]
        self.appendToolbar("My Tools", self.list)
        self.appendMenu("My Menu", self.list)
    
    def GetClassName(self):
        return "Gui::PythonWorkbench"

FreeCADGui.addWorkbench(MyWorkbench())
```

---

## Appendix: Reference Resources

| Type | Resource | Link |
|------|------|------|
| Official manual | FreeCAD Manual (Python Scripting) | https://github.com/yorikvanhavre/FreeCAD-manual |
| Wiki hub | Power Users Hub | https://wiki.freecad.org/Power_users_hub |
| Wiki Chinese | Power Users Hub/zh-cn | https://wiki.freecad.org/Power_users_hub/zh-cn |
| Python primer | Introduction to Python | https://wiki.freecad.org/Introduction_to_Python |
| Scripting tutorial | Python Scripting Tutorial | https://wiki.freecad.org/Python_scripting_tutorial |
| Topological scripting | Topological Data Scripting | https://wiki.freecad.org/Topological_data_scripting |
| Parametric objects | Scripted Objects | https://wiki.freecad.org/Scripted_objects |
| Macro library | Macros Recipes | https://wiki.freecad.org/Macros_recipes |
| PySide | PySide Tutorial | https://wiki.freecad.org/PySide |
| Dialogs | Dialog Creation | https://wiki.freecad.org/Dialog_creation |
| Workbench | Workbench Creation | https://wiki.freecad.org/Workbench_creation |
| FreeCAD API | Python API Docs | https://freecad.github.io/SourceDoc/ |

---

*This document is compiled from the Python programming chapters of the official FreeCAD manual and the FreeCAD Wiki Power Users Hub. The content has been restructured and supplemented in Chinese, and is suitable for reference by FreeCAD Python developers.*