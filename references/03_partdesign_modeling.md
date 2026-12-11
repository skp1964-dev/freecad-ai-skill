# PartDesign Modeling in Detail: LEGO Brick Case Study

> Source: FreeCAD official manual working_with_freecad/modeling_for_product_design.md

## Core Principles

- **PartDesign is designed for manufacturing**: 3D printing, CNC machining, injection molding
- **Always maintain solidity**: the model must be a closed solid so that manufacturing equipment can distinguish inside from outside
- **Feature serialization**: each operation is based on the previous step, forming a history chain
- **Sketch first**: all PartDesign operations start from a 2D sketch

---

## Complete Modeling Workflow: LEGO Brick

### Step 1: Create the Base Cube

**Goal**: establish a 47.7mm × 23.7mm × 14.4mm base block

1. Switch to the **PartDesign workbench**
2. Create a Body: `PartDesign → Body`
3. Create a new sketch: `Sketcher → New Sketch`, select the **XY plane**
4. Draw a rectangle and add constraints:
   - Width = 47.7 mm
   - Height = 23.7 mm
   - Anchor to the coordinate origin (Corner Coincident with Origin)
5. Close the sketch
6. Perform **Pad**: length = 14.4 mm

### Step 2: Hollow Out the Interior

**Goal**: create a cavity with 1.8mm wall thickness at the bottom of the brick

1. Select the **bottom face** of the cube and create a new sketch
2. Use the **External Geometry** tool to reference the four edges of the bottom face
3. Draw the inner rectangle and set offset constraints: distance to edges = 1.8 mm
4. Close the sketch
5. Perform **Pocket**: depth = 12.6 mm

### Step 3: Top Studs

**Goal**: create 4 columns of studs (cylindrical protrusions on top of the brick)

1. Select the top face and create a new sketch
2. Draw **2 circles**, radius = 3.6 mm
3. Add constraints:
   - Center distance from left edge = 6 mm
   - Center distance from top edge = 6 mm
   - Horizontal distance between the two centers = 11.85 mm
4. Close the sketch
5. Perform **Pad**: length = 2.7 mm
6. Perform **LinearPattern**:
   - Direction: X axis
   - Total length = 36 mm
   - Occurrences = 4

### Step 4: Bottom Support Columns

**Goal**: 3 support cylinders (hollow inside)

1. Create a new sketch on the inner bottom face after hollowing
2. Draw 1 circle: radius = 4.8825 mm
3. Constrain the circle center position (distance from edges)
4. Close the sketch and perform **Pad**: 12.6 mm
5. Perform **LinearPattern**:
   - Direction X axis, 3 columns, spacing
6. Draw a concentric circle on the top face of the cylinder, radius = 3.6 mm
7. Perform **Pocket**: 12.6 mm (through the cylinder)

---

## Feature Editing and History Management

### Going Back to Modify Any Step

- Double-click any feature in the model tree (such as Sketch, Pad) to edit it again
- After modification, all subsequent features are automatically recomputed
- This is the core advantage of parametric modeling

### Creating a Simplified Copy (Removing History)

```python
import Part

# Method 1: via the Part workbench
# Menu: Part → Create Simple Copy
obj_copy = doc.addObject("Part::Feature", "SimpleCopy")
obj_copy.Shape = original_obj.Shape.copy()
doc.recompute()

# Method 2: export to STEP and re-import
# Export
Part.export([obj], "/path/to/file.step")
# Re-import
Part.insert("/path/to/file.step", doc.Name)
```

---

## Sketcher Constraints in Practice

### Steps to Fully Constrain a Sketch

1. First draw all geometric elements (line segments, circles, arcs)
2. Add geometric constraints (vertical/horizontal/coincident/parallel)
3. Add dimensional constraints (length/radius/angle/distance)
4. Make sure all line segments turn **green** (fully constrained state)
5. Unconstrained parts are shown in white, over-constrained parts are shown in red

### External Geometry (Referencing External Geometry)

Reference existing solid edges in a sketch to use for positioning constraints:

```
Sketcher → Sketcher geometries → External Geometry
```

Referenced edges are shown in **orange** and cannot be edited, but they can provide constraint references for new elements.

---

## Assembly

### Using the Assembly4 Workbench

1. Install Assembly4 (via the Addon Manager)
2. Create the main assembly file
3. `Assembly4 → Insert External Part` to import part files
4. Use local coordinate systems (LCS) to define connection relationships
5. Adjust relative positions through properties

### Simple Positioning (Without Constraints)

```python
import Draft

# Move to the specified position
Draft.move(part_obj, FreeCAD.Vector(47.7, 0, 0))

# Rotate
Draft.rotate(part_obj, angle=90, center=FreeCAD.Vector(0,0,0), axis=FreeCAD.Vector(0,0,1))
```

---

## Common Problems and Solutions

| Problem | Cause | Solution |
|------|------|---------|
| Pad operation fails | Sketch is not closed or has intersections | Check the sketch and make sure the profile is closed |
| Feature shown in red | Needs recomputation or parameter conflict | Press Ctrl+R to recompute |
| Model history is messed up | Feature dependency relationships are broken | Check the dependency graph (Tools → Dependency Graph) |
| Errors when exporting STL | Model geometry is invalid | Use Part → Check Geometry to check |
| Sketch is over-constrained | Redundant constraints were added | Delete the extra constraints and restore the green state |

---

## Further Reading

- Complete PartDesign tutorial: https://wiki.freecad.org/PartDesign_tutorial
- Sketcher constraints reference: https://wiki.freecad.org/Sketcher_Workbench
- Assembly4 documentation: https://github.com/Zolko-123/FreeCAD_Assembly4
- Reference model file: https://github.com/yorikvanhavre/FreeCAD-manual/blob/master/files/lego.FCStd