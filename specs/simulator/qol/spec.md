# DoW2 Havok simulator: authoring quality-of-life (ported from the DoW3 simulator)

Same behaviour as the DoW3 simulator's R23, R26, R27 and R28 (`dow3_tools/havok_simulator/specs/simulator/ragdoll-preview/spec.md`).

- Q1. A click picks a force anywhere on its drawn volume (cylinder of its radius and length). A force with radius 0
  keeps a 0.45 m pick beam. A body that the click ray reaches inside that volume is picked instead of the force; a ray
  that reaches the ground or nothing inside the volume picks the force. The headless command `pick_ray`
  (`origin`, `direction`) reports what a click ray picks: `hit`, and when true `id` and `kind`.
- Q2. Duplicate Selected has the shortcut Ctrl+D. The copy of a ragdoll, body or force is placed 1 m along +X from the
  original, so two bodies never start overlapping. Everything else is copied.
- Q3. The Import Physics dialog starts with every system ticked; a click anywhere on a row, or Space on the current row,
  ticks or unticks it. The `import_physics` command without a choice still takes every system.
- Q4. A viewport label is drawn centred, 18 screen pixels above its anchor, whatever the camera distance or angle, and is
  not rotated or scaled with the entity. The anchor is the centre of the drawn shape, not the body's origin (the middle
  of a hull's or capsule's local bounding box carried with the body's position and rotation; the mean of a ragdoll's
  bodies' shape centres; a force's origin).
