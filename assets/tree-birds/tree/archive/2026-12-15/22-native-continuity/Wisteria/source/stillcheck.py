"""Read native PNG metadata and compare original camera controls."""
from pathlib import Path
from PIL import Image
import hashlib,re,json
import numpy as np
def digest(f):return hashlib.file_digest(f.open('rb'),'sha256').hexdigest()
pair={}
def tag(file):
 with Image.open(file) as pic:
    v=np.asarray(pic.convert('RGB'))
    assert pic.format=='PNG'
    if file.stem=='Grain-Whole-Cutting':
        # The 35 cm cutting occupies a small fraction of the 5.4 m plant's
        # fixed window. Require real dark cane and green blade pixels right
        # at the known base instead of testing mostly the grey studio sweep.
        assert pic.size==(506,901)
        base=v[770:850,388:448].astype('i')
        assert base.std()>10 and (base.mean(2)<160).sum()>50
        assert (base[:,:,1]-base[:,:,0]>7).sum()>70
    else:
        assert v.std()>6,(file,v.std())
    info=pic.info
    for key in ('Camera','Scene'):
        try:info[key]=info[key].encode('latin1').decode('utf8')
        except (UnicodeDecodeError,UnicodeEncodeError): pass
    assert info.get('File','')==''
    return {'sha256':digest(file),'size':list(pic.size),'frame':int(info['Frame']),'camera':info['Camera'],'scene':info['Scene'],'samples':int(info['cycles.ViewLayer.samples']),'mean_rgb':list(v.mean((0,1)))}
rows={p.stem:tag(p) for p in sorted(Path('.').glob('*.png'))}
specs=re.findall(r'(\d+):(\d+):(\d+):(\d+):([a-zA-Z0-9-]+)',Path('source/proofs.sh').read_text())
for cam,f,n,scale,name in specs:
 item=rows[name]
 assert (item['camera'].startswith(cam+' ·')and item['frame']==int(f) and item['samples']==int(n) and item['scene'].startswith(name.split('-')[0]+' ')),(item,name)
for old,new in [('Slender','Slender'),('Older','Older'),('Down','Down'),('Gold','Gold'),('Old-Cane','Wood'),('Flowers','Flowers'),('Velour','Velour'),('Before','Before'),('Curl','Curl')]:
 a='Sprig-'+old;b='Grain-'+new
 assert all(rows[a][k]==rows[b][k] for k in ['size','frame','camera','samples']),(a,b,rows[a],rows[b])
 with Image.open(a+'.png') as x,Image.open(b+'.png') as y:
    dif=np.abs(np.array(x.convert('RGB'),dtype='d')-np.array(y.convert('RGB'),dtype='d'))
    pair[b]={'control':a,'mean_rgb_difference_8bit':float(dif.mean()),'pixels_with_at_least_one_channel_differing_by_8':int((dif.max(axis=2)>=8).sum())}
result={'master_sha256':digest(Path('Wisteria-Grain.blend')),'new_stills':sum(k.startswith('Grain-')for k in rows),'matched_pairs':pair,'frames':rows,
 'scope':'Matched dates, camera IDs, output sizes and Cycles samples. Sprig controls for three new fruit lenses were rendered from the original opened file plus the named camera, not transplanted content or painted overlays. Native image differences include render variance.'}
Path('still-check.json').write_text(json.dumps(result,indent=2))
print(result['new_stills'],len(pair))
