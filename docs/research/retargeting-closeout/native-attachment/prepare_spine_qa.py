from pathlib import Path
import hashlib
import json
import sys

import bpy
from mathutils import Vector

out=Path(sys.argv[sys.argv.index('--')+1])
scene=bpy.data.scenes['VTA - Demo']
window=bpy.context.window
window.scene=scene
workspace=window.workspace
source=next(o for o in scene.objects if o.name.startswith('VTA yellow [') and o.type=='ARMATURE')
target=scene.objects['Yellow Y-Bot · fitted StudioFree']
movie=next(s for s in scene.sequence_editor.strips_all if s.type=='MOVIE')
movie_path=Path(bpy.path.abspath(movie.filepath))
assert movie_path.is_file() and abs(movie.fps-24)<.001
old_scene=workspace.sequencer_scene.name if workspace.sequencer_scene else None
old_fps=scene.render.fps/scene.render.fps_base
workspace.sequencer_scene=scene
scene.render.fps=24
scene.render.fps_base=1.0
scene.frame_set(1)

links=list(zip(('Hips','Spine','Spine1','Spine2','Spine3','Neck'),('Spine','Spine1','Spine2','Spine3','Neck','Head')))
links.extend([('Spine3','LeftShoulder'),('Spine3','RightShoulder'),('LeftShoulder','LeftArm'),('RightShoulder','RightArm')])
guides=bpy.data.collections.new('Spine comparison guides · cyan native / gold Y-Bot')
guides.hide_render=True
scene.collection.children.link(guides)


def points(arm,names):
    ev=arm.evaluated_get(bpy.context.evaluated_depsgraph_get())
    return [ev.matrix_world@ev.pose.bones[n].head for n in names]


def guide(arm,label,material,names):
    name=label+' '+ ' → '.join(names)
    geo=bpy.data.curves.new(name, type='CURVE')
    geo.dimensions='3D'
    geo.resolution_u=1
    geo.bevel_depth=.004
    geo.bevel_resolution=1
    geo.materials.append(material)
    line=geo.splines.new('POLY')
    line.points.add(1)
    for point,co in zip(line.points,points(arm,names)):
        point.co=(*co,1)
    obj=bpy.data.objects.new(name,geo)
    guides.objects.link(obj)
    obj.hide_select=True
    obj.show_in_front=True
    obj.color=material.diffuse_color
    ev=arm.evaluated_get(bpy.context.evaluated_depsgraph_get())
    for index,bone in enumerate(names):
        hook=obj.modifiers.new(name=bone,type='HOOK')
        hook.object=arm
        hook.subtarget=bone
        hook.vertex_indices_set([index])
        hook.matrix_inverse=(ev.matrix_world@ev.pose.bones[bone].matrix).inverted()
    return (obj,arm,names)


checks=[]
for label,arm,hue in [('Native',source,(.04,.66,.95,1)),('Fitted',target,(1,.63,.03,1))]:
    material=bpy.data.materials.new('Spine guide '+label)
    material.diffuse_color=hue
    checks.extend(guide(arm,label,material,bones) for bones in links)

largest=0
for frame in (1,54,91,163,1):
    scene.frame_set(frame)
    assert workspace.sequencer_scene==scene and workspace.sequencer_scene.frame_current==frame
    dg=bpy.context.evaluated_depsgraph_get()
    for obj,arm,names in checks:
        ev=obj.evaluated_get(dg)
        evaluated=ev.to_mesh()
        assert evaluated.vertices
        points_world=[ev.matrix_world@v.co for v in evaluated.vertices]
        for endpoint in points(arm,names):
            largest=max(largest,min((endpoint-p).length for p in points_world))
        ev.to_mesh_clear()
assert largest<.008,largest
bpy.context.preferences.filepaths.save_version=0
save=out/'Demo_Rigging_Spine_QA.blend'
assert not save.exists()
bpy.ops.wm.save_as_mainfile(filepath=str(save),compress=True)

# Decode two actual frames through Blender's sequencer in the disposable process.
# The render overrides follow Save As so the owner file retains original settings.
scene.render.use_sequencer=True
scene.render.resolution_percentage=25
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGB'
frames={}
for frame in (1,54):
    scene.frame_set(frame)
    destination=out/f'VSE-{frame:03d}.png'
    scene.render.filepath=str(destination)
    bpy.ops.render.render(write_still=True,scene=scene.name)
    frames[frame]=hashlib.sha256(destination.read_bytes()).hexdigest()
assert frames[1]!=frames[54]
print('Spine guides maximum distance to a joint endpoint',largest)
result={'previous_sequencer_scene':old_scene,'qa_sequencer_scene':workspace.sequencer_scene.name,
        'previous_fps':old_fps,'qa_fps':24,'sample_images':frames,'guide_count':len(checks),
        'guide_endpoint_check_max_m':largest}
(out/'qa_sync.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))
