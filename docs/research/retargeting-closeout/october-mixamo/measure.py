"""Quantify native evaluated source/target orientation and geometric curvature."""
import json,math
from pathlib import Path
import numpy as np
H=Path(__file__).resolve().parent
D=json.loads((H/'prototype_samples.json').read_text());saved=json.loads((H/'saved_samples.json').read_text())
def rot(m):
    r=np.asarray(m)[:3,:3];u,s,v=np.linalg.svd(r);return u@v
def qr(q):
    w,x,y,z=q
    return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)], [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def angle(a,b):return float(np.degrees(np.arccos(np.clip((np.trace(a.T@b)-1)/2,-1,1))))
def va(a,b):return float(np.degrees(np.arccos(np.clip(np.dot(a,b)/(np.linalg.norm(a)*np.linalg.norm(b)),-1,1))))
def pos(row,n):return np.array(row['bones'][n]['head'])
def curve(row,chain):
    p=np.array([pos(row,n) for n in chain]);v=np.diff(p,axis=0)
    return sum(va(a,b) for a,b in zip(v[:-1],v[1:]))
def torso_metrics(row,source=False,offsets=None):
    names=['Hips','Spine','Spine1','Spine2','Spine3','Neck','Head'] if source else ['hips','spine_lower','spine_middle','chest','neck','head']
    hips,lower,middle,chest,neck,head=(['Hips','Spine','Spine1','Spine3','Neck','Head'] if source else names)
    sh=('LeftArm','RightArm') if source else ('left_upper_arm','right_upper_arm')
    R={k:rot(row['bones'][n]['world']) for k,n in [('hips',hips),('chest',chest),('neck',neck)]}
    if offsets:R={s:r@qr(offsets[s]).T for s,r in R.items()}
    def deformation(a,b):return angle(R[a].T@R[b],REST[a].T@REST[b])
    return dict(orientation_pelvis_chest_deg=angle(R['hips'],R['chest']),orientation_chest_neck_deg=angle(R['chest'],R['neck']),orientation_pelvis_neck_deg=angle(R['hips'],R['neck']),
        rest_relative_pelvis_chest_deg=deformation('hips','chest'),rest_relative_chest_neck_deg=deformation('chest','neck'),rest_relative_pelvis_neck_deg=deformation('hips','neck'),
        geometric_lower_upper_bend_deg=va(pos(row,middle)-pos(row,lower),pos(row,neck)-pos(row,chest)),
        geometric_chest_neck_bend_deg=va(pos(row,neck)-pos(row,chest),pos(row,head)-pos(row,neck)),
        cumulative_geometric_curve_deg=curve(row,names[1:-1]),
        torso_lean_from_up_deg=va(pos(row,neck)-pos(row,hips),np.array([0.,0.,1.])),
        shoulder_relative=(.5*(pos(row,sh[0])+pos(row,sh[1]))-pos(row,hips)).tolist(),head_relative=(pos(row,head)-pos(row,hips)).tolist())
results={}
for color,c in D.items():
    REST={s:rot(c['source_rest'][n]) for s,n in [('hips','Hips'),('chest','Spine3'),('neck','Neck')]}
    source=[torso_metrics(r,True) for r in c['source_full']]
    row=dict(source=source,variants={})
    for label,v in c['variants'].items():
        metrics=[torso_metrics(r,offsets=v['offsets']) for r in v['rows']]
        for i,m in enumerate(metrics):
            for key in ('shoulder','head'):
                m[key+'_error_m']=float(np.linalg.norm(np.array(m[key+'_relative'])-source[i][key+'_relative']))
            for key in ('geometric_lower_upper_bend_deg','geometric_chest_neck_bend_deg','cumulative_geometric_curve_deg'):
                m[key+'_error']=abs(m[key]-source[i][key])
        row['variants'][label]=dict(frames=metrics,means={k:float(np.mean([m[k] for m in metrics])) for k in metrics[0] if not k.endswith('_relative')})
    # Compare saved target action against fresh unchanged production rebake.
    orig=saved[c['target']];mapping=c['variants']['baseline']['mapping'];base=c['variants']['baseline']['rows']
    maxq=0.;maxrel=0.
    for old,new in zip(orig,base):
        for s,n in mapping.items():
            if n not in old['bones']:continue
            maxq=max(maxq,angle(rot(old['bones'][n]['world']),rot(new['bones'][s]['world'])))
    row['saved_vs_rebake_max_orientation_deg']=maxq
    # Pick explicit screenshot frame, later contact, and a neutral posture control.
    neutral=int(np.argmin([m['torso_lean_from_up_deg'] for m in source]))+1
    selected=sorted(set([1,16,93,131,neutral]));row['selected_frames']=selected
    row['selected']={str(f):dict(source=source[f-1],**{lab:v['frames'][f-1] for lab,v in row['variants'].items()}) for f in selected}
    row['middle_chord_improvement_frames']={key:int(sum(b[key]>a[key] for b,a in zip(row['variants']['baseline']['frames'],row['variants']['middle_chord']['frames']))) for key in ('shoulder_error_m','head_error_m')}
    results[color]=row
(H/'measurements.json').write_text(json.dumps(results,indent=2))
for color,r in results.items():
    print(color,'neutral',r['selected_frames'],'saved/rebake angular max',r['saved_vs_rebake_max_orientation_deg'])
    for lab,v in r['variants'].items():print(lab,json.dumps(v['means']))
    for f in [16,93,131]:print('FRAME',f,{lab:{k:round(v['frames'][f-1][k],4) for k in ['head_error_m','shoulder_error_m','geometric_lower_upper_bend_deg','cumulative_geometric_curve_deg']} for lab,v in r['variants'].items()},'source',r['source'][f-1]['geometric_lower_upper_bend_deg'])
