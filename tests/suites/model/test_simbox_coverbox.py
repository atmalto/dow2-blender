"""Simbox / Coverbox tests (plan IDs S-1..S-2)."""

from __future__ import annotations

CATEGORY = "model/simbox_coverbox"

_TODO = "scaffold ; not implemented yet"

_SEEDS = ("power_armour_common", "chaos_heavy_bolter_turret")
_TOL = 1e-2


def _available_seeds(ctx):
    from framework import model_roundtrip

    return [
        (s, cfg)
        for s in _SEEDS
        if (cfg := model_roundtrip.load_seed_config(ctx.config.test_data_dir, s)) is not None
    ]


def test_simbox_coverbox_roundtrip(ctx):
    """S-1: create simbox/coverbox -> export -> import; dims + position preserved."""
    import bpy  # type: ignore
    from mathutils import Vector  # type: ignore

    from dow2_tools.model import utils as model_utils  # type: ignore
    from framework import blender_env, fixtures

    ctx.require_data()
    seeds = _available_seeds(ctx)
    if not seeds:
        ctx.skip("no test-data seeds present (run: python tests/run.py --build-test-data)")
    seed, cfg = seeds[0]
    seed_dir = ctx.config.test_data_dir / seed

    boxes = {
        "simbox": (Vector((0.3, -0.4, 1.1)), Vector((1.2, 0.8, 1.5)), True),
        "coverbox": (Vector((0.1, 0.2, 0.9)), Vector((2.0, 1.0, 0.5)), False),
    }
    problems: list[str] = []

    with fixtures.scratch_dir(ctx.config, f"simbox_{seed}") as scratch:
        with fixtures.staged_textures(ctx.config, cfg.get("textures", {}), seed_dir):
            blender_env.reset_scene()
            blender_env.import_glb(seed_dir / cfg["glb"])
            blender_env.apply_config_to_scene(cfg)

            armature = next((o for o in bpy.data.objects if o.type == "ARMATURE"), None)
            for box_type, (loc, scale, maintain) in boxes.items():
                model_utils.create_or_update_bounding_box_object(
                    bpy.context.scene, box_type, model_name="",
                    location=loc, scale=scale, maintain_contour=maintain, armature_obj=armature,
                )

            out_model = scratch / f"{seed}.model"
            result = blender_env.export_model(out_model, export_simbox=True, export_coverbox=True)
            if "FINISHED" not in result:
                ctx.fail(f"{seed}: export failed ({result})")

            for box_type in boxes:
                if not (scratch / f"{seed}.{box_type}").is_file():
                    problems.append(f"{seed}: no .{box_type} lua written")

            blender_env.reset_scene()
            imported = blender_env.import_model(out_model, import_simbox=True, import_coverbox=True)
            if "FINISHED" not in imported:
                ctx.fail(f"{seed}: re-import failed ({imported})")

            for box_type, (loc, scale, _m) in boxes.items():
                obj = model_utils.find_bounding_box_object(bpy.context.scene, box_type, "")
                if obj is None:
                    problems.append(f"{seed}: {box_type} not imported")
                    continue
                if (obj.location - loc).length > _TOL:
                    problems.append(f"{seed}: {box_type} location {tuple(obj.location)} != {tuple(loc)}")
                if (obj.scale - scale).length > _TOL:
                    problems.append(f"{seed}: {box_type} scale {tuple(obj.scale)} != {tuple(scale)}")

    if problems:
        ctx.fail(" | ".join(problems))


def test_simbox_coverbox_naming(ctx):
    """S-2: naming conventions + object props; legacy all-caps fallback detection."""
    import bpy  # type: ignore

    from dow2_tools.model import utils as model_utils  # type: ignore
    from framework import blender_env

    blender_env.reset_scene()

    problems: list[str] = []
    created = []

    def _empty(name: str):
        obj = bpy.data.objects.new(name, None)
        bpy.context.scene.collection.objects.link(obj)
        created.append(obj)
        return obj

    conv_sim = _empty("DoW2_Simbox::power_armour_common")
    conv_cov = _empty("DoW2_Coverbox::power_armour_common")
    legacy_sim = _empty("SIMBOX")
    plain = _empty("just_an_empty")

    for obj, label in ((conv_sim, "convention simbox"), (conv_cov, "convention coverbox"), (legacy_sim, "legacy SIMBOX")):
        if not model_utils.is_bounding_box_object(obj):
            problems.append(f"{label} not detected as bounding box")
    if model_utils.is_bounding_box_object(plain):
        problems.append("plain empty wrongly detected as bounding box")

    if model_utils.find_bounding_box_object(bpy.context.scene, "simbox", "power_armour_common") is not conv_sim:
        problems.append("find_bounding_box_object did not resolve convention simbox by name")
    if model_utils.find_bounding_box_object(bpy.context.scene, "coverbox", "power_armour_common") is not conv_cov:
        problems.append("find_bounding_box_object did not resolve convention coverbox by name")

    for obj in created:
        bpy.data.objects.remove(obj, do_unlink=True)

    if problems:
        ctx.fail(" | ".join(problems))



