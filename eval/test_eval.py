"""Tests use numerical and interface invariants only. No synthetic scans or readings."""
import ast
import inspect
import math
import unittest
from . import metrics, upper, spans, project, predict, run

class TestEvaluation(unittest.TestCase):
    def test_exact_limits(self):
        self.assertIsNone(upper(0,0))
        self.assertAlmostEqual(upper(0,300),100*(1-0.05**(1/300)),delta=.0001)
        self.assertAlmostEqual(upper(1,2),100*math.sqrt(.95),delta=.0001)
        self.assertEqual(upper(1,1),100)

    def test_empty_accepts(self):
        self.assertIsNone(metrics([])["accuracy"])
        self.assertIsNone(metrics([])["coverage"])

    def test_only_scorer_receives_labels(self):
        # This test must fail if the label table moves before any prediction.
        tree=ast.parse(inspect.getsource(run))
        calls={n.func.id:n.lineno for n in ast.walk(tree) if isinstance(n,ast.Call)
               and isinstance(n.func,ast.Name) and n.func.id in ("predict","table")}
        first_label_use=min(n.lineno for n in ast.walk(tree)
                            if isinstance(n,ast.Name) and n.id=="labels")
        self.assertGreater(first_label_use,calls["predict"])
        for fn in (predict,project):
            self.assertNotIn("labels",inspect.signature(fn).parameters)
            self.assertFalse(set(fn.__code__.co_names)&{"open","read_text","table","json","targets","labels"})
        self.assertEqual(set(inspect.signature(predict).parameters),{"reads","bundles","decide"})

    def test_release_requires_complete_edges(self):
        self.assertEqual(spans([None,False]),set())
        self.assertEqual(spans([True,None,True]),{(1,1),(4,4)})
        self.assertEqual(spans([False,True,False]),{(1,2),(3,4)})
