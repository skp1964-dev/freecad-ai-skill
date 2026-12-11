# Creating Custom Parametric Objects

> Source: FreeCAD official manual python_scripting/creating_parametric_objects.md

## Overview

`Part::FeaturePython` is the standard base class for creating custom parametric objects. By binding a Python proxy class (Proxy) to it, you can:

- Define custom properties
- Control geometry generation logic (the `execute` method)
- Customize the 3D view appearance (ViewProvider)
- Implement serialization/deserialization (saving/loading `.FCStd`)

---

## Minimal Working Template

```python
import FreeCAD, Part

class MyFeature:
    """Custom parametric object proxy class"""
    
    def __init__(self, obj):
        """Initialization: add properties, bind proxy"""
        obj.Proxy = self  # Key: bind the proxy
        
        # Add custom properties (type, name, group, tooltip)
        obj.addProperty("App::PropertyLength", "Length", "Dimensions", "Length")
        obj.addProperty("App::PropertyLength", "Width",  "Dimensions", "Width")
        
        # Set default values
        obj.Length = 50
        obj.Width  = 30
    
    def execute(self, obj):
        """Executed on every property change or recompute() call, generates geometry"""
        if obj.Length == 0 or obj.Width == 0:
            return  # Prevent zero-value errors
        
        # Generate geometry (here the example is a planar rectangle)
        v1 = FreeCAD.Vector(0, 0, 0)
        v2 = FreeCAD.Vector(float(obj.Length), 0, 0)
        v3 = FreeCAD.Vector(float(obj.Length), float(obj.Width), 0)
        v4 = FreeCAD.Vector(0, float(obj.Width), 0)
        
        e1 = Part.makeLine(v1, v2)
        e2 = Part.makeLine(v2, v3)
        e3 = Part.makeLine(v3, v4)
        e4 = Part.makeLine(v4, v1)
        
        wire = Part.Wire([e1, e2, e3, e4])
        face = Part.Face(wire)
        face.Placement = obj.Placement
        obj.Shape = face
    
    def onChanged(self, obj, prop):
        """Called when a property value changes (optional)"""
        FreeCAD.Console.PrintMessage(f"Property {prop} has changed\n")


def makeMyFeature():
    """Factory function: creates and returns the custom object"""
    doc = FreeCAD.ActiveDocument or FreeCAD.newDocument()
    obj = doc.addObject("Part::FeaturePython", "MyFeature")
    MyFeature(obj)
    obj.ViewObject.Proxy = 0  # Use the default view (no custom ViewProvider)
    doc.recompute()
    return obj


# Usage
new_obj = makeMyFeature()
new_obj.Length = 100
new_obj.Width = 60
FreeCAD.ActiveDocument.recompute()
```

---

## Complete Parametric Rectangle (with ViewProvider)

```python
import FreeCAD, Part

class ParametricRectangle:
    def __init__(self, obj):
        obj.Proxy = self
        obj.addProperty("App::PropertyFloat", "Length", "Rectangle", "Rectangle length (mm)")
        obj.addProperty("App::PropertyFloat", "Width",  "Rectangle", "Rectangle width (mm)")
        obj.Length = 100.0
        obj.Width  = 60.0

    def execute(self, obj):
        import Part, FreeCAD
        if obj.Length == 0 or obj.Width == 0:
            return
        
        v1 = FreeCAD.Vector(0, 0, 0)
        v2 = FreeCAD.Vector(obj.Length, 0, 0)
        v3 = FreeCAD.Vector(obj.Length, obj.Width, 0)
        v4 = FreeCAD.Vector(0, obj.Width, 0)
        
        edges = [
            Part.makeLine(v1, v2),
            Part.makeLine(v2, v3),
            Part.makeLine(v3, v4),
            Part.makeLine(v4, v1),
        ]
        wire = Part.Wire(edges)
        face = Part.Face(wire)
        face.Placement = obj.Placement
        obj.Shape = face

    def onChanged(self, obj, prop):
        pass  # Property change logic can be handled here

    def __getstate__(self):
        """Called during serialization (saving the file)"""
        return None

    def __setstate__(self, state):
        """Called during deserialization (loading the file)"""
        return None


class RectangleViewProvider:
    """Custom 3D view behavior"""
    
    def __init__(self, vobj):
        vobj.Proxy = self
    
    def attach(self, vobj):
        """Bind the view object"""
        self.Object = vobj.Object
    
    def updateData(self, obj, prop):
        """Notify the view when a property of the data object changes"""
        pass
    
    def getDefaultDisplayMode(self):
        return "FlatLines"
    
    def setDisplayMode(self, mode):
        return mode
    
    def onChanged(self, vobj, prop):
        pass
    
    def getIcon(self):
        """Return the icon (can be a path or an XPM string)"""
        return ""
    
    def __getstate__(self):
        return None
    
    def __setstate__(self, state):
        return None


def createRectangle():
    doc = FreeCAD.ActiveDocument or FreeCAD.newDocument()
    obj = doc.addObject("Part::FeaturePython", "Rectangle")
    ParametricRectangle(obj)
    if FreeCAD.GuiUp:
        RectangleViewProvider(obj.ViewObject)
    doc.recompute()
    return obj
```

