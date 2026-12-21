#!/usr/bin/env python3
"""Lossless, read-only SDNA check for authored Magnolia Orchard bud/cup stations.

Run: python verify_orchard_station_ledger.py PATH_TO_EXACT_MAGNOLIA_R10.blend
Requires Python 3.11+ and the zstandard Python package. JSON is written to stdout.
No Blender evaluation, render, source save, or remote access.
"""
import hashlib
import io
import json
import re
import struct
import sys
from pathlib import Path

import zstandard

SOURCE_SHA = "9f25761bc645c631be460fcfbd079863273f24b2512f6dea591a36654ef557b7"
SOURCE_BYTES = 103964138
PARENT_COMMIT = "e61e1e44f10e8cec011ff05e6fff7f66e6aea969"
PARENT_GIT_BLOB = "fe4bbe439e58b1a793a4e696d2ec31e64f81e1a4"
SCENE = "01 • Magnolia | Orchard"
CAMERA = "First Wood • orchard"
COLLAR = "R9 Magnolia | orchard | protected collar"
CUP_GRAPH = "Flower • before leaves • When the Cup Leaves the Tree"
BUD_GRAPH = "Bud • winter casing • maturation • Two Winter Buds"
SPUR_GRAPH = "Field / Spur casings • maturation • Two Winter Buds"
CLOCK = 'nodes["Season • day of year"].outputs[0].default_value'
PHASE_KEYS = ((9539, 365, 0), (9540, 1, 1), (9577, 38, 1), (9631, 92, 1))
MARKERS = {
    "25 · Midwinter": 9540,
    "Pink through the casing": 9596,
    "Opening flowers": 9607,
    "Full cups": 9615,
    "25 · Cup season": 9616,
    "Falling tepals": 9631,
    "First leaves": 9651,
}
BANKS = (
    {
        "name": "main",
        "bud": ("Bud • winter casing", "Bud • winter casing • anchors", BUD_GRAPH),
        "cup": ("Flower • before leaves", "Flower • before leaves • anchors", CUP_GRAPH),
        "count": 1796, "ledger_first": 0, "candidates": (50, 1157),
        "digest": "9f5547934b839cba01cc0df0c160e260a99d33289ebc5c742cd428ba9337b591",
    },
    {
        "name": "side",
        "bud": ("Field / Spur casings", "Field / Spur casings • stations", SPUR_GRAPH),
        "cup": ("Field / Side flowers", "Field / Side flowers • stations", CUP_GRAPH),
        "count": 5517, "ledger_first": 43104, "candidates": (100,),
        "digest": "3a2a20dd0b9cc12bf7395f092fdbd2d77d161e31265e0272448fe2350b3f3785",
    },
)

def need(valid, why):
    if not valid:
        raise ValueError(why)

