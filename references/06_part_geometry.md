# Part Module: Geometry Creation and Manipulation

> Source: FreeCAD official manual python_scripting/creating_and_manipulating_geometry.md

## Part Module Overview

The Part module provides a Python access interface to the **OpenCascade (OCC)** geometry kernel, enabling precise B-rep (boundary representation) modeling.

**Core concepts**:
- `TopoShape` — the base class for all geometric shapes
- `Part::Feature` — the document object that carries a Shape
- Geometry can exist independently (Shape) or be bound to a document object (doc object)

---

## Geometry Hierarchy

```
Vertex
   ↓ composes
Edge ← can be defined by a line/arc/curve
   ↓ composes
Wire ← an ordered collection of edges, connected end to end
   ↓ composes
Face ← a face enclosed by a closed wire
   ↓ composes
Shell ← multiple faces joined together (may be open)
   ↓ composes
Solid ← a closed shell
   ↓ composes
Compound ← a collection of multiple shapes
```

---

## Basic Shape Creation

```python
import Part, FreeCAD

# === Basic geometric bodies ===

# Cube
box = Part.makeBox(length, width, height)
box = Part.makeBox(3, 5, 7)

# Cylinder
cyl = Part.makeCylinder(radius, height)
cyl = Part.makeCylinder(5, 20)
# With direction
cyl = Part.makeCylinder(5, 20, FreeCAD.Vector(0,0,0), FreeCAD.Vector(0,0,1), 360)

# Sphere
sphere = Part.makeSphere(radius)
sphere = Part.makeSphere(10)

# Cone
cone = Part.makeCone(radius1, radius2, height)
cone = Part.makeCone(5, 2, 10)

# Torus
torus = Part.makeTorus(radius1, radius2)
torus = Part.makeTorus(10, 2)

# Line (Edge)
edge = Part.makeLine(FreeCAD.Vector(0,0,0), FreeCAD.Vector(10,0,0))

# Arc (requires 3 points: start, midpoint, end)
arc = Part.Arc(
    FreeCAD.Vector(0, 10, 0),    # start point
    FreeCAD.Vector(-10, 0, 0),   # midpoint
    FreeCAD.Vector(0, -10, 0)    # end point
)
arc_edge = Part.Edge(arc)

# Circle (full circle)
circle = Part.makeCircle(radius=10)
circle = Part.makeCircle(10, FreeCAD.Vector(0,0,0), FreeCAD.Vector(0,0,1))

# Face (planar)
face = Part.makePlane(length=10, width=10)
```

---

## Building Custom Shapes from Scratch

### Example: Extruded solid with arc ends

```python
import Part, FreeCAD

# Define corner points
V1 = FreeCAD.Vector(0, 10, 0)
V2 = FreeCAD.Vector(30, 10, 0)
V3 = FreeCAD.Vector(30, -10, 0)
V4 = FreeCAD.Vector(0, -10, 0)

# Create geometric elements
L1 = Part.LineSegment(V1, V2)   # top edge
L2 = Part.LineSegment(V4, V3)   # bottom edge

# Arc (left end)
VC1 = FreeCAD.Vector(-10, 0, 0)  # arc midpoint
C1 = Part.Arc(V1, VC1, V4)

# Arc (right end)
VC2 = FreeCAD.Vector(40, 0, 0)
C2 = Part.Arc(V2, VC2, V3)

# Geometry → edges
E1 = Part.Edge(L1)
E2 = Part.Edge(L2)
E3 = Part.Edge(C1)
E4 = Part.Edge(C2)

# Edges → wire (note the order, ensure end-to-end connection)
W = Part.Wire([E1, E4, E2, E3])
print("Is the wire closed:", W.isClosed())  # should be True

# Wire → face
F = Part.Face(W)

# Face → extruded solid
solid = F.extrude(FreeCAD.Vector(0, 0, 10))

# Display in the document
Part.show(solid)
# or
doc = FreeCAD.ActiveDocument
obj = doc.addObject("Part::Feature", "MyShape")
obj.Shape = solid
doc.recompute()
```

---

## Boolean Operations

```python
import Part

box1 = Part.makeBox(10, 10, 10)
box2 = Part.makeBox(8, 8, 8)
box2.Placement.Base = FreeCAD.Vector(1, 1, 1)  # inner small box

# Difference (hollow out)
hollow = box1.cut(box2)

# Union (merge)
union = box1.fuse(box2)

# Intersection (take the common part)
common = box1.common(box2)

# Check result validity
print("Is valid:", hollow.isValid())
print("Volume:", hollow.Volume)
Part.show(hollow)
```

