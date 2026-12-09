from pathlib import Path
import json
import numpy as np
from scipy.spatial.transform import Rotation

folder=Path(__file__).parent/'spine-study'
data=np.load(folder/'motion.npz')
names=list(data['names']); parent=data['parents']; j={name:i for i,name in enumerate(names)}
root=j['Root']; hips=j['Hips']; chest=j['Spine3']; neck=j['Neck']
source_rest=data['rest'][0].astype(float)
source_pose=data['pose'][:,0].astype(float)
fitted_rest=data['rest'][1].astype(float)
baseline=data['pose'][:,1].astype(float)
chains=['Hips','Spine','Spine1','Spine2','Spine3','Neck','Head']
chain_ids=[j[n] for n in chains]
left,right=j['LeftShoulder'],j['RightShoulder']
wrists=[j['LeftHand'],j['RightHand']]


def norm(x):
    return x / np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-12)


def angles(a,b):
    return np.degrees(np.arctan2(np.linalg.norm(np.cross(a,b),axis=-1),np.sum(a*b,axis=-1)))


def from_rot(a):
    shape=a.shape[:-1];return Rotation.from_rotvec(a.reshape(-1,3)).as_matrix().reshape(*shape,3,3)


def change_axis(a,b):
    return from_rot(norm(np.cross(a,b))*np.deg2rad(angles(a,b))[...,None])


def solve_geometry(rest, rotations):
    native_positions=source_pose[:,:,:3,3]
    positions=np.zeros_like(native_positions);positions[:,[root,hips]]=native_positions[:,[root,hips]]
    for index,p in enumerate(parent):
        if index in (root,hips):continue
        offset=np.linalg.solve(rest[p,:3,:3],rest[index,:3,3]-rest[p,:3,3])
        positions[:,index]=positions[:,p]+rotations[:,p]@offset
    return positions


def twist_against_clavicles(rest, rotations, positions):
    # Signed sweep about the actual chest chord. This is fixed in the common
    # rest geometry when the clavicles share a parent; no temporal processing.
    primary=norm(positions[:,neck]-positions[:,chest])
    candidate=positions[:,left]-positions[:,right]; reference=source_pose[:,left,:3,3]-source_pose[:,right,:3,3]
    a=norm(candidate-np.sum(candidate*primary,axis=1)[:,None]*primary)
    b=norm(reference-np.sum(reference*primary,axis=1)[:,None]*primary)
    theta=np.arctan2(np.sum(primary*np.cross(a,b),axis=1),np.sum(a*b,axis=1))
    answer=rotations.copy();answer[:,chest]=from_rot(primary*theta[:,None])@answer[:,chest]
    return answer,solve_geometry(rest,answer),np.degrees(theta)


def measure(positions,rot,rest):
    s=source_pose[:,:,:3,3]
    chords=np.diff(positions[:,chain_ids],axis=1); canonical=np.diff(s[:,chain_ids],axis=1)
    bend=angles(chords[:,:-1],chords[:,1:]); native_bend=angles(canonical[:,:-1],canonical[:,1:])
    delta=positions-s
    chest_vec=norm(positions[:,left]-positions[:,right]);source_vec=norm(s[:,left]-s[:,right]);
    target_grads=np.diff(rot[:,chest],axis=0);source_grads=np.diff(source_pose[:,chest,:3,:3],axis=0)
    return {'actual_chord_error_deg_p95':np.percentile(angles(chords[:,1:],canonical[:,1:]),95),
            'adjacent_bend_error_deg_p95':np.percentile(abs(bend[:,1:]-native_bend[:,1:]),95),
            'chest_display_axis_error_deg_p95':np.percentile(angles(rot[:,chest,:,1],source_pose[:,chest,:3,1]),95),
            'clavicle_line_angle_deg_p95':np.percentile(angles(chest_vec,source_vec),95),
            'clavicle_head_cm_p95':100*np.percentile(np.linalg.norm(delta[:,[left,right]],axis=-1),95),
            'wrist_cm_p95':100*np.percentile(np.linalg.norm(delta[:,wrists],axis=-1),95),
            'head_cm_p95':100*np.percentile(np.linalg.norm(delta[:,j['Head']],axis=-1),95),
            'clavicle_line_frames1_54_deg':angles(chest_vec,source_vec)[[0,53]].tolist(),
            'max_extra_chest_rotation_step_frobenius':np.max(np.abs(np.linalg.norm(target_grads,axis=(1,2))-np.linalg.norm(source_grads,axis=(1,2))))}


def comparison(rest,rot,p):
    twist,p_twist,theta=twist_against_clavicles(rest,rot,p)
    glyph=rot.copy()
    glyph[:,chest]=change_axis(rot[:,chest,:,1],source_pose[:,chest,:3,1])@rot[:,chest]
    return {'baseline':measure(p,rot,rest),'fit transverse clavicle axis':{
                **measure(p_twist,twist,rest),'applied_twist_p95_deg':np.percentile(abs(theta),95)},
            'align literal Spine3 tail':measure(solve_geometry(rest,glyph),glyph,rest)}


def synthetic(taller=False, rotated=False):
    rest=source_rest.copy()
    if taller:
        factors=dict(zip(chain_ids,[1,1.15,.85,1.30,1.2,1.12,1]))
        for index,p in enumerate(parent):
            if p<0:continue
            offset=source_rest[index,:3,3]-source_rest[p,:3,3]
            rest[index,:3,3]=rest[p,:3,3]+offset*factors.get(index,1)
    if rotated:
        pivot=rest[chest,:3,3].copy();axis=norm(rest[neck,:3,3]-pivot)
        swing=from_rot(axis*np.deg2rad(22))
        moved={left,right}
        for name in range(len(names)):
            if name in moved or parent[name] in moved:
                moved.add(name)
                rest[name,:3,3]=pivot+swing@(rest[name,:3,3]-pivot)
                rest[name,:3,:3]=swing@rest[name,:3,:3]
    return rest


results={'saved Y-Bot':comparison(fitted_rest,baseline[:,:,:3,:3],baseline[:,:,:3,3])}
for name,rest in [('unchanged native',source_rest),('proportion changes',synthetic(taller=True)),
                  ('altered shoulder attachment angle',synthetic(taller=True,rotated=True))]:
    rot=source_pose[:,:,:3,:3]
    results[name]=comparison(rest,rot,solve_geometry(rest,rot))
(folder/'experiments.json').write_text(json.dumps(results,indent=2)+'\n',encoding='utf-8')
for name, cases in results.items():
    for method, result in cases.items():
        print(name,method, {k:round(v,4) for k,v in result.items() if isinstance(v,(float,np.floating))})
