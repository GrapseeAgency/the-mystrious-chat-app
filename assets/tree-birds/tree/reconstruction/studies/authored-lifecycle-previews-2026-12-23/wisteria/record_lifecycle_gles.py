"""Run the exact viewer shader pair in detached Mesa GLES3, not a browser or Blender."""
import base64,ctypes as C,gzip,hashlib,json,math,re,struct
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np
HERE=Path(__file__).resolve().parent
I=C.c_int;U=C.c_uint;P=C.c_void_p;F=C.c_float;S=C.c_char_p
def fn(lib,name,r,*types):
 f=getattr(lib,name);f.restype=r;f.argtypes=types;return f
def need(x,m):
 if not x:raise ValueError(m)
def smooth(a,b,t):
 u=min(1,max(0,(t-a)/(b-a)));return u*u*(3-2*u)
def shader_source(key):
 txt=(HERE/"viewer.js").read_text()
 p=txt.split("const "+key+"=[",1)[1].split("].join",1)[0]
 return ("\n".join(re.findall("'([^']*)'",p))+"\n").encode()
def setup(frame,w=382):
 receipt=json.loads((HERE/"source-receipt.json").read_text());src=next(r for r in receipt if r["frame"]==frame)
 payload=(HERE/f"life-{frame}.js").read_text().split('"',2)[1]
 z=base64.b64decode(payload,validate=True)
 need(hashlib.sha256(z).hexdigest()==src["gzip_sha256"],"Variant stage transport SHA")
 d=gzip.decompress(z);need(len(d)==src["decoded"],"Variant decoded size");n=struct.unpack_from("<I",d)[0]
 h=json.loads(d[4:4+n]);data=d[4+n:];hh=round(w*h["camera"]["raster"][1]/h["camera"]["raster"][0])
 e=C.CDLL("libEGL.so.1");g=C.CDLL("libGLESv2.so.2")
 def egl(n,r,*a):return fn(e,"egl"+n,r,*a)
 def gl(n,r,*a):return fn(g,"gl"+n,r,*a)
 def ints(*a):return (I*len(a))(*a)
 display=egl("GetDisplay",P,P)(None);x=I();y=I();cfg=P();sz=I()
 need(egl("Initialize",U,P,P,P)(display,C.byref(x),C.byref(y)),"EGL initialize")
 need(egl("BindAPI",U,U)(0x30a0),"GLES bind")
 aa=ints(0x3033,1,0x3040,0x40,0x3024,8,0x3023,8,0x3022,8,0x3021,8,0x3025,24,0x3038)
 need(egl("ChooseConfig",U,P,P,P,I,P)(display,aa,C.byref(cfg),1,C.byref(sz)) and sz.value,"GLES3 config")
 surf=egl("CreatePbufferSurface",P,P,P,P)(display,cfg,ints(0x3057,w,0x3056,hh,0x3038))
 ctx=egl("CreateContext",P,P,P,P,P)(display,cfg,None,ints(0x3098,3,0x3038))
 need(surf and ctx and egl("MakeCurrent",U,P,P,P,P)(display,surf,surf,ctx),"GLES3 context")
 def shader(t,s):
  a=gl("CreateShader",U,U)(t);p=S(s)
  gl("ShaderSource",None,U,I,P,P)(a,1,C.byref(p),None);gl("CompileShader",None,U)(a)
  r=I();gl("GetShaderiv",None,U,U,P)(a,0x8b81,C.byref(r))
  if not r.value:
   msg=C.create_string_buffer(8192);gl("GetShaderInfoLog",None,U,I,P,P)(a,8192,None,msg);raise RuntimeError(msg.value)
  return a
 p=gl("CreateProgram",U)()
 for source,typ in [("V",0x8b31),("F",0x8b30)]:
  gl("AttachShader",None,U,U)(p,shader(typ,shader_source(source)))
 gl("LinkProgram",None,U)(p);r=I();gl("GetProgramiv",None,U,U,P)(p,0x8b82,C.byref(r))
 if not r.value:
  m=C.create_string_buffer(8192);gl("GetProgramInfoLog",None,U,I,P,P)(p,8192,None,m);raise RuntimeError(m.value)
 gl("UseProgram",None,U)(p);gl("Viewport",None,I,I,I,I)(0,0,w,hh);gl("Enable",None,U)(0xb71)
 gl("ClearColor",None,F,F,F,F)(.115,.139,.09,1);gl("Clear",None,U)(0x4100)
 bu=(U*2)();gl("GenBuffers",None,I,P)(2,bu)
 bind=gl("BindBuffer",None,U,U);upload=gl("BufferData",None,U,C.c_ssize_t,P,U)
 bind(0x8892,bu[0]);upload(0x8892,len(data),C.c_char_p(data),0x88e4)
 bind(0x8893,bu[1]);upload(0x8893,len(data),C.c_char_p(data),0x88e4)
 ptr=gl("VertexAttribPointer",None,U,I,U,C.c_ubyte,I,P)
 for j in range(4):gl("EnableVertexAttribArray",None,U)(j)
 get=gl("GetUniformLocation",I,U,S)
 loc={k:get(p,k.encode()) for k in ("clip","tick","stage","age","season","wind","kind","amount","scale","angle","instSeed","anchor","color")}
 def u(k):return loc[k]
 Uf=gl("Uniform1f",None,I,F);Ui=gl("Uniform1i",None,I,I);U3=gl("Uniform3f",None,I,F,F,F)
 gl("UniformMatrix4fv",None,I,I,C.c_ubyte,P)(u("clip"),1,0,(F*16)(*h["camera"]["clip"]))
 def draw(*,tick,age=1,season=0,leaf=1,bloom=0,pod=0):
  gl("Clear",None,U)(0x4100)
  for k,v in dict(tick=tick,stage=frame,age=age,season=season,wind=.73+.2*math.sin(tick*.61)).items():Uf(u(k),v)
  kinds={"wood":0,"leaf":1,"support":2,"pod":3,"donorFlower":4,"donorLeaf":5};nd=0
  for d0 in h["draw"]:
   kind=kinds[d0["kind"]];Ui(u("kind"),kind)
   if kind==3 and pod<.02:continue
   if kind==4 and bloom<.02:continue
   if kind==5 and bloom<.22:continue
   instances=(h["instances"] if kind==4 else h["instances"][::4]) if kind in (4,5) else [None]
   for inst in instances:
    amt=max(0,(bloom-.26*inst["seed"])*1.29) if kind==4 else bloom if kind==5 else pod if kind==3 else leaf
    Uf(u("amount"),amt)
    Uh=inst or {"scale":1,"angle":0,"seed":0,"xyz":[0,0,0]}
    for name,value in (("scale",Uh["scale"]*(1.36 if kind==4 else 1)),("angle",Uh["angle"]),("instSeed",Uh["seed"])):Uf(u(name),value)
    U3(u("anchor"),*Uh["xyz"]);U3(u("color"),*d0["rgb"])
    for j,offset in enumerate((0,12,24,36)):ptr(j,1 if j==3 else 3,0x1406,0,40,d0["v"]+offset)
    gl("DrawElements",None,U,I,U,P)(4,d0["k"],0x1405,d0["i"]);nd+=1
  err=gl("GetError",U)();need(not err,"GLES draw "+str(err))
  A=(C.c_ubyte*(w*hh*4))()
  gl("ReadPixels",None,I,I,I,I,U,U,P)(0,0,w,hh,0x1908,0x1401,A)
  im=Image.frombytes("RGBA",(w,hh),bytes(A)).transpose(Image.Transpose.FLIP_TOP_BOTTOM).convert("RGB")
  return im
 def close():
  egl("MakeCurrent",U,P,P,P,P)(display,None,None,None)
  egl("DestroyContext",U,P,P)(display,ctx);egl("DestroySurface",U,P,P)(display,surf);egl("Terminate",U,P)(display)
 return draw,close

