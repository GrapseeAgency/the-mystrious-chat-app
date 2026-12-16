"""Unretouched proof boards and clocked frames for the same tree."""
import hashlib,json,subprocess
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np
D=Path(__file__).resolve().parents[1]
R=D/'renders'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def font(n,s):return ImageFont.truetype(subprocess.check_output(['fc-match','-f','%{file}',n]).decode(),s)
BG='#f1eee3';INK='#2b3025';DIM='#6a705a'
def board(name,title,sub,cells,cols=3,w=364,portrait=False):
    h=round(w*1482/752)if portrait else w
    W=cols*w+18*(cols-1)+64;H=140+((len(cells)+cols-1)//cols)*(h+54)+8
    a=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(a)
    d.text((32,27),title,font=font('Cormorant Garamond',55),fill=INK)
    d.text((33,106),sub,font=font('Inter',18),fill=DIM)
    for i,cell in enumerate(cells):
        q,tag,*crop=cell;p=Image.open(D/(q+'.png')).convert('RGB')
        if crop:p=p.crop(tuple(round(v*p.width)for v in crop[0]))
        x,y=32+(i%cols)*(w+18),142+(i//cols)*(h+54)
        a.paste(p.resize((w,h),Image.Resampling.LANCZOS),(x,y))
        d.text((x,y+h+9),tag,font=font('Inter',17),fill=INK)
    a.save(D/(name+'.png'))
def film(story):
    w,h,fps=540,624,12
    path=D/'Magnolia-Spring-Span.mp4'
    ff=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-video_size',f'{w}x{h}','-r',str(fps),'-i','-','-an','-c:v','libx264','-threads','2','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',str(path)]
    p=subprocess.Popen(ff,stdin=subprocess.PIPE)
    for i,r in enumerate(story):
        art=Image.open(R/(r['image']+'.png')).convert('RGB');assert art.width==art.height
        art=art.resize((w,w),Image.Resampling.LANCZOS)
        a=Image.new('RGB',(w,h),BG);a.paste(art,(0,0))
        d=ImageDraw.Draw(a)
        d.text((21,550),r['caption'],font=font('Cormorant Garamond',31),fill=INK)
        d.text((23,590),'SPRING SPAN    /    SAUCER MAGNOLIA',font=font('Inter',14),fill=DIM)
        d.text((516,590),r.get('cue',f'{i+1:02d}'),anchor='ra',font=font('Inter',14),fill=DIM)
        q=a.tobytes()
        for j in range(r['hold']):p.stdin.write(q)
    p.stdin.close();assert p.wait()==0
    meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)]))['streams'][0]
    assert meta['r_frame_rate']=='12/1' and int(meta['nb_frames'])==sum(x['hold']for x in story)
    dec=subprocess.Popen(['ffmpeg','-v','error','-threads','2','-i',str(path),'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    compared=[]
    for r in story:
        q=R/(r['image']+'.png')
        v=np.asarray(Image.open(q).convert('RGB').resize((w,w),Image.Resampling.LANCZOS),'f')
        err=0.
        for j in range(r['hold']):
            g=np.frombuffer(dec.stdout.read(w*h*3),'u1').reshape(h,w,3)[:w]
            err=max(err,float(np.mean(abs(g-v))))
        assert err<10.,(q,err)
        compared.append(dict(**r,PNG_SHA256=sha(q),maximum_decoded_MAE=err))
    assert not dec.stdout.read(1) and dec.wait()==0
    return dict(SHA256=sha(path),duration_s=float(meta['duration']),fps=fps,decoded_frames=int(meta['nb_frames']),
                distinct_native_images=len(set(x['PNG_SHA256']for x in compared)),shots=compared)
def package():
    master=sha(D/'Magnolia-Spring-Span.blend')
    dep=json.loads((D/'spring-span-authoring.json').read_text())
    assert dep['master_SHA256']==master
    for t in ('01','04'):
        proof=json.loads((D/'proof'/('span-'+t+'.json')).read_text())
        assert proof['master_SHA256']==master and proof['source_SHA256']==dep['parent_SHA256']
        assert proof['width_changed']>0 and proof['exact_full_transform']>0
    prior=json.loads(next((D/'proof').glob('readback-*.json')).read_text())
    assert prior['output_SHA256']==master and prior['pinned_parent_SHA256']==dep['parent_SHA256']
    ver=sha(R/'Verge-Front.png')
    assert ver=='17760f309e28961a006dab7cf025970c35f5d3c008ae379e7f84dffc39ecffa2'
    build=json.loads((D/'review-settings.json').read_text())
    for b in build['boards']:board(**b)
    exact={}
    for p in R.glob('*.png'):
        if p.stem=='Verge-Front':continue
        f=D/'proof'/(p.stem+'.json')
        s=json.loads(f.read_text());assert s['input_SHA256']==master and s['PNG_SHA256']==sha(p),p
        assert np.isfinite(np.asarray(s['matrix'])).all(),p
        assert float(np.asarray(Image.open(p).convert('RGB')).std())>5.,p
        exact[p.stem]=s
    matched={}
    for k in build['matched']:
        old=D/'baseline'/(k+'.png');new=R/(k+'.png')
        settings=json.loads((D/'baseline'/(k+'.json')).read_text())
        assert settings['input_SHA256']==dep['parent_SHA256'] and sha(old)==settings['PNG_SHA256']
        A=exact[k]
        for x in (A,settings):x.setdefault('scope_of_optical_fit',None)
        excluded=('input_SHA256','PNG_SHA256')
        assert {q:v for q,v in A.items()if q not in excluded}=={q:v for q,v in settings.items()if q not in excluded},k
        a=np.asarray(Image.open(old).convert('RGB'),'f');b=np.asarray(Image.open(new).convert('RGB'),'f')
        delta=abs(a-b)
        y,x=np.where(delta.max(2)>4)
        matched[k]=dict(different_pixels_over_4_255=len(x),difference_box_xyxy=[int(x.min()),int(y.min()),int(x.max()),int(y.max())] if len(x) else None,
                        affected_fraction_of_image=float(len(x)/(delta.shape[0]*delta.shape[1])),MAE_255=float(delta.mean()))
        assert matched[k]['different_pixels_over_4_255']>60,(k,matched[k])
    portraits={}
    for k in build['portraits']:
        a=np.asarray(Image.open(R/('Phone-'+k+'.png')))
        assert a.shape==(1482,752,4)
        m=np.argwhere(a[:,:,3]>16)
        l,r,t=int(m[:,1].min()),int(751-m[:,1].max()),int(m[:,0].min())
        assert min(l,r,t)>0,(k,l,r,t)
        portraits[k]=dict(left_px=l,right_px=r,top_px=t,alpha_threshold=16)
    run=sorted((q for q in exact if q.startswith('Ease-')),key=lambda q:int(q[5:]))
    motion=[]
    start=exact['Ease-8']['frame'];assert [exact[q]['frame']for q in run]==list(range(start,start+9))
    camera=[(exact[q]['matrix'],exact[q]['lens'],exact[q]['samples'],exact[q]['dimensions'])for q in run]
    assert all(row==camera[0]for row in camera)
    for a,b in zip(run,run[1:]):
        A=np.asarray(Image.open(R/(a+'.png')).convert('RGB'),'f')
        B=np.asarray(Image.open(R/(b+'.png')).convert('RGB'),'f')
        d=abs(A-B)
        motion.append(dict(left=exact[a]['frame'],right=exact[b]['frame'],pixels_changed_gt4=int((d.max(2)>4).sum()),mean_absolute_255=float(d.mean())))
    info=dict(master_SHA256=master,native_transition=dict(direct_images=len(run),camera='fixed physical prior-parent camera at leaf-age day 12',start=start,end=start+8,adjacent=motion,scope='Nine consecutive Blender samples at a locked same-leaf lens; every frame is native and encoded. Pixel changes include other inherited seasonal motion and shading in frame.'),
              matched_native_views=matched,portrait_edges=portraits,checked_native_stills=len(exact),credited_verge_SHA256=ver,film=film(build['story']))
    (D/'media-proof.json').write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n')
    print('MEDIA checked',len(exact),info['film']['decoded_frames'],len(portraits),flush=True)
if __name__=='__main__':package()
