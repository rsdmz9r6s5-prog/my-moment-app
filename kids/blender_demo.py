"""Run locally: blender -b -t 2 -P kids/blender_demo.py -- /absolute/new/output.mp4
Original procedural test character; not generative AI.
"""
import bpy, math, sys
from pathlib import Path
from mathutils import Vector

def main():
    out=Path(sys.argv[sys.argv.index("--")+1]).resolve()
    if out.exists() or out.suffix.lower()!=".mp4": raise ValueError("New MP4 required")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    def material(name,color):
        m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);return m
    fur=material("Amber",(.95,.48,.12));cream=material("Cream",(.98,.87,.65));dark=material("Eyes",(.035,.025,.02))
    ground=material("Meadow",(.22,.52,.35))
    root=bpy.data.objects.new("Original character",None);bpy.context.collection.objects.link(root)
    def sphere(name,loc,scale,mat,parent=None):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,location=loc)
        o=bpy.context.object;o.name=name;o.scale=scale;o.data.materials.append(mat)
        for p in o.data.polygons:p.use_smooth=True
        if parent:o.parent=parent
        return o
    sphere("Body",(0,0,.65),(.48,.38,.62),fur,root)
    sphere("Head",(0,0,1.45),(.62,.52,.58),fur,root)
    for x in (-.39,.39):
        sphere("Ear",(x,0,1.98),(.18,.16,.29),fur,root)
        sphere("Eye",(x*.65,-.46,1.53),(.085,.045,.11),dark,root)
        sphere("Foot",(x*.65,-.08,.17),(.22,.27,.17),cream,root)
    sphere("Muzzle",(0,-.45,1.27),(.26,.15,.19),cream,root)
    sphere("Nose",(0,-.59,1.34),(.08,.05,.05),dark,root)
    bpy.ops.mesh.primitive_plane_add(size=200);bpy.context.object.data.materials.append(ground)
    for f,x,z in [(1,-.8,0),(30,0,.35),(60,.8,0),(90,0,0)]:
        root.location=(x,0,z);root.keyframe_insert(data_path="location",frame=f)
    bpy.ops.object.camera_add(location=(3,-8,3.4));cam=bpy.context.object
    cam.rotation_euler=(Vector((0,0,1.05))-cam.location).to_track_quat("-Z","Y").to_euler()
    cam.data.lens=48
    for loc,power,size in [(( -3,-4,6),1000,5),((4,-1,4),700,4)]:
        bpy.ops.object.light_add(type="AREA",location=loc);light=bpy.context.object
        light.data.energy=power;light.data.shape="DISK";light.data.size=size
        light.rotation_euler=(Vector((0,0,1))-light.location).to_track_quat("-Z","Y").to_euler()
    s=bpy.context.scene;s.camera=cam;s.world=bpy.data.worlds.new("Sky");s.world.color=(.3,.3,.3)
    s.render.engine="CYCLES";s.cycles.device="CPU";s.cycles.samples=8
    s.render.resolution_x=360;s.render.resolution_y=640;s.render.resolution_percentage=100
    s.render.fps=30;s.frame_start=1;s.frame_end=90
    s.render.image_settings.file_format="FFMPEG";s.render.ffmpeg.format="MPEG4";s.render.ffmpeg.codec="H264"
    s.render.filepath=str(out);bpy.ops.render.render(animation=True)

if __name__=="__main__":main()
