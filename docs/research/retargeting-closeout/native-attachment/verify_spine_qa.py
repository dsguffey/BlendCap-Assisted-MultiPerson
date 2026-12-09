import hashlib
from pathlib import Path
import sys
from array import array

import bpy

out=Path(sys.argv[sys.argv.index('--')+1])


def floats(seq, prop, width):
    buf=array('f',[0.0]) * (width*len(seq))
    seq.foreach_get(prop,buf)
    return hashlib.sha256(buf).hexdigest()


def signature(path,qa):
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=True,use_scripts=False)
    scene=bpy.context.scene
    assert scene.name=='VTA - Demo'
    if qa:
        assert scene.frame_current==1 and bpy.context.workspace.sequencer_scene==scene and scene.render.fps==24
    source=next(o for o in scene.objects if o.name.startswith('VTA yellow [') and o.type=='ARMATURE')
    target=scene.objects['Yellow Y-Bot · fitted StudioFree']
    meshes=[scene.objects['Yellow Y-Bot '+n] for n in ('Surface','Joints')]
    rig_states=[]
    sample_mesh=[]
    actions={}
    detail={}
    for arm in (source,target):
        detail[arm.name]=[(b.name,tuple(b.head_local),tuple(b.tail_local),tuple(tuple(row) for row in b.matrix_local)) for b in arm.data.bones]
        for a in (arm.animation_data.action,source['vta_camera_rotation_backup'],bpy.data.actions.get('Yellow Y-Bot · native Action direct reuse')):
            if a and a.name not in actions:
                actions[a.name]=[(fc.data_path,fc.array_index,[(tuple(k.co),k.interpolation) for k in fc.keyframe_points])
                    for layer in a.layers for strip in layer.strips for bag in strip.channelbags for fc in bag.fcurves]
    for mesh in meshes:
        detail[mesh.name]=(floats(mesh.data.vertices,'co',3),list(mesh.data.materials.keys()),
            [floats(u.uv,'vector',2) for u in mesh.data.uv_layers],
            [[(z.group,z.weight) for z in v.groups] for v in mesh.data.vertices])
    for frame in range(1,164):
        scene.frame_set(frame)
        dg=bpy.context.evaluated_depsgraph_get()
        for obj in (source,target):
            ev=obj.evaluated_get(dg)
            rig_states.append((ev.hide_viewport,ev.hide_render,tuple(tuple(row) for row in ev.matrix_world),
                [tuple(tuple(row) for row in b.matrix) for b in ev.pose.bones]))
        if frame in (1,54,91,145,163):
            for obj in meshes:
                ev=obj.evaluated_get(dg)
                sample_mesh.append(floats(ev.data.vertices,'co',3))
    return actions,detail,rig_states,sample_mesh


assert signature(out/'baseline.blend',False)==signature(out/'Demo_Rigging_Spine_QA.blend',True)
print('Reopened QA file: every evaluated source/fitted pose matrix and visible flag across 163 frames is identical to baseline.')
print('Verified original and fallback Actions, fitted rest geometry, weights, UVs, and material slots. Deformed mesh vertices match on five sampled frames.')
