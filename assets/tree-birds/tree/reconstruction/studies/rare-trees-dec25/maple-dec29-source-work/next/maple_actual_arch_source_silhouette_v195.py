"""Actual V7 versus V193 source projection, not a Blender or final visual.
Orthographic geometric silhouettes of the actual original wood and physical
serrated V17 adult leaf rims; same camera and scale for both. Source geometry
only: no textured soil, artistic lighting, photorealistic claim or app render.
"""
import argparse,hashlib,json,math,sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont

def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return (json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(v):return v/max(1e-14,np.linalg.norm(v))

def main(src,cache,physical,arch,out):
    sys.path.insert(0,str(src));sys.dont_write_bytecode=True
    from maple_source_live_closed_growth_front_v14 import lookup
    D=json.loads((cache/'source-geometry-plan.json').read_bytes());P=np.asarray(D['wood_vertices'],'f8');F=[tuple(f)for f in D['wood_faces']];A=D['source_leaf_actors'];assert len(A)==1920
    wraw=(arch/'maple-v193-mature-source-wood.f64').read_bytes();traw=(arch/'maple-v193-mature-actual-leaf-subtree-transforms.json').read_bytes();assert H(wraw)=='4c4f056f41bd3517d7c77c456df9854d38dc92e2ecea9271b13ee0c496ae472b' and H(traw)=='92bbe93a9ea78a0f9840805554349430fc48991eafe1d71a97cd56dc478d19ea';V=np.frombuffer(wraw,'<f8').reshape(-1,3);T=json.loads(traw);L=lookup(D)
    record=json.loads((physical/'leaf-actor-records.json').read_bytes());pv=np.fromfile(physical/'leaf-vertices.f32','<f4').reshape(-1,3);oldrims=[];newrims=[]
    for i,x in enumerate(A):
        q=record[i];B=q['actual_physical_rim_vertex_count'];v=pv[q['actual_vertex_offset']:q['actual_vertex_offset']+q['actual_vertex_count']].astype('f8');rim=v[25+2*B:25+3*B].copy();assert len(rim)==B;r=T[i];seat=r['actual_prior_corrected_host_vertex']
        if i<8:
            a=D['axis_records'][x['host_axis']];j=x['host_station'];ids=np.asarray([L[a['id']][j,k]for k in range(a['sides'])]);s=x['host_mesh_index'];a0=unit(P[s]-P[ids].mean(0));b0=unit(P[seat]-P[ids].mean(0));ang=math.acos(np.clip(a0@b0,-1,1));u=unit(np.cross(a0,b0));rim=rim if ang<1e-9 else rim*np.cos(ang)+np.cross(u,rim)*np.sin(ang)+u*(rim@u)[:,None]*(1-np.cos(ang))
        oldrims.append(P[seat]+rim);newrims.append(V[seat]+rim@np.asarray(r['actual_leaf_rigid_subtree_rotation']).T)
    # Fixed orthographic view. Exact source shape, no artistic visual claim.
    yaw=math.radians(36.);elev=math.radians(7.);camera=np.array([math.cos(yaw)*math.cos(elev),math.sin(yaw)*math.cos(elev),math.sin(elev)]);right=unit(np.cross([0.,0.,1.],camera));up=unit(np.cross(camera,right));allpts=np.concatenate([P,V]+oldrims+newrims);lo=np.array([min(allpts@right),min(allpts@up)]);hi=np.array([max(allpts@right),max(allpts@up)]);padding=.09;lo-=padding;hi+=padding
    width,height=420,500;scale=min((width-20)/(hi[0]-lo[0]),(height-20)/(hi[1]-lo[1]));origin=(lo+hi)*.5
    def paint(wood,rims,leaf):
        img=Image.new('RGB',(width*2,height*2),(238,241,232));draw=ImageDraw.Draw(img);mask=Image.new('1',(width*2,height*2),0);md=ImageDraw.Draw(mask);surf=[]
        # True all original wood mesh faces, approximate painter rather than a
        # final normal/material render. Surface projection diagnostic only.
        light=unit(np.array([-.4,-.3,.85]));xy=lambda a:list(map(tuple,((a-origin)*[scale,-scale]+[width/2,height/2])*2))
        for f in F:
            q=wood[list(f)];d=q.mean(0)@camera;n=unit(np.cross(q[1]-q[0],q[2]-q[0]));shade=.56+.30*abs(n@light);color=tuple(int(x*shade)for x in (128,102,75));surf.append((d,np.stack((q@right,q@up),axis=1),color))
        if leaf:
            for i,q in enumerate(rims):
                d=q.mean(0)@camera;n=unit(np.sum(np.cross(q,np.roll(q,-1,axis=0)),axis=0));shade=.70+.30*abs(n@light);color=tuple(int(x*shade)for x in (69,106,43));surf.append((d,np.stack((q@right,q@up),axis=1),color))
        for _,q,c in sorted(surf,key=lambda x:x[0]):
            pts=xy(q);draw.polygon(pts,fill=c);md.polygon(pts,fill=1)
        return img.resize((width,height),Image.Resampling.LANCZOS),int(np.asarray(mask).sum())
    old,op=paint(P,oldrims,True);new,npix=paint(V,newrims,True);bare0,bp=paint(P,oldrims,False);bare1,bq=paint(V,newrims,False);sheet=Image.new('RGB',(width*2,height*2+80),(245,245,238));draw=ImageDraw.Draw(sheet);draw.text((14,10),'ACTUAL SOURCE PROJECTION - NOT A BLENDER RENDER',fill=(25,29,24));draw.text((14,30),'OLD  |  V193 ARCH     matched orthographic source, summer and bare',fill=(25,29,24));sheet.paste(old,(0,56));sheet.paste(new,(width,56));sheet.paste(bare0,(0,height+56));sheet.paste(bare1,(width,height+56));out.mkdir(exist_ok=False);sheet.save(out/'Maple-V193-Actual-Source-Comparison-NOT-FINAL.png');q=dict(scope='Actual V7/V193 source geometry matched orthographic silhouette projection, painter approximation, not native/render/optical or final',actual_1920_source_rims=True,actual_original_wood_faces=len(F),actual_new_arch_wood_sha256=H(wraw),actual_new_arch_leaf_transform_sha256=H(traw),same_camera_yaw_deg=36,same_camera_elevation_deg=7,old_summer_projected_area_pixels=op,new_summer_projected_area_pixels=npix,old_bare_projected_area_pixels=bp,new_bare_projected_area_pixels=bq,source_diagnostic_png_sha256=H((out/'Maple-V193-Actual-Source-Comparison-NOT-FINAL.png').read_bytes()));(out/'maple-actual-arch-source-silhouette-v195-proof.json').write_bytes(raw(q));print(json.dumps(q,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();[p.add_argument(k,type=Path)for k in ('src','cache','physical','arch','out')];a=p.parse_args();main(a.src,a.cache,a.physical,a.arch,a.out)
