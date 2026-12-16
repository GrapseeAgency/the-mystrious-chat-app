"""Review-only montage, synchronized native comparisons and complete decoder receipt."""
import hashlib,json,subprocess,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np
D=Path(sys.argv[1]).resolve()
A=Path(sys.argv[2]).resolve()
B=D/'baseline';R=D/'renders'
H=json.loads((A/'draw-of-air-authoring.json').read_text())
assert H['master_SHA256']==hashlib.sha256((A/'Magnolia-Draw-of-Air.blend').read_bytes()).hexdigest()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def font(n,s):return ImageFont.truetype(subprocess.check_output(['fc-match','-f','%{file}',n]).decode(),s)
INK='#272e28';PAPER='#f1eee3';DIM='#646a53'
def read(F,ph,expected):
    data=json.loads((F/(ph+'.json')).read_text())
    x=F/(ph+'.png')
    assert data['input_SHA256']==expected and data['PNG_SHA256']==sha(x)
    im=Image.open(x)
    if data['transparent']:
        Y=np.asarray(im);assert Y.shape==(1482,752,4)
        a,b=np.where(Y[:,:,3]>16)
        assert len(a)>0 and min(int(a.min()),int(b.min()),int(751-b.max()))>0
    else:assert float(np.asarray(im).std())>4.0
    return data
def pair(k,w=420):
    out=Image.new('RGB',(w*2,w),PAPER)
    for i,t in enumerate((B,R)):
        p=Image.open(t/(k+'.png')).convert('RGB')
        out.paste(p.resize((w,w),Image.Resampling.LANCZOS),(i*w,0))
    return out
def single(k,w=420):
    p=Image.open(R/(k+'.png')).convert('RGB')
    assert p.height==p.width
    return p.resize((w,w),Image.Resampling.LANCZOS)
