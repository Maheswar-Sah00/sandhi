"""Training labels enter only the offline fit stage. Predictors never see scoring labels."""
import json
from pathlib import Path
import numpy as np
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.model_selection import GroupKFold
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import roc_auc_score
def rows(d,k):return list(map(json.loads,(d/(k+'.jsonl')).read_text(encoding='utf8').splitlines()))
def inputs(d):
 m=rows(d,'manifest')
 return m,np.array([j for j,r in enumerate(m) if r['position']!=1])
def target(d,m,idx):
 by={r['page_id']:r['start'] for r in rows(d,'labels')}
 return np.asarray([by[m[i]['page_id']] for i in idx],bool)
def trees():
 return ExtraTreesClassifier(n_estimators=280,max_features=.18,min_samples_leaf=2,random_state=243,n_jobs=4)
def choose(p):
 distance=np.abs(p-.5)
 return np.argsort(-distance,kind='stable')
def summary(y,p):
 print('auc',round(roc_auc_score(y,p),4))
 for targetcov in [.5,.7,.8,1]:
  ids=choose(p)[:int(np.ceil(len(y)*targetcov))]
  print(len(ids),'accepted',round(100*((p[ids]>=.5)==y[ids]).mean(),2),'accuracy',int((p[ids]>=.5).sum()),'predicted starts')
def train(d):
 m,idx=inputs(d);labels=target(d,m,idx)
 x=np.load(d/'layout.npy');g=np.array([m[i]['bundle_id'] for i in idx])
 pred=np.empty(len(x))
 for train,valid in GroupKFold(4).split(x,labels,g):
  pred[valid]=trees().fit(x[train],labels[train]).predict_proba(x[valid])[:,1]
 summary(labels,pred)
if __name__=='__main__':train(Path('../Datasets/fit'))