---

## Common Property Types Quick Reference

```python
obj.addProperty("App::PropertyFloat",        "Value",    "Group", "Float")
obj.addProperty("App::PropertyInteger",       "Count",    "Group", "Integer")
obj.addProperty("App::PropertyLength",        "Length",   "Group", "Length (mm, automatic unit conversion)")
obj.addProperty("App::PropertyAngle",         "Angle",    "Group", "Angle (degrees)")
obj.addProperty("App::PropertyString",        "Name",     "Group", "String")
obj.addProperty("App::PropertyBool",          "Flag",     "Group", "Boolean")
obj.addProperty("App::PropertyVector",        "Direction","Group", "3D vector")
obj.addProperty("App::PropertyLink",          "Source",   "Group", "Reference to another object")
obj.addProperty("App::PropertyLinkList",      "Sources",  "Group", "List of referenced objects")
obj.addProperty("App::PropertyEnumeration",   "Mode",     "Group", "Enumeration value")
obj.addProperty("App::PropertyFile",          "FilePath", "Group", "File path")
obj.addProperty("App::PropertyFileIncluded",  "DataFile", "Group", "Included file")
obj.addProperty("App::PropertyPath",          "DirPath",  "Group", "Directory path")

# How to set an enumeration
obj.Mode = ["A", "B", "C"]  # First set the list of options
obj.Mode = "A"               # Then set the current value
```

---
## Saving and Loading Custom Objects

When a file contains `FeaturePython` objects, FreeCAD needs to be able to find the corresponding Python class when loading.

**Methods to ensure the class can be loaded**:

1. **Save as a macro file** and load it automatically when FreeCAD starts:
   ```python
   # Set in FreeCAD preferences: Edit → Preferences → General → Macro
   # Or place the module in the FreeCAD modules directory
   ```

2. **As an Addon/Workbench**, automatically imported when FreeCAD starts

3. **Implement persistence in `__getstate__`/`__setstate__`** (pass the necessary data)

```python
class MyFeature:
    def __getstate__(self):
        # Return the extra data to be saved (serializable Python objects)
        return {"version": 1}
    
    def __setstate__(self, state):
        # Restore state from the saved data
        pass
```

---

## Solid Parametric Object (3D Solid)

```python
import FreeCAD, Part

class ParametricCylinder:
    def __init__(self, obj):
        obj.Proxy = self
        obj.addProperty("App::PropertyLength", "Radius", "Cylinder", "Radius")
        obj.addProperty("App::PropertyLength", "Height", "Cylinder", "Height")
        obj.Radius = 10.0
        obj.Height = 20.0

    def execute(self, obj):
        import Part
        if float(obj.Radius) <= 0 or float(obj.Height) <= 0:
            return
        
        # Create a solid cylinder
        shape = Part.makeCylinder(float(obj.Radius), float(obj.Height))
        
        # Apply Placement
        shape.Placement = obj.Placement
        obj.Shape = shape
    
    def __getstate__(self):
        return None
    
    def __setstate__(self, state):
        return None
```

---

## Parametric Object That Depends on Other Objects

```python
import FreeCAD, Part

class DependentFeature:
    def __init__(self, obj):
        obj.Proxy = self
        # Link to another object
        obj.addProperty("App::PropertyLink", "BaseShape", "Input", "Base shape")
        obj.addProperty("App::PropertyLength", "Offset", "Settings", "Offset")
        obj.Offset = 5.0

    def execute(self, obj):
        import Part
        if not obj.BaseShape:
            return
        if not hasattr(obj.BaseShape, 'Shape'):
            return
        
        base = obj.BaseShape.Shape
        # Offset the base shape
        try:
            offset_shape = base.makeOffsetShape(float(obj.Offset), 1e-7)
            obj.Shape = offset_shape
        except Exception as e:
            FreeCAD.Console.PrintError(f"Offset failed: {e}\n")
```

---

## Further Reading

- Scripted objects in detail: https://wiki.freecad.org/Scripted_objects
- FeaturePython property types: https://wiki.freecad.org/FeaturePython_Custom_Properties
- ViewProvider development: https://wiki.freecad.org/Viewprovider
- Addon development guide: https://wiki.freecad.org/Workbench_creation