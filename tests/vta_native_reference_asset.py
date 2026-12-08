"""Background Blender validation using a disposable copy of the December 7 Demo."""

import json
from pathlib import Path
import sys

import bpy
from mathutils import Euler, Matrix, Vector

asset, demo, output, result = map(Path, sys.argv[sys.argv.index('--') + 1:])
if output.resolve() == result.resolve() or output.exists() or result.exists():
    raise FileExistsError('Use new, distinct paths for the disposable replay and report.')
rig_name = 'StudioFree Native Skeleton'
tolerance = 0.00002
weighted_bones = ('Hips', 'Spine2', 'LeftUpLeg', 'LeftForeArm', 'LeftHandIndex2')


def difference(a, b):
    return max(abs(x - y) for u, v in zip(a, b) for x, y in zip(u, v))


def update():
    bpy.context.view_layer.update()


def append_rig(name):
    with bpy.data.libraries.load(str(asset), link=False) as (library, loaded):
        assert library.objects == [rig_name]
        loaded.objects = [rig_name]
    rig, = loaded.objects
    rig.name = name
    bpy.context.scene.collection.objects.link(rig)
    update()
    return rig


def compare_rest(a, b):
    assert a.rotation_mode == b.rotation_mode
    assert len(a.data.bones) == len(b.data.bones) == 54
    assert list(a.data.bones.keys()) == list(b.data.bones.keys())
    assert a.data.bones['Hips'].parent.name == 'Root'
    largest = 0.0
    for x, y in zip(a.data.bones, b.data.bones):
        assert (x.parent.name if x.parent else None) == (y.parent.name if y.parent else None)
        assert a.pose.bones[x.name].rotation_mode == b.pose.bones[y.name].rotation_mode
        for name in ('use_connect', 'use_deform', 'use_inherit_rotation', 'inherit_scale', 'use_local_location'):
            assert getattr(x, name) == getattr(y, name), (x.name, name)
        largest = max(largest, difference(x.matrix_local, y.matrix_local),
                      (x.head_local - y.head_local).length, (x.tail_local - y.tail_local).length)
    assert largest == 0, largest
    return largest


bpy.ops.wm.open_mainfile(filepath=str(asset), load_ui=False, use_scripts=False)
rig, = bpy.data.objects
assert rig.type == 'ARMATURE' and rig.name == rig_name
assert len(bpy.data.armatures) == 1 and len(bpy.data.scenes) == 1
assert rig.animation_data is None and rig.data.animation_data is None
assert not rig.parent and not rig.constraints and not rig.modifiers
assert not rig.keys() and not rig.data.keys() and not bpy.context.scene.keys()
assert not any(b.keys() for b in rig.data.bones)
assert not any(p.keys() or p.constraints for p in rig.pose.bones)
for name in ('actions', 'libraries', 'meshes', 'cameras', 'lights', 'texts', 'node_groups', 'movieclips', 'sounds'):
    assert not getattr(bpy.data, name), name
assert bpy.context.scene.sequence_editor is None
assert bpy.context.scene.unit_settings.system == 'METRIC'
assert bpy.context.scene.unit_settings.scale_length == 1.0
assert difference(rig.matrix_world, Matrix.Identity(4)) == 0
assert all(difference(b.matrix_basis, Matrix.Identity(4)) == 0 for b in rig.pose.bones)

bpy.ops.wm.open_mainfile(filepath=str(demo), load_ui=False, use_scripts=False)
scene = next(s for s in bpy.data.scenes if sum('vta_character_id' in o for o in s.objects) == 2)
bpy.context.window.scene = scene
source_rigs = sorted((o for o in scene.objects if o.type == 'ARMATURE' and 'vta_character_id' in o),
                     key=lambda o: o['vta_character_id'])
assert len(source_rigs) == 2


