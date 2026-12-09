"""Read latest owner safety copy in fresh factory Blender; never save it."""
import sys,json,math
from pathlib import Path
sys.dont_write_bytecode=True
import bpy
from mathutils import Vector
H=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(H/'owner-before'/'QA.blend'),load_ui=False,use_scripts=False)
scene=bpy.data.scenes['VTA - Wrestling1_altAngle'];bpy.context.window.scene=scene
def mat(x):return [list(r) for r in x]
def prop(x):return {k:str(v)[:1000] for k,v in x.items() if k.startswith('vta')}
rigs=[o for o in scene.objects if o.type=='ARMATURE']
inventory=dict(scene=scene.name,fps=scene.render.fps/scene.render.fps_base,saved_frame=scene.frame_current,objects=[])
for o in rigs:
    a=o.animation_data.action if o.animation_data else None
    inventory['objects'].append(dict(name=o.name,props=prop(o),world=mat(o.matrix_world),hidden=o.hide_get(),hide_viewport=o.hide_viewport,
        bones=[dict(name=b.name,parent=b.parent.name if b.parent else None,length=b.length,rest=mat(b.matrix_local)) for b in o.data.bones],
        action=a.name if a else None,action_props=prop(a) if a else {},action_range=list(a.frame_range) if a else None,
        constraints=[dict(name=c.name,type=c.type,target=c.target.name if getattr(c,'target',None) else None,
                         influence=c.influence,mute=c.mute,axes=[getattr(c,'use_'+x,None) for x in 'xyz']) for c in o.constraints]))
(H/'inventory.json').write_text(json.dumps(inventory,indent=2))
print(json.dumps({k:v for k,v in inventory.items() if k!='objects'}))
for o in inventory['objects']:print(o['name'],o['props'],o['action'],o['action_range'],o['constraints'])
# Sample full source/target body chains, including the unexported source Spine2.
samples={}
for o in rigs:
    if not (o.name.startswith('VTA ') or o.name.startswith('Mixamo')):continue
    o.hide_viewport=False;o.hide_set(False)
    for c in o.constraints:c.mute=True
names=['Hips','Spine','Spine1','Spine2','Spine3','Neck','Head','LeftShoulder','RightShoulder','LeftArm','RightArm','LeftForeArm','RightForeArm','LeftHand','RightHand','LeftUpLeg','RightUpLeg','LeftLeg','RightLeg','LeftFoot','RightFoot']
for f in range(1,164):
    scene.frame_set(f)
    for o in rigs:
        if not (o.name.startswith('VTA ') or o.name.startswith('Mixamo')):continue
        o.hide_viewport=False;o.hide_set(False);o.update_tag()
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    for o in rigs:
        if not (o.name.startswith('VTA ') or o.name.startswith('Mixamo')):continue
        ev=o.evaluated_get(dg);row={}
        for b in ev.pose.bones:
            if b.name.split(':')[-1] not in names:continue
            row[b.name]=dict(world=mat(ev.matrix_world@b.matrix),basis=mat(b.matrix_basis),head=list(ev.matrix_world@b.head),tail=list(ev.matrix_world@b.tail))
        samples.setdefault(o.name,[]).append(dict(frame=f,world=mat(ev.matrix_world),bones=row))
(H/'saved_samples.json').write_text(json.dumps(samples))
print('SAMPLED',[(k,len(v)) for k,v in samples.items()],flush=True)
