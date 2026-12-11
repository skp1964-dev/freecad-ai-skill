# FreeCAD Workbench Overview

> Source: FreeCAD official manual working_with_freecad/all_workbenches_at_a_glance.md

## Built-in Workbenches Overview

| Workbench | Purpose | Core Tools |
|--------|------|---------|
| **Part** | Basic geometric primitives + boolean operations, core of the geometry system | Box/Cylinder/Sphere, Union/Cut/Common, Extrude, Revolve |
| **PartDesign** | Parametric solid modeling (recommended primary modeling workbench) | Pad, Pocket, Revolution, Fillet, Chamfer, LinearPattern |
| **Sketcher** | 2D sketches with constraints (foundation of PartDesign) | Line segments, arcs, ellipses, horizontal/vertical/symmetric/distance/radius constraints |
| **Draft** | 2D CAD drafting + general-purpose operation tools | Line, circle, rectangle, polygon, array, clone, move, rotate |
| **Arch** | Building Information Modeling (BIM), includes all Draft tools | Walls, structural columns, windows, stairs, floors, sites, section planes |
| **TechDraw** | Generate 2D engineering drawings | Projection views, section views, detail views, dimension annotations |
| **Mesh** | Polygon mesh processing | Mesh import/export, solid ↔ mesh conversion |
| **Path** | CNC machining paths (CAM) | Contour machining, pocket machining, drilling, post-processing |
| **Spreadsheet** | Parametric spreadsheets, supports formula-driven models | Create spreadsheets, read/write property values |
| **FEM** | Finite element analysis (structural, thermal, fluid) | Meshing, boundary conditions, solvers, result visualization |

---

## Workbench Relationship Notes

```
Sketcher ──included in──► PartDesign (solid modeling)
Draft    ──included in──► Arch (building BIM)
Part     ◄──used by── PartDesign (depends on the Part geometry kernel)
```

**Part vs PartDesign selection principles**:
- **Part**: CSG boolean operations, independent geometry operations, need to freely move objects
- **PartDesign**: Sequential feature modeling, part design, 3D printing/machining, **recommended for most product design**

---

## Part Workbench

### Primitives

| Tool | Python equivalent |
|------|------------|
| Box | `Part.makeBox(l, w, h)` |
| Cylinder | `Part.makeCylinder(r, h)` |
| Sphere | `Part.makeSphere(r)` |
| Cone | `Part.makeCone(r1, r2, h)` |
| Torus | `Part.makeTorus(r1, r2)` |

### Boolean Operations

| Operation | GUI menu | Python |
|------|---------|--------|
| Union | Part → Boolean → Union | `Part.fuse(shape1, shape2)` |
| Cut | Part → Boolean → Cut | `Part.cut(shape1, shape2)` |
| Intersection | Part → Boolean → Intersection | `Part.common(shape1, shape2)` |

### Shape Operations

```python
import Part

# Extrude
face = Part.Face(wire)
solid = face.extrude(FreeCAD.Vector(0, 0, 10))

# Revolve into a solid
solid = face.revolve(FreeCAD.Vector(0,0,0), FreeCAD.Vector(0,0,1), 360)

# Chamfer
chamfered = shape.makeChamfer(distance, edges)

# Fillet
filleted = shape.makeFillet(radius, edges)

# Offset surface
offset = shape.makeOffsetShape(offset_value, tolerance)
```

---

## PartDesign Workbench

### Workflow

1. Activate the PartDesign workbench
2. Create a Body (container): `PartDesign → Body`
3. Create a Sketch inside the Body
4. Apply feature operations to the sketch (Pad, Pocket, etc.)

### Core Feature Operations

| Operation | Description | Key parameters |
|------|------|---------|
| **Pad** | Extrude a sketch along the normal direction into a solid | Length, Symmetric, Reversed |
| **Pocket** | Cut a sketch into the interior of a solid | Depth, Through All |
| **Revolution** | Revolve a sketch around an axis into a solid | Angle, Axis |
| **Groove** | Revolve a sketch around an axis to cut | Angle, Axis |
| **Fillet** | Apply fillets to edges | Radius |
| **Chamfer** | Apply chamfers to edges | Size |
| **Draft** | Add casting draft angle | Angle |
| **LinearPattern** | Repeat features in a linear direction | Direction, Length, Occurrences |
| **PolarPattern** | Repeat features in a circular direction | Axis, Angle, Occurrences |

