"""Synthetic unit fixtures only, never Blender flower observations."""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import sys
import unittest
from check_orchard_contact import *

DIGEST=lambda text:sha256(("synthetic fixture: "+text).encode()).hexdigest()
def aff(x=0.):
    return [[1,0,0,x],[0,1,0,0],[0,0,1,0],[0,0,0,1]]
def ref(name):
    return {"object":name,"mesh":"synthetic "+name,"mesh_sha256":DIGEST(name)}
def setup_site(c,b,atlas):
    def o(role,name,bank,**extra):
        return dict(owner=bank,role=role,ref=ref(name),ledger=c["ledger_row_base"],
                    spreadsheet_receipt_sha256=DIGEST("not a spreadsheet"),depsgraph_receipt_sha256=DIGEST("not a depsgraph"),
                    visible_axis=list(c["authored_axis"]),season_fields=[*c["authored_day_bounds"],c["authored_rest_mask"]],
                    world_matrix=aff(),owner_matrix=aff(),spreadsheet_local_origin=[0,0,0],
                    max_world_join_error_m=.001,native_candidates=[[0,0,0],[.003,0,0]],**extra)
    def k(a,b,d,r):
        # Independently chosen segment and XY triangle. Their true crossing is (0,0,0).
        return dict(donor=a,receiver=b,donor_feature=d,receiver_feature=r,edge_id=2,polygon_id=3,
                    donor_edge_local=[[0,0,-.001],[0,0,.002]],
                    receiver_triangle_local=[[-.01,-.01,0],[.01,-.01,0],[0,.01,0]],
                    independent_world_hit=[0,0,0],status="face_intersection",
                    independent_receipt_sha256=DIGEST("analytic hit"),
                    surface_selection_receipt_sha256=DIGEST("invented facets"),other_possible_receivers=[])
    bud=o("floral_casing","Bud 01 • casing and spur",b["bud_owner_mesh_graph"][0])
    cup=o("heart",atlas["authored_heart_donor_reference"],b["cup_owner_mesh_graph"][0])
    tepal=atlas["tepals"][0]
    t=o("tepal",f'Tepal {atlas["form"]:02}.00 • attached to ground',b["cup_owner_mesh_graph"][0],
        atlas_row=tepal["atlas_row"],whorl=tepal["authored_whorl_zero_based"])
    w=dict(ref=ref("synthetic twig"),ancestry=["synthetic twig","synthetic branch","synthetic trunk"],
           world_matrix=aff(),ancestry_receipt_sha256=DIGEST("invented lineage"))
    return dict(bud=dict(frame=9564,view_layer="Synthetic",organ=bud,wood=deepcopy(w),
                          contact=k(bud["ref"],w["ref"],"casing_base","branch_face")),
                cup=dict(frame=9615,view_layer="Synthetic",organ=cup,wood=deepcopy(w),
                          contact=k(cup["ref"],w["ref"],"heart_base","branch_face"),
                          tepals=[dict(organ=t,days_loose=-1,lost_contact=0,
                                       contact=k(t["ref"],cup["ref"],"tepal_heel","receptacle_insertion"))]))