class Source:
    def __init__(self, path):
        self.path = path
        need(path.stat().st_size == SOURCE_BYTES, "R10 source size")
        with path.open("rb") as src:
            need(hashlib.file_digest(src, "sha256").hexdigest() == SOURCE_SHA, "R10 source SHA-256")
        dna, = (b for _, _, _, _, b in self.blocks(lambda code, *_: code == b"DNA1"))
        self.layout = self.layouts(dna)
        self.types = {row[0]: ty for ty, row in self.layout.items()}
        kinds = {
            "bAction", "AnimData", "BezTriple", "FCurve", "Scene", "TimeMarker", "Object",
            "Mesh", "CustomDataLayer", "NodesModifierData", "bNodeTree",
            "Collection", "CollectionObject", "CollectionChild",
        }
        ids = {b"AC", b"SC", b"OB", b"ME", b"NT", b"GR"}
        self.raw = {}
        self.named = {}
        def keep(code, size, _, typ, count):
            name = self.types.get(typ)
            return code in ids or name in kinds and (
                count == 1 or name in {"CustomDataLayer", "BezTriple"}
            ) or typ == 0 and size <= 2048
        for code, ptr, typ, _, data in self.blocks(keep):
            name = self.types[typ]
            self.raw[ptr] = (name, data)
            if code in ids:
                label = self.string(self.field(data, name, "id"), "ID", "name")
                need(label[:2].encode() == code, "ID type")
                label = label[2:]
                need((name, label) not in self.named, "ambiguous named ID")
                self.named[name, label] = ptr

    def blocks(self, keep):
        with self.path.open("rb") as src:
            with io.BufferedReader(zstandard.ZstdDecompressor().stream_reader(src)) as f:
                need(f.read(12) == b"BLENDER-v403", "Blender 4.3 archive format")
                while True:
                    head = f.read(24)
                    need(len(head) == 24, "incomplete Blender block")
                    code, size, ptr, typ, count = struct.unpack("<4siQii", head)
                    code = code.rstrip(b"\0")
                    if code == b"ENDB":
                        return
                    need(0 <= size <= 265 * 2**20, "source block exceeds bound")
                    if keep(code, size, ptr, typ, count):
                        b = f.read(size)
                        need(len(b) == size, "truncated observed block")
                        yield code, ptr, typ, count, b
                    else:
                        for off in range(0, size, 524288):
                            n = min(size - off, 524288)
                            need(len(f.read(n)) == n, "truncated skipped block")

    @staticmethod
    def layouts(dna):
        off = 0
        def consume(n):
            nonlocal off
            v = dna[off:off+n]
            need(len(v) == n, "incomplete SDNA")
            off += n
            return v
        def expect(tag):
            need(consume(4) == tag, "unexpected SDNA tag")
        def u32():
            return struct.unpack("<I", consume(4))[0]
        def u16():
            return struct.unpack("<H", consume(2))[0]
        def align():
            consume(-off % 4)
        def strings():
            rows = []
            for _ in range(u32()):
                n = dna.index(0, off) - off
                rows.append(consume(n+1)[:-1].decode("ascii"))
            align()
            return rows
        expect(b"SDNA")
        expect(b"NAME")
        labels = strings()
        expect(b"TYPE")
        types = strings()
        expect(b"TLEN")
        widths = [u16() for _ in types]
        align()
        expect(b"STRC")
        out = {}
        for idx in range(u32()):
            typ, n = u16(), u16()
            start = 0
            fields = {}
            for _ in range(n):
                t, f = u16(), u16()
                label = labels[f]
                width = 8 if "*" in label else widths[t]
                for factor in re.findall(r"\[(\d+)\]", label):
                    width *= int(factor)
                name = re.sub(r"\[\d+\]", "", label).replace("*", "")
                fields[name] = (start, width)
                start += width
            out[types[typ]] = (idx, widths[typ], start, fields)
        need(off == len(dna), "trailing SDNA data")
        return out

    def field(self, b, ty, name):
        _, width, total, fields = self.layout[ty]
        need(width == total and len(b) >= width, f"unexpected {ty} layout")
        off, n = fields[name]
        return b[off:off+n]

    def integer(self, b, ty, name):
        return int.from_bytes(self.field(b, ty, name), "little", signed=True)

    def pointer(self, b, ty, name):
        return struct.unpack("<Q", self.field(b, ty, name))[0]

    def string(self, b, ty, name):
        return self.field(b, ty, name).split(b"\0", 1)[0].decode()

    def resolve(self, ptr, ty):
        actual, b = self.raw[ptr]
        need(actual == ty, f"expected {ty}; found {actual}")
        return b

    def by_name(self, ty, name):
        return self.resolve(self.named[ty, name], ty)

    def entries(self, b, ty, field, item_ty):
        p, tail = struct.unpack("<QQ", self.field(b, ty, field))
        visited = set()
        prev = 0
        while p:
            need(p not in visited, "list cycle")
            visited.add(p)
            n = self.resolve(p, item_ty)
            nxt, back = struct.unpack_from("<QQ", n)
            need(back == prev, "list back-pointer mismatch")
            yield n
            prev, p = p, nxt
        need(prev == tail, "list tail mismatch")

    def verify_scene(self):
        b = self.by_name("Scene", SCENE)
        need(self.pointer(b, "Scene", "camera") == self.named["Object", CAMERA], "authored camera")
        found = {}
        for m in self.entries(b, "Scene", "markers", "TimeMarker"):
            name = self.string(m, "TimeMarker", "name")
            if name in MARKERS:
                need(name not in found, "duplicate authored marker")
                found[name] = self.integer(m, "TimeMarker", "frame")
        need(found == MARKERS, "authored marker drift")
        seen, objects = set(), set()
        def walk(ptr):
            if ptr in seen:
                return
            seen.add(ptr)
            g = self.resolve(ptr, "Collection")
            objects.update(self.pointer(e, "CollectionObject", "ob")
                           for e in self.entries(g, "Collection", "gobject", "CollectionObject"))
            for e in self.entries(g, "Collection", "children", "CollectionChild"):
                walk(self.pointer(e, "CollectionChild", "collection"))
        walk(self.pointer(b, "Scene", "master_collection"))
        want = {x[k][0] for x in BANKS for k in ("bud", "cup")} | {CAMERA}
        need(all(self.named["Object", o] in objects for o in want), "Orchard ownership")

    def verify_owner(self, owner, mesh, graph):
        b = self.by_name("Object", owner)
        need(self.pointer(b, "Object", "data") == self.named["Mesh", mesh], "anchor mesh link")
        mods = []
        for mod in self.entries(b, "Object", "modifiers", "NodesModifierData"):
            mods.append(self.pointer(mod, "NodesModifierData", "node_group"))
        need(mods == [self.named["bNodeTree", x] for x in (graph, COLLAR)], "authored graph stack")

    def clock(self, group):
        g = self.by_name("bNodeTree", group)
        ad = self.resolve(self.pointer(g, "bNodeTree", "adt"), "AnimData")
        need(all(not any(self.field(ad, "AnimData", k)) for k in ("nla_tracks", "drivers")),
             "cannot independently verify NLA or driver clock")
        a = self.resolve(self.pointer(ad, "AnimData", "action"), "bAction")
        need(self.integer(a, "bAction", "layer_array_num") == 0, "unexpected layered clock")
        matches = [c for c in self.entries(a, "bAction", "curves", "FCurve")
                   if self.raw[self.pointer(c, "FCurve", "rna_path")][1].split(b"\0", 1)[0].decode() == CLOCK]
        c, = matches
        need(self.integer(c, "FCurve", "array_index") == 0
             and not any(self.field(c, "FCurve", "modifiers"))
             and self.pointer(c, "FCurve", "driver") == 0, "unsupported clock modifier/driver")
        _, stride, _, _ = self.layout["BezTriple"]
        arr = self.resolve(self.pointer(c, "FCurve", "bezt"), "BezTriple")
        count = self.integer(c, "FCurve", "totvert")
        need(len(arr) == count*stride, "season key array size")
        keys = []
        for i in range(count):
            bb = arr[i*stride:(i+1)*stride]
            _, _, _, f, day, *_ = struct.unpack("<9f", self.field(bb, "BezTriple", "vec"))
            keys.append((f, day, self.integer(bb, "BezTriple", "ipo")))
        need(tuple(k for k in keys if 9539 <= k[0] <= 9631) == PHASE_KEYS, "authored season key drift")
        days = {}
        for frame in (9564, 9615):
            (left, day, ipo), (right, end, _) = next((p, q) for p, q in zip(keys, keys[1:])
                                                    if p[0] <= frame < q[0])
            need(ipo == 1, "non-linear clock")
            days[frame] = day + (frame-left)/(right-left)*(end-day)
        need(days == {9564: 25, 9615: 76}, "authored day clock drift")
        return self.string(self.field(a, "bAction", "id"), "ID", "name")[2:], days

    def columns(self, mesh, count, keys):
        b = self.by_name("Mesh", mesh)
        need(self.integer(b, "Mesh", "totvert") == count, "station count drift")
        cd = self.field(b, "Mesh", "vdata")
        layers = self.resolve(self.pointer(cd, "CustomData", "layers"), "CustomDataLayer")
        n = self.integer(cd, "CustomData", "totlayer")
        _, stride, _, _ = self.layout["CustomDataLayer"]
        need(len(layers) == n*stride, "POINT layer array size")
        requests = {}
        for i in range(n):
            d = layers[i*stride:(i+1)*stride]
            label = self.string(d, "CustomDataLayer", "name")
            if label not in keys:
                continue
            need(label not in requests, "duplicate POINT layer")
            width = 12 if label in {"position", "axis"} else 4
            need(self.integer(d, "CustomDataLayer", "type") == (48 if width == 12 else 10),
                 f"unexpected {label} dtype")
            requests[label] = self.pointer(d, "CustomDataLayer", "data"), count*width
        need(set(requests) == set(keys), "missing POINT layer")
        return requests

