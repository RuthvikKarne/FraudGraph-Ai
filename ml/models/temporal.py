"""Causal temporal graph snapshot and delayed-feedback evaluation contracts."""
from __future__ import annotations
from dataclasses import dataclass,field
import hashlib,json

@dataclass
class TemporalState:
    dataset_version:str
    model_version:str
    last_step:int=0
    predictions:dict[str,dict]=field(default_factory=dict)
    released_labels:dict[str,int]=field(default_factory=dict)

    def predict_step(self,step:int,rows:list[dict],edges:list[tuple[str,str]],score):
        if step<=self.last_step:raise ValueError('steps must be processed once in increasing order')
        visible=[r for r in rows if r['step']<=step and r['observed_step']<=step]
        ids={r['id'] for r in visible}
        visible_edges=[e for e in edges if e[0] in ids and e[1] in ids]
        outputs=[]
        for row in sorted((r for r in visible if r['step']==step),key=lambda r:r['id']):
            if row['id'] in self.predictions:raise ValueError('duplicate prediction')
            if row['id'].split(':')[0]!=self.dataset_version:raise ValueError('dataset version mismatch')
            probability=float(score(row,visible,visible_edges))
            if not 0<=probability<=1:raise ValueError('score must be probability in [0,1]')
            pred={'transaction_id':row['id'],'step':step,'model_version':self.model_version,'probability':probability,
                  'label_available_step':row['label_available_step']}
            self.predictions[row['id']]=pred;outputs.append(pred)
        self.last_step=step
        return outputs

    def release_labels(self,step:int,rows:list[dict])->list[dict]:
        row_by_id={r['id']:r for r in rows};released=[]
        for identity,pred in sorted(self.predictions.items()):
            row=row_by_id[identity]
            if identity not in self.released_labels and row['label'] is not None and row['label_available_step']<=step:
                self.released_labels[identity]=row['label']
                released.append({'transaction_id':identity,'label':row['label'],'available_step':row['label_available_step']})
        return released

    def checkpoint(self)->dict:
        value={'dataset_version':self.dataset_version,'model_version':self.model_version,'last_step':self.last_step,
               'predictions':self.predictions,'released_labels':self.released_labels}
        value['sha256']=hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()
        return value

def resume(checkpoint:dict,dataset_version:str,model_version:str)->TemporalState:
    value={k:v for k,v in checkpoint.items() if k!='sha256'}
    expected=hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    if checkpoint.get('sha256')!=expected:raise ValueError('checkpoint integrity mismatch')
    if value['dataset_version']!=dataset_version or value['model_version']!=model_version:raise ValueError('checkpoint version mismatch')
    state=TemporalState(dataset_version,model_version,value['last_step'],value['predictions'],value['released_labels'])
    if set(state.released_labels)-set(state.predictions):raise ValueError('released label without prediction')
    return state
