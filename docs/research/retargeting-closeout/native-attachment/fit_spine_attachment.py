"""Static landmark fit with a fixed semantic map. No Blender state or animation writes."""
from pathlib import Path
import json
import numpy as np
from scipy.spatial.transform import Rotation

kit=Path(__file__).parent
out=kit/'attachment-study'
data=np.load(kit/'spine-study'/'motion.npz')
names=list(data['names']); ids={n:i for i,n in enumerate(names)}
parents=data['parents']; source,target=data['rest'].astype(float)
chain=['Hips','Spine','Spine1','Spine2','Spine3','Neck']
upper=['LeftShoulder','RightShoulder']; hips=['LeftUpLeg','RightUpLeg']
source_heads={n:source[i,:3,3] for n,i in ids.items()}
original_heads={n:target[i,:3,3] for n,i in ids.items()}
donor={n:np.asarray(v) for n,v in json.loads((out/'donor_landmarks.json').read_text()).items()}


def unit(v): return v/np.linalg.norm(v,axis=-1,keepdims=True)


def angle(a,b): return np.degrees(np.arctan2(np.linalg.norm(np.cross(a,b),axis=-1),np.sum(a*b,axis=-1)))


def anatomy_frame(p):
    lateral=unit(p[hips[0]]-p[hips[1]])
    up=p['Neck']-p['Hips'];up=unit(up-lateral*np.dot(up,lateral))
    return np.column_stack([lateral,np.cross(up,lateral),up])


def arclength(polyline): return np.r_[0.,np.cumsum(np.linalg.norm(np.diff(polyline,axis=0),axis=1))]


def shoulder_station(polyline, stations, marks):
    center=(marks[upper[0]]+marks[upper[1]])/2
    # Restrict chest projection to the upper torso so a crouched or unusually
    # shaped bind pose cannot project the shoulder onto a lower segment.
    d=np.diff(polyline,axis=0)
    t=np.clip(np.sum((center-polyline[:-1])*d,axis=1)/np.sum(d*d,axis=1),0,1)
    errors=np.linalg.norm(polyline[:-1]+d*t[:,None]-center,axis=1)
    errors[stations[1:]<.55*stations[-1]]=np.inf
    i=np.argmin(errors)
    return stations[i]+t[i]*(stations[i+1]-stations[i])


def distribute(reference, marks, donor_order, method):
    native=np.stack([reference[n] for n in chain]);s=arclength(native)
    point=marks['Hips'];end=marks['Neck']
    scale=np.linalg.norm(end-point)/np.linalg.norm(native[-1]-native[0])
    first=point+anatomy_frame(marks)@anatomy_frame(reference).T@(native[1]-native[0])*scale
    if method=='pelvis only':return {'Spine':first}
    donor_points=[marks[n] for n in donor_order[1:]]
    # Start from the transferred low-spine landmark and retain the rest shape
    # supplied by the artist. Ignore donor samples behind the new first level.
    up=anatomy_frame(marks)[:,2]
    track=np.stack([point,first,*[p for p in donor_points if np.dot(p-first,up)>.0001]])
    station=arclength(track)
    wanted=station[1]+(s-s[1])/(s[-1]-s[1])*(station[-1]-station[1])
    if method=='landmarks + clavicles':
        native_offset=shoulder_station(native,s,reference)-s[-2]
        wanted[-2]=np.clip(shoulder_station(track,station,marks)-native_offset*station[-1]/s[-1],
                          wanted[-3]+.40*(wanted[-2]-wanted[-3]),station[-1]-.025*station[-1])
    proposed=np.column_stack([np.interp(wanted[1:-1],station,track[:,k]) for k in range(3)])
    return dict(zip(chain[1:-1],proposed))


def rest_edit(rest, changes):
    changed=rest.copy()
    for n,p in changes.items():changed[ids[n],:3,3]=p
    for n,child in zip(chain[1:-1],chain[2:]):
        i=ids[n]
        v=rest[i,:3,1];w=unit(changed[ids[child],:3,3]-changed[i,:3,3]);cross=np.cross(v,w)
        if np.linalg.norm(cross)>1e-9:
            correction=Rotation.from_rotvec(unit(cross)*np.deg2rad(angle(v,w))).as_matrix()
            changed[i,:3,:3]=correction@rest[i,:3,:3]
    return changed


