from collections import defaultdict
from math import acos, degrees
from pathlib import Path
import json
import sys

import bpy
import numpy as np

folder, source_file = map(Path, sys.argv[sys.argv.index('--')+1:])
bpy.ops.wm.open_mainfile(filepath=str(source_file), load_ui=False, use_scripts=False)
original_scene = bpy.data.scenes['VTA - Demo']
play_scene = bpy.data.scenes['Yellow Y-Bot Playback']
native = next(o for o in original_scene.objects if o.name.startswith('VTA yellow ['))
white = next(o for o in original_scene.objects if o.name.startswith('VTA white ['))
new = next(o for o in play_scene.objects if o.type=='ARMATURE')
parts = [play_scene.objects['Yellow Y-Bot '+name] for name in ('Surface','Joints')]
assert len(new.data.bones) == 54 and new.data != native.data
assert new.animation_data.action != native.animation_data.action
assert new.animation_data.action_slot.identifier == native.animation_data.action_slot.identifier
assert len(native.users_scene) == len(white.users_scene) == 1
assert all(b.parent.name == native.data.bones[b.name].parent.name for b in new.data.bones if b.parent)
for mesh, from_name in zip(parts,('Alpha_Surface','Alpha_Joints')):
    original=bpy.data.objects[from_name]
    assert mesh.data != original.data and mesh.parent == new
    assert list(mesh.data.materials) == list(original.data.materials)
    assert list(mesh.data.uv_layers.keys()) == list(original.data.uv_layers.keys())
    assert all(a.co==b.co for a,b in zip(mesh.data.vertices,original.data.vertices))
    assert all(len(a.vertices)==len(b.vertices) and tuple(a.vertices)==tuple(b.vertices) for a,b in zip(mesh.data.polygons,original.data.polygons))
    ms = next(m for m in mesh.modifiers if m.type=='ARMATURE')
    assert ms.object==new
    for v in mesh.data.vertices:
        assert abs(sum(g.weight for g in v.groups)-1) < .001


def change_scene(scene, frame):
    bpy.context.window.scene=scene
    scene.frame_set(frame)
    return bpy.context.evaluated_depsgraph_get()


def sample(arm, deps):
    ev = arm.evaluated_get(deps)
    transform = ev.matrix_world.copy()
    bones = {}
    motion = {}
    lines = {}
    world_rotation = transform.to_quaternion()
    for bone in ev.pose.bones:
        bones[bone.name] = transform @ bone.head
        lines[bone.name] = [transform @ bone.head, transform @ bone.tail]
        motion[bone.name] = (world_rotation @ bone.matrix.to_quaternion() @ bone.bone.matrix_local.to_quaternion().inverted()).normalized()
    return transform, bones, motion, (ev.hide_viewport, ev.hide_render), lines


def get_mesh(obj, deps):
    ev=obj.evaluated_get(deps)
    mesh=ev.to_mesh()
    try:
        mesh.calc_loop_triangles()
        points=np.array([ev.matrix_world@v.co for v in mesh.vertices])
        indices=np.array([tri.vertices[:] for tri in mesh.loop_triangles],dtype=np.int32)
        assert np.isfinite(points).all() and indices.size>0
        return points,indices
    finally:
        ev.to_mesh_clear()


angles=defaultdict(list)
points=defaultdict(list)
max_root=0.0
max_hips=0.0
max_object=0.0
max_relative=0.0
evaluated=0
visual={}
samples=(17,38,59,91,133,145)
groups={'torso':('Spine','Spine1','Spine2','Spine3','Neck'),
        'wrists':('LeftHand','RightHand'),
        'fingers':('LeftHandIndex3','RightHandIndex3','LeftHandPinky3','RightHandPinky3'),
        'ankles and toes':('LeftFoot','RightFoot','LeftToe','RightToe')}
for frame in range(original_scene.frame_start-1,original_scene.frame_end+2):
    og=change_scene(original_scene,frame)
    m, p, q, visibility, source_lines=sample(native,og)
    _, white_p, _, white_vis, _ = sample(white,og)
    dg=change_scene(play_scene,frame)
    mm, pp, qq, actual, fitted_lines=sample(new,dg)
    assert actual==visibility
    assert all((o.hide_viewport,o.hide_render)==visibility for o in parts)
    if visibility[0]:
        continue
    evaluated+=1
    max_object=max(max_object,max(abs(a-b) for ar,br in zip(m,mm) for a,b in zip(ar,br)))
    max_root=max(max_root,(p['Root']-pp['Root']).length)
    max_hips=max(max_hips,(p['Hips']-pp['Hips']).length)
    if not white_vis[0]:
        max_relative=max(max_relative,((p['Hips']-white_p['Hips'])-(pp['Hips']-white_p['Hips'])).length)
    for group,names in groups.items():
        for name in names:
            points[group].append((p[name]-pp[name]).length*100)
            angles[group].append(degrees(2*acos(min(1,abs(q[name].dot(qq[name]))))))
    if frame in samples:
        visual[f'{frame}_pelvis'] = np.array(pp['Hips'])
        names = list(new.data.bones.keys())
        visual[f'{frame}_source'] = np.array([source_lines[n] for n in names])
        visual[f'{frame}_fitted'] = np.array([fitted_lines[n] for n in names])
        for i, obj in enumerate(parts):
            vertices, polygons = get_mesh(obj,dg)
            visual[f'{frame}_{i}_verts'] = vertices
            visual[f'{frame}_{i}_faces'] = polygons
assert evaluated > 130 and len(visual)>0
assert max_object<1e-5 and max_root<1e-5 and max_hips<1e-5,(max_object,max_root,max_hips)
report={'visible_frames':evaluated,'max_object_matrix_error':max_object,'max_root_error_m':max_root,
        'max_pelvis_error_m':max_hips,'max_white_relative_pelvis_change_m':max_relative,
        'visible_sample_frames':[f for f in samples if f'{f}_fitted' in visual],
        'groups':{group:{'position_median_cm':float(np.median(points[group])),
                         'position_p95_cm':float(np.percentile(points[group],95)),
                         'rest_relative_angle_median_deg':float(np.median(angles[group])),
                         'rest_relative_angle_p95_deg':float(np.percentile(angles[group],95))} for group in groups}}
(folder/'playback-validation.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
np.savez_compressed(folder/'playback-samples.npz',**visual)
print(json.dumps(report,indent=2))
