"""Portable exact stored nursery stem shape at its authored peak + original stake cage."""
import argparse, collections, hashlib, importlib.util, json, math, re, struct, sys
from pathlib import Path

MASTER = "89393149a79ca64866d43ec2093e9635107fb79ef039792d911e3398063335a5"
SDNA = "7fc811c2055a2a653231e730d996f9c172df8daee14c659a04eaf4e301ece6a2"
EXPORT = "706c159f7e7d75a3f4f0434f9b8e78ca6fc9c4f359f7279d9f241b1f95f8c5c7"
STEM = "A · stem"
STAKE = "Fujidana · first split stake"
PEAK = "Year 4.00"
FILE = "Wisteria-First-Stake-and-Young-Stem-Saved-Cages.glb"
ACTORS = {
    STEM: ("stem.001", 1464, 1442, 5808, "Kioku • sap through silvered grain", [(1., 0.), (527., 1.)]),
    STAKE: (STAKE, 8, 6, 24, "Fujidana · split cedar end", [(1., 1.), (94., 0.), (320., 1.)]),
}
def need(ok, msg):
    if not ok:
        raise ValueError(msg)
def sha(b):
    return hashlib.sha256(b).hexdigest()
def digest(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()
def load(p, pin):
    need(not p.is_symlink() and digest(p) == pin, "wrong published helper")
    spec = importlib.util.spec_from_file_location(p.stem, p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod
def compact(obj):
    return json.dumps(obj, ensure_ascii=False, allow_nan=False, separators=(",", ":")).encode()
def extract(source, D):
    schema, layout = D.parse_dna(next(row[5] for row in D.files(source) if row[0] == b"DNA1"))
    types = ("Object", "Mesh", "Material", "Key", "KeyBlock", "AnimData", "bAction", "FCurve", "BezTriple", "CustomData", "CustomDataLayer")
    need(all(layout[t][0] == layout[t][2] for t in types), "unsupported exact storage layout")
    get = lambda t, b, k, fmt: D.mp(layout, t, b, k, fmt)
    sl = lambda t, b, k: D.slice_field(layout, t, b, k)
    lb = lambda t, b, k: struct.unpack("<QQ", sl(t, b, k))
    objects, meshes, materials, pool = {}, {}, {}, {}
    def records():
        for code, _, ptr, sdna, count, data in D.files(source):
            yield code, ptr, schema[sdna], count, data
    for code, ptr, t, count, b in records():
        if t in ("AnimData", "bAction", "FCurve", "Key", "KeyBlock"):
            need(ptr not in pool and count == 1, "duplicate exact source owner")
            pool[ptr] = (t, b)
        if code == b"DATA" or t not in ("Object", "Mesh", "Material"):
            continue
        name = D.nname(layout, t, b)
        if t == "Object" and name in ACTORS:
            need(name not in objects, "duplicate source Object")
            objects[name] = b
        if t == "Mesh" and name in {v[0] for v in ACTORS.values()}:
            need(name not in meshes, "duplicate source Mesh")
            meshes[name] = (ptr, b)
        if t == "Material":
            materials[ptr] = name
    def take(p, expected):
        t, b = pool[p]
        need(t == expected, "wrong pinned pointer type: " + expected)
        return b
    def select(pointers, cap=100000):
        need(0 not in pointers and len(pointers) < 260, "unbounded source payload selection")
        out = {}
        for _, p, t, n, data in records():
            if p in pointers:
                need(p not in out and 0 < len(data) < cap, "duplicate or oversized selected raw block")
                out[p] = (t, n, data)
                if len(out) == len(pointers):
                    break
        need(set(out) == pointers, "incomplete raw source payload")
        return out
    refs = set()
    def action(owner_type, b, name):
        ad = take(get(owner_type, b, "adt", "Q"), "AnimData")
        need(not any(lb("AnimData", ad, "drivers")) and not any(lb("AnimData", ad, "nla_tracks"))
             and get("AnimData", ad, "act_influence", "f") == 1., "unproven animation binding")
        a = take(get("AnimData", ad, "action", "Q"), "bAction")
        need(D.nname(layout, "bAction", a) == name and get("bAction", a, "layer_array_num", "i") == 0, "wrong original action")
        head, tail = lb("bAction", a, "curves")
        seen, rows = set(), []
        while head:
            need(head not in seen and len(seen) < 80, "unbounded source action")
            seen.add(head)
            fc = take(head, "FCurve")
            G = lambda k, fmt: get("FCurve", fc, k, fmt)
            need(not G("driver", "Q") and not any(lb("FCurve", fc, "modifiers")) and G("extend", "h") == 0
                 and not G("flag", "h") & ((1 << 4) | (1 << 10)), "unsupported curve")
            p, k = G("rna_path", "Q"), G("bezt", "Q")
            refs.update((p,k))
            rows.append((p, k, G("totvert", "i"), G("array_index", "i")))
            head = G("next", "Q")
        need(tail in seen, "bad original action tail")
        return rows
    picked = {}
    need(set(objects) == set(ACTORS), "source actor identity missing")
    for name, (mn,nv,np,nc,role,vis) in ACTORS.items():
        o = objects[name]; ma,m = meshes[mn]
        O = lambda k, f: get("Object", o, k, f)
        M = lambda k, f: get("Mesh", m, k, f)
        need(O("type","h") == 1 and O("data","Q") == ma and O("parent","Q") == 0
             and not any(lb("Object",o,"constraints"))
             and O("rotmode","h") == int(name == STEM)
             and O("restrictflag","h") == 5
             and bool(lb("Object",o,"modifiers")[0]) == (name == STAKE), "unproven object membership or placement")
        for field, target in (("dloc",[0.]*3),("rot",[0.]*3),("drot",[0.]*3),("dscale",[1.]*3),
                              ("size",[1.]*3),("dquat",[1.,0.,0.,0.])):
            need(O(field,"f") == target, "unexpected source delta: " + field)
        loc,q = O("loc","f"),O("quat","f")
        need(all(math.isfinite(v) and abs(v) < 2 for v in loc) and abs(math.hypot(*q)-1.) < 2e-6
             and (name != STEM or (loc == [0.]*3 and q == [1.,0.,0.,0.])), "unproven saved origin/quaternion")
        need((M("totvert","i"),M("totpoly","i"),M("totloop","i")) == (nv,np,nc)
             and M("totcol","h") == O("totcol","i") == 1, "source topology/role totals differ")
        cds = {}
        for dom in ("vdata","pdata","ldata"):
            cd = sl("Mesh",m,dom)
            p, n = get("CustomData",cd,"layers","Q"),get("CustomData",cd,"totlayer","i")
            need(not get("CustomData",cd,"external","Q") and bool(p) == bool(n), "unresolved mesh table")
            if p:
                cds[dom] = (p,n)
        os = action("Object",o,name+"Action")
        kp = M("key","Q")
        sch, shapes = [], {}
        need(bool(kp) == (name == STEM), "wrong native shape ownership")
        if kp:
            k = take(kp,"Key")
            need(D.nname(layout,"Key",k) == "Key" and get("Key",k,"from","Q") == ma
                 and get("Key",k,"type","B") == 1 and get("Key",k,"flag","h") == 0
                 and get("Key",k,"elemsize","i") == 12, "unsupported relative shape program")
            cur, tail = lb("Key",k,"block")
            need(cur == get("Key",k,"refkey","Q"),"wrong reference shape")
            prev = 0
            while cur:
                b = take(cur,"KeyBlock")
                nm = D.txt(sl("KeyBlock",b,"name"))
                need(len(shapes) < 70 and nm not in shapes and get("KeyBlock",b,"prev","Q") == prev
                     and get("KeyBlock",b,"totelem","i") == nv and not D.txt(sl("KeyBlock",b,"vgroup"))
                     and not any(get("KeyBlock",b,s,"h") for s in ("relative","flag","type"))
                     and get("KeyBlock",b,"curval","f") == 0., "unsupported shape mask/relative ownership")
                shapes[nm] = get("KeyBlock",b,"data","Q")
                prev,cur = cur,get("KeyBlock",b,"next","Q")
            need(prev == tail and next(iter(shapes)) == "Full form" and PEAK in shapes, "missing exact stem shapes")
            sch = action("Key",k,"KeyAction")
            refs.update(shapes[n] for n in ("Full form", PEAK))
        mp,bits,off = M("mat","Q"),O("matbits","Q"),M("poly_offset_indices","Q")
        refs.update((mp,bits,off,*(a for a,n in cds.values())))
        picked[name] = (loc,q,cds,os,sch,shapes,mp,bits,off)
    raw = select(refs)
    def curve_rows(rows):
        result = {}
        for path, kp, n, ix in rows:
            t, count, data = raw[kp]
            need(t == "BezTriple" and n == count and 2 <= n <= 4 and len(data) == 72*n, "wrong exact control count")
            vals = []
            for i in range(n):
                item = data[i*72:(i+1)*72]
                v = get(t,item,"vec","f")
                vals.append((v[3],v[4],get(t,item,"ipo","B")))
            label = (D.txt(raw[path][2]),ix)
            need(label not in result and all(a[0] < b[0] for a,b in zip(vals,vals[1:])), "duplicate or reversed source curve")
            result[label] = vals
        return result
    stem_curves = curve_rows(picked[STEM][4])
    shapes = picked[STEM][5]
    need(set(stem_curves) == {(f'key_blocks["{n}"].value',0) for n in shapes if n != "Full form"},
         "shape action does not cover all original non-reference shapes")
    target = (f'key_blocks["{PEAK}"].value',0)
    positive = [f for f,v,ipo in stem_curves[target] if v == 1.]
    need(len(positive) == 1 and 210.8 < positive[0] < 210.9, "wrong authored nursery key peak")
    frame = positive[0]
    def at(keys):
        need(all(ipo == 1 and v in (0.,1.) for _,v,ipo in keys), "nonlinear/unknown shape keys")
        if frame <= keys[0][0]: return keys[0][1]
        if frame >= keys[-1][0]: return keys[-1][1]
        for a,b in zip(keys,keys[1:]):
            if a[0] <= frame <= b[0]:
                return a[1] + (b[1]-a[1])*(frame-a[0])/(b[0]-a[0])
        raise ValueError("unresolved exact frame")
    need(all(at(c) == float(n == target) for n,c in stem_curves.items()), "original exact peak mixes shapes")
    table = {}
    for name,(_,_,cds,*_) in picked.items():
        fields = {}
        for dom,(p,n) in cds.items():
            kind,count,data = raw[p];sz = layout["CustomDataLayer"][0]
            need(kind == "CustomDataLayer" and count == n and len(data) == n*sz,"wrong exact attribute table")
            for i in range(n):
                b = data[i*sz:(i+1)*sz]
                nm,t = D.txt(sl(kind,b,"name")),get(kind,b,"type","i")
                if (dom,nm,t) in (("vdata","position",48),("ldata",".corner_vert",11),("pdata","material_index",11)):
                    need(nm not in fields,"duplicate source attribute")
                    fields[nm] = get(kind,b,"data","Q")
        need({"position",".corner_vert"} <= set(fields), "missing exact topology attributes")
        table[name] = fields
    arr = select({p for t in table.values() for p in t.values()})
    result = {}
    for name,(loc,q,_,os,sch,shape,mp,bits,off) in picked.items():
        mn,nv,np,nc,role,vis = ACTORS[name]
        rows = curve_rows(os)
        non_view = {k for k in rows if k[0] not in ("hide_viewport","hide_render")}
        need(non_view == ({("color",i) for i in range(4)} if name == STEM else set()), "unresolved object animation")
        for prop in ("hide_viewport","hide_render"):
            keys = rows[(prop,0)]
            need(keys == [(*p,0) for p in vis] and next(v for f,v,_ in reversed(keys) if f <= frame) == 0.,
                 "cohort not authored visible at nursery peak")
        need(len(raw[mp][2]) == 8 and materials[struct.unpack("<Q",raw[mp][2])[0]] == role
             and not any(raw[bits][2]), "original native role mismatch")
        a = table[name]
        t,count,b = arr[a["position"]]
        need(t == "vec3f" and count == nv and len(b) == 12*nv, "wrong mesh position array")
        if shape:
            need(raw[shape["Full form"]][2] == b, "mesh basis diverges from original reference")
            b = raw[shape[PEAK]][2]
        p = struct.unpack(f"<{nv*3}f",b)
        corners = struct.unpack(f"<{nc}i",arr[a[".corner_vert"]][2])
        offs = struct.unpack(f"<{np+1}i",raw[off][2])
        need(offs[0] == 0 and offs[-1] == nc and collections.Counter(y-x for x,y in zip(offs,offs[1:])) ==
             ({4:1440,24:2} if name == STEM else {4:6}) and all(0 <= i < nv for i in corners)
             and all(math.isfinite(v) and abs(v) < 3 for v in p), "unsupported source cage")
        if "material_index" in a:
            need(not any(arr[a["material_index"]][2]), "unhandled per-face material")
        result[name] = dict(xyz=list(zip(p[::3],p[1::3],p[2::3])),
                            faces=[corners[x:y] for x,y in zip(offs,offs[1:])], sha=sha(b), loc=loc,q=q)
    return frame, result, len(stem_curves)

def build(frame, records, key_count, T):
    blob = bytearray(); views = []; acc = []; nodes = []; meshes = []; mats = []; proof = {}
    def put(fmt, values, dim, component, shape, target, span=None):
        blob.extend(b"\0" * (-len(blob)%4))
        payload = struct.pack(f"<{len(values)}{fmt}",*values)
        views.append(dict(buffer=0,byteOffset=len(blob),byteLength=len(payload),target=target))
        a = dict(bufferView=len(views)-1,componentType=component,count=len(values)//dim,type=shape)
        if span: a.update(min=span[0],max=span[1])
        acc.append(a);blob.extend(payload)
        return len(acc)-1,payload
    def qrot(q,v):
        w,x,y,z = q
        a = (x,y,z)
        c = T.cross(a,v)
        return tuple(v[i]+2*(w*c[i]+T.cross(a,c)[i]) for i in range(3))
    exact = []
    for i,(n,r) in enumerate(records.items()):
        p = tuple(map(T.rotate,r["xyz"]))
        ts = [t for f in r["faces"] for t in T.diagonals(f,p,p)]
        need(len(ts) == sum(len(f)-2 for f in r["faces"]),"source triangles incomplete")
        bounds = [list(fn(x) for x in zip(*p)) for fn in (min,max)]
        ia,ab = put("f",[x for v in p for x in v],3,5126,"VEC3",34962,bounds)
        ii,ib = put("H",[x for t in ts for x in t],1,5123,"SCALAR",34963)
        exact.extend(((ia,ab),(ii,ib)))
        normalized = [x/math.hypot(*r["q"]) for x in r["q"]]
        w,x,y,z = normalized
        nodes.append(dict(name=n,mesh=i,translation=T.rotate(r["loc"]),rotation=[x,z,-y,w]))
        meshes.append(dict(name=ACTORS[n][0],primitives=[dict(attributes={"POSITION":ia},indices=ii,material=i,mode=4)]))
        palette = ([.25,.14,.085,1.] if n == STEM else [.48,.31,.16,1.])
        mats.append(dict(name=ACTORS[n][4]+" (neutral display)",extensions={"KHR_materials_unlit":{}},doubleSided=True,
                         pbrMetallicRoughness={"baseColorFactor":palette,"metallicFactor":0.}))
        placed = [tuple(c+d for c,d in zip(r["loc"],qrot(normalized,v))) for v in r["xyz"]]
        native = [list(fn(x) for x in zip(*placed)) for fn in (min,max)]
        need(native[0][2] < 0. and 2. < native[1][2] < 2.6,"full early training scale unsupported")
        proof[n] = dict(source_mesh=ACTORS[n][0], source_position_sha256=r["sha"], original_material_role=ACTORS[n][4],
                        authored_Z_up_bounds_m=native, authored_translation_Z_up_m=r["loc"],
                        authored_quaternion_wxyz=r["q"], stored_shape=PEAK if n == STEM else "raw mesh position",
                        original_visibility_keys=ACTORS[n][5], vertices=len(r["xyz"]), source_polygons=len(r["faces"]),
                        portable_triangles=len(ts), original_modifier_present_not_applied=n == STAKE)
    blob.extend(b"\0" * (-len(blob)%4))
    j = dict(asset=dict(version="2.0",generator="Fujidana first-stake and young-stem stored assembly"),
             scene=0, scenes=[dict(name="First stake and young-stem exact saved cages",nodes=list(range(len(nodes))))],
             nodes=nodes, meshes=meshes, materials=mats, extensionsUsed=["KHR_materials_unlit"],
             buffers=[dict(byteLength=len(blob))],bufferViews=views,accessors=acc)
    jd = compact(j)
    jd += b" " * (-len(jd)%4)
    glb = struct.pack("<4sII",b"glTF",2,28+len(jd)+len(blob))+struct.pack("<I4s",len(jd),b"JSON")+jd+struct.pack("<I4s",len(blob),b"BIN\0")+blob
    parsed = json.loads(glb[20:20+len(jd)])
    binary = glb[28+len(jd):]
    need(parsed == json.loads(compact(j)) and binary == blob and "animations" not in parsed,"GLB structure mismatch")
    for a,b in exact:
        v = parsed["bufferViews"][parsed["accessors"][a]["bufferView"]]
        need(binary[v["byteOffset"]:v["byteOffset"]+v["byteLength"]] == b,"GLB transport changed")
    return glb, dict(asset=FILE, asset_sha256=sha(glb), bytes=len(glb), source_sha256=MASTER,
                     saved_shape_peak_frame=frame, authored_shape_curves_checked=key_count,
                     independent_parentless_original_objects=proof, source_frame_claim="stored key peak only",
                     excluded=["native evaluation","native shaders","stake modifier","loose loop curves","roots",
                               "foliage","soil","hardware contact","app integration","viewer check"])

if __name__ == "__main__":
    sys.dont_write_bytecode = True
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("master","sdna","neutral_exporter","new_output"):
        p.add_argument(key,type=Path)
    a = p.parse_args()
    need(a.master.stat().st_size == 104719949 and digest(a.master) == MASTER and not a.new_output.exists(),
         "wrong immutable original or output already exists")
    D,T = load(a.sdna,SDNA),load(a.neutral_exporter,EXPORT)
    frame, records, keys = extract(a.master,D)
    glb,receipt = build(frame,records,keys,T)
    need(digest(a.master) == MASTER and a.new_output.parent.is_dir(), "source altered or missing output parent")
    a.new_output.mkdir(mode=0o700)
    for n,b in ((FILE,glb),("first-stake-vine.receipt.json",json.dumps(receipt,indent=2,ensure_ascii=False).encode()+b"\n")):
        with (a.new_output/n).open("xb") as f:
            f.write(b)
    print(receipt)
