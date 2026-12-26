"""Materialize exact post-stock R6 matched native root optical wrapper and
same original R5 camera/guard. No native launch, no old source modifications.
"""
import ast,hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent;B=P.parent;OLD=B/"paired-r5-rounded-root-matched-optical-source";R=B/"paired-r6-real-rounded-root-grade-source-study"
ACTUAL={"ginkgo":("autumn-gold-ginkgo-v52r6-living-crests-and-fissures","Autumn-Gold-Ginkgo-Living-Crests-and-Fissures-v5.2r6","ginkgo-v52r5-native-root-crop-f0506-first","ginkgo-v52r6-native-root-crop-f0506-first",(72125720,"ebba271bc7ca4c4fb53a4a7ff472b569d80dab34e1052df2e2d1d1caf66509fa"),(8969,"2f03d425b7347a5bc8ae9f8f984d6b6513d590a71d1c26179ca17b7723919131"),(1636,"b7a518c0034b7d8464796d0110c6f703d2678ea85c76799227041e96395c0ae8")),
"sweetgum":("american-sweetgum-v41r6-living-crests-and-fissures","American-Sweetgum-Living-Crests-and-Fissures-v4.1r6","sweetgum-v41r5-native-root-front-f0506-first","sweetgum-v41r6-native-root-front-f0506-first",(47826659,"52f6203dbdf174651d756acb8946e7a0d5a1878ac6bb0e7e67caa8b243c65064"),(8815,"7097433fa80ec06fe4e02fc4f1d5c9813de8db05bb997cf04e455c9f9146dd44"),(1636,"5a50edecf1ebd14ca12d3e41357a045c3a7fdf1456c7d4e21b34e0593f82e7ac"))}
def pin(p):return (p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest())
def read(p):return json.loads(p.read_bytes())
def config(t,n):
 return ast.literal_eval(next(q.value for q in ast.parse(t).body if isinstance(q,ast.Assign) and any(isinstance(z,ast.Name)and z.id==n for z in q.targets)))
def config_edit(t,n,v):
 a=next(q for q in ast.parse(t).body if isinstance(q,ast.Assign)and any(isinstance(z,ast.Name)and z.id==n for z in q.targets))
 return "".join(t.splitlines(keepends=True)[:a.lineno-1])+n+"="+repr(v)+"\n"+"".join(t.splitlines(keepends=True)[a.end_lineno:])
def one(t,a,b):assert t.count(a)==1,(a,t.count(a));return t.replace(a,b)
def write(n,body):
 q=P/n;assert not q.exists(),q
 if n.endswith(".py"):compile(body,n,"exec")
 q.open("x").write(body);return pin(q)