class Unit(unittest.TestCase):
    def setUp(self):
        self.e=dict(scene=SCENE,master_sha256=MASTER,binary_sha256=RUNTIME, mode="VIEWPORT",
                    class_="synthetic_unit_fixture",view_layer="Synthetic")
        self.e["class"]=self.e.pop("class_")
        self.e["sites"]={key:setup_site(*v) for key,v in AUTH.items()}
        self.first=next(iter(self.e["sites"]))
        self.x=self.e["sites"][self.first]
    def get(self): return validate(self.e,AUTH)["sites"][self.first]
    def test_three_sites_synthetic(self):
        a=validate(self.e,AUTH)
        self.assertEqual(a["evidence_class"],"synthetic_unit_fixture")
        for r in a["sites"].values():
            self.assertEqual(r["scoped_wood_continuity"],"supported_by_supplied_intersections")
            self.assertCountEqual(r["tepal_to_heart_by_atlas_row"].values(),
                                  ["unknown"]*8+["crossing_from_supplied_geometry"])
            self.assertEqual(r["opening_aperture"],"unknown")
    def test_unknown_no_observations(self):
        self.e["sites"]={}
        self.assertEqual(self.get()["scoped_wood_continuity"],"unknown_or_not_supported")
        self.assertEqual(len(self.get()["tepal_to_heart_by_atlas_row"]),9)
    def test_tepal_cannot_replace_wood(self):
        self.x["cup"]["contact"]=None
        self.assertEqual(self.get()["f9615_heart_to_wood"],"unknown")
        self.assertIn("crossing_from_supplied_geometry",self.get()["tepal_to_heart_by_atlas_row"].values())
    def test_ancestry_mismatch(self):
        self.x["cup"]["wood"]["ancestry"][1]="different ancestor"
        self.assertEqual(self.get()["same_wood_ancestry"],"mismatch")
        self.assertEqual(self.get()["scoped_wood_continuity"],"unknown_or_not_supported")
    def test_axis_mismatch(self):
        self.x["cup"]["organ"]["visible_axis"][0]+=.003
        with self.assertRaises(Invalid):self.get()
    def test_wrong_atlas(self):
        self.x["cup"]["tepals"][0]["organ"]["atlas_row"]+=50
        with self.assertRaises(Invalid):self.get()
    def test_wrong_mode(self):
        self.e["mode"]="RENDER"
        with self.assertRaises(Invalid):self.get()
    def test_wrong_frame(self):
        self.x["cup"]["frame"]=9607
        with self.assertRaises(Invalid):self.get()
    def test_competing_origin_rejected(self):
        self.x["cup"]["organ"]["native_candidates"].append([.0015,0,0])
        with self.assertRaises(Invalid):self.get()
    def test_stand_off_not_attachment(self):
        self.x["cup"]["contact"].update(status="stand_off",signed_separation_m=.00001)
        self.assertEqual(self.get()["f9615_heart_to_wood"],"stand_off")
    def test_grazing_is_not_contact(self):
        self.x["cup"]["contact"]["donor_edge_local"]=[[0,0,0],[0,0,.01]]
        with self.assertRaises(Invalid):self.get()
    def test_surface_role_rejected(self):
        self.x["cup"]["contact"]["donor_feature"]="tepal_heel"
        with self.assertRaises(Invalid):self.get()
    def test_released_cannot_claim_attachment(self):
        self.x["cup"]["tepals"][0]["lost_contact"]=.1
        with self.assertRaises(Invalid):self.get()
    def test_released_classified_without_contact(self):
        t=self.x["cup"]["tepals"][0]
        t.update(days_loose=1,contact=None)
        self.assertIn("released_in_supplied_fields",self.get()["tepal_to_heart_by_atlas_row"].values())
    def test_wrong_independent_point(self):
        self.x["cup"]["contact"]["independent_world_hit"]=[0,.00001,0]
        with self.assertRaises(Invalid):self.get()
    def test_wrong_ledger(self):
        self.x["cup"]["organ"]["ledger"]+=1
        with self.assertRaises(Invalid):self.get()
    def test_competing_branch_blocks(self):
        self.x["cup"]["contact"]["other_possible_receivers"]=["alternate branch"]
        self.assertEqual(self.get()["f9615_heart_to_wood"],"unknown")
    def test_excess_join_error(self):
        self.x["bud"]["organ"]["max_world_join_error_m"]=.003
        with self.assertRaises(Invalid):self.get()

if __name__=="__main__":
    a,b,*remaining=sys.argv[1:]
    AUTH=layout(source(a,ANATOMY),source(b,LEDGER))
    unittest.main(argv=[sys.argv[0],*remaining])
