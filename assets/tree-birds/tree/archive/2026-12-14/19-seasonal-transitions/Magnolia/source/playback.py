"""Read the final H.264 against its exact native input sequence, not its captions.
Requires the motion folder produced by movie.py and the release directory.
"""
import json, hashlib, subprocess, statistics, sys
from pathlib import Path
from PIL import Image, ImageChops, ImageStat
D=Path(__file__).resolve().parents[1];M=Path(sys.argv[1]).resolve()
def load(k):
    return json.loads((D/(k+'.json')).read_text())
def sha(raw):return hashlib.sha256(raw).hexdigest()
e=load('evidence'); lineage=load('continuity')
assert lineage['matched'] and lineage['output_SHA256']==e['master_SHA256']
calendar=load('verification')
stat={}
for pose in ['01','04']:
    ages=calendar[pose]['summer']
    assert [p['year']for p in ages]==list(range(2,26))
    for a,b in zip(ages,ages[1:]):
        assert a['stem_diameter_mm_at_12cm']<b['stem_diameter_mm_at_12cm']
        assert a['permanent_main_arms']<=b['permanent_main_arms'] and a['wood_height_m']<=b['wood_height_m']
    full=calendar[pose]['almanac']['calendar'];assert len(full)==24
    for year,point in enumerate(full,2):
        assert sorted(map(int,point['days']))==[1,78,182,287,365]
        for day,q in point['days'].items():assert q['frame']==1144+(year-2)*365+int(day)
        assert point['days']['365'].get('Blade',0)==0
    stat[pose]=dict(ages=len(ages),calendar_samples=sum(len(x['days'])for x in full),
        observed_years_without_winter_blades=len(full),
        width_mm_at_12cm=[row['stem_diameter_mm_at_12cm']for row in ages],
        permanent_arms=[row['permanent_main_arms']for row in ages])
# The four prior-file shots are rendered with the exact same exported optics.
pairs={}
for name in ['Network','Twig','Hem14','Nap']:
    current=name
    lens=load('optics/'+current)
    plate=e['images'][current]
    assert lens['name'].startswith(plate['camera']) and lens['frame']==plate['frame']
    prior=load('baseline/views')[name]
    assert all(prior[k]==lens[k] for k in ('name','frame','lens','stop'))
    matrix_error=max(abs(a-b)for q,r in zip(prior['matrix'],lens['matrix'])for a,b in zip(q,r))
    focus_error=abs(prior['focus']-lens['focus'])
    assert matrix_error<.00001 and focus_error<.00001,(name,matrix_error,focus_error)
    assert lens['samples']==plate['samples'] and lens['width']==plate['width']
    with Image.open(D/'baseline'/(name+'.png')) as a, Image.open(D/'renders'/(current+'.png'))as b:
        assert a.size==b.size and a.mode==b.mode=='RGB'
        baseline=load('baseline/inputs')[name]
        assert baseline['camera']==plate['camera'] and baseline['frame']==plate['frame']
        assert baseline['samples']==plate['samples'] and baseline['width']==plate['width']
        assert baseline['raw_pixels_SHA256']==sha(a.tobytes())
        diff=ImageChops.difference(a,b).convert('L')
        assert diff.getextrema()[1]>4
        pairs[name]={'current_photo':current,'max_matrix_element_error':matrix_error,'focus_distance_error_m':focus_error,'baseline_pixels_SHA256':sha(a.tobytes()),'current_pixels_SHA256':sha(b.tobytes()),
            'pixels_over_8_in_weighted_absolute_RGB':sum(diff.histogram()[9:])}
# Labels can change even when two underlying pictures are the same. Inspect only the picture.
shots=load('shots')
assert len(shots)==e['native_views'] and (D/'shots.json').read_bytes()==(M/'shots.json').read_bytes()
release=load('flowerproof')['tracked']['release_frames']
frames=448*448*3
cmd=['ffmpeg','-v','error','-threads','2','-i',str(D/'Magnolia-Unfurl.mp4'),
    '-vf','crop=448:448:0:0','-pix_fmt','rgb24','-f','rawvideo','pipe:1']
