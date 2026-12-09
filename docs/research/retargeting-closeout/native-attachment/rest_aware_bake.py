"""Offline rest-aware playback for the saved Yellow Y-Bot working copy."""
from collections import defaultdict
from math import atan2, degrees
from pathlib import Path
import hashlib
import json
import re
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector


path, output, evidence = map(Path, sys.argv[sys.argv.index('--')+1:])
assert path.resolve() != output.resolve() and not output.exists()
win = bpy.context.window
scene = bpy.data.scenes['VTA - Demo']
win.scene = scene
source = next(o for o in scene.objects if o.name.startswith('VTA yellow [') and o.type == 'ARMATURE')
target = bpy.data.objects['Yellow Y-Bot · fitted StudioFree']
parts = [bpy.data.objects['Yellow Y-Bot '+p] for p in ('Surface','Joints')]
frames = range(1,164)
assert len(source.data.bones) == len(target.data.bones) == 54
assert source.data != target.data
assert [(b.name,b.parent.name if b.parent else None) for b in source.data.bones] == [
    (b.name,b.parent.name if b.parent else None) for b in target.data.bones]
assert all(obj.parent == target and any(m.type=='ARMATURE' and m.object==target for m in obj.modifiers) for obj in parts)
linked = []


def ensure_link(obj):
    if obj.parent:
        ensure_link(obj.parent)
    if obj.name not in scene.objects:
        scene.collection.objects.link(obj)
        linked.append(obj.name)


for obj in [target,*parts]:
    ensure_link(obj)
for obj in (source,target,*parts):
    obj.hide_set(False)
assert scene.sequence_editor and any(s.type=='MOVIE' for s in scene.sequence_editor.strips_all)
original_action = source.animation_data.action
fallback = target.animation_data.action
slot_name = target.animation_data.action_slot.identifier
assert fallback != original_action


def curves(arm):
    anim = arm.animation_data
    return {(fc.data_path,fc.array_index):fc for layer in anim.action.layers for strip in layer.strips
            for bag in strip.channelbags if bag.slot == anim.action_slot for fc in bag.fcurves}


def action_signature(arm):
    return hashlib.sha256(repr([(key,c.extrapolation,[(tuple(k.co),tuple(k.handle_left),tuple(k.handle_right),k.interpolation)
                              for k in c.keyframe_points]) for key,c in sorted(curves(arm).items())]).encode()).hexdigest()


def skin_signature(obj):
    payload = ([(tuple(v.co),[(g.group,g.weight) for g in v.groups]) for v in obj.data.vertices],
               [tuple(p.vertices) for p in obj.data.polygons],
               [(uv.name,[tuple(entry.vector) for entry in uv.uv]) for uv in obj.data.uv_layers],
               [m.name for m in obj.data.materials],[v.name for v in obj.vertex_groups])
    return hashlib.sha256(repr(payload).encode()).hexdigest()


spines = ('Spine','Spine1','Spine2','Spine3','Neck')
tip_for = dict(zip(spines, ('Spine1','Spine2','Spine3','Neck','Head')))
for side in ('Left','Right'):
    for chain in (('Shoulder','Arm','ForeArm','Hand','HandMiddle1'),('UpLeg','Leg','Foot','Toe')):
        for name, child in zip(chain,chain[1:]):
            tip_for[side+name] = side+child
    for digit in ('Thumb','Index','Middle','Ring','Pinky'):
        for i in (1,2):
            tip_for[f'{side}Hand{digit}{i}'] = f'{side}Hand{digit}{i+1}'


def anatomical_frame(arm,name):
    bones=arm.data.bones
    bone=bones[name]
    # Use head-to-child because the visible tail can be a display stub.
    tip=bones[tip_for[name]].head_local if name in tip_for else bone.tail_local
    primary=(tip-bone.head_local).normalized()
    rest=bone.matrix_local.to_3x3()
    guide=rest.col[2].copy()
    if 'Hand' in name:
        side='Left' if name.startswith('Left') else 'Right'
        hand=bones[side+'Hand'].head_local
        middle=bones[side+'HandMiddle1'].head_local
        cross_palm=bones[side+'HandIndex1'].head_local-bones[side+'HandPinky1'].head_local
        guide=(middle-hand).cross(cross_palm).normalized()
    z=guide-primary*primary.dot(guide)
    if z.length < .04:
        guide=rest.col[0].copy()
        z=guide-primary*primary.dot(guide)
    z.normalize()
    x=primary.cross(z).normalized()
    z=x.cross(primary).normalized()
    return rest.inverted() @ Matrix((x,primary,z)).transposed()


