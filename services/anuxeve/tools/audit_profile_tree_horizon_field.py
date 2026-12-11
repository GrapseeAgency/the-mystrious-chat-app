#!/usr/bin/env python3
"""Offline, nonidentifying plausibility check; comparisons are not a fitted species model."""
import csv
import hashlib
import io
import json
import statistics
import sys
from pathlib import Path
from zipfile import ZipFile

# USDA FS Research Data Archive (McPherson et al. 2016, updated 2020).
USDA = "c0c888e2531ca58b673b7c18a30a01cbd33e90bd8b041fb3483e394bd8664faf"
SOURCE = "67494b4aaaa97ce3999d018217a94b9c0334f7aac74c22cf086117debc3d9116"
# Published means (not individuals), table 1, Chen et al., Forests 2021 12:1313:
# height (m), basal diameter (cm), crown diameter (m). Thirty selected fruit-bearing
# A. palmatum in two light contexts at three Nanjing sites. No age, genotype or rates.
NANJING = [(3.0, 8.5, 3.6), (2.9, 8.4, 3.2), (3.4, 12.6, 3.9),
           (3.2, 12.4, 3.4), (2.7, 6.6, 2.9), (2.6, 6.5, 2.4)]


def positive(v):
    if not v:
        return None
    return float(v)


def distribution(items):
    return dict(n=len(items), minimum=min(items), median=statistics.median(items),
                maximum=max(items)) if items else dict(n=0)


def main(archive, poses):
    archive, poses = Path(archive), Path(poses)
    if archive.is_symlink() or not archive.is_file() or not 0 < archive.stat().st_size <= 2 << 20:
        raise ValueError("expected bounded published archive")
    raw = archive.read_bytes()
    if hashlib.sha256(raw).hexdigest() != USDA:
        raise ValueError("wrong USDA release")
    with ZipFile(io.BytesIO(raw)) as z:
        m = z.getinfo("Data/TS3_Raw_tree_data.csv")
        if m.file_size > 4 << 20:
            raise ValueError("unexpected CSV size")
        specimens, total, same_species = [], 0, 0
        with z.open(m) as fh:
            for row in csv.DictReader(io.TextIOWrapper(fh, encoding="latin-1")):
                total += 1
                if row["ScientificName"].strip().casefold() != "acer palmatum":
                    continue
                same_species += 1
                h, crown, dbh = (positive(row[k]) for k in ("TreeHt (m)", "AvgCdia (m)", "DBH (cm)"))
                if h and crown and dbh and min(h, crown, dbh) > 0:
                    specimens.append((h, dbh, crown))
    assert (total, same_species, len(specimens)) == (14487, 38, 35)
    if poses.is_symlink() or not poses.is_file() or not 0 < poses.stat().st_size <= 1 << 20:
        raise ValueError("expected bounded checked geometry")
    checked = poses.read_bytes()
    if hashlib.sha256(checked).hexdigest() != "94a306494b99fea64383a7d617a79fa537a384d092664297238227c37353b238":
        raise ValueError("wrong private geometry audit")
    data = json.loads(checked)
    assert data["sha"] == SOURCE
    fixed = {}
    for t in ["720", "1080", "1260", "1440", "1800"]:
        p = data["selected"][t]
        # Fixed neighborhood, not nearest favorable individual or an extrapolated DBH.
        matches = [r for r in specimens if abs(r[0] - p["heightM"]) <= .35]
        fruit = [r for r in NANJING if abs(r[0] - p["heightM"]) <= .35]
        fixed[t] = dict(
            modeledHeightM=p["heightM"], modeledAnalyticCollarCm=p["analyticCollarUpperBoundCm"],
            modeledMeanOrthogonalLeafMountExtentsM=p["meanPerpendicularLeafSocketM"],
            measuredUSAPairedCount=len(matches), measuredUSAHeightM=distribution([r[0] for r in matches]),
            measuredUSADiameterAtInventoryProtocolCm=distribution([r[1] for r in matches]),
            measuredUSAAvgCrownM=distribution([r[2] for r in matches]),
            inventoryDiametersAboveEvenModelCollar=sum(r[1]>p["analyticCollarUpperBoundCm"] for r in matches),
            fruitingStudyMatchedGroupMeanHeights=len(fruit),
            fruitingStudyGroupMeanBasalDiameterCm=distribution([r[1] for r in fruit]),
            fruitingStudyGroupMeanCrownM=distribution([r[2] for r in fruit]))
    print(json.dumps(dict(format="same-lineage-in-domain-plausibility/1", archiveSha=USDA,
                          privateFixtureSha=SOURCE, heightWindowM=.35, selected=fixed,
                          references=["https://doi.org/10.2737/RDS-2016-0005",
                                      "https://doi.org/10.3390/f12101313"],
                          caveats=["Neither source measures this simulated tree, the same cultivar/age, or its longitudinal rate.",
                                   "USDA measures at breast height or above a basal flare under its low-fork rule. The modeled collar is only an upper bound along this analytic tree.",
                                   "Nanjing reports group means and includes fruit-bearing individuals. Do not count six means as thirty independent matches or pool them with USDA.",
                                   "Synthetic width uses longest and perpendicular extents of *leaf sockets*, not blade tips or the inventory canopy exclusion rules."]), indent=2))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: audit_profile_tree_horizon_field.py USDA-ZIP RENDER-GEOMETRY-AUDIT-JSON")
    main(*sys.argv[1:])