evidence=[];seen=set();observed=0;errors=[]
with subprocess.Popen(cmd,stdout=subprocess.PIPE)as process:
    for ix,q in enumerate(shots):
        if q['original'] is None:
            source=M/('%03d.png'%ix)
        else:
            source=D/'renders'/(q['original']+'.png')
            assert q['f']==e['images'][q['original']]['frame'] and q['cam']==e['images'][q['original']]['camera']
        if q['chapter']=='fall':
            assert int(q['label'].split('/')[-1])==sum(x>=q['f'] for x in release)
        with Image.open(source)as original:
            assert original.size[0]==original.size[1]
            image=original.convert('RGB')
            digest=sha(image.tobytes());assert digest not in seen,ix
            seen.add(digest)
            if image.size[0]!=448:image=image.resize((448,448),Image.Resampling.LANCZOS)
        local=[]
        for _ in range(q['hold']):
            p=process.stdout.read(frames);assert len(p)==frames
            decoded=Image.frombytes('RGB',(448,448),p)
            absolute=ImageStat.Stat(ImageChops.difference(image,decoded))
            local.append(statistics.mean(absolute.mean))
            observed+=1
        evidence.append(dict(index=ix,first_index=observed-q['hold'],length=q['hold'],
            native_RGB_SHA256=digest,maximum_mean_absolute_RGB_difference=round(max(local),4)))
        errors.extend(local)
    assert not process.stdout.read(1) and process.wait()==0
assert observed==int(e['stream']['nb_read_frames']) and max(errors)<12
# The loupe pair is separate from the main cut. Its field is narrower.
# Check it independently so it does not inflate either the stock still count
# or the number of views in the movie.
L=load('loupe-Axil');R=load('loupe-Unfurl')
assert L['sha256']==lineage['input_SHA256'] and R['sha256']==lineage['output_SHA256']
for attr in ('station','donor','frame','width','samples'):
    assert L[attr]==R[attr],attr
assert R['station']==6 and R['frame']==1319 and R['donor'].startswith('Blade 11 ')
assert L['lens']==R['lens']
data=R['lens']
assert data['depth_of_field'] is False and abs(data['sensor_mm']*data['focus_mm']/data['lens_mm']-5.2)<1e-5
assert L['distinct_strips_hit']==0 and R['distinct_strips_hit']>=3
with Image.open(D/'baseline'/'Loupe.png')as aa,Image.open(D/'renders'/'Loupe.png')as bb:
    assert aa.size==bb.size==(640,640) and aa.mode==bb.mode=='RGB'
    diff=ImageChops.difference(aa,bb)
    assert diff.getbbox()
    micro=dict(fibre_hits=R['distinct_strips_hit'],ray_count=R['rays'],frame=R['frame'],
        station=R['station'],field_width_mm=data['field_width_mm'],identical_poses=True,
        input_raw_rgb_sha256=sha(aa.tobytes()),output_raw_rgb_sha256=sha(bb.tobytes()),
        max_channel_change=[m[1]for m in diff.getextrema()],mean_absolute_change=statistics.mean(ImageStat.Stat(diff).mean),
        scope='Separate high-magnification comparison outside the sequence. The geometry ray count is not the number visible in the final denoised picture. No claim of botanical precision.')
report=dict(loupe_comparison=micro,master_SHA256=e['master_SHA256'],mp4_SHA256=sha((D/'Magnolia-Unfurl.mp4').read_bytes()),
    description='Two summer inventories and five annual dates over 24 years per form; four matched-camera image comparisons. Each decoded H.264 frame checked against the declared native PNG on its hold interval, excluding captions. RGB differences are channel absolute values averaged over the picture, on 0–255. Larger stills independently resized with Lanczos. These are fidelity checks, not botanical or photorealism scores.',
    records=stat,matched_pairs=pairs,native_pixel_hashes=len(seen),checked_playback_frames=observed,
    worst_mean_absolute_RGB_difference=round(max(errors),4),median_mean_absolute_RGB_difference=round(statistics.median(errors),4),mapping=evidence)
(D/'playback.json').write_text(json.dumps(report,indent=2)+'\n')
print('Verified',len(seen),'source frames against',observed,'decoded frames; worst mean absolute RGB difference',round(max(errors),4))





