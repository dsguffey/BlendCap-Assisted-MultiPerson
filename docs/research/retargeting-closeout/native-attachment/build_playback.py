from collections import Counter
from math import degrees, radians
from pathlib import Path
import json
import sys

import bpy
from mathutils import Euler, Matrix, Vector

out = Path(sys.argv[sys.argv.index('--') + 1]).resolve()
pending = out / 'pending_playback.blend'
assert not pending.exists(), pending
main = bpy.data.scenes['VTA - Demo']
source = next(o for o in main.objects if o.type == 'ARMATURE' and o.name.startswith('VTA yellow ['))
white = next(o for o in main.objects if o.type == 'ARMATURE' and o.name.startswith('VTA white ['))
imported = bpy.data.objects['Y-Bot Yellow']
parts = [bpy.data.objects[name] for name in ('Alpha_Surface', 'Alpha_Joints')]
source_action = source.animation_data.action
source_slot = source.animation_data.action_slot
assert source_action and source_slot and len(source.data.bones) == 54
assert all(part.parent.name == 'Y-Bot White' for part in parts)
part_transforms = {o.name: o.matrix_world.copy() for o in parts}
imported_transform = imported.matrix_world.copy()
original_parent = source.parent


def make_copy(o, scene, name):
    clone = o.copy()
    if o.data:
        clone.data = o.data.copy()
    clone.name = name
    scene.collection.objects.link(clone)
    clone.animation_data_clear()
    for key in list(clone.keys()):
        del clone[key]
    clone.parent = None
    clone.hide_viewport = False
    clone.hide_render = False
    clone.hide_set(False)
    return clone


scene = bpy.data.scenes.new('Yellow Y-Bot Playback')
scene.frame_start, scene.frame_end = main.frame_start, main.frame_end
scene.render.fps, scene.render.fps_base = main.render.fps, main.render.fps_base
scene.unit_settings.system = 'METRIC'
bpy.context.window.scene = scene
fitted = make_copy(source, scene, 'Yellow Y-Bot · fitted StudioFree')
fitted.matrix_world = Matrix.Identity(4)
fitted.data.name = 'Yellow Y-Bot fitted rest bones'
fitted.data.pose_position = 'REST'
fitted.show_in_front = False
for bone in fitted.pose.bones:
    bone.matrix_basis = Matrix.Identity(4)


def imported_head(name):
    return imported_transform @ imported.data.bones['mixamorig:' + name].head_local


# Align the authored mesh as a rigid object. An exact Hips head and unchanged
# native Root/Hips bases keep the copied Root and Hips channels in their gauge.
offset = source.data.bones['Hips'].head_local - imported_head('Hips')
translate = Matrix.Translation(offset)


def target_head(name):
    return imported_head(name) + offset


def profile():
    heads = {'Root': source.data.bones['Root'].head_local.copy(),
             'Hips': source.data.bones['Hips'].head_local.copy()}
    for name in ('Spine','Spine1','Spine2','Neck','Head'):
        heads[name] = target_head(name)
    heads['Spine3'] = heads['Spine2'].lerp(heads['Neck'], 0.58)
    tails = {name: source.data.bones[name].tail_local.copy() for name in ('Root','Hips')}
    for name, child in zip(('Spine','Spine1','Spine2','Spine3','Neck'), ('Spine1','Spine2','Spine3','Neck','Head')):
        tails[name] = heads[child]
    tails['Head'] = target_head('HeadTop_End')
    for side in ('Left','Right'):
        arm = [side + n for n in ('Shoulder','Arm','ForeArm','Hand')]
        leg = [side + n for n in ('UpLeg','Leg','Foot','Toe')]
        for name in arm + leg:
            heads[name] = target_head(name if name != side+'Toe' else side+'ToeBase')
        for chain in (arm, leg):
            for name, child in zip(chain, chain[1:]):
                tails[name] = heads[child]
        tails[side+'Hand'] = target_head(side+'HandMiddle1')
        tails[side+'Toe'] = target_head(side+'Toe_End')
        for digit in ('Thumb','Index','Middle','Ring','Pinky'):
            base = side+'Hand'+digit
            for i in range(1,4):
                heads[base+str(i)] = target_head(base+str(i))
                tails[base+str(i)] = target_head(base+str(i+1))
    return heads, tails


