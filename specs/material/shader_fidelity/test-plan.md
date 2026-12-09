# Test plan: shader fidelity

Module: tests/suites/model/test_material_shader_fidelity.py. Builders are driven directly with `RelicMaterialData`; empty texture paths create empty image nodes, so no game data is needed.

| Requirement | Test |
|---|---|
| R1 | test_r1_unit_dirt_layer_built_when_visible |
| R2 | test_r2_unit_without_visible_dirt_has_no_dirt_layer |
| R3 | test_r3_unit_2uv_routes_surface_maps_to_second_uv |
| R4 | test_r4_unit_2uv_never_builds_dirt_layer |
| R5 | test_r5_find_terrain_tile_texture_prefers_non_default_dif |
| R6 | test_r6_terrain_tile_without_files_uses_procedural_default |
| R7 | test_r7_additive_falloff_adds_facing_factor |
| R8 | test_r8_world_and_building_roughness_follows_gloss_value |
| R9 | test_r9_world_object_without_gloss_value_keeps_spec_roughness |
