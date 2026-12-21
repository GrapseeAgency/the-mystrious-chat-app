import unittest
from release_math import ScratchTransaction,attempt_all,ordered_pivots

def fail():
    raise RuntimeError("injected")

class TransactionTest(unittest.TestCase):
    def test_success_restores_context_and_keeps_scratch(self):
        calls=[]
        with ScratchTransaction(lambda:calls.append("restore")) as tx:
            tx.defer(lambda:calls.append("undo"))
        self.assertEqual(calls,["restore"])

    def test_failed_second_pivot_releases_both_in_reverse(self):
        calls=[]
        with self.assertRaisesRegex(ValueError,"pivot 2"):
            with ScratchTransaction(lambda:calls.append("restore")) as tx:
                tx.defer(lambda:calls.append("first"))
                tx.defer(lambda:calls.append("second"))
                raise ValueError("pivot 2")
        self.assertEqual(calls,["restore","second","first"])

    def test_failed_restore_does_not_keep_partial_study(self):
        calls=[]
        with self.assertRaisesRegex(RuntimeError,"injected"):
            with ScratchTransaction(fail) as tx:
                tx.defer(lambda:calls.append("undo"))
        self.assertEqual(calls,["undo"])

    def test_failed_cleanup_does_not_hide_primary_or_skip_other_cleanup(self):
        calls=[]
        with self.assertRaises(BaseExceptionGroup) as cm:
            with ScratchTransaction(fail) as tx:
                tx.defer(lambda:calls.append("last"))
                tx.defer(fail)
                raise ValueError("primary")
        self.assertEqual(calls,["last"])
        self.assertEqual(str(cm.exception.exceptions[0]),"primary")
        rest=[]
        with self.assertRaises(BaseExceptionGroup):
            attempt_all((fail,lambda:rest.append("scene"),lambda:rest.append("layer")))
        self.assertEqual(rest,["scene","layer"])

    def test_two_distinct_chronological_pivots(self):
        p=((3,899.4559326171875),(6,937.2216186523438))
        self.assertEqual(ordered_pivots(p),p)
        for bad in (p[::-1],((3,937),(6,899)),((3,899),(6,float("nan")))):
            with self.assertRaises(ValueError):ordered_pivots(bad)