def ledger(source):
    source.verify_scene()
    clocks = {group: source.clock(group) for group in (BUD_GRAPH, SPUR_GRAPH, CUP_GRAPH)}
    paired = ("position", "axis", "start", "end", "rest seasons")
    sides = {
        "bud": paired + ("tip year", "form"),
        "cup": paired + ("first spring", "last spring", "form", "Ledger row", "Flower number"),
    }
    requests = {}
    for bank in BANKS:
        for side in sides:
            owner, mesh, graph = bank[side]
            source.verify_owner(owner, mesh, graph)
            requests[bank["name"], side] = source.columns(mesh, bank["count"], sides[side])
    wanted = {p: n for request in requests.values() for p, n in request.values()}
    arrays = {ptr: b for _, ptr, _, _, b in source.blocks(lambda _, size, p, _t, _n: p in wanted)}
    need(set(arrays) == set(wanted) and all(len(b) == wanted[p] for p, b in arrays.items()),
         "POINT data closure")
    report = []
    ledger_ids = set()
    for bank in BANKS:
        name, n, start = bank["name"], bank["count"], bank["ledger_first"]
        bud, cup = ({k: arrays[p] for k, (p, _) in requests[name, side].items()}
                    for side in sides)
        need(all(bud[k] == cup[k] for k in paired), f"{name} authored station field drift")
        p, a = cup["position"], cup["axis"]
        need(len({p[i:i+12]+a[i:i+12] for i in range(0, len(p), 12)}) == n,
             f"{name} ambiguous position+axis")
        float_at = lambda fields, k, i: struct.unpack_from("<f", fields[k], 4*i)[0]
        ids = [float_at(cup, "Ledger row", i) for i in range(n)]
        need(ids == [start+24*i for i in range(n)]
             and all(float_at(cup, "Flower number", i) == i for i in range(n))
             and not (ledger_ids & set(ids)), f"{name} authored ledger lineage drift")
        ledger_ids.update(ids)
        joined = p+a+cup["Ledger row"]+cup["Flower number"]
        digest = hashlib.sha256(joined).hexdigest()
        need(digest == bank["digest"], f"{name} POINT+ID fingerprint drift")
        candidates = []
        for i in bank["candidates"]:
            item = {
                "id": f"{name}:{i}/ledger-{int(ids[i])}",
                "source_row_zero_based": i,
                "ledger_row_base": int(ids[i]),
                "authored_flower_number_field": i,
                "anchor_local_m": struct.unpack_from("<3f", p, 12*i),
                "authored_axis": struct.unpack_from("<3f", a, 12*i),
                "authored_day_bounds": [float_at(cup, k, i) for k in ("start", "end")],
                "authored_rest_mask": int(float_at(cup, "rest seasons", i)),
                "authored_tip_year": float_at(bud, "tip year", i),
                "authored_first_spring": float_at(cup, "first spring", i),
                "authored_last_spring": float_at(cup, "last spring", i),
                "authored_casing_form_index": int(float_at(bud, "form", i)),
                "authored_cup_form_index": int(float_at(cup, "form", i)),
            }
            left, right = item["authored_day_bounds"]
            need(item["authored_rest_mask"] == 0 and left < 76 < right, "candidate eligibility drift")
            candidates.append(item)
        report.append({
            "bank": name,
            "bud_owner_mesh_graph": bank["bud"],
            "cup_owner_mesh_graph": bank["cup"],
            "paired_points": n,
            "first_ledger_base": start,
            "last_ledger_base": int(ids[-1]),
            "ledger_stride": 24,
            "point_plus_id_sha256": digest,
            "pair_field_sha256": {k: hashlib.sha256(cup[k]).hexdigest() for k in paired},
            "candidates": candidates,
        })
    need(len(ledger_ids) == 7313, "global source station count")
    return {
        "schema": "anuxeve.magnolia.orchard-authored-station-ledger.v1",
        "parent": {"sha256": SOURCE_SHA, "bytes": SOURCE_BYTES,
                   "commit": PARENT_COMMIT, "git_blob": PARENT_GIT_BLOB,
                   "scene": SCENE, "camera": CAMERA},
        "scope": "Authored POINT correspondence and calendar only. Not counts of flowers or evaluated flowering, contact, or visibility.",
        "shared_subsequent_authored_group": COLLAR,
        "paired_sites": 7313,
        "pair_identity": "Unique byte-identical position+axis in same row per bank; start/end/rest seasons also bit-identical.",
        "paired_bank_fingerprint_encoding": "SHA-256 of position bytes || axis bytes || cup Ledger row bytes || cup Flower number bytes, in authored row order.",
        "frame_markers": MARKERS,
        "authored_clock_keys_near_transition": PHASE_KEYS,
        "authored_clock_by_group": {name: {"action": action, "frame_to_day": days}
                                    for name, (action, days) in clocks.items()},
        "banks": report,
        "prior_native_reference": {
            "scope": "Separate original Blender 4.3.2 VIEWPORT geometry capture; not replayed by this source verifier.",
            "frame": 9564, "stage": "Dormant in the captured Orchard closure",
            "bud_parts": 6523, "main_bank_parts": 1794, "side_bank_parts": 4729,
            "live_leaf_parts": 0, "flower_parts": 0,
            "native_bud_table_sha256": "676e1d88af2b123140ec0066ae3162d889fb7e2c764824f8b5a5cf6632cc8c81",
            "native_bud_table_receipt_sha256": "3dc8f4572a1578765ae326ab0caa9aa19d422fc20dc2ff692da7d53f85577c39",
            "native_closure_log_sha256": "5cea892b77864fbefb0e037a3f9e4d99a592fe3ad7690326c9edc94e98b494a3",
            "identity_caution": "Dense emitted persistent_id ranks (0..1793 and 0..4728) are not source row indices. No candidate is identified in the existing f9564 native table by rank.",
        },
        "held": {"frame": 9615, "site_activation": "not evaluated",
                 "native_attachment": "not proven in either candidate pose",
                 "aperture_or_visibility": "not evaluated",
                 "visual_output": "none"},
    }

def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: verify_orchard_station_ledger.py PATH_TO_EXACT_MAGNOLIA_R10.blend")
    receipt = ledger(Source(Path(sys.argv[1])))
    print(json.dumps(receipt, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False))

if __name__ == "__main__":
    main()
