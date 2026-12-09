from pathlib import Path
import hashlib
import json
import sys
import bpy

before, candidate, report_path = map(Path, sys.argv[sys.argv.index('--')+1:])
report=json.loads(report_path.read_text(encoding='utf-8'))


def action_signature(a):
    contents=[]
    for layer in a.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for curve in bag.fcurves:
                    contents.append((bag.slot.identifier,curve.data_path,curve.array_index,curve.extrapolation,
                        [(tuple(k.co),tuple(k.handle_left),tuple(k.handle_right),k.interpolation)
                         for k in curve.keyframe_points]))
    return hashlib.sha256(repr(contents).encode()).hexdigest()


def skin_signature(obj):
    payload = ([(tuple(v.co),[(g.group,g.weight) for g in v.groups]) for v in obj.data.vertices],
               [tuple(p.vertices) for p in obj.data.polygons],
               [(uv.name,[tuple(entry.vector) for entry in uv.uv]) for uv in obj.data.uv_layers],
               [m.name for m in obj.data.materials],[v.name for v in obj.vertex_groups])
    return hashlib.sha256(repr(payload).encode()).hexdigest()


def baseline(path):
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    scene=bpy.data.scenes['VTA - Demo']
    bpy.context.window.scene=scene
    source=next(o for o in scene.objects if o.name.startswith('VTA yellow [') and o.type=='ARMATURE')
    target=bpy.data.objects['Yellow Y-Bot · fitted StudioFree']
    white=next(o for o in scene.objects if o.name.startswith('VTA white [') and o.type=='ARMATURE')
    backup=source.get('vta_camera_rotation_backup')
    clips=[(s.name,s.frame_final_start,s.frame_final_end,s.frame_start,Path(bpy.path.abspath(s.filepath)).resolve())
           for s in scene.sequence_editor.strips_all if s.type=='MOVIE']
    assert clips and all(x[-1].is_file() for x in clips), clips
    actions={name:action_signature(action) for name,action in {'native yellow':source.animation_data.action,
                   'native white':white.animation_data.action,'camera backup':backup,'fallback':bpy.data.actions[report['fallback']]}.items()}
    rest=[(bone.name,bone.parent.name if bone.parent else None,tuple(bone.head_local),tuple(bone.tail_local),
           tuple(v for row in bone.matrix_local for v in row),target.pose.bones[bone.name].rotation_mode) for bone in target.data.bones]
    skins={name:skin_signature(bpy.data.objects[name]) for name in report['skin']}
    return scene,source,target,(clips,actions,rest,skins),[entry[0] for entry in clips]


_,_,_,initial,_=baseline(before)
scene,source,target,saved,clips=baseline(candidate)
assert initial==saved
assert saved[-1]==report['skin']
assert all(name in scene.objects for name in [target.name,*report['skin']])
anim=target.animation_data
current=anim.action
fallback=bpy.data.actions[report['fallback']]
assert current.name==report['baked_action'] and fallback.use_fake_user
assert anim.action_slot.identifier==source.animation_data.action_slot.identifier
check=[]
for frame in (1,38,91,145,163):
    scene.frame_set(frame)
    dg=bpy.context.evaluated_depsgraph_get()
    s=source.evaluated_get(dg)
    t=target.evaluated_get(dg)
    assert all((s.matrix_world@s.pose.bones[n].head-t.matrix_world@t.pose.bones[n].head).length<1e-5
               for n in ('Root','Hips'))
    assert (s.hide_viewport,s.hide_render)==(t.hide_viewport,t.hide_render)
    for name in report['skin']:
        assert (bpy.data.objects[name].hide_viewport,bpy.data.objects[name].hide_render)==(s.hide_viewport,s.hide_render)
    check.append(tuple(t.pose.bones['RightHand'].head))
anim.action=fallback
anim.action_slot=next(slot for slot in fallback.slots if slot.identifier==source.animation_data.action_slot.identifier)
scene.frame_set(1)
original=target.evaluated_get(bpy.context.evaluated_depsgraph_get()).pose.bones['RightHand'].head
assert (original-target.pose.bones['RightHand'].head).length <1e-5
assert sum((x-y)**2 for x,y in zip(original,check[0]))>.001
print('Reopened baked file. Native Yellow, White, camera backup, fallback curves, fitted rest, weights, UVs, mesh vertices and materials are unchanged.')
print('Synchronized media:',clips,'| Root, pelvis and visibility passed on representative saved frames.')
