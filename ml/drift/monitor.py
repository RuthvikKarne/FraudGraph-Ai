"""Dependency-free drift signals with explicit separation of shift and degradation."""
from __future__ import annotations
from dataclasses import dataclass,field
import math
from statistics import mean

@dataclass
class DriftEvent:
    signal_kind:str
    method:str
    score:float
    threshold:float
    start_step:int
    end_step:int
    affected_features:list[int]=field(default_factory=list)
    verified_label_count:int=0
    evidence:dict=field(default_factory=dict)
    severity:str='none'

    @property
    def concept_drift_confirmed(self)->bool:
        return self.signal_kind=='verified_performance' and self.verified_label_count>0 and self.score>=self.threshold

def severity(score:float,threshold:float)->str:
    if score<threshold:return 'none'
    if score<threshold*1.5:return 'low'
    if score<threshold*2:return 'medium'
    return 'high'

def psi(reference:list[float],current:list[float],bins:int=10,epsilon:float=1e-6)->float:
    if bins<2 or epsilon<=0 or not reference or not current:raise ValueError('nonempty data, bins>=2 and epsilon>0 required')
    if not all(math.isfinite(v) for v in reference+current):raise ValueError('finite values required')
    ordered=sorted(reference)
    cuts=[ordered[min(len(ordered)-1,math.ceil(i*len(ordered)/bins)-1)] for i in range(1,bins)]
    def counts(values):
        result=[0]*(bins+1)
        for value in values:
            index=0
            while index<len(cuts) and value>cuts[index]:index+=1
            result[index]+=1
        return [max(c/len(values),epsilon) for c in result]
    a,b=counts(reference),counts(current)
    return sum((y-x)*math.log(y/x) for x,y in zip(a,b))

def _adwin_bound(n0:int,n1:int,delta:float)->float:
    if n0<1 or n1<1 or not 0<delta<1:raise ValueError('invalid ADWIN segment or delta')
    m=1/(1/n0+1/n1);return math.sqrt(math.log(4/delta)/(2*m))

@dataclass
class ADWIN:
    delta:float=0.002
    min_window:int=10
    window:list[float]=field(default_factory=list)

    def update(self,value:float)->bool:
        if not 0<self.delta<1 or self.min_window<2 or not math.isfinite(value):raise ValueError('invalid ADWIN configuration/value')
        if not 0<=value<=1:raise ValueError('ADWIN input must be in [0,1]')
        self.window.append(value);changed=False
        if len(self.window)<2*self.min_window:return False
        while len(self.window)>=2*self.min_window:
            detected=False
            for cut in range(self.min_window,len(self.window)-self.min_window+1):
                left,right=self.window[:cut],self.window[cut:]
                if abs(mean(left)-mean(right))>_adwin_bound(len(left),len(right),self.delta):
                    self.window=self.window[cut:];detected=changed=True;break
            if not detected:break
        return changed

@dataclass
class PageHinkley:
    delta:float=0.005
    threshold:float=5.0
    alpha:float=0.999
    count:int=0
    average:float=0.0
    cumulative:float=0.0
    minimum:float=0.0

    def update(self,value:float)->bool:
        if not math.isfinite(value) or not 0<=value<=1:raise ValueError('error input must be in [0,1]')
        self.count+=1;self.average+=(value-self.average)/self.count
        self.cumulative=self.alpha*self.cumulative+(value-self.average-self.delta)
        self.minimum=min(self.minimum,self.cumulative)
        if self.cumulative-self.minimum>self.threshold:
            self.cumulative=self.minimum=0.0;self.count=0;self.average=0.0;return True
        return False

def feature_shift(reference:list[list[float]],current:list[list[float]],threshold:float=0.2)->DriftEvent:
    if not reference or not current or not reference[0] or any(len(r)!=len(reference[0]) for r in reference+current):raise ValueError('rectangular nonempty matrices required')
    scores=[psi([r[j] for r in reference],[r[j] for r in current]) for j in range(len(reference[0]))]
    score=max(scores);affected=[i for i,value in enumerate(scores) if value>=threshold]
    return DriftEvent('covariate','PSI',score,threshold,0,0,affected,0,{'feature_scores':scores},severity(score,threshold))

def prediction_shift(reference:list[float],current:list[float],threshold:float=0.2)->DriftEvent:
    score=psi(reference,current)
    return DriftEvent('prediction_shift','PSI',score,threshold,0,0,[],0,{'reference_count':len(reference),'current_count':len(current)},severity(score,threshold))

def verified_error_event(errors:list[tuple[int,int]],threshold:float=0.2)->DriftEvent:
    """errors are (step, 0/1) for labels released by that step only."""
    if not errors or any(error not in (0,1) for _,error in errors):raise ValueError('verified binary errors required')
    rate=mean(error for _,error in errors)
    return DriftEvent('verified_performance','released_label_error_rate',rate,threshold,min(s for s,_ in errors),max(s for s,_ in errors),[],len(errors),{'error_count':sum(e for _,e in errors),'label_count':len(errors)},severity(rate,threshold))