def render_frame(row,W=840,H=505):
    k,label,is_pair,hold=row
    w=420
    p=Image.new('RGB',(W,H),PAPER)
    p.paste(pair(k,w)if is_pair else single(k,w),(0 if is_pair else (W-w)//2,0))
    a=ImageDraw.Draw(p)
    a.text((19,427),label,font=font('Cormorant Garamond',33),fill=INK)
    if is_pair:
        a.text((21,480),'SPRING SPAN • BEFORE',font=font('Inter',14),fill=DIM)
        a.text((W-21,480),'DRAW OF AIR • AFTER',anchor='ra',font=font('Inter',14),fill=DIM)
    else:
        a.text((21,480),'DRAW OF AIR • SAUCER MAGNOLIA',font=font('Inter',14),fill=DIM)
    return p
def film(rows):
    W,H=840,506
    fps=12
    p=D/'Magnolia-Draw-of-Air.mp4'
    args=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-video_size',f'{W}x{H}','-r',str(fps),'-i','-',
      '-an','-c:v','libx264','-threads','2','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',str(p)]
    q=[render_frame(row,W,H)for row in rows]
    z=subprocess.Popen(args,stdin=subprocess.PIPE)
    for k,row in enumerate(rows):
        payload=q[k].tobytes()
        for j in range(row[-1]):z.stdin.write(payload)
    z.stdin.close();assert z.wait()==0
    m=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(p)]))['streams'][0]
    assert m['r_frame_rate']=='12/1' and int(m['nb_frames'])==sum(row[-1]for row in rows)
    z=subprocess.Popen(['ffmpeg','-v','error','-threads','2','-i',str(p),'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    proofs=[]
    for k,row in enumerate(rows):
        v=np.asarray(q[k],'f');mx=0.
        for i in range(row[-1]):
            b=z.stdout.read(W*H*3)
            assert len(b)==W*H*3
            a=np.frombuffer(b,'u1').reshape(H,W,3)
            mx=max(mx,float(abs(a[:420]-v[:420]).mean()))
        assert mx<10.,(row,mx)
        name=row[0];stats={'sample':name,'display_frames':row[-1],'native_art_SHA256':sha(R/(name+'.png')),'decoded_max_MAE':mx}
        if row[2]:stats['native_control_SHA256']=sha(B/(name+'.png'))
        proofs.append(stats)
    assert not z.stdout.read(1) and z.wait()==0
    return dict(name=p.name,SHA256=sha(p),duration_s=float(m['duration']),decoded_frames=int(m['nb_frames']),story=proofs)
def board(keys):
    W=1114;w=514;gap=18
    pairs=len(keys);out=Image.new('RGB',(W,151+pairs*575),PAPER);a=ImageDraw.Draw(out)
    a.text((33,26),'The leaf gives',font=font('Cormorant Garamond',56),fill=INK)
    a.text((36,104),'The same original petiole still carries the same blade. Only its outer tissue flexes.',font=font('Inter',18),fill=DIM)
    for i,(k,name) in enumerate(keys):
        y=145+i*575
        for j,t in enumerate((B,R)):
            x=34+j*(w+18)
            p=Image.open(t/(k+'.png')).convert('RGB').resize((w,w),Image.Resampling.LANCZOS)
            out.paste(p,(x,y))
            a.text((x,y+w+10),('Spring Span / ' if j==0 else 'Draw of Air / ')+name,font=font('Inter',17),fill=INK)
    p=D/'The-Leaf-Gives.png';out.save(p)
    return sha(p)
def main():
    rr={p.stem:read(R,p.stem,H['master_SHA256']) for p in R.glob('*.png') if p.stem!='Verge-Front'}
    bb={p.stem:read(B,p.stem,H['parent_SHA256']) for p in B.glob('*.png')}
    assert len(rr)==27 and len(bb)==12
    runs=sorted(k for k in rr if k.startswith('Flex-'))
    fines=sorted(k for k in rr if k.startswith('Fine-'))
    assert len(runs)==9 and len(fines)==5
    # The last two fixed studies let the old expanding blade cross the lower frame.
    # Keep them as native audit references, but only show complete tip silhouettes.
    displayed_runs=[k for k in runs if rr[k]['frame']<=6379]
    assert len(displayed_runs)==7
    for series in (runs,fines):
        f=[rr[n]['frame']for n in series];A=[rr[n]['matrix']for n in series]
        assert f==list(range(f[0],f[0]+len(f))) and all(z==A[0]for z in A),(f,'fixed native optics')
    match={}
    for n,y in bb.items():
        a=rr[n]
        assert {k:v for k,v in a.items()if k not in ('input_SHA256','PNG_SHA256')}=={k:v for k,v in y.items()if k not in ('input_SHA256','PNG_SHA256')},n
        C=np.asarray(Image.open(R/(n+'.png')).convert('RGB'),'f')
        V=np.asarray(Image.open(B/(n+'.png')).convert('RGB'),'f')
        delta=abs(C-V);ys,xs=np.where(delta.max(2)>4)
        match[n]=dict(pixels_over4_255=len(xs),normalized_MAE_255=float(delta.mean()),
            changed_box_xyxy=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())]if len(xs)else None,
            output_SHA256=a['PNG_SHA256'],parent_PNG_SHA256=y['PNG_SHA256'])
    assert sum(v['pixels_over4_255']>120 for k,v in match.items()if k.startswith('Flex-'))>=4,match
    assert match['First-Edge']['pixels_over4_255']>40 and match['Older-Branch']['pixels_over4_255']>90,match
    rows=[('First-Edge','The first blade bends from the same stem',True,25),
          *[(k,'First-year leaf moving at one fixed lens',False,3)for k in fines],
          ('Sapling','The same first-year shoot',False,16),
          ('Nursery-Return','Spring returns to the original wood',False,16),
          *[(k,'Same movement at the stem, a quieter bend at the tip',True,3)for k in displayed_runs],
          ('Middle-Branch','The outer blade follows a little later',True,22),
          ('Older-Branch','The marked adult branch in a spring breeze',True,22),
          ('After-the-Branch','In the settled live crown',False,18),
          ('Grown-Crown','The existing summer crown',False,18),
          ('Late-Autumn','The same old release and return',False,18),
          ('Bare-Crown','The unchanged winter framework',False,24)]
    proof=dict(master_SHA256=H['master_SHA256'],parent_SHA256=H['parent_SHA256'],native_render_count=len(rr),old_native_render_count=len(bb),
      fixed_motion={k:dict(frame=rr[k]['frame'],output=rr[k]['PNG_SHA256'],control=bb[k]['PNG_SHA256']) for k in runs},matched=match,
      film_fixed_motion_selection=dict(complete_tip_sequence=displayed_runs,review_only_edge_crops=[k for k in runs if k not in displayed_runs],reason='The oldest still-growing blade crosses the lower fixed optics after frame 6379. Keep the complete same-tip view in the film.'),
      first_motion={k:dict(frame=rr[k]['frame'],output=rr[k]['PNG_SHA256'])for k in fines},
      board_SHA256=board([('First-Edge','first blade'),('Middle-Branch','same year-16 leaf'),('Older-Branch','same marked older leaf')]),
      phone_composition_SHA256=sha(D/'profile-safe-areas.json'),film=film(rows),scope='Private temporal media only; fixed-lens comparisons do not certify a collision solver or live app.')
    (D/'review-proof.json').write_text(json.dumps(proof,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
    print('Reviewed',len(rr),len(bb),proof['film']['decoded_frames'],flush=True)
if __name__=='__main__':main()
