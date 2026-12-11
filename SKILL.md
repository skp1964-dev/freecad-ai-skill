---
name: freecad
version: 1.2.0
description: >
  This skill should be used whenever the user asks about FreeCAD — including
  3D modeling, parametric design, workbench operations (Part, PartDesign,
  Sketcher, Draft, Arch, TechDraw, FEM, Path), Python scripting/macros,
  file import/export (STEP, IGES, IFC, STL, DXF), building custom FreeCAD
  features, automating FreeCAD workflows, or developing FreeCAD addons and
  extensions. Also covers: AI Copilot plugin development for FreeCAD,
  PySide6 GUI development in FreeCAD 1.1+, LLM integration in desktop CAD
  tools, and reading/writing .md files as AI context.
  Trigger phrases include: "FreeCAD", "freecad", "Part workbench",
  "PartDesign", "sketch constraints", "FEM analysis", "FreeCAD Python",
  "FreeCAD macro", "OpenCascade", "B-rep modeling", "FreeCAD addon
  development", "AI Copilot", "FreeCAD AI", "PySide6", "QDockWidget",
  plus the Chinese equivalents "Part工作台", "草图约束", "FEM分析",
  "FreeCAD宏", "B-rep建模", "freecad插件开发".
tags:
  - freecad
  - cad
  - 3d-modeling
  - python-scripting
  - addon-development
  - pyside6
  - ai-copilot
  - llm-integration
license: MIT
homepage: https://github.com/your-org/workbuddy-skill-freecad
requires:
  - freecad: ">=0.20"
  - python: ">=3.8"
tested_with:
  freecad: "1.1"
  python: "3.11.14"
  pyside: "6.8.3"
changelog: CHANGELOG.md
---

# FreeCAD Expert Skill

## Overview

FreeCAD is open-source parametric 3D modeling software built on the
OpenCascade geometry kernel. It uses the Qt interface framework and has deep
Python scripting support. This skill provides complete support for FreeCAD
development: modeling workflows, the Python API, addon development, and
automation scripts.

**Official website**: https://freecad.org
**Official wiki**: https://wiki.freecad.org
**Manual source**: https://github.com/yorikvanhavre/FreeCAD-manual
(FreeCAD 0.16–0.19)

---

## Reference index

Load the matching reference document for the task at hand:

| Task | Load |
| --- | --- |
| Understand FreeCAD fundamentals, parametric objects | `references/01_fundamentals.md` |
| Choose a workbench, learn what each one does | `references/02_workbenches.md` |
| PartDesign / Sketcher modeling | `references/03_partdesign_modeling.md` |
| File import/export, format conversion | `references/04_import_export.md` |
| Python scripting basics, manipulating objects | `references/05_python_scripting.md` |
| Creating geometry with the Part module (TopoShape) | `references/06_part_geometry.md` |
| Creating custom parametric objects | `references/07_parametric_objects.md` |
| Building GUI tools and task panels (including PySide6) | `references/08_gui_tools.md` |
| Complete Python programming manual (recommended first read) | `references/09_python_full_manual.md` |
| **AI Copilot plugin development, LLM integration, MD input** | `references/10_ai_copilot_dev.md` |
| Addon / macro code templates | `scripts/` |

---

## Core workflows

### Workflow 1: Modeling

1. Read `references/02_workbenches.md` to pick the right workbench.
2. For parametric solid modeling → read
   `references/03_partdesign_modeling.md`.
3. For CSG / boolean operations → use the basic Part workbench operations.
4. If you need to export → read `references/04_import_export.md`.

### Workflow 2: Python scripting / addon development

1. Read `references/05_python_scripting.md` first (core API).
2. If you need to manipulate geometry → read
   `references/06_part_geometry.md`.
3. If you need a custom parametric object → read
   `references/07_parametric_objects.md`.
4. If you need GUI tools or dialogs → read `references/08_gui_tools.md`.
5. Use the runnable examples in `scripts/`.

### Workflow 3: Feature development (addon / workbench)

1. Read `references/07_parametric_objects.md` (the FeaturePython object
   pattern).
2. Read `references/08_gui_tools.md` (the TaskPanel pattern).
3. Combine with the document-operations API in
   `references/05_python_scripting.md`.
4. Start from `scripts/addon_template.py`.

### Workflow 4: AI Copilot / LLM integration plugin development ⭐ new

