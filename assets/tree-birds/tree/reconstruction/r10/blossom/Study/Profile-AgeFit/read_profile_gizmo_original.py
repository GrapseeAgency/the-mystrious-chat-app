"""Calculate f52 original Profile raw Cycles ID coverage and luminance."""
import json, math, re, struct, sys
from collections import Counter
from hashlib import file_digest
from pathlib import Path

def sha(path):
    with path.open("rb") as f: return file_digest(f,"sha256").hexdigest()

def read(path):
    data=path.read_bytes()
    def unpack(fmt,p): return struct.unpack_from('<'+fmt,data,p)
    def string(p):
        end=data.index(0,p);return data[p:end].decode(),end+1
    magic, version=unpack('II',0)
    assert magic==20000630 and (version & ~0x4ff)==0,version
    attr={};p=8
    while data[p]:
        key,p=string(p);typ,p=string(p);n,=unpack('I',p);p+=4
        attr[key]=typ,p,n;p+=n
    p+=1
    assert data[attr['compression'][1]]==0
    x,y,X,Y=unpack('iiii',attr['dataWindow'][1]);w,h=X-x+1,Y-y+1
    assert 1<=w<=390 and 1<=h<=844
    fields=[];q=attr['channels'][1]
    while data[q]:
        key,q=string(q);ptype,=unpack('i',q);xs,ys=unpack('ii',q+8);q+=16
        assert xs==ys==1
        fmt,size={0:('I',4),1:('e',2),2:('f',4)}[ptype]
        fields.append((key,fmt,size))
    channels={key:[None]*h for key,_,_ in fields}
    for offset in unpack(str(h)+'Q',p):
        row,n=unpack('iI',offset);q=offset+8
        assert y<=row<=Y and n==w*sum(t[2] for t in fields)
        for key,fmt,z in fields:
            channels[key][row-y]=unpack(str(w)+fmt,q);q+=w*z
    return [x,y,X,Y],channels

def main(folder):
    data=folder/"profile-gizmo-original-f52.exr"
    state=folder/"profile-gizmo-original-f52-state.json"
    dest=folder/"profile-gizmo-original-f52-pixels.json"
    s=json.loads(state.read_text())
    window,channels=read(data)
    def chan(regex):
        key,=[x for x in channels if re.search(regex,x)]
        return [v for row in channels[key] for v in row]
    ids=chan(r'\.IndexOB(?:\.[A-Z])?$')
    rgba=[chan(r'\.Combined\.'+c+r'$') for c in 'RGBA']
    Y=[.2126*r+.7152*g+.0722*b for r,g,b in zip(*rgba[:3],strict=True)]
    assert all(math.isfinite(v) for v in ids+Y+rgba[3])
    assert len(set(rgba[3]))>0
    def measure(q):
        subset=[i for i,v in enumerate(ids) if v==q]
        w=window[2]-window[0]+1
        if not subset:return {"pixel_count":0}
        return {"pixel_count":len(subset),"linear_Y_min_mean_max":[min(Y[i] for i in subset),sum(Y[i] for i in subset)/len(subset),max(Y[i] for i in subset)],
          "alpha_min_max":[min(rgba[3][i] for i in subset),max(rgba[3][i] for i in subset)],
          "crop_local_index_bbox_xyxy":[min(i%w for i in subset),min(i//w for i in subset),max(i%w for i in subset),max(i//w for i in subset)]}
    result={"render_exr_sha256":sha(data),"render_state_sha256":sha(state),"exact_source_sha256":s['source_sha256'],"frame":s["frame"],"original_camera":s["original_camera"],"exr_data_window":window,"entire_cropped_region_pixel_count":len(ids),"original_object_id_counts":Counter(ids),"helper_raw_rgb":measure(s["raw_object_id"]["helper"]),"actual_skin_raw_rgb":measure(s["raw_object_id"]["real_skin"]),"scope":"Original camera, exact source and native engine; raw linear Cycles Combined and Object Index in projected helper border only; no compositor RGB, final portrait, optional camera, full animation or app claim."}
    with dest.open('x') as f:json.dump(result,f,indent=2,sort_keys=True)
    print(json.dumps(result,sort_keys=True))
if __name__=="__main__":main(Path(sys.argv[1]))