bones=list(target.pose.bones)
assert {b.rotation_mode for b in bones} <= {'XYZ','XZY','YXZ','YZX','ZXY','ZYX'}
assert all(not b.constraints for b in bones) and not target.constraints
untouched={'Root','Hips'}
f_s={b.name:anatomical_frame(source,b.name) for b in bones if b.name not in untouched}
f_t={b.name:anatomical_frame(target,b.name) for b in bones if b.name not in untouched}
axes={name:(f_s[name] @ f_t[name].inverted()).to_quaternion() for name in f_s}
baseline_skin={m.name:skin_signature(m) for m in parts}
baseline_source=action_signature(source)
baseline_fallback=action_signature(target)
baseline_rest={b.name:tuple(x for row in b.bone.matrix_local for x in row) for b in bones}


def snapshot(arm,dg):
    ev=arm.evaluated_get(dg)
    return (ev.matrix_world.copy(),
            {b.name:b.matrix.copy() for b in ev.pose.bones},
            {b.name:b.location.copy() for b in ev.pose.bones},
            {b.name:b.scale.copy() for b in ev.pose.bones},
            (ev.hide_viewport,ev.hide_render))


def angle(a,b):
    difference=a.rotation_difference(b)
    return degrees(2*atan2(Vector((difference.x,difference.y,difference.z)).length,abs(difference.w)))


regions={'spine':spines,'shoulders and elbows':tuple(s+n for s in ('Left','Right') for n in ('Arm','ForeArm')),
         'wrists':('LeftHand','RightHand'),
         'fingers':tuple(b.name for b in bones if re.search(r'Hand.*[123]$',b.name)),
         'ankles and toes':('LeftFoot','RightFoot','LeftToe','RightToe')}


def errors(origin, candidate, into):
    a, mats, _, _, vis=origin
    b, actual, _, _, actual_vis=candidate
    assert actual_vis==vis
    if vis[0]:
        return
    into['object matrix max'].append(max(abs(x-y) for p,q in zip(a,b) for x,y in zip(p,q)))
    for name in untouched:
        into[name+' placement (m)'].append(((a@mats[name].translation)-(b@actual[name].translation)).length)
    for group,names in regions.items():
        for name in names:
            sm,tm=mats[name],actual[name]
            aim=(sm.to_quaternion() @ f_s[name].to_quaternion()).normalized()
            seen=(tm.to_quaternion() @ f_t[name].to_quaternion()).normalized()
            into[group+' anatomical angle (deg)'].append(angle(aim,seen))
            into[group+' position (cm)'].append(((a@sm.translation)-(b@tm.translation)).length*100)
            if name in tip_for:
                tip=tip_for[name]
                x=mats[tip].translation-sm.translation
                y=actual[tip].translation-tm.translation
                into[group+' joint direction (deg)'].append(degrees(x.angle(y)))


old_metrics=defaultdict(list)
new_metrics=defaultdict(list)
reference={}
direct={}
keys={b.name:[] for b in bones if b.name not in untouched}
last={}
for frame in frames:
    scene.frame_set(frame)
    dg=bpy.context.evaluated_depsgraph_get()
    a=snapshot(source,dg)
    t=snapshot(target,dg)
    reference[frame]=a
    direct[frame]=t
    errors(a,t,old_metrics)
    # The object, Root, and Hips placement keys stay on their original curves.
    # Solve each remaining bone's Blender pose basis against its already solved parent.
    src_world,src_pose,_,_,_=a
    dst_world,dst_pose,loc,scale,_=t
    to_target=dst_world.to_quaternion().inverted() @ src_world.to_quaternion()
    solved={}
    for b in bones:
        name=b.name
        if name in untouched:
            solved[name]=dst_pose[name]
            continue
        bn=b.bone
        parent_args=dict(parent_matrix=solved[b.parent.name],parent_matrix_local=b.parent.bone.matrix_local)
        baseline=bn.convert_local_to_pose(Matrix.LocRotScale(loc[name],None,scale[name]),bn.matrix_local,**parent_args)
        wanted=to_target @ src_pose[name].to_quaternion() @ axes[name]
        world=Matrix.LocRotScale(baseline.translation,wanted,scale[name])
        local=bn.convert_local_to_pose(world,bn.matrix_local,invert=True,**parent_args)
        rotation=local.to_quaternion()
        euler=rotation.to_euler(b.rotation_mode,last[name]) if name in last else rotation.to_euler(b.rotation_mode)
        last[name]=euler.copy()
        keys[name].append(tuple(euler))
        solved[name]=bn.convert_local_to_pose(Matrix.LocRotScale(loc[name],euler,scale[name]),bn.matrix_local,**parent_args)

