import unittest,itertools
from review import prioritize,releasable
class Test(unittest.TestCase):
    def test_every_completion(self):
        for size in range(7):
            for e in itertools.product([0,1,None],repeat=size):
                sets=[]
                for choices in itertools.product([0,1],repeat=e.count(None)):
                    it=iter(choices);complete=[next(it) if v==None else v for v in e]
                    sets.append(set(releasable(complete)))
                self.assertEqual(set.intersection(*sets),set(releasable(e)))
    def test_review(self):
        self.assertEqual(prioritize([None,None,1,0,0,None,0])[0]['before_page'],7)
if __name__=='__main__':unittest.main()