def timeline_samples(fps=18):
 import subprocess
 js=r'''const fs=require('fs'),vm=require('vm');const t=fs.readFileSync('viewer.js','utf8');
 const a=t.indexOf('function un('),z=t.indexOf('function drawOne(');
 if(a<0||z<a)throw Error('missing exact viewer clock');
 const rows=vm.runInNewContext(t.slice(a,z)+'\nArray.from({length:32*18},(_,i)=>timeline(i/18))');
 process.stdout.write(JSON.stringify(rows));'''
 return json.loads(subprocess.check_output(['node','-e',js],cwd=HERE))
def record(out):
 import subprocess,sys
 from PIL import ImageFont
 fps=18;W,H=540,900
 assert out.suffix=='.mp4' and not out.exists()
 curves=timeline_samples(fps);assert len(curves)==32*fps
 old=None;run=None;close=lambda:None
 fonts=Path('/usr/share/fonts/truetype/dejavu')
 font=lambda n,s:ImageFont.truetype(str(fonts/n),s)
 top=font('DejaVuSans-Bold.ttf',16);big=font('DejaVuSerif.ttf',30)
 copy=font('DejaVuSans.ttf',13);small=font('DejaVuSans.ttf',12)
 clay=(29,35,23);text=(226,218,192);accent=(215,190,121);muted=(180,187,165)
 cmd=['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-n','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-an','-c:v','libx264','-threads','2','-crf','22','-pix_fmt','yuv420p','-movflags','+faststart',str(out)]
 proc=subprocess.Popen(cmd,stdin=subprocess.PIPE);cuts=[]
 try:
  for i,q in enumerate(curves):
   n=q['frame'];t=i/fps
   if n!=old:
    close();run,close=setup(n,382);old=n;cuts.append((i,n));print('locked original age',n,'at frame',i,flush=True)
   img=run(tick=t,age=q['age'],season=q.get('season',0),leaf=q.get('leaf',1),bloom=q.get('flower',0),pod=q.get('pod',0))
   cv=Image.new('RGB',(W,H),clay);a=ImageDraw.Draw(cv)
   a.text((29,18),"WISTERIA  /  SOURCE–MESH 3D STUDY",fill=accent,font=top)
   a.text((29,43),q['name'],fill=text,font=big)
   cv.paste(img,((W-img.width)//2,111+(680-img.height)//2))
   y=795;a.line((28,y,W-28,y),fill=(95,105,79))
   a.text((29,808),q['detail'],font=copy,fill=text)
   if n==832:
    label='f832 fixed wood · new seasonal animation and rooted blossom placements'
   elif n==420:
    label='f420 discrete age cut · original early training geometry'
   else:
    label='f217 original nursery · separate age pose, not a topology morph'
   a.text((29,832),label,font=small,fill=muted)
   a.text((29,858),'Additive viewing study · not original f726 footage or production realism',font=small,fill=accent)
   proc.stdin.write(cv.tobytes())
 finally:
  close();proc.stdin.close()
 assert proc.wait()==0 and cuts==[(0,217),(80,420),(171,832)],cuts
 with out.open('rb') as f:print(out.name,out.stat().st_size,hashlib.file_digest(f,'sha256').hexdigest())
if __name__=='__main__':
 import sys
 record(Path(sys.argv[1]))
