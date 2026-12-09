from pathlib import Path
import sys, json
import bpy
import numpy as np

folder=Path(sys.argv[sys.argv.index('--')+1]);scene=bpy.context.scene
native=next(o for o in scene.objects if o.name.startswith('VTA yellow [') and o.type=='ARMATURE')
target=scene.objects['Yellow Y-Bot · fitted StudioFree']
donor=scene.objects['Y-Bot Yellow']
names=['Hips','Spine','Spine1','Spine2','Neck','Head','LeftShoulder','RightShoulder','LeftArm','RightArm','LeftUpLeg','RightUpLeg']
from mathutils import Vector
offset=target.data.bones['Hips'].head_local-donor.matrix_world@donor.data.bones['mixamorig:Hips'].head_local
landmarks={n:list(offset+donor.matrix_world@donor.data.bones['mixamorig:'+n].head_local) for n in names}
fitted={n:list(target.data.bones[n].head_local) for n in names}
assert max((Vector(landmarks[n])-Vector(fitted[n])).length for n in names)<.001
mesh=scene.objects['Yellow Y-Bot Surface']; world=mesh.matrix_parent_inverse@mesh.matrix_basis
vertices=np.array([world@v.co for v in mesh.data.vertices])
orig=scene.objects['Alpha_Surface']; names_b=[g.name.split(':')[-1] for g in orig.vertex_groups]
dominant=[names_b[max(v.groups,key=lambda g:g.weight).group] if v.groups else '' for v in orig.data.vertices]
np.savez_compressed(folder/'donor_mesh.npz',vertices=vertices,dominant=dominant)
(folder/'donor_landmarks.json').write_text(json.dumps(landmarks,indent=2))
print(json.dumps(dict(offset=list(offset),max_preserved_donor_m=max((Vector(landmarks[n])-Vector(fitted[n])).length for n in names),donor=landmarks),indent=2))