def bind_proxy(rig, index):
    rig.data.pose_position = 'REST'
    vertices, faces = [], []
    for name in weighted_bones:
        bone = rig.data.bones[name]
        side = min(0.035, bone.length * 0.18)
        start = len(vertices)
        for x, y, z in ((-1, .16, -1), (1, .16, -1), (1, .76, -1), (-1, .76, -1),
                        (-1, .16, 1), (1, .16, 1), (1, .76, 1), (-1, .76, 1)):
            vertices.append(bone.matrix_local @ Vector((x * side, y * bone.length, z * side)))
        faces.extend(tuple(start + idx for idx in face) for face in
                     ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)))
    mesh = bpy.data.meshes.new(f'Proxy {index}')
    mesh.from_pydata(vertices, [], faces)
    proxy = bpy.data.objects.new(mesh.name, mesh)
    scene.collection.objects.link(proxy)
    original = rig.matrix_world.copy()
    fit = Matrix.LocRotScale(Vector((2 + index, 1.5, .4)), Euler((.2, -.18, .4)).to_quaternion(),
                             Vector((1.2, 1.2, 1.2)))
    rig.matrix_world = fit
    proxy.matrix_world = fit
    update()
    for obj in bpy.context.selected_objects:
        obj.select_set(False)
    proxy.select_set(True)
    rig.select_set(True)
    bpy.context.view_layer.objects.active = rig
    assert bpy.ops.object.parent_set(type='ARMATURE_NAME') == {'FINISHED'}
    update()
    assert proxy.parent == rig
    modifier, = proxy.modifiers
    assert modifier.type == 'ARMATURE' and modifier.object == rig
    relative = rig.matrix_world.inverted() @ proxy.matrix_world
    assert difference(relative, Matrix.Identity(4)) < tolerance

    rig.select_set(False)
    bpy.context.view_layer.objects.active = proxy
    for bone_index, name in enumerate(weighted_bones):
        for vert in mesh.vertices:
            vert.select = vert.index // 8 == bone_index
        mesh.use_paint_mask_vertex = True
        proxy.vertex_groups.active_index = proxy.vertex_groups[name].index
        scene.tool_settings.vertex_group_weight = 1.0
        bpy.ops.object.mode_set(mode='WEIGHT_PAINT')
        assert bpy.ops.paint.weight_set() == {'FINISHED'}
        bpy.ops.object.mode_set(mode='OBJECT')
        for i in range(bone_index * 8, (bone_index + 1) * 8):
            assert abs(proxy.vertex_groups[name].weight(i) - 1.0) < tolerance

    rig.matrix_world = original
    update()
    assert difference(rig.matrix_world, original) < tolerance
    assert difference(rig.matrix_world.inverted() @ proxy.matrix_world, relative) < tolerance
    evaluated = proxy.evaluated_get(bpy.context.evaluated_depsgraph_get())
    assert max((evaluated.matrix_world @ v.co - wanted).length
               for v, wanted in zip(evaluated.data.vertices, vertices)) < tolerance
    rig.data.pose_position = 'POSE'
    return proxy


def assign(source, rig):
    original = source.animation_data
    slot = original.action_slot
    target = rig.animation_data_create()
    target.action = original.action.copy()
    target.action_slot = next(s for s in target.action.slots if s.identifier == slot.identifier)
    assert target.action_slot.identifier == slot.identifier
    assert target.action_slot_handle == original.action_slot_handle
    rig.parent = source.parent
    rig.matrix_parent_inverse = source.matrix_parent_inverse.copy()
    rig.matrix_basis = source.matrix_basis.copy()
    rig.delta_location = source.delta_location.copy()
    rig.delta_rotation_euler = source.delta_rotation_euler.copy()
    rig.delta_rotation_quaternion = source.delta_rotation_quaternion.copy()
    rig.delta_scale = source.delta_scale.copy()
    assert not source.constraints
    return target.action, target.action_slot


def curves(action, slot):
    return {curve.data_path: curve for layer in action.layers for strip in layer.strips
            for bag in strip.channelbags if bag.slot == slot for curve in bag.fcurves}


def key_mesh_visibility(source, proxy):
    anim = source.animation_data
    channels = curves(anim.action, anim.action_slot)
    for path in ('hide_render', 'hide_viewport'):
        previous = None
        for frame in range(0, 165):
            value = channels[path].evaluate(frame) > .5
            if previous != value:
                setattr(proxy, path, value)
                proxy.keyframe_insert(data_path=path, frame=frame)
            previous = value
    anim = proxy.animation_data
    for curve in curves(anim.action, anim.action_slot).values():
        for point in curve.keyframe_points:
            point.interpolation = 'CONSTANT'


