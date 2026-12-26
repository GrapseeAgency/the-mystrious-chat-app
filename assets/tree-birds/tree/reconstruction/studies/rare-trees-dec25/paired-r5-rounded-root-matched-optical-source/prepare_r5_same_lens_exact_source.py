"""Seal exact R5 separately verified source/receipt optics after both real stock passes.
No native launch: adapts the already native-passed R4 matched renderer and official
proof guard only to observed exact current R5 inputs, same physical camera and caps.
"""
import ast,hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent;B=P.parent;R=B/"paired-r4-root-grain-matched-optical-source";SOURCE=B/"paired-r5-rounded-buttress-source-study"
SPECS={"ginkgo":("autumn-gold-ginkgo-v52r5-rounded-root-bodies","Autumn-Gold-Ginkgo-Rounded-Root-Bodies-v5.2r5","ginkgo-v52r4-native-root-crop-f0506-first"),"sweetgum":("american-sweetgum-v41r5-rounded-root-bodies","American-Sweetgum-Rounded-Root-Bodies-v4.1r5","sweetgum-v41r4-native-root-front-f0506-first")}
SCHEMA="anuxeve.rare-tree.r5-rounded-original-root-bark-native-slot.v1"
ACTUAL_STOCK={"ginkgo":((23018,"6ab8e1534d87da86c432dc933cb741b4f2699b1aaed53d133b956680401dd13b"),(1723,"865d50b12d11ad6fb53634e2156eac1467ce24acf1e1818a870b93f91384ec5d")),"sweetgum":((28726,"89975edb0235bc876e11646a2492457de9e36e97e4160b24c1ff98193766ee8e"),(1724,"b1401ade741a8e6aa4758817778a478b31c684339be3c3df80aa4284923b85d7"))}
def pin(p):return (p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest())
def rd(p):return json.loads(p.read_bytes())
def exact(n,o,new):
 assert n.count(o)==1,(o,n.count(o));return n.replace(o,new)
def config(t,n):return ast.literal_eval(next(q.value for q in ast.parse(t).body if isinstance(q,ast.Assign) and any(isinstance(z,ast.Name) and z.id==n for z in q.targets)))
def config_edit(t,n,v):
 a=next(q for q in ast.parse(t).body if isinstance(q,ast.Assign) and any(isinstance(z,ast.Name) and z.id==n for z in q.targets))
 return "".join(t.splitlines(keepends=True)[:a.lineno-1])+n+"="+repr(v)+"\n"+"".join(t.splitlines(keepends=True)[a.end_lineno:])
def write(n,body):
 f=P/n;assert not f.exists(),f
 if n.endswith(".py"):compile(body,n,"exec")
 f.open("x").write(body);return pin(f)