def select(primary, others=()):
    for o in bpy.context.selected_objects:
        o.select_set(False)
    bpy.context.view_layer.objects.active = primary
    for o in (primary, *others):
        o.select_set(True)


heads, tails = profile()
select(fitted)
bpy.ops.object.mode_set(mode='EDIT')
edit_bones = fitted.data.edit_bones
connections = {bone.name:bone.use_connect for bone in edit_bones}
for bone in edit_bones:
    if bone.name not in ('Root','Hips'):
        bone.use_connect = False
for bone in edit_bones:
    if bone.name in ('Root','Hips'):
        continue
    original = source.data.bones[bone.name]
    axis = (original.tail_local-original.head_local).normalized()
    local_z = original.matrix_local.to_3x3().col[2].copy().normalized()
    head, tail = heads[bone.name], tails[bone.name]
    assert (tail-head).length > 0.004, bone.name
    swing = axis.rotation_difference((tail-head).normalized())
    bone.head, bone.tail = head, tail
    bone.align_roll(swing @ local_z)
for bone in edit_bones:
    if connections[bone.name] and bone.parent and (bone.head-bone.parent.tail).length < 1e-6:
        bone.use_connect = True
bpy.ops.object.mode_set(mode='OBJECT')
assert [(b.name,b.parent and b.parent.name) for b in fitted.data.bones] == [(b.name,b.parent and b.parent.name) for b in source.data.bones]
for name in ('Root','Hips'):
    assert fitted.data.bones[name].matrix_local == source.data.bones[name].matrix_local
fitted.data.bones['Root'].use_deform = False

