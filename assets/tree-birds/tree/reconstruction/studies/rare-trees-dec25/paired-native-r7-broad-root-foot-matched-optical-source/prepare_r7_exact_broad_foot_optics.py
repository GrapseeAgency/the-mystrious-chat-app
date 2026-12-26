"""Root-only source materializer after actual R7 independent stock receipt.
Supply the exact actual independent root-reported stock/guard SHA values.
No new native render, master write, opaque transfer or ref update.
"""
import ast,hashlib,json,sys
from pathlib import Path
P=Path(__file__).resolve().parent;B=P.parent;R=B/"paired-native-r7-grounded-trunk-flare-source-study";OLD=B/"paired-r6-side-root-mantle-matched-optical-source"
ACTUAL={
 "ginkgo":{"dir":"autumn-gold-ginkgo-v52r7f-broad-root-foot","master":(72127693,"c91c4270d5a0e12b6aa83246f3059fb8facd12cf289636510354fd47b578521e"),"author":(8147,"d1f0af1cd69f5efae92b00d6a7e3349eb78e01dd5913412a5ad9ad2b726bd408"),"guard":(1523,"abcd934af6fba4712f6e20f4e3f1407c41ee1ed1b8d770a8682bb68591ae30e7"),"previous_out":"ginkgo-v52r6-native-root-crop-f0506-first","previous_png":"Cambial-ginkgo-adult-root-front-cropped-f0506.png","previous_png_sha":"f56f98ba279c867a0972680597e39ba5f609bad9dd6a2eca9601fdf70f68c36f","previous_receipt_sha":"9b55ecca9ef1946cf0c86a0aaf2f4db8a118a21bdbf76bc2e7a3858272836f04","previous_schema":"anuxeve.rare-tree.r6-matched-root-lens-native-optics.v1","previous_shot":"adult-root-front-cropped","previous_image_master":"ebba271bc7ca4c4fb53a4a7ff472b569d80dab34e1052df2e2d1d1caf66509fa","previous_size":[522,416],"crop":[96,32,618,448],"size":[522,416],"margin":16.,"plan":"ginkgo_cambial_close_review_plan_v51.json","plan_pin":(15409,"f82a1f69406fba75f15ce83f3275755296903f7060d74a4e8263c9e0a63d09cd"),"old_stage_pin":(3301,"ffe48e8464b57645251ad246c9a33cc7aa6c69b4d747c2e0c2e42da0c32aa71d"),"projection_sha":"45623c49c3b6127a8ab97487022022f2a74a5335ea45e95c1526aa55fb19be6c","scope":"Actual prior independently guarded R6 same 522x416 crop, rejected as production art; matched exact lens/ray lattice, no full-frame claim.","crop_scope":"Same 522x416 crop at 768x512 same physical camera/ray density and original OIDN quality; OIDN edge context differs from full-frame."},
 "sweetgum":{"dir":"american-sweetgum-v41r7f-broad-root-foot","master":(47828362,"5d7c64979fda431761899995250117d1cabcc47ef6360a70ecc809a5e6d5d84a"),"author":(8069,"ec720c5fb8ef5d944cdc0cac5ab1b3c3617e572d54e3bf58cee9e5685fbb495f"),"guard":(1525,"7237a93bac2431258cbde150e939ee6a1a927a9f8d9d2c9a6b075f961f7dc03a"),"previous_out":"sweetgum-v41r5-native-root-front-f0506-first","previous_png":"Cambial-sweetgum-adult-root-front-f0506.png","previous_png_sha":"f4b8e391239dd04aae47b0d2e01e80e9d594b9544bce0ee94896f6febf562faa","previous_receipt_sha":"4be96835621a7926f8071260c5825ec4962aa600967db25d644900eccc417c6e","previous_schema":"anuxeve.rare-tree.r5-matched-root-lens-native-optics.v1","previous_shot":"adult-root-front","previous_image_master":"625a90e9f5204d446470f1beeaa9828cdb56123c033b730a6e5c0e1d67b46cdd","previous_size":[768,512],"crop":[149,84,604,451],"size":[455,367],"margin":40.,"plan":"cambial_close_review_plan_v2.json","plan_pin":(18809,"77fac29fc899614d66c0ace2cd4b4396197dc9640886787787680a81571f4755"),"old_stage_pin":(3051,"c0b080f1e27f3cd13c918ee83d364c0c0ef6d1ff0257d2155270210d615f3555"),"projection_sha":"ccacf62a3c48222995f6f7ec699341589f6c60f0773b1a86dabc5c69e784cc95","scope":"Actual prior independently guarded R5 full root view rejected as production; R6 full native optical timeout retained, no R6 optical image claimed. Distinct R7 same-lens crop, not a retry or full-frame replacement.","crop_scope":"Distinct 455x367 crop at actual prior 768x512 40mm camera and exact same ray density, 42.5% of original full primary rays; OIDN edge context differs from prior full frame. R6 full timeout retained."}}
def pin(p):
 with p.open("rb")as f:return(p.stat().st_size,hashlib.file_digest(f,"sha256").hexdigest())
def info(p):
 q=pin(p);return {"bytes":q[0],"sha256":q[1]}
def read(p):return json.loads(p.read_bytes())
def config_edit(t,n,v):
 a=next(q for q in ast.parse(t).body if isinstance(q,ast.Assign)and any(isinstance(z,ast.Name)and z.id==n for z in q.targets))
 return "".join(t.splitlines(keepends=True)[:a.lineno-1])+n+"="+repr(v)+"\n"+"".join(t.splitlines(keepends=True)[a.end_lineno:])
def write(p,s):
 if p.suffix==".py":compile(s,p.name,"exec")
 with p.open("x")as f:f.write(s)
 return pin(p)