def main():
 assert pin(R/"paired_root_r4_matched_native.py")== (12921,"86f3c8f8149d40f0dc01f040016e49c15b40bfc886943b2a9ff76edfd0d2b144")
 assert pin(R/"paired_root_r4_matched_guard.py")== (16045,"334b26ff136643d16069f2abf7d17a27607e452b23142fb2006f06f584b278b0")
 m=rd(SOURCE/"source-manifest.json");assert pin(SOURCE/"source-manifest.json")== (12090,"78a30579702b1cfab14cb0d644932ec25f7814949229d637bf80aff6148813bf")
 sid=rd(P/"R5-Actual-Scene-ID-Readback.json")
 n=(R/"paired_root_r4_matched_native.py").read_text();g=(R/"paired_root_r4_matched_guard.py").read_text()
 nc=config(n,"CONFIG");gc=config(g,"CFG");proofname="R5-Rounded-Original-Root-Bark-Native-Guard-Receipt.json"
 for k,(d,b,previous) in SPECS.items():
  a=B/(d+"-native-author-first");r=B/(d+"-native-reopen-exact-scene-id-first");pr=B/previous
  ar=a/(b+".author.json");ag=Path(str(a)+"-state")/proofname;rb=r/"Native-Lifecycle-Readback.json";rg=Path(str(r)+"-state")/proofname;f=a/(b+".blend")
  old=pr/"Native-Cambial-Review-Receipt.json";j=rd(old);pp=pr/j["sanitized_png"]["file"];p=m["actual_parents"][k]
  assert (pin(rb),pin(rg))==ACTUAL_STOCK[k]
  aa,aa_g,rr,rr_g=map(rd,(ar,ag,rb,rg))
  assert aa_g["schema"]==rr_g["schema"]==SCHEMA and rr_g["result"]==aa_g["result"]=="success" and rr["source_unchanged"] and rr["master_sha256"]==sid[k]["master_sha256"]==pin(f)[1] and rr_g["exact_actual_scene_id_proof_sha256"]==pin(P/"R5-Actual-Scene-ID-Readback.json")[1] and rr_g["actual_saved_scene_id_name"]==sid[k]["actual_saved_scene_id"]["actual_name"]
  assert aa["new_master"]=={"name":f.name,"bytes":pin(f)[0],"sha256":pin(f)[1]} and rr["author_receipt_sha256"]==pin(ar)[1]
  v=nc[k];v.update(name=f.name,title=sid[k]["actual_saved_scene_id"]["actual_name"],edition=p["future_edition"],master=list(pin(f)),author=list(pin(ar)),readback=list(pin(rb)),prior_master=p["master"]["sha256"],previous_png=pin(pp)[1],previous_witness=pin(old)[1],prior_scope="Actual previous independently guarded R4 matched root native optical pixels, art rejected; exact physical camera and genuine earlier source.")
  cfg=gc[k];cfg.update(master=pin(f),ag=pin(ag),ar=pin(ar),rg=pin(rg),rb=pin(rb),prevpng=pin(pp),prevw=pin(old),projection=pin(P/f"{k}-R5-Same-Lens-Saved-Source-Projection.json"))
  assert cfg["pin"]==pin(P/cfg["plan"])
 n=config_edit(n,"CONFIG",nc)
 n=n.replace('new R4 native scene','new R5 native scene').replace('NOTE="04 | Metric root crests, living bark and fine turf"','NOTE="05 | Rounded original root bodies and living fissures"').replace('"03 | Fine tapered roots, real loam and curved meadow"','"04 | Metric root crests, living bark and fine turf"')
 n=n.replace("actual_r3_parent_sha256","actual_r4_parent_sha256").replace("earlier_r3_native_note_sha256","earlier_r4_native_note_sha256")
 n=n.replace("root_source_proof_sha256","geometry_source_proof_sha256").replace('"meadow_contact_proof_sha256":ar["meadow_contact_proof_sha256"],"fine_grass_source_proof_sha256":ar["fine_grass_source_proof_sha256"],','"turf_source_proof_sha256":ar["turf_source_proof_sha256"],')
 n=n.replace("r4-matched-root-lens-native-optics","r5-matched-root-lens-native-optics").replace("actual newly authored and independent reopened r4","actual newly authored and independent reopened r5").replace("same r3 native lens","same r4 native lens").replace("earlier matched r3,","earlier matched r4,").replace("inherited lens r4 root","inherited lens r5 rounded root")
 assert all(x not in n for x in ("actual_r3_parent_sha256","meadow_contact_proof_sha256","fine_grass_source_proof_sha256"))
 rp=write("paired_root_r5_matched_native.py",n)
 g=config_edit(g,"CFG",gc)
 g=exact(g,'MANIFEST=(7891,"a895b94165e82a22a53639844a392d14ae746642068184ced065cf7b4616e1b1")','MANIFEST='+repr(pin(SOURCE/"source-manifest.json")))
 g=exact(g,'RENDER=(12921,"86f3c8f8149d40f0dc01f040016e49c15b40bfc886943b2a9ff76edfd0d2b144")','RENDER='+repr(rp))
 g=g.replace('rare-r4-root-grain-one-matched-optical-shot','rare-r5-rounded-original-root-one-matched-optical-shot').replace('paired_root_r4_matched_native.py','paired_root_r5_matched_native.py')
 g=g.replace('RECOVERY=(3854,"6093e54ac00099b9f14efdd89082f4e348652f56e07aa06154d3b1bd6a72a953")','SCENE_ID='+repr(pin(P/"R5-Actual-Scene-ID-Readback.json")))
 g=g.replace('anuxeve.rare-tree.fine-root-garden-r3-matched-native-optics.v1','anuxeve.rare-tree.r4-matched-root-lens-native-optics.v1')
 first=g.index(' if k=="ginkgo":\n  recover=');last=g.index(' for n,v in m["files"].items():',first)
 check=''' need(previous["sanitized_png"]=={"file":prevpng.name,**rec(pb)} and ps==pb and not pm and pi==previous["original_idat_chunks_crc_sha256"] and pr==previous["same_filtered_scanline_sha256"] and p["actual_prior_optical_receipt"]==file_info(prevrec) and previous["actual_native_guard"]["native_master_sha256"]==p["master"]["sha256"],"true earlier guarded R4 source and exact metadata-safe original pixels")
 side=checked(review/"R5-Actual-Scene-ID-Readback.json",tup(SCENE_ID));pins[side]=tup(SCENE_ID);sj=json.loads(side.read_bytes())[k]
 pj=checked(review/f"{k}-R5-Same-Lens-Saved-Source-Projection.json",tup(c["projection"]));pins[pj]=tup(c["projection"]);projection_source=json.loads(pj.read_bytes())
 sp=projection_source["after_saved_r5"]
 need(sj["master_sha256"]==c["master"][1] and sj["actual_saved_scene_id"]["actual_name_bytes"]==63 and projection_source["actual_prior_r4_optical_receipt_sha256"]==c["prevw"][1] and projection_source["actual_prior_r4_camera"]==previous["camera"] and sp["inside_fraction"]==1. and len(sp["actual_saved_source_root_counts"])==7 and min(sp["actual_saved_source_root_counts"].values())>10 and min(sp["same_crop_margin_pixels"])>=16.,"actual same-lens original saved-source R5 crop and all seven true rooted shoulders preflight")
'''
 g=g[:first]+check+g[last:]
 g=exact(g,'proof_names={"root":p["geometry_proof"],"bark":"Paired-R4-Curvilinear-Bark-Stock-Proof.json","meadow":p["existing_meadow_proof"],"fine_grass":p["fine_grass_proof"]}','proof_names={"root":p["geometry_proof"],"bark":p["bark_proof"],"turf":p["turf_proof"]}')
 g=g.replace("anuxeve.rare-tree.paired-r4-root-grain-turf-native-slot.v1",SCHEMA).replace("actual_r3_parent_sha256","actual_r4_parent_sha256").replace("actual_r3_parent_stock_readback_sha256","actual_r4_parent_stock_readback_sha256").replace("actual_r3_parent_stock_guard_sha256","actual_r4_parent_stock_guard_sha256")
 g=exact(g,'keys=rj["all_age"]["keys"]','keys=rj["all_age_witnesses"]')
 g=exact(g,'all(q["strict_gate"] is None or q["strict_gate"]["strict_nonadjacent_cross_pairs"]==0 for q in keys)','not rj["failures"] and all(q["strict_gate"] is None or (q["strict_gate"]["strict_nonadjacent_cross_pairs"]==0 and q["whole_actual_changed_face_gate"]["strict_cross_pairs"]==0) for q in keys) and projection_source["actual_current_stock_candidate_adult_sha256"]==key_hashes[-1]')
 g=exact(g,'fields={"root":"root_source_proof_sha256","bark":"bark_source_proof_sha256","meadow":"meadow_contact_proof_sha256","fine_grass":"fine_grass_source_proof_sha256"}','fields={"root":"geometry_source_proof_sha256","bark":"bark_source_proof_sha256","turf":"turf_source_proof_sha256"}')
 g=g.replace('need(all(na[n]==sha(pp[q])','need(rr["exact_actual_scene_id_proof_sha256"]==SCENE_ID[1] and rr["actual_saved_scene_id_name"]==sj["actual_saved_scene_id"]["actual_name"] and all(na[n]==sha(pp[q])')
 g=g.replace('d["schema"]=="anuxeve.rare-tree.r4-matched-root-lens-native-optics.v1"','d["schema"]=="anuxeve.rare-tree.r5-matched-root-lens-native-optics.v1"')
 g=g.replace("anuxeve.rare-tree.r4-root-grain-matched-optical-slot.v1","anuxeve.rare-tree.r5-rounded-root-matched-optical-slot.v1").replace("new R4","new R5").replace("earlier r3","earlier r4").replace("matched native r3 pixels","matched native r4 pixels").replace("saved R4 editable","saved R5 editable").replace("actual R4 local original root","actual R5 local original root").replace("actual independent R4 root","actual independent R5 root").replace("same-lens R4 source","same-lens R5 source").replace("previous r3 camera","previous r4 camera")
 g=g.replace("Prior Ginkgo reference is post-save failure evidence,\nnot a successful guard result.","The prior R4 reference is an actual guarded technical pass,\nart-rejected. No change to native camera/quality/guard.")
 gp=write("paired_root_r5_matched_guard.py",g)
 root=(R/"root-run-matched-optical-local.sh").read_text()
 root=root.replace("actual R4","actual R5").replace("paired-r4-curvilinear-root-source-study","paired-r5-rounded-buttress-source-study").replace("paired-r4-root-grain-matched-optical-source","paired-r5-rounded-root-matched-optical-source")
 root=root.replace("autumn-gold-ginkgo-v52r4-root-grain-native-author-first","autumn-gold-ginkgo-v52r5-rounded-root-bodies-native-author-first").replace("autumn-gold-ginkgo-v52r4-root-grain-native-reopen-first","autumn-gold-ginkgo-v52r5-rounded-root-bodies-native-reopen-exact-scene-id-first").replace("Autumn-Gold-Ginkgo-Root-and-Grain-v5.2r4","Autumn-Gold-Ginkgo-Rounded-Root-Bodies-v5.2r5")
 root=root.replace("american-sweetgum-v41r4-root-grain-native-author-first","american-sweetgum-v41r5-rounded-root-bodies-native-author-first").replace("american-sweetgum-v41r4-root-grain-native-reopen-first","american-sweetgum-v41r5-rounded-root-bodies-native-reopen-exact-scene-id-first").replace("American-Sweetgum-Root-and-Grain-v4.1r4","American-Sweetgum-Rounded-Root-Bodies-v4.1r5")
 root=root.replace('O="$B/ginkgo-v52r4-native-root-crop-f0506-first"','O="$B/ginkgo-v52r5-native-root-crop-f0506-first"').replace('O="$B/sweetgum-v41r4-native-root-front-f0506-first"','O="$B/sweetgum-v41r5-native-root-front-f0506-first"').replace("ginkgo-v52r3-native-root-crop-f0506-first-state/original-native-pngs","ginkgo-v52r4-native-root-crop-f0506-first").replace("sweetgum-v41r3-native-root-front-f0506-first","sweetgum-v41r4-native-root-front-f0506-first").replace("Native-Cambial-Review-Witness.json","Native-Cambial-Review-Receipt.json")
 root=root.replace("R4-Root-Grain-Turf-Native-Guard-Receipt.json",proofname).replace("paired_root_r4_matched_guard.py","paired_root_r5_matched_guard.py").replace("rare-r4-root-grain-one-matched-optical-shot","rare-r5-rounded-original-root-one-matched-optical-shot")
 cp=write("root-run-r5-matched-optical-local.sh",root)
 print("EXACT renderer",rp,"guard",gp,"command",cp)
if __name__=="__main__":main()