mesh_copies = []
for o in parts:
    clone=make_copy(o, scene, 'Yellow Y-Bot '+('Surface' if o.name.endswith('Surface') else 'Joints'))
    clone.modifiers.clear()
    clone.vertex_groups.clear()
    clone.matrix_world = translate @ part_transforms[o.name]
    mat = clone.data.materials[0]
    color_node = next((n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
    clone.color = color_node.inputs['Base Color'].default_value if color_node else mat.diffuse_color
    mesh_copies.append(clone)
bpy.context.view_layer.update()
bind_space={o.name:o.matrix_world.copy() for o in mesh_copies}
select(fitted,mesh_copies)
status = bpy.ops.object.parent_set(type='ARMATURE_AUTO', keep_transform=True)
assert status == {'FINISHED'}, status
bpy.context.view_layer.update()


def weights(o, vert):
    return [(o.vertex_groups[g.group].name,g.weight) for g in vert.groups if g.weight > 1e-6]


def fallback_weights(original, vertex):
    by_name = Counter()
    for group,w in weights(original, original.data.vertices[vertex.index]):
        name = group.split(':')[-1].replace('ToeBase','Toe')
        if name in fitted.data.bones and name != 'Root':
            by_name[name] += w
    if not by_name:
        raise RuntimeError(f'No trustworthy weight for {original.name} vertex {vertex.index}')
    total = sum(by_name.values())
    return [(name,w/total) for name,w in by_name.items()]


weight_stats = []
for original, clone in zip(parts,mesh_copies):
    assert clone.parent == fitted
    modifier = next(m for m in clone.modifiers if m.type=='ARMATURE')
    assert modifier.object == fitted
    modifier.use_deform_preserve_volume = True
    assert max(abs(x-y) for p,q in zip(clone.matrix_world,bind_space[clone.name]) for x,y in zip(p,q)) < 2e-5
    missing=0
    normalized=0
    for vertex in clone.data.vertices:
        old = weights(clone,vertex)
        total = sum(w for _,w in old)
        if total < 1e-5:
            missing += 1
            new = fallback_weights(original,vertex)
        elif abs(total-1) > 1e-4:
            normalized += 1
            new = [(name,w/total) for name,w in old]
        else:
            continue
        for name,_ in old:
            clone.vertex_groups[name].remove([vertex.index])
        for name,w in new:
            group = clone.vertex_groups.get(name) or clone.vertex_groups.new(name=name)
            group.add([vertex.index],w,'REPLACE')
    distribution = Counter()
    crossed = 0
    for vertex in clone.data.vertices:
        observed=weights(clone,vertex)
        assert observed and abs(sum(w for _,w in observed)-1)<.001 and all(n in fitted.data.bones for n,_ in observed)
        distribution[len(observed)] += 1
        authored=fallback_weights(original,vertex)
        expected = max(authored,key=lambda pair:pair[1])[0]
        for side, other in (('Left','Right'),('Right','Left')):
            if expected.startswith(side) and sum(w for n,w in observed if n.startswith(other)) > .1:
                crossed += 1
    weight_stats.append(dict(mesh=clone.name,vertices=len(clone.data.vertices),heat_unweighted_repaired=missing,
                             normalized=normalized,cross_side_at_10_percent=crossed,influence_counts=dict(distribution)))


# Direct Action reuse. Mesh local placement from the bind is kept while the
# armature is restored to the generated rig's parent and object transform.
if original_parent:
    stage_parent = make_copy(original_parent, scene, 'Yellow playback reference space')
    stage_parent.matrix_world = original_parent.matrix_world.copy()
    fitted.parent = stage_parent
    fitted.matrix_parent_inverse = source.matrix_parent_inverse.copy()
fitted.matrix_basis = source.matrix_basis.copy()
fitted.delta_location = source.delta_location.copy()
fitted.delta_rotation_euler = source.delta_rotation_euler.copy()
fitted.delta_rotation_quaternion = source.delta_rotation_quaternion.copy()
fitted.delta_scale = source.delta_scale.copy()
fitted.data.pose_position = 'POSE'
anim = fitted.animation_data_create()
anim.action = source_action.copy()
anim.action.name = 'Yellow Y-Bot · native Action direct reuse'
anim.action_slot = next(slot for slot in anim.action.slots if slot.identifier==source_slot.identifier)

channels = {fc.data_path:fc for layer in source_action.layers for strip in layer.strips
            for bag in strip.channelbags if bag.slot==source_slot for fc in bag.fcurves
            if fc.data_path in ('hide_viewport','hide_render')}
for clone in mesh_copies:
    for path, curve in channels.items():
        previous = None
        for frame in range(scene.frame_start-1,scene.frame_end+2):
            visible = curve.evaluate(frame)>.5
            if visible != previous:
                setattr(clone,path,visible)
                clone.keyframe_insert(data_path=path,frame=frame)
                previous=visible
    for layer in clone.animation_data.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for curve in bag.fcurves:
                    for point in curve.keyframe_points:
                        point.interpolation='CONSTANT'

if main.camera:
    camera = make_copy(main.camera,scene,'Yellow playback source camera')
    camera.matrix_world = main.camera.matrix_world.copy()
    scene.camera = camera
    scene.render.resolution_x = main.render.resolution_x
    scene.render.resolution_y = main.render.resolution_y

scene.frame_set(38)
bpy.context.view_layer.update()
hips = fitted.matrix_world @ fitted.pose.bones['Hips'].head
select(fitted)
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        space=area.spaces.active
        space.shading.type='SOLID'
        space.shading.color_type='OBJECT'
        space.overlay.show_overlays=False
        space.region_3d.view_perspective='ORTHO'
        space.region_3d.view_location=hips
        space.region_3d.view_rotation=Euler((radians(80),0,radians(-10))).to_quaternion()
        space.region_3d.view_distance=3.7

report=dict(scene=scene.name, rig=fitted.name, original_action=source_action.name, slot=anim.action_slot.identifier,
            binding_passes=1, correction_passes=int(any(w['heat_unweighted_repaired'] or w['normalized'] for w in weight_stats)),
            weights=weight_stats, mesh_translation_m=list(offset),
            rest_basis_degrees={b.name:degrees(b.matrix_local.to_quaternion().rotation_difference(
                source.data.bones[b.name].matrix_local.to_quaternion()).angle) for b in fitted.data.bones})
(out/'playback-build.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(pending),compress=True)
print(json.dumps(report,indent=2))
