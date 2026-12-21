"""Availability-safe online learning and replay reference implementation."""
from __future__ import annotations
from dataclasses import dataclass,field
import hashlib,json,math

@dataclass
class Example:
    identity:str
    features:list[float]
    label:int
    available_step:int

@dataclass
class ReplayLearner:
    width:int
    learning_rate:float=0.05
    replay_capacity:int=256
    weights:list[float]=field(default_factory=list)
    bias:float=0.0
    replay:list[Example]=field(default_factory=list)
    seen:set[str]=field(default_factory=set)
    updates:int=0

    def __post_init__(self):
        if self.width<1 or not 0<self.learning_rate<=1 or self.replay_capacity<0:raise ValueError('invalid learner configuration')
        if not self.weights:self.weights=[0.0]*self.width
        if len(self.weights)!=self.width:raise ValueError('weight width mismatch')

    def score(self,features:list[float])->float:
        if len(features)!=self.width or not all(math.isfinite(v) for v in features):raise ValueError('invalid features')
        z=max(-30,min(30,self.bias+sum(a*b for a,b in zip(self.weights,features))))
        return 1/(1+math.exp(-z))

    def update(self,example:Example,step:int)->None:
        if example.available_step>step:raise ValueError('label is not available yet')
        if example.identity in self.seen:raise ValueError('label already learned')
        if example.label not in (0,1) or len(example.features)!=self.width or not all(math.isfinite(v) for v in example.features):raise ValueError('invalid labeled example')
        p=self.score(example.features);error=p-example.label
        self.weights=[w-self.learning_rate*error*x for w,x in zip(self.weights,example.features)]
        self.bias-=self.learning_rate*error
        self.seen.add(example.identity);self.updates+=1
        if self.replay_capacity:
            self.replay.append(example)
            if len(self.replay)>self.replay_capacity:self.replay.pop(0)

    def receive(self,examples:list[Example],step:int,replay_count:int=0)->int:
        if replay_count<0:raise ValueError('replay_count must be nonnegative')
        released=sorted((x for x in examples if x.available_step<=step and x.identity not in self.seen),key=lambda x:(x.available_step,x.identity))
        count=0
        for item in released:
            self.update(item,step);count+=1
            history=[x for x in self.replay if x.identity!=item.identity][-replay_count:] if replay_count else []
            for old in history:
                # Replay gradients use old labels but are not counted as newly released feedback.
                p=self.score(old.features);error=p-old.label
                self.weights=[w-self.learning_rate*error*x for w,x in zip(self.weights,old.features)]
                self.bias-=self.learning_rate*error
        return count

    def checkpoint(self)->dict:
        value={'width':self.width,'learning_rate':self.learning_rate,'replay_capacity':self.replay_capacity,'weights':self.weights,'bias':self.bias,'updates':self.updates,
               'seen':sorted(self.seen),'replay':[x.__dict__ for x in self.replay]}
        value['sha256']=hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest();return value

    @classmethod
    def restore(cls,checkpoint:dict):
        raw={k:v for k,v in checkpoint.items() if k!='sha256'}
        if hashlib.sha256(json.dumps(raw,sort_keys=True,separators=(',',':')).encode()).hexdigest()!=checkpoint.get('sha256'):raise ValueError('checkpoint integrity mismatch')
        model=cls(raw['width'],raw['learning_rate'],raw['replay_capacity'],raw['weights'],raw['bias'],[Example(**e) for e in raw['replay']],set(raw['seen']),raw['updates'])
        if not {x.identity for x in model.replay}<=model.seen:raise ValueError('replay contains unseen labels')
        return model

def forgetting(before:dict,after:dict,examples:list[dict],threshold:float=0.5)->dict:
    if not examples:raise ValueError('forgetting evaluation needs examples')
    def accuracy(model):
        correct=sum((model.score(x['features'])>=threshold)==bool(x['label']) for x in examples)
        return correct/len(examples)
    old,new=accuracy(before),accuracy(after)
    return {'support':len(examples),'accuracy_before':old,'accuracy_after':new,'forgetting':max(0.0,old-new)}