### Sketcher Constraint Types

| Constraint type | Description |
|---------|------|
| **Fixed** | Lock a point to the coordinate origin |
| **Horizontal** | Line segment is horizontal |
| **Vertical** | Line segment is vertical |
| **Coincident** | Two points coincide |
| **Parallel** | Two lines are parallel |
| **Perpendicular** | Two lines are perpendicular |
| **Equal** | Two lines have equal length or two circles have equal radius |
| **Symmetric** | Symmetric about a line or point |
| **Lock** | Lock point coordinates |
| **Distance** | Distance between two points or from a point to a line |
| **Horizontal Distance** | Horizontal distance |
| **Vertical Distance** | Vertical distance |
| **Radius** | Arc radius |
| **Angle** | Angle between two lines |

**Fully constrained sketch**: All geometric elements turn green, indicating complete constraints and no accidental movement.

---

## Draft Workbench

### Basic Drawing Tools

```python
import Draft

# Draw a line
line = Draft.makeLine(FreeCAD.Vector(0,0,0), FreeCAD.Vector(100,0,0))

# Draw a rectangle
rect = Draft.makeRectangle(width=100, height=50)

# Draw a circle
circle = Draft.makeCircle(radius=50)

# Draw a polygon
polygon = Draft.makePolygon(sides=6, radius=50)

# Move an object
Draft.move(obj, FreeCAD.Vector(10, 0, 0))

# Rotate an object
Draft.rotate(obj, angle=45, center=FreeCAD.Vector(0,0,0))

# Linear array
array = Draft.makeArray(obj, FreeCAD.Vector(50,0,0), FreeCAD.Vector(0,50,0), 4, 3)

# Clone
clone = Draft.clone(obj)
```

---

## TechDraw Workbench

Generates 2D drawings that conform to engineering standards, with support for export to SVG, PDF, and DXF.

### Basic Workflow

1. Create a new Page: TechDraw → Insert Default Page
2. Insert views: TechDraw → Insert View
3. Add dimension annotations
4. Export: File → Export → SVG/PDF

---

## FEM Workbench

Finite element analysis workflow:

1. Prepare the solid geometry model (Part/PartDesign)
2. Switch to the FEM workbench
3. Create a new analysis container: Model → Analysis container
4. Add materials: Model → Materials
5. Generate the mesh: Mesh → Create FEM mesh
6. Set boundary conditions (fixed constraints, forces, pressure, temperature, etc.)
7. Run the solver (CalculiX or Elmer)
8. View results (displacement, stress, strain)

---

## Path Workbench (CAM)

Generates G-code for CNC machining:

1. Import the solid model
2. Create a new Job: Path → Job
3. Add machining operations (contour, pocket, drilling, etc.)
4. Set tool and feed parameters
5. Post-process to output G-code

---
## External Workbenches (Requires Installation)

Install via `Tools → Addon Manager`:

| Workbench | Purpose |
|--------|------|
| **Assembly4** | Multi-file part assembly (recommended) |
| **Assembly3** | Another assembly approach |
| **A2Plus** | Simple assembly constraints |
| **Fasteners** | Standard screw/bolt/nut library |
| **Render** | Connect to Blender/Povray rendering |
| **BIM** | Enhanced version of the Arch workbench |
| **SheetMetal** | Sheet metal unfolding design |
| **BOLTS** | Standard parts library |

---

## Further Reading

- Complete workbench list: https://wiki.freecad.org/Workbenches
- PartDesign tutorial: https://wiki.freecad.org/PartDesign_Workbench
- Sketcher constraints in detail: https://wiki.freecad.org/Sketcher_Workbench
- TechDraw manual: https://wiki.freecad.org/TechDraw_Workbench
- FEM tutorial: https://wiki.freecad.org/FEM_tutorial