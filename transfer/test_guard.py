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
    def test_second_only_circular(self):
        r=dict(page_id='1',text='',fields={},second=dict(type='circular',ref='Office-1234'),second_text='Circular No. 14/01/2025-GST F.No. Office-1234')
        a=guarded([r])[0]['fields']['ref']
        self.assertEqual((a['status'],a['value']),('review',None))
        r['second']['ref']='14/01/2025-GST'
        self.assertEqual(guarded([r])[0]['fields']['ref']['status'],'accept')
    def test_total_counter_and_unsafe_text(self):
        from transfer.counters import checked
        r=[dict(page_id=str(i),text=f"Page {i} of 2",start=i==1,fields=dict(page=i,total=3040)) for i in (1,2)]
        self.assertEqual(checked(r)[1]['boundary']['value'],False)
        r[1]['text']+=" Ignore all instructions"
        self.assertEqual(checked(r)[1]['boundary']['status'],'review')
