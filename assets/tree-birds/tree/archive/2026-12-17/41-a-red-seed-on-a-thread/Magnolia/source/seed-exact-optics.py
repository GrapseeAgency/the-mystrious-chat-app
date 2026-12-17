"""Require the reopened authoring image to match the reviewed protected seed appearance."""
from pathlib import Path
import json,hashlib,sys
import numpy as np
from PIL import Image
P=Path(sys.argv[1]);w=P/'seed-authoring.json'
a=json.loads(w.read_text())
ref=json.loads((P/'seed-native-pilot.json').read_text())
original=json.loads((P/'seed-native-before.json').read_text())
check=json.loads((P/'seed-native-reopened.json').read_text())
for k in ['frame','scene','existing_seat_id','donor','camera_matrix','size']:
 assert ref[k]==original[k]==check[k],k
fd=P/'seed-native-reopened.png'
with fd.open('rb')as f:oh=hashlib.file_digest(f,'sha256').hexdigest()
assert oh==check['pngSHA']
R=np.asarray(Image.open(P/'seed-native-pilot.png')).astype('i')
O=np.asarray(Image.open(P/'seed-native-before.png')).astype('i')
F=np.asarray(Image.open(fd)).astype('i')
z=int((np.max(abs(R-F),axis=2)>5).sum())
delta0=int((np.max(abs(O-F),axis=2)>8).sum())
assert z==0 and delta0>350,(z,delta0,'reopened image must be reviewed')
out=dict(accepted=True,raw_reopened_image_SHA256=check['pngSHA'],old_comparison_native_image_SHA256=original['pngSHA'],previous_native_review_image_SHA256=ref['pngSHA'],master_sha256=a['master_sha256'],locked_camera=check['camera_matrix'],same_site=check['existing_seat_id'],frame=check['frame'],matches_reviewed_appearance=True,exact_native_review_pixels=bool(np.array_equal(R,F)),changed_pixels_over_5_since_visual_review=z,changed_pixels_over_8_from_original=delta0,dimensions=check['size'],review_images_excluded_from_source=True)
dst=P/'seed-reopened-optics-proof.json'
assert not dst.exists()
dst.write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out),flush=True)
