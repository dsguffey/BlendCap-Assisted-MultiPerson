"""Drive the previous offline Action bake with a separate static bind fit."""
from pathlib import Path
import sys, json
import bpy
from mathutils import Vector

args=sys.argv[sys.argv.index('--')+1:]
input_file,output_file,report_file,variant=args
sys.argv=sys.argv[:-1]
path_code=Path(__file__).with_name('rest_aware_bake.py')
bake=path_code.read_text(encoding='utf-8')
stop=bake.index('linked = []')
exec(bake[:stop])
folder=Path(report_file).parent
positions=json.loads((folder/'candidates.json').read_text(encoding='utf-8'))[variant]
prior={b.name:(b.head_local.copy(),b.tail_local.copy(),b.matrix_local.copy()) for b in target.data.bones}
scene.frame_set(1)
for obj in bpy.context.selected_objects:obj.select_set(False)
bpy.context.view_layer.objects.active=target
target.hide_set(False);target.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
edit=target.data.edit_bones
seq=['Spine','Spine1','Spine2','Spine3','Neck']
connected={b.name:b.use_connect for b in edit if b.name in positions or (b.parent and b.parent.name in positions)}
for name in connected:edit[name].use_connect=False
for name,child in zip(seq,seq[1:]):
    b=edit[name]
    head=Vector(positions[name]);tail=Vector(positions[child]) if child in positions else prior[child][0]
    before=(b.tail-b.head).normalized()
    basis=b.z_axis.copy()
    after=(tail-head).normalized()
    assert (tail-head).length>.03
    b.head,b.tail=head,tail
    b.align_roll(before.rotation_difference(after)@basis)
for name,flag in connected.items():
    b=edit[name]
    if flag and (b.head-b.parent.tail).length<1e-6:b.use_connect=True
bpy.ops.object.mode_set(mode='OBJECT')
for b in target.data.bones:
    if b.name not in positions:
        assert (b.head_local-prior[b.name][0]).length<2e-6 and (b.tail_local-prior[b.name][1]).length<2e-6,b.name
        assert max(abs(x-y) for u,v in zip(b.matrix_local,prior[b.name][2]) for x,y in zip(u,v))<2e-6,b.name

# The previous guide hooks store inverse transforms at frame 1 and must be
# rebuilt after a static binding change. The baseline file stays separate.
for col in tuple(scene.collection.children):
    if col.name.startswith('Spine comparison guides'):
        scene.collection.children.unlink(col)
helper=Path(__file__).with_name('prepare_spine_qa.py').read_text(encoding='utf-8')
guide_code=helper[helper.index('links=list'):helper.index('bpy.context.preferences.filepaths')]
workspace=bpy.context.workspace
part=bake[stop:].replace("baked.name='Yellow Y-Bot · rest-aware native bake'", "baked.name='Yellow Y-Bot · anatomical attachment experiment'")
part=part.replace('if frame in (1,38,91,145)', 'if frame in (1,38,54,91,145)')
part=part.replace("bpy.context.preferences.filepaths.save_version=0", "exec(guide_code)\nbpy.context.preferences.filepaths.save_version=0")
exec(part)
