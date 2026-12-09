from pathlib import Path
import sys, json
import bpy
import numpy as np

out = Path(sys.argv[sys.argv.index('--')+1])
scene = bpy.data.scenes['VTA - Demo']
bpy.context.window.scene = scene
rigs = [next(o for o in scene.objects if o.name.startswith('VTA yellow [') and o.type=='ARMATURE'),
        scene.objects['Yellow Y-Bot · fitted StudioFree']]
order = [b.name for b in rigs[0].data.bones]
focus = ['Hips','Spine','Spine1','Spine2','Spine3','Neck','Head','LeftShoulder','RightShoulder','LeftArm','RightArm','LeftForeArm','RightForeArm','LeftHand','RightHand']
spine = focus[:7]
def xyz(v): return tuple(v)
def arr(v): return np.array(v)
def angle(v,w):
    return np.degrees(np.arctan2(np.linalg.norm(np.cross(v,w),axis=-1),np.sum(v*w,axis=-1)))
metadata={}
rist=[]
for o in rigs:
    metadata[o.name]={'parent':o.parent.name if o.parent else None,'action':o.animation_data.action.name,'bones':{}}
    for b in o.data.bones:
        if b.name not in focus:continue
        metadata[o.name]['bones'][b.name]={'parent':b.parent.name if b.parent else None,'head':xyz(b.head_local),'tail':xyz(b.tail_local),
             'length_cm':100*b.length,'connected':b.use_connect,'local axes':arr(b.matrix_local.to_3x3()).tolist(),
             'parent_head_offset':xyz(b.parent.matrix_local.inverted()@b.head_local) if b.parent else None}
    rist.append(np.stack([arr(b.matrix_local) for b in o.data.bones]))

record={k:[] for k in ('heads','tails','world','pose','local')}
for frame in range(1,164):
    scene.frame_set(frame)
    dg=bpy.context.evaluated_depsgraph_get()
    batch={k:[] for k in record}
    for arm in rigs:
        ev=arm.evaluated_get(dg); w=ev.matrix_world.copy()
        batch['world'].append(arr(w))
        for key,extract in [('heads',lambda b:w@b.head),('tails',lambda b:w@b.tail),('pose',lambda b:b.matrix),('local',lambda b:b.matrix_basis)]:
            batch[key].append(np.stack([arr(extract(ev.pose.bones[name])) for name in order]))
    for k in record:record[k].append(batch[k])
record={k:np.array(v) for k,v in record.items()}
np.savez_compressed(out/'motion.npz', names=order, parents=[order.index(b.parent.name) if b.parent else -1 for b in rigs[0].data.bones],rest=np.array(rist),**record)

head=record['heads'][:,:, [order.index(n) for n in focus]]
tail=record['tails'][:,:, [order.index(n) for n in focus]]
glyphs=tail[:,:,:7]-head[:,:,:7]
chords=np.diff(head[:,:,:7],axis=2)
glyph_angle=angle(glyphs[:,0],glyphs[:,1])
chord_angle=angle(chords[:,0],chords[:,1])
bend_glyph=angle(glyphs[:,:,:-1],glyphs[:,:,1:]); bend_chord=angle(chords[:,:,:-1],chords[:,:,1:]);
displacement=np.linalg.norm(head[:,1]-head[:,0],axis=-1)*100
shoulder_angle=angle(head[:,0,7]-head[:,0,8],head[:,1,7]-head[:,1,8])
local=record['local'][:,:,:,:3,:3]
local=np.take(local,[order.index(n) for n in spine],axis=2)
local_cos=(np.sum(local[:,0]*local[:,1],axis=(-1,-2))-1)/2
local_angles=np.degrees(np.arccos(np.clip(local_cos,-1,1)))

def report(matrix,names):
    return {n:{'frame1':float(matrix[0,i]),'frame54':float(matrix[53,i]),'p95':float(np.percentile(matrix[:,i],95)),'max':float(matrix[:,i].max())}for i,n in enumerate(names)}

spaces=[]
for a in bpy.context.screen.areas:
    if a.type=='SEQUENCE_EDITOR':
        s=a.spaces.active
        spaces.append({p.identifier:str(getattr(s,p.identifier,None)) for p in s.bl_rna.properties if any(k in p.identifier for k in ('sync','frame','scene','view_type'))})
strips=[dict(name=s.name,path=str(Path(bpy.path.abspath(s.filepath))),start=s.frame_start,final_start=s.frame_final_start,final_end=s.frame_final_end,fps=s.fps) for s in scene.sequence_editor.strips_all if s.type=='MOVIE']
data={'scene_fps':scene.render.fps/scene.render.fps_base,'spaces':spaces,'strips':strips,'rest':metadata,
      'head_tail_angle_deg':report(glyph_angle,spine),'joint_chord_angle_deg':report(chord_angle,spine[:-1]),
      'adjacent_head_tail_bend_error_deg':report(np.abs(bend_glyph[:,1]-bend_glyph[:,0]),[f'{a}/{b}' for a,b in zip(spine,spine[1:])]),
      'adjacent_joint_bend_error_deg':report(np.abs(bend_chord[:,1]-bend_chord[:,0]),[f'{a}/{b}' for a,b in zip(spine,spine[1:-1])]),
      'head_displacement_cm':report(displacement,focus),'local_euler_basis_angle_deg':report(local_angles,spine),
      'transverse_shoulder_angle_deg':report(shoulder_angle[:,None],['clavicle heads'])}
(out/'measurement.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
for key,v in data.items():
    if key!='rest':print(key,v)