def pose_heads(rest, motion):
    orig=motion[:,:,:3,3]; rotations=motion[:,:,:3,:3]; heads=np.zeros_like(orig)
    for i,p in enumerate(parents):
        if names[i] in ('Root','Hips'):heads[:,i]=orig[:,i];continue
        offset=np.linalg.solve(rest[p,:3,:3],rest[i,:3,3]-rest[p,:3,3])
        heads[:,i]=heads[:,p]+rotations[:,p]@offset
    return heads


src_pose=data['pose'][:,0].astype(float)
dst_pose=data['pose'][:,1].astype(float)


def summarize(rest, motion):
    anatomical=rest[:, :3,3]; points=pose_heads(rest,motion)
    lows=[ids[n] for n in ('Hips','Spine')]; a,b=np.diff(anatomical[lows],axis=0)[0],np.diff(source[lows,:3,3],axis=0)[0]
    s=anatomical[[ids[n] for n in chain]]
    chord=unit(s[-1]-s[-2]); clav=anatomical[[ids[n] for n in upper]].mean(0)
    m={'low_rest_angle_deg':float(angle(a,b)),'low_rest_span_cm':100*float(np.linalg.norm(a)),
       'clavicle_projection_cm':100*float(np.dot(clav-s[-2],chord)),'chain_lengths_cm':list(100*np.linalg.norm(np.diff(s,axis=0),axis=1))}
    for label,chosen in [('clavicle',upper),('head',['Head']),('wrists',['LeftHand','RightHand']),('vertical torso',['Spine','Spine1','Spine2','Spine3','Neck'])]:
        joint_ids=[ids[n] for n in chosen]
        distance=np.linalg.norm(points[:,joint_ids]-src_pose[:,:,:3,3][:,joint_ids],axis=-1)*100
        m[label+'_cm_p95']=float(np.percentile(distance,95))
        m[label+'_cm_frame1_54']=distance[[0,53]].tolist()
    pp=points[:,[ids[n] for n in chain]]
    ss=src_pose[:,:,:3,3][:,[ids[n] for n in chain]]
    dd=np.diff(pp,axis=1); ds=np.diff(ss,axis=1)
    m['spine_bend_error_deg_p95']=float(np.percentile(abs(angle(dd[:,1:-1],dd[:,2:])-angle(ds[:,1:-1],ds[:,2:])),95))
    return m


variants={}
for method in ('pelvis only','proportional landmarks','landmarks + clavicles'):
    c=distribute(source_heads,donor,['Hips','Spine','Spine1','Spine2','Neck'],method)
    variants[method]={n:v.tolist() for n,v in c.items()}
result={'Y-Bot':{'baseline':summarize(target,dst_pose)}}
result['Y-Bot'].update({n:summarize(rest_edit(target,c),dst_pose) for n,c in variants.items()})
native_check=distribute(source_heads,source_heads,chain,'landmarks + clavicles')
identity=max(np.linalg.norm(v-source_heads[n]) for n,v in native_check.items())
assert identity<1e-6
result['unchanged native maximum landmark change m']=identity
for label,proportions in [('wide, long torso',(1.23,1.30,1.18)),('short, deep torso',(.90,1.45,.79))]:
    scale=np.asarray(proportions)
    pivot=target[ids['Hips'],:3,3]
    marks={n:pivot+scale*(v-pivot) for n,v in donor.items()}
    art=target.copy();art[:,:3,3]=pivot+scale*(target[:,:3,3]-pivot)
    fit=distribute(source_heads,marks,['Hips','Spine','Spine1','Spine2','Neck'],'landmarks + clavicles')
    posed=rest_edit(art,fit)
    result[label]={'baseline':summarize(art,dst_pose),'candidate':summarize(posed,dst_pose)}
(out/'candidates.json').write_text(json.dumps(variants,indent=2),encoding='utf8')
(out/'simulation.json').write_text(json.dumps(result,indent=2),encoding='utf8')
for model,variants in result.items():
    if not isinstance(variants,dict): print(model,variants);continue
    for name,row in variants.items():
        print(model,name,{k:round(v,2) for k,v in row.items() if isinstance(v,float)})
