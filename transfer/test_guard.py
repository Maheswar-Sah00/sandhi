import unittest
from transfer.guard import guarded
from engine import decide,release
class TestGuard(unittest.TestCase):
    def test_repeat(self):
        r=[dict(page_id=str(i),text="Page 1 of 1",start=True,fields=dict(page=1,total=1)) for i in range(10)]
        self.assertTrue(any(d['boundary']['status']=='accept' for d in decide(r)[1:]))
        ds=guarded(r)
        self.assertTrue(all(d['boundary']['status']=='review' for d in ds[1:]))
        self.assertFalse(release(ds))
    def test_sequential(self):
        r=[dict(page_id=str(i),text=f"Page {i} of 5",start=i==1,fields=dict(page=i,total=5)) for i in range(1,6)]
        self.assertEqual(guarded(r),decide(r))
