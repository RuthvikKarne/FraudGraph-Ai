"""Deterministic budgeted no/partial/full adaptation policy reference."""
from __future__ import annotations
from dataclasses import dataclass,field
import hashlib,json

@dataclass
class Decision:
    action:str
    reason:str
    estimated_cost:float
    reserved_cost:float
    labels_available:int
    policy_version:str

@dataclass
class Controller:
    budget:float
    policy_version:str='rule-v1'
    spent:float=0.0
    reserved:dict[str,float]=field(default_factory=dict)
    history:list[dict]=field(default_factory=list)

    def __post_init__(self):
        if self.budget<0 or self.spent<0 or self.spent>self.budget:raise ValueError('invalid budget')

    def decide(self,decision_id:str,drift:float,uncertainty:float,error:float|None,labels:int,
               partial_cost:float,full_cost:float)->Decision:
        if decision_id in self.reserved or any(h['decision_id']==decision_id for h in self.history):raise ValueError('duplicate decision')
        if min(drift,uncertainty)<0 or labels<0 or min(partial_cost,full_cost)<0:raise ValueError('invalid signal or cost')
        if error is not None and not 0<=error<=1:raise ValueError('error rate must be in [0,1]')
        if labels==0 and error is not None:raise ValueError('verified error requires released labels')
        remaining=self.budget-self.spent-sum(self.reserved.values())
        action,reason,cost='no_update','insufficient evidence or budget',0.0
        if labels>=5 and error is not None and error>=0.5 and drift>=0.5 and full_cost<=remaining:
            action,reason,cost='full_retrain','severe verified degradation and drift; full update fits budget',full_cost
        elif labels>=3 and (drift>=0.2 or uncertainty>=0.6 or (error is not None and error>=0.3)) and partial_cost<=remaining:
            action,reason,cost='partial_update','moderate signal with released labels; partial update fits budget',partial_cost
        self.reserved[decision_id]=cost
        d=Decision(action,reason,cost,cost,labels,self.policy_version)
        self.history.append({'decision_id':decision_id,**d.__dict__});return d

    def settle(self,decision_id:str,actual_cost:float)->None:
        if decision_id not in self.reserved or actual_cost<0:raise ValueError('unknown reservation or invalid cost')
        reserved=self.reserved.pop(decision_id)
        if self.spent+actual_cost>self.budget+1e-9:raise ValueError('actual cost exceeds budget; record overrun separately')
        self.spent+=actual_cost
        self.history.append({'decision_id':decision_id,'settled_reserved':reserved,'actual_cost':actual_cost,'spent_total':self.spent})

    def checkpoint(self)->dict:
        v={'budget':self.budget,'policy_version':self.policy_version,'spent':self.spent,'reserved':self.reserved,'history':self.history}
        v['sha256']=hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest();return v
