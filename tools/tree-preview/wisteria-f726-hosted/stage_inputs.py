"""Hosted project input staging; exact public source pins; no Blender import."""
from pathlib import Path
from hashlib import sha256
import hashlib
import subprocess
import sys

BASE="assets/tree-birds/tree/reconstruction"
REPO="https://raw.githubusercontent.com/GrapseeAgency/the-mystrious-chat-app/"
MASTER="89393149a79ca64866d43ec2093e9635107fb79ef039792d911e3398063335a5"
MASTER_RAW="dec8e3fa03ba8aa1b2b6093822dba2b9c6556f2f2532708e8d69c2ab08793b51"
r420="58d2bb89260c61795f6282c0e208ab64b556a639";d420=BASE+"/studies/wisteria/F420-Early-Cedar-Profile-Native-Capture/"
r832="ca5bc04aba84326f748a6f7c27c0770e8294919d";d832=BASE+"/studies/wisteria/F832-Mature-Cedar-Profile-Native-Components/"
ORIG=("132e22928a3ee7e3981af66b7e35f8f9a3cb076b",BASE+"/r10/wisteria/Master/Wisteria-R10-Living-Bark.blend",
      "recovery/Wisteria-R10-Living-Bark.blend",104719949,MASTER)
W420=(
 ("capture_wisteria_whole_profile_f420_self_component_exact.py",31380,"1f287cf883ff8776dbf17eb58da959ebbd033227d72e2a3b1cef3caa924617cc"),
 ("f420-authored-carrier-closure.json",1456,"a6f6d32e8926d4414e96d4568fc6c33d831017183f2054194044f3895e12c980"),
 ("f420-exact-fibre-source-witness.json",9564,"3e7093e5776e0f56b91c89eb69a8685de38e1a2363b002fdf56be881c36fc9e1"),
 ("f420-exact-scene-role-manifest.json",446311,"085d75ad3a5ae4c7c14f3d1cbcb873aadac4d543adeea7a4c0d7adcd68712342"),
)
W832=(
 ("component.part032",1228800,"f762dda1609316740e0ad81ee2e21f20fa9ff2697ce861e50564f06b344fd34a"),
 ("component.part033",356792,"06b0154332a5764c6ed9e64ad16be5c22ddb76854f0107550890e5368cbcdbb7"),
)
def verify(path,size,digest):
    with path.open("rb") as f:
        if path.stat().st_size!=size or hashlib.file_digest(f,"sha256").hexdigest()!=digest:
            raise RuntimeError("Wrong exact input: "+path.name)

def pull(root,row):
    ref,url,rel,nb,h=row
    p=root/rel;q=p.with_suffix(p.suffix+".partial")
    p.parent.mkdir(exist_ok=True)
    if p.exists() or p.is_symlink():raise RuntimeError("Nested stage path must be absent")
    with q.open("xb") as f:
        subprocess.run(["curl","--disable","--fail","--silent","--show-error","--max-time","300","--max-filesize",str(nb),
                        "--proto","=https",REPO+ref+"/"+url],stdout=f,check=True,timeout=305)
    verify(q,nb,h);q.rename(p)
    return p

def main():
    root=Path(sys.argv[1]).resolve(strict=True)
    for ref,base,table in ((r420,d420,W420),(r832,d832,W832)):
        for k,nb,h in table:pull(root,(ref,base+k,"verified-input/"+k,nb,h))
    p=pull(root,ORIG)
    m=p.with_suffix(".decoded")
    with m.open("xb") as fp:
        subprocess.run(["zstd","-q","-d","-c","--",str(p)],stdout=fp,check=True,timeout=90)
    verify(m,506751409,MASTER_RAW)
    seed=root/"nonfloral-source-identity-seeds.json"
    subprocess.run([sys.executable,"-B",root/"derive_original_identity_seeds.py",root/"verified-input",seed],check=True,timeout=60)
    verify(seed,1080992,"4f2d605ca39246e17043099d0b4999dd4dbe5c8b271a727b486eea5a71986d80")
    roles=root/"recovery/f726-sdna-v2"
    subprocess.run([sys.executable,"-B",root/"recovery/derive_f726_sdna.py",m,seed,roles],check=True,timeout=150)
    verify(roles/"f726-saved-source-eligibility-v2.json",4808907,"0f7a05862b88af46395c4e084a92d63fa458dd12c0fc5e9d3728320398c69734")
    verify(roles/"f726-stored-hide-channel-closure-v2.json",350086,"2a8b93907d07ad742efef99db9f8404a7ba6b558d7836a58444a6f0fbd72570c")
    m.unlink() # Remove only this launch's scratch decode, never the original.
    print("RECONSTRUCTED_V2_SOURCE_BYTE_PINS_MATCH",flush=True)
if __name__=="__main__":main()

