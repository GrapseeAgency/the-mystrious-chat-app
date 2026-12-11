#!/usr/bin/env python3
"""Analyze the exact public USDA Japanese-maple measurements; no download or age fitting."""
import csv
import hashlib
import io
import json
from pathlib import Path
import statistics
import sys
from zipfile import ZipFile

USDA_SHA = "c0c888e2531ca58b673b7c18a30a01cbd33e90bd8b041fb3483e394bd8664faf"
SYNTH = {"maple-bud-wide-720-v2": "f2873f35ced89fdff63afda45bccb7067db7f5c769d44cf69b6c10b5ceddd759",
         "maple-bud-ramified-720-v1": "6e044b41a9483319b2dc3e45644405c0bc73a65882ad8f621fa797c90fc5f844"}


def pinned(path, sha, limit):
    p = Path(path)
    if p.is_symlink() or not p.is_file() or not 0 < p.stat().st_size <= limit:
        raise ValueError("expected the bounded local published input")
    data = p.read_bytes()
    if hashlib.sha256(data).hexdigest() != sha:
        raise ValueError("unexpected input checksum")
    return data


def field(x):
    return {"n": len(x), "min": min(x), "median": statistics.median(x), "max": max(x)}


def main(archive, study):
    f = Path(study)
    if f.is_symlink() or not f.is_file() or not 0 < f.stat().st_size <= 2 << 20:
        raise ValueError("unbounded study")
    data = f.read_bytes()
    sha = hashlib.sha256(data).hexdigest()
    if sha not in SYNTH.values():
        raise ValueError("unrecognized synthetic carrier")
    synthetic = json.loads(data)
    assert SYNTH[synthetic["Fixture"]] == sha
    raw = pinned(archive, USDA_SHA, 2 << 20)
    with ZipFile(io.BytesIO(raw)) as z:
        # Only open one named, size-checked member. Never extract paths. Never emit
        # addresses, locations within cities, inventory IDs or unneeded row details.
        member = z.getinfo("Data/TS3_Raw_tree_data.csv")
        assert 0 < member.file_size <= 4 << 20
        with z.open(member) as f:
            rows, selected = 0, []
            for row in csv.DictReader(io.TextIOWrapper(f, encoding="latin-1")):
                rows += 1
                if row["ScientificName"].strip().casefold() != "acer palmatum":
                    continue
                selected.append([float(row[k]) if row[k].strip() else None for k in
                                 ("TreeHt (m)", "AvgCdia (m)", "DBH (cm)")])
    xy = [(h, w, d) for h, w, d in selected if h and w and d and min(h, w, d) > 0]
    assert len(xy) == 35 and len(selected) == 38 and rows == 14487
    h = synthetic["Metrics"][-1]["H"]
    w = synthetic["Metrics"][-1]["WoodSpan"]
    smallest = min(xy)
    out = {"schema": "usda-maple-measured-domain/1",
           "publication": "McPherson, van Doorn and Peper (2016, updated 2020), USDA Forest Service Research Data Archive. https://doi.org/10.2737/RDS-2016-0005",
           "archiveSHA256": USDA_SHA, "syntheticSHA256": sha,
           "inventoryRows": rows, "exactSpecies": len(selected), "positivePairedDimensions": len(xy),
           "heightM": field([r[0] for r in xy]), "meanPerpendicularCrownM": field([r[1] for r in xy]),
           "diameterBreastHeightCm": field([r[2] for r in xy]),
           "measuredRecordsAtOrBelowLargestSimulatedHeight": sum(r[0] <= h for r in xy),
           "shortestCompleteExample": {"heightM": smallest[0], "averageCrownDiameterM": smallest[1], "DBHCm": smallest[2]},
           "simulatedEndpoint": {"heightM": h, "maximumBareWoodSpanM": w},
           "heightShortfallToMinimumM": smallest[0] - h,
           "status": "outside this field sample's height domain; no fitted or validated allometry",
           "limits": ["USDA height omits erratic leaders; its average crown diameter is not a maximum axis-to-axis woody span.",
                      "DBH is at 1.37m, or above butt flare and below a low fork under the published protocol; it is not the simulated ground collar.",
                      "USDA age measures years since planting, not biological age. This comparison maps no social data or model day to real age.",
                      "A single public inventory cannot define species size limits and contains no longitudinal bud records."]}
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: audit_profile_tree_maple_reference.py USDA_ARCHIVE WIDE_FICTIONAL_FIXTURE")
    main(*sys.argv[1:])