1. Read `references/10_ai_copilot_dev.md` (the full development reference).
2. Read `references/08_gui_tools.md` (QDockWidget + PySide6 details).
3. Start from `scripts/ai_copilot_template.py` (a skeleton that runs as-is).
4. **Key point**: FreeCAD 1.1 uses PySide6, so every enum needs its full path
   (see the quick reference below).

---

## Key concepts quick reference

### FreeCAD object types

- `Part::Box` / `Part::Cylinder` and friends → basic parametric primitives.
- `Part::Feature` → the generic container that carries a TopoShape.
- `Part::FeaturePython` → base class for custom parametric objects (you must
  implement `execute(obj)`).
- `App::DocumentObject` → base class of every document object.

### Important modules

```python
import FreeCAD          # core API: documents, vectors, placement, properties
import FreeCADGui       # GUI API: view objects, task panels (GUI mode only)
import Part             # Part geometry kernel: TopoShape, booleans, NURBS
import Draft            # Draft workbench tools
import Arch             # Arch/BIM workbench tools
import Sketcher         # Sketcher workbench tools

# FreeCAD 1.0 and older:
from PySide2 import QtGui, QtCore, QtWidgets

# FreeCAD 1.1+ (the current environment) ⚠️ PySide6 is required:
from PySide6 import QtGui, QtCore, QtWidgets
from PySide6.QtCore import Qt
```

> ⚠️ **PySide version warning**: FreeCAD 1.1 uses **PySide6**, so every enum
> needs its full path. A common change:
> `Qt.RightDockWidgetArea` → `Qt.DockWidgetArea.RightDockWidgetArea`.
> See section 4, "PySide6 compatibility layer", in
> `references/10_ai_copilot_dev.md`.

### Common operation patterns

```python
# Get or create a document
doc = FreeCAD.ActiveDocument
doc = FreeCAD.newDocument("MyDoc")

# Add an object
obj = doc.addObject("Part::FeaturePython", "MyObject")

# Recompute
doc.recompute()

# Save
doc.saveAs("/path/to/file.FCStd")
```

---

## Best practices for FreeCAD feature development

1. **Always generate geometry in `execute(obj)`**, never in `__init__`.
2. **Define properties in `__init__`** with
   `obj.addProperty(type, name, group, tooltip)`.
3. **Use a ViewProvider** to control how the object looks in the 3D view; it
   must implement `attach(vobj)`.
4. **Macros** live in FreeCAD's macro directory (`FreeCAD.getUserMacroDir()`).
5. **Addon structure**: `InitGui.py` + `Init.py` + the workbench class.
6. **Avoid circular dependencies**: object A must not depend on object B while
   B depends on A.
7. **FreeCAD 1.1+ GUI work must use PySide6**, with fully qualified enums — see
   reference 10.

---

## Debugging tips

```python
# Print object information from the Python console
print(obj.PropertiesList)         # list every property
print(obj.Shape.Volume)           # solid volume
print(obj.Shape.isValid())        # check geometry validity

# Inspect the dependency graph (menu: Tools → Dependency Graph)
# Errors appear in the Report View (menu: View → Panels → Report View)
```

---

## AI Copilot plugin: model-interaction features already implemented

> Field results (FreeCAD 1.1 + DeepSeek API, 2026-03-27 to 2026-03-29)

### Feature list

| Feature | Description |
| --- | --- |
| Natural-language modeling | Describe the requirement → the AI writes FreeCAD Python code |
| Streaming output | Displays token by token, like ChatGPT |
| Code preview | ` ```python ``` ` blocks are highlighted |
| One-click run | A ▶ Run button executes the code inside FreeCAD |
| Multi-turn chat | Keeps history; follow-up questions and incremental edits |
| File attachment | Injects .md/.txt/.py content into the system prompt |
| Settings | Dialog for API key / model / base URL |
| Stop | Aborts a request in flight |
| Clear | Empties the conversation and the attached files |

### Opening the panel

**View → Panels → AI Copilot** (a QDockWidget, in the same menu group as
"Tasks").

### Typical uses of an MD file as input

| Attached file | Example prompt | AI action |
| --- | --- | --- |
| nozzle-geometry-parameters.md | "Generate a modeling script from the attached parameters" | Emits a parametric Python script |
| an existing model.py | "Refactor this script and add an expansion-ratio parameter" | Restructures the code |
| api-reference.md | "How do I make a lofted transition with Part.makeLoft?" | Answers the API question precisely |

### Quick template

See `scripts/ai_copilot_template.py` (runs directly in FreeCAD's Python
console).