def main(expected):
 # Independently supplied actual independent stock receipt SHA pins from
 # root after exact current native run; never trust auto-discovered files.
 assert set(expected)==set(ACTUAL)
 assert pin(OLD/"paired_root_r5_matched_native.py")==(12780,"4afe29f93e26d08cd159fa722eaad9e445249311b4d9b8266e22f22c3fed133a")
 assert pin(OLD/"paired_root_r5_matched_guard.py")==(16120,"94caa2595cbc6243034a2762c311908eb194808269acf099c913ea18a352c163")
 assert pin(R/"source-manifest.json")==(10462,"212d348e4106bee5e1b3954a2c9151636245fc97b61d4253ad498df78847b7d2")
 sid=read(P/"R6-Actual-Scene-ID-Readback.json");m=read(R/"source-manifest.json")
 n=(OLD/"paired_root_r5_matched_native.py").read_text();g=(OLD/"paired_root_r5_matched_guard.py").read_text();nc=config(n,"CONFIG");gc=config(g,"CFG");RN="R6-Side-Root-Mantle-Native-Guard-Receipt.json"
 for k,(d,b,prev,output,master,author,guard) in ACTUAL.items():
  a=B/(d+"-native-author-first");r=B/(d+"-native-reopen-first");f=a/(b+".blend");ar=a/(b+".author.json");ag=Path(str(a)+"-state")/RN;rb=r/"Native-Lifecycle-Readback.json";rg=Path(str(r)+"-state")/RN;prev=B/prev;pr=prev/"Native-Cambial-Review-Receipt.json";pj=read(pr);png=prev/pj["sanitized_png"]["file"];p=m["actual_parents"][k]
  assert pin(f)==master and pin(ar)==author and pin(ag)==guard and [pin(rb)[1],pin(rg)[1]]==expected[k]
  na,ga,rd,gr=map(read,(ar,ag,rb,rg));assert ga["schema"]==gr["schema"]=="anuxeve.rare-tree.r6-rounded-side-root-mantle-native-slot.v1" and ga["result"]==gr["result"]=="success" and rd["source_unchanged"]is True and rd["master_sha256"]==master[1]and rd["author_receipt_sha256"]==author[1]and na["physical_fracture_graph"]==rd["physical_fracture_graph"]
  assert sid[k]["actual_saved_scene_id"]["actual_name"]==p["future_title"] and sid[k]["actual_saved_scene_id"]["actual_name_bytes"]<63
  nc[k].update(name=f.name,title=p["future_title"],edition=p["future_edition"],master=list(master),author=list(author),readback=list(pin(rb)),prior_master=p["master"]["sha256"],previous_png=pin(png)[1],previous_witness=pin(pr)[1],prior_scope="Actual previous independently guarded R5 root optics same lens, partial geometry improvement but art rejected; real existing source.")
  gc[k].update(master=master,ag=guard,ar=author,rg=pin(rg),rb=pin(rb),prevpng=pin(png),prevw=pin(pr),projection=pin(P/f"{k}-R6-Exact-Root-Saved-Source-Same-Lens-Projection.json"))
  assert gc[k]["pin"]==pin(P/gc[k]["plan"])
 n=config_edit(n,"CONFIG",nc);n=n.replace("new R5 native scene","new R6 native scene").replace('NOTE="05 | Rounded original root bodies and living fissures"','NOTE="06 | Living rounded root crests and fine fissures"').replace('"04 | Metric root crests, living bark and fine turf"','"05 | Rounded original root bodies and living fissures"').replace("actual_r4_parent_sha256","actual_r5_parent_sha256").replace("earlier_r4_native_note_sha256","earlier_r5_native_note_sha256").replace("r5-matched-root-lens-native-optics","r6-matched-root-lens-native-optics").replace("independent reopened r5","independent reopened r6").replace("same r4 native lens","same r5 native lens").replace("earlier matched r4,","earlier matched r5,").replace("inherited lens r5 rounded root","inherited lens r6 rounded side root and actual coarse mantle")
 n=one(n,'("bark_fields","bark_graphs","curvilinear_chart","actual_grass","protected_scene_sha256")','("bark_fields","bark_graphs","physical_fracture_graph","curvilinear_chart","actual_grass","protected_scene_sha256")')
 np=write("paired_root_r6_matched_native.py",n);g=config_edit(g,"CFG",gc)
 g=one(g,'MANIFEST=(12090, \'78a30579702b1cfab14cb0d644932ec25f7814949229d637bf80aff6148813bf\')' if "MANIFEST=(12090, '" in g else 'MANIFEST=(12090,"78a30579702b1cfab14cb0d644932ec25f7814949229d637bf80aff6148813bf")','MANIFEST='+repr(pin(R/"source-manifest.json")))
 # Exact previous generator writes repr tuples, no unknown textual normalization.
 g=one(g,'RENDER=(12780, \'4afe29f93e26d08cd159fa722eaad9e445249311b4d9b8266e22f22c3fed133a\')','RENDER='+repr(np))
 sid5=pin(OLD/"R5-Actual-Scene-ID-Readback.json");g=one(g,'SCENE_ID='+repr(sid5),'SCENE_ID='+repr(pin(P/"R6-Actual-Scene-ID-Readback.json")))
 g=g.replace("rare-r5-rounded-original-root-one-matched-optical-shot","rare-r6-rounded-side-root-mantle-one-matched-optical-shot").replace("paired_root_r5_matched_native.py","paired_root_r6_matched_native.py").replace("R5-Actual-Scene-ID-Readback.json","R6-Actual-Scene-ID-Readback.json").replace('{k}-R5-Same-Lens-Saved-Source-Projection.json','{k}-R6-Exact-Root-Saved-Source-Same-Lens-Projection.json')
 g=g.replace('projection_source["after_saved_r5"]','projection_source["candidate_saved_r6"]').replace('sj["actual_saved_scene_id"]["actual_name_bytes"]==63','sj["actual_saved_scene_id"]["actual_name_bytes"]<63 and sj["actual_saved_scene_id"]["actual_name"]==p["future_title"]').replace('projection_source["actual_prior_r4_optical_receipt_sha256"]','projection_source["actual_previous_R5_optical_receipt"]').replace('projection_source["actual_prior_r4_camera"]','projection_source["actual_prior_same_camera"]').replace('sp["actual_saved_source_root_counts"]','sp["actual_visible_root_source_counts"]').replace('sp["same_crop_margin_pixels"]','sp["original_same_crop_margins_pixels"]').replace('projection_source["actual_current_stock_candidate_adult_sha256"]','projection_source["candidate_r6_exact_adult_key_sha256"]')
 g=g.replace("anuxeve.rare-tree.r4-matched-root-lens-native-optics.v1","anuxeve.rare-tree.r5-matched-root-lens-native-optics.v1").replace("anuxeve.rare-tree.r5-rounded-original-root-bark-native-slot.v1","anuxeve.rare-tree.r6-rounded-side-root-mantle-native-slot.v1").replace("actual_r4_parent_sha256","actual_r5_parent_sha256").replace("actual_r4_parent_stock_readback_sha256","actual_r5_parent_stock_readback_sha256").replace("actual_r4_parent_stock_guard_sha256","actual_r5_parent_stock_guard_sha256")
 g=one(g,'rr["exact_actual_scene_id_proof_sha256"]==SCENE_ID[1] and rr["actual_saved_scene_id_name"]==sj["actual_saved_scene_id"]["actual_name"] and ','sj["actual_saved_scene_id"]["actual_name"]==p["future_title"] and ')
 g=one(g,'("bark_fields","bark_graphs","curvilinear_chart","actual_grass","protected_scene_sha256")','("bark_fields","bark_graphs","physical_fracture_graph","curvilinear_chart","actual_grass","protected_scene_sha256")')
 g=g.replace('d["schema"]=="anuxeve.rare-tree.r5-matched-root-lens-native-optics.v1"','d["schema"]=="anuxeve.rare-tree.r6-matched-root-lens-native-optics.v1"').replace("anuxeve.rare-tree.r5-rounded-root-matched-optical-slot.v1","anuxeve.rare-tree.r6-rounded-side-root-mantle-matched-optical-slot.v1")
 g=g.replace("new R5","new R6").replace("prior R4 reference","prior R5 reference").replace("earlier r4","earlier r5").replace("matched native r4 pixels","matched native r5 pixels").replace("earlier guarded R4","earlier guarded R5").replace("saved R5 editable","saved R6 editable").replace("actual R5 local original root","actual R6 local original root").replace("actual independent R5 root","actual independent R6 root").replace("same-lens R5 source","same-lens R6 source").replace("previous r4 camera","previous r5 camera")
 gp=write("paired_root_r6_matched_guard.py",g)
 cmd=(OLD/"root-run-r5-matched-optical-local.sh").read_text().replace("actual R5","actual R6").replace("paired-r5-rounded-buttress-source-study","paired-r6-real-rounded-root-grade-source-study").replace("paired-r5-rounded-root-matched-optical-source","paired-r6-side-root-mantle-matched-optical-source")
 for k,(d,b,prev,output,master,author,guard) in ACTUAL.items():
  v=(B/"paired-r5-rounded-buttress-source-study"/"source-manifest.json");c=read(v)["actual_parents"][k];oldstem=c["future_name"].replace(".blend","");oldbase=("autumn-gold-ginkgo-v52r5-rounded-root-bodies"if k=="ginkgo"else"american-sweetgum-v41r5-rounded-root-bodies")
  # Replace new input/output paths only; actual previous image now R5.
  cmd=cmd.replace(oldbase+"-native-author-first",d+"-native-author-first").replace(oldbase+"-native-reopen-exact-scene-id-first",d+"-native-reopen-first").replace(oldstem,b)
  oldout=prev;prior=("ginkgo-v52r4-native-root-crop-f0506-first"if k=="ginkgo"else"sweetgum-v41r4-native-root-front-f0506-first")
  cmd=cmd.replace('O="$B/'+oldout+'"','O="$B/'+output+'"').replace('P="$B/'+prior+'"','P="$B/'+prev+'"')
 cmd=cmd.replace("R5-Rounded-Original-Root-Bark-Native-Guard-Receipt.json",RN).replace("paired_root_r5_matched_guard.py","paired_root_r6_matched_guard.py").replace("rare-r5-rounded-original-root-one-matched-optical-shot","rare-r6-rounded-side-root-mantle-one-matched-optical-shot")
 cp=write("root-run-r6-matched-optical-local.sh",cmd);print("renderer",np,"guard",gp,"command",cp)
if __name__=="__main__":
 import sys
 main(json.loads(sys.argv[1]))
