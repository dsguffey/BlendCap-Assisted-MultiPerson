from math import atan2, degrees
from pathlib import Path
import json
import sys

import bpy
from mathutils import Matrix, Vector

out=Path(sys.argv[sys.argv.index('--')+1])
code=Path(__file__).with_name('rest_aware_bake.py').read_text(encoding='utf-8')
exec(code[code.index('spines = '):code.index('bones=list(target.pose.bones)')])
exec(code[code.index('def angle(a,b):'):code.index('regions=')])

scene=bpy.context.scene
assert scene.name=='VTA - Demo' and scene.frame_current==1
source=next(o for o in scene.objects if o.name.startswith('VTA yellow [') and o.type=='ARMATURE')
fitted=scene.objects['Yellow Y-Bot · fitted StudioFree']
mata={}
matb={}
root_bones={'Root','Hips'}
for bone in fitted.data.bones:
    name=bone.name
    mata[name]=anatomical_frame(source,name).to_quaternion() if name not in root_bones else None
    matb[name]=anatomical_frame(fitted,name).to_quaternion() if name not in root_bones else None


def inherited_offset(b):
    rotation=b.parent.matrix_local.to_quaternion()
    return rotation.inverted() @ (b.head_local-b.parent.head_local)


maximum_alignment=0
geometry_error=0
roots=0
local_translation=0
source_bones=source.data.bones
count=0
for frame in range(1,164):
    scene.frame_set(frame)
    dg=bpy.context.evaluated_depsgraph_get()
    a=source.evaluated_get(dg); b=fitted.evaluated_get(dg)
    assert (a.hide_viewport,a.hide_render)==(b.hide_viewport,b.hide_render)
    assert (b.matrix_world.translation-a.matrix_world.translation).length < 1e-5
    residual={}
    for bone in b.pose.bones:
        name=bone.name
        match=a.pose.bones[name]
        ra, rb=match.matrix.to_quaternion(), bone.matrix.to_quaternion()
        if name in root_bones:
            roots=max(roots,(a.matrix_world@match.head-b.matrix_world@bone.head).length)
            alignment=angle(ra,rb)
            residual[name]=Vector((0,0,0))
        else:
            alignment=angle(ra@mata[name], rb@matb[name])
            local_translation=max(local_translation,match.location.length,bone.location.length)
            residual[name]=(residual[bone.parent.name]+
                            (bone.parent.matrix.to_quaternion()@inherited_offset(bone.bone))-
                            (match.parent.matrix.to_quaternion()@inherited_offset(source_bones[name])))
        geometry_error=max(geometry_error,(bone.head-match.head-residual[name]).length)
        maximum_alignment=max(maximum_alignment,alignment)
        count+=1
assert count==54*163
assert maximum_alignment<.01 and geometry_error<.00002 and roots<.00002
report=dict(checked_bone_frames=count,maximum_anatomical_alignment_degrees=maximum_alignment,
            maximum_error_explaining_positions_from_fitted_rest_offsets_m=geometry_error,
            maximum_root_or_hips_location_error_m=roots,maximum_non_root_hips_local_translation_m=local_translation)
out.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report,indent=2))
