"""Fresh-process graph, constraint and prototype regression assertions."""
import json,math,sys
from pathlib import Path
sys.dont_write_bytecode=True
import bpy
from mathutils import Matrix,Vector
H=Path(__file__).resolve().parent
D=json.loads((H/'prototype_samples.json').read_text())
checks=[]
def check(name,yes):
    assert yes,name
    checks.append(name)
def ang(a,b):
    q=a.to_quaternion().normalized().rotation_difference(b.to_quaternion().normalized())
    return math.degrees(2*math.atan2(Vector((q.x,q.y,q.z)).length,abs(q.w)))
bpy.ops.wm.open_mainfile(filepath=str(H/'prototype-diagnostic.blend'),load_ui=False,use_scripts=False)
scene=bpy.data.scenes['VTA - Wrestling1_altAngle'];bpy.context.window.scene=scene
stats={}
for color,c in D.items():
    owner=scene.objects[c['target']];base=c['variants']['baseline'];candidate=c['variants']['middle_chord']
    o=scene.objects[candidate['object']];o.hide_viewport=False;o.hide_set(False)
    check(color+' bind matrices and bone lengths unchanged',all(max(abs(x-y) for a,z in zip(o.data.bones[b.name].matrix_local,b.matrix_local) for x,y in zip(a,z))<1e-6 and abs(o.data.bones[b.name].length-b.length)<1e-6 for b in owner.data.bones))
    scene.frame_set(0);o.hide_set(False);bpy.context.view_layer.update();ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    check(color+' frame zero original placement',max(abs(a-b) for ar,br in zip(ev.matrix_world,Matrix(candidate['import_world'])) for a,b in zip(ar,br))<1e-4)
    check(color+' frame zero neutral body',max(abs(a-b) for pb in ev.pose.bones for ar,br in zip(pb.matrix,pb.bone.matrix_local) for a,b in zip(ar,br))<1e-4)
    maxq=maxp=0.;newflips=[];maxrest=0.;fresh=0.
    limbs=[s for s in base['mapping'] if s.startswith(('left_','right_'))]
    legs=[s for s in limbs if any(z in s for z in ('thigh','shin','foot','toe'))]
    for i,(br,cr) in enumerate(zip(base['rows'],candidate['rows'])):
        for s in limbs:maxq=max(maxq,ang(Matrix(br['bones'][s]['world']),Matrix(cr['bones'][s]['world'])))
        for s in legs:maxp=max(maxp,(Vector(br['bones'][s]['head'])-Vector(cr['bones'][s]['head'])).length)
        if i:
            for s in base['mapping']:
                oldstep=ang(Matrix(base['rows'][i-1]['bones'][s]['world']),Matrix(br['bones'][s]['world']))
                newstep=ang(Matrix(candidate['rows'][i-1]['bones'][s]['world']),Matrix(cr['bones'][s]['world']))
                if oldstep<90 and newstep>=90:newflips.append((i+1,s,oldstep,newstep))
    check(color+' limb world rotations retained',maxq<.002)
    check(color+' leg placements retained',maxp<2e-5)
    check(color+' no additional >90-degree jumps',not newflips)
    for f in [1,16,87,93,131,163]:
        scene.frame_set(f);o.hide_set(False);bpy.context.view_layer.update();ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
        for s,n in candidate['mapping'].items():
            expected=Matrix(candidate['rows'][f-1]['bones'][s]['world']);got=ev.matrix_world@ev.pose.bones[n].matrix
            fresh=max(fresh,max(abs(a-b) for ar,br in zip(expected,got) for a,b in zip(ar,br)))
    check(color+' fresh reopen samples match',fresh<2e-5)
    # Object Copy Location can translate, but cannot change relative skeletal shape.
    constraint_error=constraint_q=0.
    for f in [1,16,87,93,131]:
        rows=[]
        for mute in [False,True]:
            for con in owner.constraints:con.mute=mute
            scene.frame_set(f);owner.hide_viewport=False;owner.hide_set(False);owner.update_tag();bpy.context.view_layer.update();e=owner.evaluated_get(bpy.context.evaluated_depsgraph_get())
            mats={s:e.matrix_world@e.pose.bones[n].matrix for s,n in base['mapping'].items()};rows.append(mats)
        for s in rows[0]:
            a,b=rows
            constraint_error=max(constraint_error,((a[s].translation-a['hips'].translation)-(b[s].translation-b['hips'].translation)).length)
            constraint_q=max(constraint_q,ang(a[s],b[s]))
    check(color+' owner constraint does not change shape',constraint_error<2e-5 and constraint_q<.002)
    stats[color]=dict(limb_rotation_delta_deg=maxq,leg_position_delta_m=maxp,new_over_90_jumps=newflips,fresh_reopen_matrix_error=fresh,
                      constraint_relative_position_delta_m=constraint_error,constraint_orientation_delta_deg=constraint_q)
result=dict(assertions_passed=len(checks),assertions=checks,stats=stats)
(H/'native_validation.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2),flush=True)