# --- Box export behaviour (specs/model/bounding_box_export) ------------------
# Synthetic scenes, so these need no test-data seeds.

_CENTER = (-4.0, 1.0, 7.0)
_HALF = (4.0, 5.0, 7.0)
_LUA = (4.0, 7.0, -1.0, 4.0, 7.0, 5.0)  # offset xyz, scale xyz for the box above


def _add_box(name_suffix, center=_CENTER, half=_HALF, box_type="simbox"):
    import bpy  # type: ignore
    from mathutils import Vector  # type: ignore

    from dow2_tools.model import utils as model_utils  # type: ignore

    return model_utils.create_or_update_bounding_box_object(
        bpy.context.scene, box_type, model_name=name_suffix,
        location=Vector(center), scale=Vector(half), maintain_contour=True,
    )


def _new_scene():
    """Clean scene with one mesh spanning -1..1, so a fitted default is obvious."""
    import bpy  # type: ignore
    from framework import blender_env

    blender_env.reset_scene()
    bpy.ops.mesh.primitive_cube_add()


def _export_box(ctx, stem="arch"):
    """Return ([offset xyz, scale xyz], warnings) written for the simbox."""
    import re
    from types import SimpleNamespace

    import bpy  # type: ignore

    from dow2_tools.model import exporter_scene  # type: ignore
    from framework import fixtures

    bpy.context.view_layer.update()
    with fixtures.scratch_dir(ctx.config, "box_export") as scratch:
        exporter = SimpleNamespace(
            filepath=str(scratch / f"{stem}.model"), data_path=str(scratch),
            _get_archive_path=lambda: str(scratch), warnings=[],
        )
        exporter_scene.export_bounding_box(exporter, "simbox")
        text = (scratch / f"{stem}.simbox").read_text()
    return [float(v) for v in re.findall(r"[xyz] = (-?[\d.e-]+)", text)], exporter.warnings


def _expect(ctx, actual, expected, label):
    if len(actual) != len(expected) or any(abs(a - e) > _TOL for a, e in zip(actual, expected)):
        ctx.fail(f"{label}: exported {actual}, expected {list(expected)}")


def test_r1_applied_transform_keeps_box(ctx):
    _new_scene()
    box = _add_box("arch")
    box.data.transform(box.matrix_basis)
    box.matrix_basis.identity()
    _expect(ctx, _export_box(ctx)[0], _LUA, "applied transform")


def test_r1_object_transform_keeps_box(ctx):
    _new_scene()
    _add_box("arch")
    _expect(ctx, _export_box(ctx)[0], _LUA, "object transform")


def test_r2_only_box_used_despite_other_name(ctx):
    _new_scene()
    _add_box("Scene")
    _expect(ctx, _export_box(ctx)[0], _LUA, "box named Scene")


def test_r3_box_matching_export_name_wins(ctx):
    _new_scene()
    _add_box("arch")
    other = _add_box("zzz", center=(9.0, 9.0, 9.0))
    if other.name == "DoW2_Simbox::arch":
        ctx.fail("setup: second box replaced the first")
    _expect(ctx, _export_box(ctx)[0], _LUA, "matching name")


def test_r4_ambiguous_boxes_warn_and_fit_meshes(ctx):
    _new_scene()
    first = _add_box("one")
    second = first.copy()
    second.name = "DoW2_Simbox::two"
    second["dow2_bounding_box_model_name"] = "two"
    first.users_collection[0].objects.link(second)
    values, warnings = _export_box(ctx)
    _expect(ctx, values, (0.0, 0.0, 0.0, 1.0, 1.0, 1.0), "ambiguous")
    if not warnings:
        ctx.fail("no warning for ambiguous boxes")


def test_r6_empty_box_uses_position_and_scale(ctx):
    import bpy  # type: ignore

    _new_scene()
    empty = bpy.data.objects.new("SIMBOX", None)
    bpy.context.scene.collection.objects.link(empty)
    empty.location, empty.scale = _CENTER, _HALF
    _expect(ctx, _export_box(ctx)[0], _LUA, "empty box")
