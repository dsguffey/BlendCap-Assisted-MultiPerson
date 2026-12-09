from pathlib import Path
import json
import sys
import bpy
import numpy as np

baseline,folder=map(Path,sys.argv[sys.argv.index('--')+1:])
images={}
summary={}
samples=(1,17,38,54,79,91,117,145,163)
torso_groups={'Hips','Spine','Spine1','Spine2','Spine3','Neck','LeftShoulder','RightShoulder'}


def bones(arm):
    return {b.name:(b.parent and b.parent.name,tuple(b.head_local),tuple(b.tail_local),list(map(tuple,b.matrix_local))) for b in arm.data.bones}


def mesh_signature(obj):
    return ([tuple(v.co) for v in obj.data.vertices],[tuple(p.vertices) for p in obj.data.polygons],
            [[(g.group,g.weight) for g in v.groups] for v in obj.data.vertices],
            [m.name for m in obj.data.materials],[(u.name,[tuple(x.vector) for x in u.uv]) for u in obj.data.uv_layers],
            [(m.type,m.object.name) for m in obj.modifiers if m.type=='ARMATURE'])


def fcurve_state(o):
    a=o.animation_data
    return { (c.data_path,c.array_index):[(tuple(k.co),k.interpolation) for k in c.keyframe_points]
        for layer in a.action.layers for strip in layer.strips for bag in strip.channelbags
        if bag.slot==a.action_slot for c in bag.fcurves}


def probe(file,name):
    bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=True,use_scripts=False)
    scene=bpy.context.scene
    assert scene.name=='VTA - Demo' and scene.frame_current==1
    assert bpy.context.workspace.sequencer_scene==scene and scene.render.fps==24
    orig=next(o for o in scene.objects if o.name.startswith('VTA yellow [') and o.type=='ARMATURE')
    target=scene.objects['Yellow Y-Bot · fitted StudioFree']
    white=next(o for o in scene.objects if o.name.startswith('VTA white [') and o.type=='ARMATURE')
    meshes=[scene.objects['Yellow Y-Bot '+n] for n in ('Surface','Joints')]
    state=(bones(orig),bones(target),fcurve_state(orig),fcurve_state(white),[mesh_signature(o) for o in meshes],
           [o.name for o in meshes],[c.name for c in scene.sequence_editor.strips_all])
    edges=[]
    for obj in meshes:
        topo=np.array([tuple(e.vertices) for e in obj.data.edges],int)
        coords=np.array([obj.matrix_world.to_3x3()@v.co for v in obj.data.vertices])
        lengths=np.linalg.norm(coords[topo[:,0]]-coords[topo[:,1]],axis=1)
        affected=np.array([sum(g.weight for g in v.groups if obj.vertex_groups[g.group].name in torso_groups)>.25
                           for v in obj.data.vertices])
        keep=(lengths>.0015) & affected[topo].any(axis=1)
        edges.append((topo[keep],lengths[keep]))
    motion=[]; root_error=0; vis=[]; stretch=[[],[]]
    slots=['Spine','Spine1','Spine2','Spine3','Neck','LeftShoulder','RightShoulder','Head','LeftHand','RightHand']
    for frame in range(1,164):
        scene.frame_set(frame)
        dg=bpy.context.evaluated_depsgraph_get()
        s,t=orig.evaluated_get(dg),target.evaluated_get(dg)
        root_error=max(root_error,*[(s.matrix_world@s.pose.bones[b].head-t.matrix_world@t.pose.bones[b].head).length for b in ('Root','Hips')])
        expected=(s.hide_viewport,s.hide_render)
        vis.append(expected)
        assert expected==(t.hide_viewport,t.hide_render)
        for mesh in meshes:
            e=mesh.evaluated_get(dg)
            assert (e.hide_viewport,e.hide_render)==expected
        motion.append([t.matrix_world@t.pose.bones[n].head for n in slots])
        if frame in samples:
            images[f'{name}_{frame}_pelvis']=np.array(t.matrix_world@t.pose.bones['Hips'].head)
            for i,obj in enumerate(meshes):
                ev=obj.evaluated_get(dg); mesh=ev.to_mesh();mesh.calc_loop_triangles()
                coords=np.array([ev.matrix_world@v.co for v in mesh.vertices]);topo,rest_lengths=edges[i]
                length=np.linalg.norm(coords[topo[:,0]]-coords[topo[:,1]],axis=1)
                ratio=(length/rest_lengths).clip(.00001)
                stretch[i].append(np.maximum(ratio,1/ratio))
                if frame in (1,54,91,145):
                    images[f'{name}_{frame}_{i}_verts']=coords
                    images[f'{name}_{frame}_{i}_faces']=np.array([tri.vertices[:] for tri in mesh.loop_triangles])
                ev.to_mesh_clear()
    assert root_error<1e-5
    dd=np.linalg.norm(np.diff(np.array(motion),n=2,axis=0),axis=-1)*100
    summary[name]={'source_root_and_hips_error_m':root_error,'position_step_change_cm_p95':float(np.percentile(dd,95)),
                   'skin':[dict(region=o.name,edges_per_sample=len(edges[i][0]),p95=float(np.percentile(stretch[i],95)),
                            p99=float(np.percentile(stretch[i],99)),over_2x_percent=float((np.array(stretch[i])>2).mean()*100))
                           for i,o in enumerate(meshes)]}
    return state,vis


before,before_vis=probe(baseline,'baseline')
for name in ('arclength','anchored'):
    after,vis=probe(folder/name/'Demo_Rigging_Attachment_QA.blend',name)
    for i in (0,2,3,4,5,6): assert after[i]==before[i],(name,i)
    assert vis==before_vis
    changed=[n for n in before[1] if before[1][n]!=after[1][n]]
    for node in changed:
        a,b=before[1][node],after[1][node]
        assert a[0]==b[0]
        if node not in ('Spine','Spine1','Spine2','Spine3'):
            assert np.max(np.abs(np.array(a[3])-b[3]))<2e-6,node
    print(name,'verified armature topology, roots, visibility, meshes, weights, UVs, materials and original Actions')
(folder/'qa-validation.json').write_text(json.dumps(summary,indent=2))
np.savez_compressed(folder/'qa-mesh-samples.npz',**images)
print(json.dumps(summary,indent=2))