def test_frames(pairs):
    maximum = 0.0
    maximum_skinning_error = 0.0
    deformations = []
    hidden = 0
    for frame in range(0, 165):
        bpy.context.scene.frame_set(frame)
        graph = bpy.context.evaluated_depsgraph_get()
        for source, rig, proxy in pairs:
            reference, baked = (o.evaluated_get(graph) for o in (source, rig))
            assert (reference.hide_viewport, reference.hide_render) == (baked.hide_viewport, baked.hide_render), frame
            assert (proxy.hide_viewport, proxy.hide_render) == (reference.hide_viewport, reference.hide_render), frame
            if reference.hide_viewport or reference.hide_render:
                hidden += 1
                if reference.hide_viewport:
                    continue
            maximum = max(maximum, difference(reference.matrix_world, baked.matrix_world))
            for left, right in zip(reference.pose.bones, baked.pose.bones):
                maximum = max(maximum, difference(reference.matrix_world @ left.matrix,
                                                  baked.matrix_world @ right.matrix))
            if frame in (1, 35, 91, 133, 163):
                evaluated = proxy.evaluated_get(graph)
                deformations.append(max((a.co - b.co).length for a, b in zip(proxy.data.vertices, evaluated.data.vertices)))
                for rest, animated in zip(proxy.data.vertices, evaluated.data.vertices):
                    bone = reference.pose.bones[weighted_bones[rest.index // 8]]
                    expected = reference.matrix_world @ bone.matrix @ bone.bone.matrix_local.inverted() @ rest.co
                    maximum_skinning_error = max(maximum_skinning_error, (evaluated.matrix_world @ animated.co - expected).length)
    assert maximum < tolerance, maximum
    assert len(deformations) == 10 and min(deformations) > .05, deformations
    assert maximum_skinning_error < tolerance, maximum_skinning_error
    return maximum, maximum_skinning_error, hidden


pairs = []
feature_evidence = []
for index, source in enumerate(source_rigs):
    rig = append_rig(f'Bound native {index}')
    assert compare_rest(rig, source) == 0
    proxy = bind_proxy(rig, index)
    action, slot = assign(source, rig)
    channels = curves(action, slot)
    backup = source.get('vta_camera_rotation_backup')
    assert source.get('vta_camera_rotation_finalized') and isinstance(backup, bpy.types.Action)
    root = 'pose.bones["Root"].'
    original_slot = backup.slots[0]
    raw = curves(backup, original_slot)
    assert any(any(abs(raw[path].evaluate(f) - channels[path].evaluate(f)) > tolerance
                   for f in range(1, 164)) for path in channels if path.startswith(root) and path in raw)
    assert any(p.startswith('pose.bones["LeftHandIndex') for p in channels)
    assert any(path.startswith(root+'location') and len(curve.keyframe_points) > 1 for path, curve in channels.items())
    assert len(channels['location'].keyframe_points) > 1 and any(abs(key.co.y) > tolerance for key in channels['location'].keyframe_points)
    assert all(path in channels for path in ('hide_render', 'hide_viewport'))
    key_mesh_visibility(source, proxy)
    feature_evidence.append(dict(action=source.animation_data.action.name, slot=slot.identifier))
    pairs.append((source, rig, proxy))

assert pairs[0][1].data != pairs[1][1].data
assert pairs[0][1].animation_data.action != pairs[1][1].animation_data.action
first = test_frames(pairs)

# A separate disposable take exercises a hide/show gap inside the action.
source, target, proxy = pairs[0]
second_action = pairs[1][1].animation_data.action
source_action, source_slot = source.animation_data.action, source.animation_data.action_slot
temp = source_action.copy()
source.animation_data.action = temp
source.animation_data.action_slot = next(slot for slot in temp.slots if slot.identifier == source_slot.identifier)
for path in ('hide_viewport', 'hide_render'):
    curve = curves(temp, source.animation_data.action_slot)[path]
    for frame, hide in ((29, 0), (30, 1), (31, 1), (32, 1), (33, 0)):
        curve.keyframe_points.insert(frame, hide).interpolation = 'CONSTANT'
    curve.update()
assign(source, target)
key_mesh_visibility(source, proxy)
assert pairs[1][1].animation_data.action == second_action
gap_metrics = test_frames(pairs)
assert gap_metrics[2] == first[2] + 3, (first, gap_metrics)

names = [(a.name, b.name, c.name) for a, b, c in pairs]
scene.frame_set(133)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(output), compress=True)
bpy.ops.wm.open_mainfile(filepath=str(output), load_ui=False, use_scripts=False)
reopened = [tuple(bpy.data.objects[name] for name in row) for row in names]
for source, target, proxy in reopened:
    assert compare_rest(source, target) == 0
    assert target.animation_data.action_slot.identifier == source.animation_data.action_slot.identifier
    assert proxy.parent == target and proxy.modifiers[0].object == target
second = test_frames(reopened)
assert second == gap_metrics, (gap_metrics, second)
report = dict(blender=bpy.app.version_string, bones=54, source=feature_evidence,
              frames_per_character=165, max_world_matrix_component_error=first[0],
              max_proxy_skinning_error_m=first[1], hidden_character_frames=first[2],
              in_range_hidden_frames_tested=gap_metrics[2] - first[2], reopened_identical=True)
result.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
print(json.dumps(report, indent=2))
