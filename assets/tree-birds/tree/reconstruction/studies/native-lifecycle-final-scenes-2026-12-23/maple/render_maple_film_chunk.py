"""Render the reviewed V5 native scene to 360 unique ordinary PNGs. No save."""
import json,sys
from pathlib import Path
import bpy
def need(ok,msg):
    if not ok:raise ValueError(msg)
def main():
    args=sys.argv[sys.argv.index("--")+1:]
    need(len(args)==4 and tuple(bpy.app.version)==(4,3,2) and not bpy.data.filepath,"exact clean native renderer")
    scene,folder=map(Path,args[:2]);start,stop=map(int,args[2:])
    need(0<=start<stop<=360 and stop-start in (6,36),"bounded exact native chunk")
    need(bpy.ops.wm.open_mainfile(filepath=str(scene),use_scripts=False,load_ui=False)=={"FINISHED"},"reviewed V5 open")
    s=bpy.context.scene
    need(s.frame_start==1 and s.frame_end==720 and s.render.engine=="CYCLES" and s.cycles.device=="CPU","exact V5 rig clock")
    need(bpy.data.texts.get("MAPLE • unchanged native V4 ancestry / final garden finish") is not None,"V5 scene anchor")
    actual=sorted((m.frame,m.camera) for m in s.timeline_markers if m.camera is not None)
    expected={1:"Optional early detail · f1 cotyledon",37:"FINAL · first branch portrait",
              111:"FINAL · whole mature garden / 3D portrait",505:"FINAL · original 3D palmate branch detail",567:"FINAL · whole mature garden / 3D portrait"}
    need([(f,c.name) for f,c in actual]==list(expected.items()),"no unreviewed cut or camera")
    need(folder.is_dir() and not any(folder.iterdir()),"fresh frame directory")
    s.render.resolution_x=312;s.render.resolution_y=676;s.render.resolution_percentage=100
    s.render.image_settings.file_format="PNG";s.render.image_settings.color_mode="RGB"
    s.render.image_settings.color_depth="8";s.render.image_settings.compression=19
    s.render.use_compositing=False;s.render.use_sequencer=False;s.render.use_persistent_data=False
    s.cycles.samples=8;s.cycles.use_denoising=True;s.cycles.denoiser="OPENIMAGEDENOISE"
    s.render.threads_mode="FIXED";s.render.threads=2
    for i in range(start,stop):
        f=2*i+1
        camera=[c for cut,c in actual if cut<=f][-1]
        s.frame_set(f);s.camera=camera
        p=folder/("%04d.png"%i);need(not p.exists(),"duplicate output index")
        s.render.filepath=str(p)
        need(bpy.ops.render.render(write_still=True)=={"FINISHED"} and p.is_file() and 1000<p.stat().st_size<=2*2**20,"native frame output")
        print("MAPLE_RENDERED",json.dumps({"i":i,"source_frame":f,"camera":camera.name,"bytes":p.stat().st_size}),flush=True)
if __name__=="__main__":main()
