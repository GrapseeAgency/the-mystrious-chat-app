"""Offline mock checks. No bpy, Docker, workflow or original asset."""
from pathlib import Path
from types import SimpleNamespace as Obj
import ast
import subprocess
import sys

candidate=Path(sys.argv[1]); code=candidate.read_bytes()
ast.parse(code)
ns={"__name__":"offline_case"}
exec(compile(code,str(candidate),"exec"),ns)
check=ns["check_authored_context"]
sanitize=ns["failure"]
p=Path("/fictional/original.blend")
f="F · From the first fork"
scene="Maple | Between the Lobes"
life="Maple | One continuous life"
names=["open_original","opened_original_path","external_dependencies","main_scene","main_view_layer",
       "composite_scene","sequencer_strip","strip_source_mode","strip_scene","strip_camera","cut_frame_mapping","composite_viewport"]
private="PRIVATE /private/root/secret ::error::DO_NOT_COPY"
def fresh():
    calls=[]
    camera=Obj(name=f,fixture_id="original")
    m=Obj(name=scene,camera=camera,view_layers={"ViewLayer":object()})
    q=Obj(name="SQ02 · Same seedling across the years",type="SCENE",scene_input="CAMERA",scene=m,
          scene_camera=camera,frame_start=168,frame_final_start=168,frame_final_end=3288)
    n=Obj(sequence_editor=Obj(sequences=[q]),render=Obj(resolution_x=960,resolution_y=720,
          resolution_percentage=100,pixel_aspect_x=1.,pixel_aspect_y=1.))
    def exact_open(**kw):
        calls.append(kw); return {"FINISHED"}
    b=Obj(ops=Obj(wm=Obj(open_mainfile=exact_open)),data=Obj(filepath=str(p),libraries=[],
          scenes={scene:m,life:n}),utils=Obj(blend_paths=lambda **kw: []))
    return b,q,m,n,calls
def cases():
    yield names[0],lambda b,q,m,n:setattr(b.ops.wm,"open_mainfile",lambda **kw: {"CANCELLED"})
    def fail_open(b,q,m,n):
        def throw(**kw):raise RuntimeError(private)
        b.ops.wm.open_mainfile=throw
    yield names[0],fail_open
    yield names[1],lambda b,q,m,n:setattr(b.data,"filepath",private)
    yield names[2],lambda b,q,m,n:b.data.libraries.append(private)
    yield names[2],lambda b,q,m,n:setattr(b.utils,"blend_paths",lambda **kw: [private])
    yield names[3],lambda b,q,m,n:b.data.scenes.pop(scene)
    yield names[4],lambda b,q,m,n:m.view_layers.clear()
    yield names[5],lambda b,q,m,n:b.data.scenes.pop(life)
    yield names[6],lambda b,q,m,n:setattr(n,"sequence_editor",None)
    yield names[6],lambda b,q,m,n:n.sequence_editor.sequences.append(q)
    yield names[6],lambda b,q,m,n:setattr(q,"type","IMAGE")
    yield "strip_source_mode",lambda b,q,m,n:setattr(q,"scene_input","SEQUENCER")
    yield "strip_scene",lambda b,q,m,n:setattr(q,"scene",None)
    yield "strip_scene",lambda b,q,m,n:setattr(q,"scene",Obj(name=scene))
    yield "strip_camera",lambda b,q,m,n:setattr(q,"scene_camera",Obj(name=f,fixture_id="impostor"))
    yield "strip_camera",lambda b,q,m,n:setattr(q.scene_camera,"name",private)
    yield "strip_camera",lambda b,q,m,n:setattr(q,"scene_camera",None)
    yield "cut_frame_mapping",lambda b,q,m,n:setattr(q,"frame_final_end",3287)
    yield "composite_viewport",lambda b,q,m,n:setattr(n.render,"pixel_aspect_x",2.)
b,q,m,n,calls=fresh()
ph=[]; assert check(b,p,f,ph.append)==(m,m.view_layers["ViewLayer"]) and ph==names
assert calls==[{"filepath":str(p),"load_ui":False,"use_scripts":False}]
num=0
for wanted,corrupt in cases():
    b,q,m,n,calls=fresh();corrupt(b,q,m,n);seen=[]
    try: check(b,p,f,seen.append)
    except Exception as e:
        doc=sanitize(seen[-1],e)
        assert seen==names[:names.index(wanted)+1],seen
        assert doc["status"]=="HOLD" and doc["stage"]==wanted
        assert "DO_NOT_COPY" not in str(doc) and "PRIVATE" not in str(doc)
    else:raise AssertionError(("missing fail-closed stage",wanted))
    num+=1
b,q,m,n,calls=fresh();b.data.filepath="wrong";q.scene_camera=None;seen=[]
try: check(b,p,f,seen.append)
except ValueError: assert seen[-1]=="opened_original_path"
else:raise AssertionError("not first failure")
p0=subprocess.run([sys.executable,"-I","-B",str(candidate),"--self-test"],capture_output=True,text=True,check=True)
assert "no native pose" in p0.stdout
print(f"PASS: {num} authored-context negative fixtures, exact positive context, first-failure ordering, message privacy, original evidence fixture checks.")
