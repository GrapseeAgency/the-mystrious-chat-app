from pathlib import Path
import hashlib,re,sys,json
b="/work/kit/"
p=Path(sys.argv[1]); ref=sys.argv[2]; exp=sys.argv[3]
if not re.fullmatch(r"f726-[A-Za-z0-9_-]{6,64}",ref) or not re.fullmatch(r"[0-9]{10}",exp):
    raise SystemExit("Root-reviewed nonce and expiry are mandatory")
d=dict(scope="one-wisteria-r10-f726-native-evaluated-capture-v2",frame=726,
       expires_epoch=int(exp),approval_reference=ref,
       runtime="/usr/bin/blender",master=b+"recovery/Wisteria-R10-Living-Bark.blend",
       scratch_root="/work",output="/work/f726-single/Wisteria-R10-f726-exact-source.zip",
       roles=b+"recovery/f726-sdna-v2/f726-saved-source-eligibility-v2.json",
       hide=b+"recovery/f726-sdna-v2/f726-stored-hide-channel-closure-v2.json",
       camera=b+"f726-fixed-original-camera.json",seeds=b+"nonfloral-source-identity-seeds.json",fibre_folder=b+"verified-input")
body=(json.dumps(d,sort_keys=True,separators=(",",":"))+"\n").encode()
with p.open("xb") as f:f.write(body)
print(hashlib.sha256(body).hexdigest())