def main(k,rbsha,rgsha):
 a=ACTUAL[k];m=read(R/"source-manifest.json");p=m["species"][k];assert pin(R/"source-manifest.json")== (31198,"37343ff6ec7cfbc991135faa3ad54243bf5bb3f9ff69604846e2be24eb1114b1")
 A=B/(a["dir"]+"-native-author-first");Q=B/(a["dir"]+"-native-reopen-first");rn="R7-Broad-Rooted-Foot-Native-Guard-Receipt.json";M=A/p["new_master_name"];AR=A/p["new_master_name"].replace(".blend",".author.json");AG=Path(str(A)+"-state")/rn;RB=Q/"Native-Lifecycle-Readback.json";RG=Path(str(Q)+"-state")/rn
 assert pin(M)==a["master"]and pin(AR)==a["author"]and pin(AG)[1]==a["guard"][1]and pin(RB)[1]==rbsha and pin(RG)[1]==rgsha
 # Receipt length is independently measured from its exact pinned SHA,
 # never assumed from another species' variable receipt JSON.
 na,ga,rd,gr=map(read,(AR,AG,RB,RG));assert ga["result"]==gr["result"]=="success"and ga["schema"]==gr["schema"]=="anuxeve.rare-tree.r7-broad-rooted-foot-native-slot.v1"and rd["master_sha256"]==a["master"][1]and rd["source_unchanged"] and rd["author_receipt_sha256"]==a["author"][1]and na["actual_new_native_keys"]==rd["actual_new_native_keys"]
 prev=B/a["previous_out"];png=prev/a["previous_png"];w=prev/"Native-Cambial-Review-Receipt.json";assert pin(png)[1]==a["previous_png_sha"]and pin(w)[1]==a["previous_receipt_sha"]
 proj=R/f"{k}-Actual-R7-Broad-Rooted-Foot-Same-Lens-Projection-Plan.json";assert pin(proj)[1]==a["projection_sha"]and pin(OLD/a["plan"])==a["plan_pin"]and pin(B/p["old_species_stage"]/"source-manifest.json")==a["old_stage_pin"]
 c={"name":M.name,"title":p["new_scene_name"],"edition":p["edition"],"shot":"adult-root-front-cropped","plan_sha":a["plan_pin"][1],"master":list(a["master"]),"author":list(a["author"]),"readback":list(pin(RB)),"prior_master":p["master"]["sha256"],"previous_png":a["previous_png_sha"],"previous_witness":a["previous_receipt_sha"],"previous_image_master":a["previous_image_master"],"previous_shot":a["previous_shot"],"prior_scope":a["scope"],"crop":a["crop"],"min_crop_margin":a["margin"],"crop_scope":a["crop_scope"]}
 g={"plan_rel":str((OLD/a["plan"]).relative_to(B)),"plan":a["plan_pin"],"old_source_manifest_rel":str((B/p["old_species_stage"]/"source-manifest.json").relative_to(B)),"old_source_manifest":a["old_stage_pin"],"projection_name":proj.name,"projection":pin(proj),"author_dir":A.name,"reopen_dir":Q.name,"master":a["master"],"ar":a["author"],"ag":pin(AG),"rb":pin(RB),"rg":pin(RG),"previous_png_rel":str(png.relative_to(B)),"previous_receipt_rel":str(w.relative_to(B)),"prevpng":pin(png),"prevw":pin(w),"previous_schema":a["previous_schema"],"previous_image_master":a["previous_image_master"],"previous_shot":a["previous_shot"],"previous_size":a["previous_size"],"crop":a["crop"],"size":a["size"],"min_crop_margin":a["margin"]}
 out=P/k;out.mkdir(exist_ok=False)
 n=config_edit((P/"r7_broad_foot_optical_renderer_template.py").read_text(),"CONFIG",{k:c});np=write(out/"r7_broad_foot_optical_renderer.py",n);z=config_edit((P/"r7_broad_foot_optical_guard_template.py").read_text(),"CFG",{k:g});z=config_edit(z,"RENDER",np);gp=write(out/"r7_broad_foot_optical_guard.py",z)
 runner='''#!/usr/bin/env bash
# Root-only one native matched R7 rooted-foot optical slot.
set -euo pipefail
B=/workspace/shared/rare-trees-dec25
P="$B/paired-native-r7-broad-root-foot-matched-optical-source/''' + k + '''"
O="$B/''' + ("ginkgo-v52r7f"if k=="ginkgo"else"sweetgum-v41r7f")+'''-native-root-crop-f0506-first"
T="$O-state";test ! -e "$O";test ! -e "$T";mkdir -m 700 "$O" "$T"
exec env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python -B "$P/r7_broad_foot_optical_guard.py" --species '''+k+''' --authorization rare-r7-broad-rooted-foot-one-matched-native-optical-shot --base "$B" --stage "$P" --out "$O" --state "$T"
'''
 rp=write(out/"root-run-r7-matched-optics-local.sh",runner)
 d={"species":k,"actual_native_master":info(M),"actual_native_author":info(AR),"actual_native_author_guard":info(AG),"actual_native_stock":info(RB),"actual_native_stock_guard":info(RG),"actual_previous_optical_png":info(png),"actual_previous_optical_receipt":info(w),"actual_projection_source":info(proj),"source_only_members":{q.name:info(q)for q in out.iterdir()},"scope":a["scope"]}
 f=out/"source-handoff-manifest.json";write(f,json.dumps(d,sort_keys=True,indent=2)+"\n");print(k,"manifest",pin(f),"renderer",np,"guard",gp,"runner",rp,flush=True)
if __name__=="__main__":main(*sys.argv[1:])