fallback.use_fake_user=True
baked=fallback.copy()
baked.name='Yellow Y-Bot · rest-aware native bake'
baked.use_fake_user=True
target.animation_data.action=baked
target.animation_data.action_slot=next(slot for slot in baked.slots if slot.identifier==slot_name)
bake_curves=curves(target)
bag=next(b for layer in baked.layers for strip in layer.strips for b in strip.channelbags if b.slot==target.animation_data.action_slot)
for b in bones:
    if b.name not in keys:
        continue
    path_r=b.path_from_id('rotation_euler')
    for i in range(3):
        curve=bake_curves.get((path_r,i)) or bag.fcurves.new(path_r,index=i)
        old=[(k.co.x,k.co.y,k.interpolation) for k in curve.keyframe_points if not (1 <= k.co.x <= 163)]
        new=sorted(old+[(frame,values[i],'CONSTANT') for frame,values in zip(frames,keys[b.name])])
        curve.keyframe_points.clear()
        curve.keyframe_points.add(len(new))
        curve.keyframe_points.foreach_set('co',[v for f,y,_ in new for v in (f,y)])
        for k,(_,_,interp) in zip(curve.keyframe_points,new):
            k.interpolation=interp
        curve.update()
scene.frame_set(1)

visual={}
for frame in frames:
    scene.frame_set(frame)
    dg=bpy.context.evaluated_depsgraph_get()
    candidate=snapshot(target,dg)
    errors(reference[frame],candidate,new_metrics)
    visible=candidate[-1]
    assert all((m.hide_viewport,m.hide_render)==visible for m in parts)
    if frame in (1,38,91,145) and not visible[0]:
        for i,obj in enumerate(parts):
            ev=obj.evaluated_get(dg)
            mesh=ev.to_mesh()
            mesh.calc_loop_triangles()
            visual[f'{frame}_{i}_verts']=np.array([ev.matrix_world@v.co for v in mesh.vertices])
            visual[f'{frame}_{i}_faces']=np.array([tri.vertices[:] for tri in mesh.loop_triangles])
            ev.to_mesh_clear()
        visual[f'{frame}_pelvis']=np.array(candidate[0] @ candidate[1]['Hips'].translation)
        for label,s in [('source',reference[frame]),('fitted',candidate),('direct',direct[frame])]:
            arm=source if label=='source' else target
            visual[f'{frame}_{label}']=np.array([[s[0]@s[1][b.name].translation,
                s[0]@s[1][b.name]@Vector((0,b.length,0))] for b in arm.data.bones])

assert len(new_metrics['object matrix max'])==163
for name in ('object matrix max','Root placement (m)','Hips placement (m)'):
    assert max(new_metrics[name])<1e-5,(name,max(new_metrics[name]))
assert max(new_metrics['wrists anatomical angle (deg)'])<.1
assert baseline_source==action_signature(source)
assert baseline_skin=={m.name:skin_signature(m) for m in parts}
assert baseline_rest=={b.name:tuple(x for row in b.bone.matrix_local for x in row) for b in bones}
scene.frame_set(1)
saved_name=baked.name
target.animation_data.action=fallback
target.animation_data.action_slot=next(slot for slot in fallback.slots if slot.identifier==slot_name)
assert baseline_fallback==action_signature(target)
target.animation_data.action=baked
target.animation_data.action_slot=next(slot for slot in baked.slots if slot.identifier==slot_name)
scene.frame_set(1)
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.overlay.show_overlays=True
    if area.type=='SEQUENCE_EDITOR':
        assert area.spaces.active is not None
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(output),compress=True)
summary={label:{name:dict(median=float(np.median(v)),p95=float(np.percentile(v,95)),maximum=max(v))
                 for name,v in metrics.items() if v}
         for label,metrics in [('direct',old_metrics),('baked',new_metrics)]}
report=dict(input=path.name,scene=scene.name,checked_frames=163,baked_action=saved_name,fallback=fallback.name,
            linked=linked,metrics=summary,source_digest=baseline_source,skin=baseline_skin)
evidence.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
np.savez_compressed(evidence.with_name('rest-aware-samples.npz'),**visual)
print(json.dumps(report,indent=2))