---
## Shape Analysis

```python
import Part

shape = Part.makeBox(3, 5, 7)

# Basic information
print("Number of vertices:", len(shape.Vertexes))
print("Number of edges:", len(shape.Edges))
print("Number of wires:", len(shape.Wires))
print("Number of faces:", len(shape.Faces))
print("Number of shells:", len(shape.Shells))
print("Number of solids:", len(shape.Solids))

# Geometric properties
print("Volume:", shape.Volume)
print("Area:", shape.Area)
print("Bounding box:", shape.BoundBox)
bb = shape.BoundBox
print(f"  X: {bb.XMin:.2f} ~ {bb.XMax:.2f}, width={bb.XLength:.2f}")
print(f"  Y: {bb.YMin:.2f} ~ {bb.YMax:.2f}, height={bb.YLength:.2f}")

# Iterate over all faces and compute their areas
for i, face in enumerate(shape.Faces):
    print(f"Face {i}: area = {face.Area:.2f}")

# Iterate over all edges and get their endpoints
for i, edge in enumerate(shape.Edges):
    v_list = edge.Vertexes
    if len(v_list) >= 2:
        print(f"Edge {i}: {v_list[0].Point} → {v_list[1].Point}")

# Check geometric validity
print("Shape is valid:", shape.isValid())

# Center of mass
print("Center of mass:", shape.CenterOfMass)
```

---

## Shape Transformations

```python
import Part, FreeCAD

box = Part.makeBox(10, 10, 10)

# Translation
translated = box.translated(FreeCAD.Vector(20, 0, 0))

# Rotation (45 degrees around the Z axis)
rotated = box.rotated(FreeCAD.Vector(0,0,0), FreeCAD.Vector(0,0,1), 45)

# Mirror (about the XZ plane)
mirrored = box.mirror(FreeCAD.Vector(0,0,0), FreeCAD.Vector(0,1,0))

# Scaling
scaled = box.scaled(2.0)  # uniform scaling

# General transformation matrix
import FreeCAD
mat = FreeCAD.Matrix()
mat.scale(1, 2, 1)  # stretch 2x along Y
transformed = box.transformGeometry(mat)
```

---

## Curves and Surfaces

```python
import Part, FreeCAD

# B-spline curve
pts = [
    FreeCAD.Vector(0, 0, 0),
    FreeCAD.Vector(10, 10, 0),
    FreeCAD.Vector(20, 0, 0),
    FreeCAD.Vector(30, 10, 0),
]
bspline = Part.BSplineCurve()
bspline.interpolate(pts)
edge = bspline.toShape()

# Extruded surface (Extrude face)
wire = Part.Wire([edge])
# If the curve is not closed, use makeFilledFace or makeOffset2D

# Offset surface
offset_shape = shape.makeOffsetShape(2.0, 1e-7)

# Normal direction (for closest-point queries)
face = shape.Faces[0]
u, v = face.Surface.parameter(FreeCAD.Vector(5,5,5))
normal = face.normalAt(u, v)
```

---

## Topology Repair

```python
import Part

# Check and repair the shape
shape = Part.read("/path/to/imported.step")

if not shape.isValid():
    print("Shape is invalid, attempting repair...")
    shape = shape.fix(1e-7, 1e-7, 1e-7)
    
    if shape.isValid():
        print("Repair succeeded")
    else:
        print("Repair failed, manual handling may be required")

# Sewing (merge multiple faces into a shell/solid)
shell = Part.makeShell(list_of_faces)
solid = Part.makeSolid(shell)
```

---

## Saving a Shape to the Document

```python
import Part, FreeCAD

doc = FreeCAD.ActiveDocument or FreeCAD.newDocument()

# Method 1: Part.show (shortcut, creates the object automatically)
shape = Part.makeBox(10, 10, 10)
Part.show(shape)

# Method 2: manually create a Part::Feature object
obj = doc.addObject("Part::Feature", "MyShape")
obj.Shape = shape
obj.Label = "My Shape"

# Set visual properties
obj.ViewObject.ShapeColor = (0.2, 0.6, 1.0)  # blue
obj.ViewObject.Transparency = 30

doc.recompute()
```

---

## Further Reading

- Part scripting in detail: https://wiki.freecad.org/Part_scripting
- Topological Data Scripting: https://wiki.freecad.org/Topological_data_scripting
- OpenCascade geometry kernel: https://wiki.freecad.org/OpenCASCADE
- Shape manipulation API: https://wiki.freecad.org/Shape_API