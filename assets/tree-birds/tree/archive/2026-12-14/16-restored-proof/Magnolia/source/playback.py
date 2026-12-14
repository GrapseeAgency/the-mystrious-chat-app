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
e=load('evidence'); register=load('circlet'); lineage=load('continuity')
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
# The three prior-file shots are rendered with the exact same exported optics.
pairs={}
for name in ['NewLeaf','WinterNode','Fork14']:
    lens=load('optics/'+name)
    plate=e['images'][name]
    assert lens['name'].startswith(plate['camera']) and lens['frame']==plate['frame']
    assert lens['samples']==plate['samples'] and lens['width']==plate['width']
    with Image.open(D/'baseline'/(name+'.png')) as a, Image.open(D/'renders'/(name+'.png'))as b:
        assert a.size==b.size and a.mode==b.mode=='RGB'
        diff=ImageChops.difference(a,b).convert('L')
        assert diff.getextrema()[1]>4
        pairs[name]={'baseline_pixels_SHA256':sha(a.tobytes()),'restored_pixels_SHA256':sha(b.tobytes()),
            'pixels_over_8_in_weighted_absolute_RGB':sum(diff.histogram()[9:])}
# Labels can change even when two underlying pictures are the same. Inspect only the picture.
shots=load('shots')
assert len(shots)==e['native_views'] and (D/'shots.json').read_bytes()==(M/'shots.json').read_bytes()
release=load('flowerproof')['tracked']['release_frames']
frames=376*376*3
cmd=['ffmpeg','-v','error','-threads','2','-i',str(D/'Magnolia-Circlet.mp4'),
    '-vf','crop=376:376:0:0','-pix_fmt','rgb24','-f','rawvideo','pipe:1']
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
            if image.size[0]!=376:image=image.resize((376,376),Image.Resampling.LANCZOS)
        local=[]
        for _ in range(q['hold']):
            p=process.stdout.read(frames);assert len(p)==frames
            decoded=Image.frombytes('RGB',(376,376),p)
            absolute=ImageStat.Stat(ImageChops.difference(image,decoded))
            local.append(statistics.mean(absolute.mean))
            observed+=1
        evidence.append(dict(index=ix,first_index=observed-q['hold'],length=q['hold'],
            native_RGB_SHA256=digest,maximum_mean_absolute_RGB_difference=round(max(local),4)))
        errors.extend(local)
    assert not process.stdout.read(1) and process.wait()==0
assert observed==int(e['stream']['nb_read_frames']) and max(errors)<12
report=dict(master_SHA256=e['master_SHA256'],mp4_SHA256=sha((D/'Magnolia-Circlet.mp4').read_bytes()),
    description='Two summer inventories and five annual dates over 24 years per form; three matched-camera image comparisons. Each decoded H.264 frame checked against the declared native PNG on its hold interval, excluding captions. RGB differences are channel absolute values averaged over the picture, on 0–255. Larger stills independently resized with Lanczos. These are fidelity checks, not botanical or photorealism scores.',
    records=stat,matched_pairs=pairs,native_pixel_hashes=len(seen),checked_playback_frames=observed,
    worst_mean_absolute_RGB_difference=round(max(errors),4),median_mean_absolute_RGB_difference=round(statistics.median(errors),4),mapping=evidence)
(D/'playback.json').write_text(json.dumps(report,indent=2)+'\n')
print('Verified',len(seen),'source frames against',observed,'decoded frames; worst mean absolute RGB difference',round(max(errors),4))

