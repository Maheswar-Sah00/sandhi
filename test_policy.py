import unittest,json
from evaluate import predict,score
class Tests(unittest.TestCase):
    def test_blank(self):
        d=predict(['bad', '{}'])
        self.assertEqual(d['answers'][0]['status'],'abstain')
        self.assertEqual(d['released'],[])
    def test_collision(self):
        d=predict(['{"page":1,"id":"A123"}','{"page":1,"id":"A123"}'])
        self.assertEqual(d['answers'][0]['status'],'send for review')
    def test_counts(self):
        p=['{"page":1}','{"page":2,"start":"CONTINUE"}','{"page":1}','bad']
        sample=[{'key':'a','group':'b','pages':[dict(raw=x,truth=y) for x,y in zip(p,[1,0,0,1])]}]
        s,d=score(sample,3,False)
        self.assertEqual((s['n'],s['accepted'],s['wrong'],s['exact'],s['released']),(3,2,1,0,1))
        self.assertEqual(s['accuracy'],50)
    def test_hold_edge(self):
        p=['{"page":1}','{"page":2,"start":"CONTINUE"}','{"page":1}','bad']
        self.assertEqual(predict(p)['released'],[(1,2)])
if __name__=='__main__':unittest.main()
