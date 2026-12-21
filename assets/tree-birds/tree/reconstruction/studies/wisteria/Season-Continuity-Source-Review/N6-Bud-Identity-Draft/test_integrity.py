import importlib.util
import unittest
from pathlib import Path
from bud_shape import declared_on_at,outward_limits,unique_ids
from scratch_transaction import ScratchTransaction

def draft():
    p=Path(__file__).resolve().with_name("prepare_n6_renewal.DRAFT.py")
    spec=importlib.util.spec_from_file_location("opt_in_study",p)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    return m

class Integrity(unittest.TestCase):
    def test_independent_exact_raw_ledger_binds_without_bpy(self):
        m=draft()
        from importlib import import_module
        m.pinned_ledger(import_module("bud_shape"))
    def test_reject_misordered_duplicate_or_missing_key(self):
        for seq in ([[1,1],[1,0]],[[3,0],[2,1]],[[3000,0]],[[1,2]]):
            with self.assertRaises(ValueError):declared_on_at({"constant_both_hide_channels":seq},1016)
    def test_reject_inside_or_false_exit(self):
        outward_limits(-.001,.008,.0008,.9)
        for bad in ((.001,.008,0,.9),(-.001,-.002,0,.9),(-.001,.008,.007,.9),(-.001,.008,.0007,.39)):
            with self.assertRaises(ValueError):outward_limits(*bad)
    def test_reject_original_or_within_plan_collisions(self):
        self.assertEqual(unique_ids(("a","b"),("parent",)),("a","b"))
        for planned in (("a","parent"),("a","a")):
            with self.assertRaises(ValueError):unique_ids(planned,("parent",))
    def test_second_stage_failure_rolls_back_allocations_even_on_restore_failure(self):
        done=[]
        def fail():raise RuntimeError("restore")
        with self.assertRaises(BaseExceptionGroup) as e:
            with ScratchTransaction(fail) as tx:
                tx.defer(lambda:done.append("scene1"));tx.defer(lambda:done.append("mesh2"))
                raise ValueError("stage 2")
        self.assertEqual(done,["mesh2","scene1"])
        self.assertEqual(str(e.exception.exceptions[0]),"stage 2")
