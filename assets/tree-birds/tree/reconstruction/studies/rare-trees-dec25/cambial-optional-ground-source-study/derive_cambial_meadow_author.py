#!/usr/bin/env python3
"""Emit an OPTIONAL new additive author-source revision for close meadow detail.

Do not use on the sealed V4/V5 source directory in place. A future root must
independently verify the actual native predecessor and authorize its distinct
new source closure/guard before authoring. This tool only emits text to stdout.
"""
import argparse,hashlib,re,sys
from pathlib import Path
PINS={"sweetgum":(4,"59ad1e8897685c020f8b39c54d7f86feae2d74509f81fd1c18c6961aa36a25d5",
 "American-Sweetgum-Cambial-Crown-v4.blend","American Sweetgum | Cambial Crown",
 "American-Sweetgum-Cambial-Meadow-v5.blend","American Sweetgum | Cambial Meadow"),
 "ginkgo":(5,"c866554681f379a3ee2332b27256295753f422b1ea44b06453c522165613eb60",
 "Autumn-Gold-Ginkgo-Cambial-Crown-v5.blend","Autumn Gold Ginkgo | Cambial Crown",
 "Autumn-Gold-Ginkgo-Cambial-Meadow-v6.blend","Autumn Gold Ginkgo | Cambial Meadow")}
def need(x,m):
 if not x:raise RuntimeError(m)
def main():
 p=argparse.ArgumentParser();p.add_argument("--species",choices=tuple(PINS),required=True);p.add_argument("--sealed-author",type=Path,required=True)
 p.add_argument("--verified-clean-predecessor-sha",required=True)
 a=p.parse_args();old,h,name,title,newname,newtitle=PINS[a.species];b=a.sealed_author.read_bytes()
 need(a.sealed_author.is_file() and not a.sealed_author.is_symlink() and hashlib.sha256(b).hexdigest()==h,"exact sealed source only")
 need(re.fullmatch(r"[0-9a-f]{64}",a.verified_clean_predecessor_sha) and a.verified_clean_predecessor_sha!="0"*64,"actual independently verified native predecessor required")
 s=b.decode("utf-8")
 def rep(x,y):
  nonlocal s
  need(s.count(x)==1,"exact sealed patch anchor");s=s.replace(x,y)
 rep("from cambial_geometry import CambialPlant as Plant","from cambial_geometry import CambialPlant as Plant\nfrom ground_cambial_detail import add_cambial_grass")
 rep('SOURCE_NAMES=("botanical_geometry.py","botanical_presets.py","botanical_nodes.py","cambial_geometry.py","author_rare_tree.py")',
     'SOURCE_NAMES=("botanical_geometry.py","botanical_presets.py","botanical_nodes.py","cambial_geometry.py","ground_cambial_detail.py","author_rare_tree.py")')
 rep("def yard(sc,w,spec):","def yard(sc,w,spec,p):")
 first=s.index(' r=random.Random(spec["seed"]+555);ve=[];fa=[];mk=[];gk=spec["kind"]=="ginkgo"')
 marker=' mesh(w,"Creased grass and dry fine stems",ve,fa,mts,mk)\n';last=s.index(marker,first)+len(marker)
 s=s[:first]+" gk=spec['kind']=='ginkgo';grass,grass_witness=add_cambial_grass(sc,w,spec,p,mesh,material)\n"+s[last:]
 rep("def cameras(sc,w,p):"," return grass_witness\ndef cameras(sc,w,p):")
 rep(" yard(s,earth,c);ob,front,right=cameras(s,cams,p);"," grass_witness=yard(s,earth,c,p);ob,front,right=cameras(s,cams,p);")
 rep('"continuous_cambial_surface":p.witness(),','"continuous_cambial_surface":p.witness(),"ground_close_geometry":grass_witness,')
 rep('len(science["source_script_sha256"])==5','len(science["source_script_sha256"])==6')
 rep(f'"edition":"native-v{old}"',f'"edition":"native-v{old+1}"')
 s,n=re.subn(r'"previous_v'+str(old-1)+r'_clean_native_sha256":"[a-f0-9]{64}",',
  '"previous_v'+str(old)+'_clean_native_sha256":"'+a.verified_clean_predecessor_sha+'",',s)
 need(n==1,"actual new predecessor field")
 rep(name,newname);rep(title,newtitle)
 need(name not in s and title not in s and "def yard(sc,w,spec,p)" in s,"distinct additive native output identity")
 compile(s,"new_cambial_meadow_author.py","exec")
 sys.stdout.write(s)
if __name__=="__main__":main()
