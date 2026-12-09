"""Build .blend scenes of real game models, one scene per shader change, for visual inspection.

Usage (from the addon folder):
    blender --background --python scripts/build_shader_scenes.py -- <Data folder> <output folder>

<Data folder> is the game's Data folder that contains `art/`. Each scene lays its models out in a row.
"""

from __future__ import annotations

import os
import sys

import addon_utils  # type: ignore
import bpy  # type: ignore

ADDON_MODULE = "dow2_tools"
SPACING = 5.0

SCENES = {
    "unit_dirt_and_2uv": [
        "race_chaos/troops/chaos_lord/chaos_lord.model",
        "race_chaos/vehicles/dreadnought/dreadnought.model",
        "race_marine/troops_wargear/accessories/bloodravens_banner/bloodravens_banner.model",
        "race_ig/troops_wargear/armour/cadian_armour_camo_1/cadian_armour_camo_1.model",
        "race_ig/troops_wargear/armour/stormtrooper_armour/stormtrooper_armour_forwb.model",
    ],
    "terrain_tile": [
        "world_objects/desert_terrain/cliffs/spike/desert_spike.model",
        "world_objects/jungle_terrain/cliffs/ruin_edge_01/ruin_edge_01.model",
        "world_objects/ice_objects/rocks/rock_cover_03/rock_cover_03_rubble.model",
    ],
    "fx_additive_falloff": [
        "fx/fx_mesh/engine_glow/engine_glow.model",
        "fx/fx_mesh/explosion_ring/explosion_ring.model",
        "fx/fx_mesh/arrow/arrow.model",
    ],
    "gloss_world_and_building": [
        "world_objects/desert_objects/buildings/desert_building_sb_sevenslot/desert_building_sb_sevenslot.model",
        "world_objects/ice_objects/buildings/guardtower_4slot_01/guardtower_4slot_01.model",
        "world_objects/chaos/pain_wheels/pain_wheels.model",
        "world_objects/chaos/portal/portal.model",
    ],
}


def import_row(data_root: str, model_paths: list[str]) -> list[str]:
    """Import each model, shifting its top-level objects along X. Returns the paths that failed."""
    failed = []
    for index, rel_path in enumerate(model_paths):
        full_path = os.path.join(data_root, "art", rel_path)
        before = set(bpy.data.objects)
        try:
            bpy.ops.import_scene.dow2_model(
                filepath=full_path,
                import_meshes=True,
                import_materials=True,
                import_bones=True,
                import_markers=False,
                group_meshes=True,
            )
        except Exception as error:
            failed.append(f"{rel_path}: {error}")
            continue
        for obj in set(bpy.data.objects) - before:
            if obj.parent is None:
                obj.location.x += index * SPACING
    return failed


def main() -> None:
    args = sys.argv[sys.argv.index("--") + 1:]
    data_root, out_dir = args[0], args[1]
    os.makedirs(out_dir, exist_ok=True)
    if not addon_utils.check(ADDON_MODULE)[0]:
        addon_utils.enable(ADDON_MODULE, default_set=True, persistent=True)

    for scene_name, model_paths in SCENES.items():
        bpy.ops.wm.read_homefile(use_empty=True)
        failed = import_row(data_root, model_paths)
        out_path = os.path.join(out_dir, f"{scene_name}.blend")
        bpy.ops.wm.save_as_mainfile(filepath=out_path, compress=True)
        print(f"[scene] {scene_name}: {len(bpy.data.objects)} objects, {len(failed)} failed -> {out_path}")
        for line in failed:
            print(f"[scene]   FAILED {line}")


if __name__ == "__main__":
    main()
