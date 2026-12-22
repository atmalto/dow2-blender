# Simbox / coverbox export

## Problem

A hand-adjusted box was exported as a default box in two cases: its transform
had been applied (or it was edited in Edit Mode), or it was named after a
different model than the export file (common for models imported from DoW1).

## Requirements

- R1. A mesh box exports the center and half-size of its axis-aligned bounds, as
  placed in the scene relative to the armature. Object transform, Apply Transform
  and Edit Mode changes that give the same shape export the same values.
- R2. If the scene holds only one box of a type, it is exported whatever model it
  is named after.
  - Given a box `DoW2_Simbox::Scene`, when exporting `arch.model`, then that box
    is written to `arch.simbox`.
- R3. With several boxes of a type, the one named for the scene's model is used,
  otherwise the one named for the export file.
- R4. With several boxes of a type and no match, a box fitted to the meshes is
  written and the export warns.
- R5. With no box of a type, a box fitted to the meshes is written (unchanged).
- R6. An Empty used as a box takes its center from its position and its
  half-size from its scale (unchanged).
- R7. The export dialog offers Sim Box / Cover Box whenever R2 or R3 finds a box.

## Design

`model/exporter_scene.py` owns both steps: `find_export_box` (which object) and
`_measure_box` (what center and half-size). The dialog uses `find_export_box`
too, so it cannot disagree with the export. Import and the create buttons are
unchanged. The DoW2 format has no box rotation, so a rotated box exports the
bounds that enclose it.
