"""Mixamo torso investigation on disposable objects; no production edits/saves."""
import copy,hashlib,importlib,importlib.util,json,math,sys
from pathlib import Path
sys.dont_write_bytecode=True
import bpy
from mathutils import Matrix,Vector
H=Path(__file__).resolve().parent;ROOT=H.parents[2]
sys.path[:0]=[str(ROOT),str(ROOT.parent/'Video-to-Animation')]
import vta_core
spec=importlib.util.spec_from_file_location('spine_research_addon',ROOT/'__init__.py',submodule_search_locations=[str(ROOT)])
addon=importlib.util.module_from_spec(spec);sys.modules[spec.name]=addon;spec.loader.exec_module(addon)
rt=importlib.import_module(spec.name+'.blendcap.vta_retarget')
bpy.types.Scene.blendcap_retarget_source_prefix=bpy.props.StringProperty(default='')
bpy.types.Scene.blendcap_retarget_namespace_strip=bpy.props.StringProperty(default='')
bpy.ops.wm.open_mainfile(filepath=str(H/'owner-before/QA.blend'),load_ui=False,use_scripts=False)
scene=bpy.data.scenes['VTA - Wrestling1_altAngle'];bpy.context.window.scene=scene
source_names=['Hips','Spine','Spine1','Spine2','Spine3','Neck','Head','LeftArm','RightArm','LeftHand','RightHand','LeftFoot','RightFoot']
def mat(m):return [list(r) for r in m]
def consume(g):
    while True:
        try:next(g)
        except StopIteration as e:return e.value
def angle(a,b):
    q=a.rotation_difference(b);return math.degrees(2*math.atan2(Vector((q.x,q.y,q.z)).length,abs(q.w)))
def va(a,b):return math.degrees(a.angle(b)) if min(a.length,b.length)>1e-9 else 0.
def sample(obj,mapping):
    rows=[]
    for f in range(1,164):
        scene.frame_set(f);obj.hide_viewport=False;obj.hide_set(False);obj.update_tag();bpy.context.view_layer.update()
        ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
        rows.append(dict(frame=f,world=mat(ev.matrix_world),bones={s:dict(world=mat(ev.matrix_world@ev.pose.bones[n].matrix),basis=mat(ev.pose.bones[n].matrix_basis),
                          head=list(ev.matrix_world@ev.pose.bones[n].head),tail=list(ev.matrix_world@ev.pose.bones[n].tail)) for s,n in mapping.items()}))
    return rows
all_results={};all_motions={};saved=json.loads((H/'saved_samples.json').read_text())
for color,target_name in [('white','Mixamo 2'),('yellow','Mixamo 1')]:
    source=next(o for o in scene.objects if o.name.startswith('VTA '+color+' '));owner=scene.objects[target_name]
    source_fp=rt.action_fingerprint(source)
    rest,ss=consume(rt.capture_motion(source,vta_core.retarget_source_bindings(include_fingers=True),1,163,preserve=(owner,)))
    motion=vta_core.normalize_retarget_motion(character_id=source['vta_character_id'],source_id=source['vta_source_id'],fps=24,rest=rest,samples=ss)
    all_motions[color]=motion
    # Full source includes Spine2, which is not a semantic DTO joint.
    source_rows=sample(source,{n:n for n in source_names})
    source_rest={n:source.matrix_world@source.data.bones[n].matrix_local for n in source_names}
    variants={'baseline':motion}
    for label,changed in [('middle_chord',['spine_middle']),('torso_chords',['spine_lower','spine_middle','chest','neck'])]:
        candidate=copy.deepcopy(motion);J={j['id']:j for j in candidate['joints']}
        for s in changed:
            end=rt.ENDPOINTS[s]
            chord=Matrix(J[end]['rest']).translation-Matrix(J[s]['rest']).translation
            J[s]['direction']=list(chord)
            local=Matrix(J[s]['rest']).to_quaternion().inverted()@chord
            for row in candidate['samples']:
                a=Matrix(row['poses'][s]);b=Matrix(row['poses'][end]);q=a.to_quaternion().normalized()
                swing=(q@local).rotation_difference(b.translation-a.translation)
                row['poses'][s]=mat(Matrix.LocRotScale(a.translation,swing@q,(1,1,1)))
        candidate['provenance']['research_variant']=label
        candidate['provenance']['digest']=hashlib.sha256(json.dumps(candidate,sort_keys=True).encode()).hexdigest()
        variants[label]=candidate
    result=dict(source=source.name,target=owner.name,source_full=source_rows,source_rest={s:mat(v) for s,v in source_rest.items()},variants={})
    for label,current in variants.items():
        target=owner.copy();target.data=owner.data.copy();scene.collection.objects.link(target);target.name='Diagnostic '+color+' '+label
        target.constraints.clear();target.hide_viewport=False;target.hide_set(False)
        scene.frame_set(scene.frame_current);target.update_tag();bpy.context.view_layer.update()
        job=rt.RetargetJob(scene,target,current)
        consume(job.steps())
        rows=sample(target,job.mapping)
        result['variants'][label]=dict(object=target.name,rows=rows,mapping=job.mapping,offsets={s:list(q) for s,q in job.offsets.items()},
            rest={s:mat(m) for s,m in job.rest.items()},import_world=mat(job.import_world),aligned_world=mat(job.aligned_world),
            frame_world={f:mat(m) for f,m in job.frame_world.items()},action=target.animation_data.action.name)
        target.hide_set(True)
        print('BAKED',color,label,len(rows),flush=True)
    assert rt.action_fingerprint(source)==source_fp,'Source Action changed'
    all_results[color]=result
(H/'motions.json').write_text(json.dumps(all_motions))
(H/'prototype_samples.json').write_text(json.dumps(all_results))
# Diagnostic only; no VTA observer registered; no owner or companion paths written.
scene.frame_set(16)
bpy.ops.wm.save_as_mainfile(filepath=str(H/'prototype-diagnostic.blend'),copy=True)
print('PROTOTYPES COMPLETE',flush=True)
