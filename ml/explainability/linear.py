"""Deterministic contribution explanations for a linear logit model."""
from __future__ import annotations
import math

def explain_linear(weights:list[float],bias:float,features:list[float],feature_names:list[str],
                   top_k:int=10,baseline:list[float]|None=None)->dict:
    n=len(weights)
    if n==0 or len(features)!=n or len(feature_names)!=n or (baseline is not None and len(baseline)!=n):raise ValueError('feature dimensions mismatch')
    if top_k<1 or not all(math.isfinite(v) for v in weights+features+[bias]+(baseline or [])):raise ValueError('invalid values')
    base=baseline or [0.0]*n
    contributions=[w*(x-b) for w,x,b in zip(weights,features,base)]
    logit=bias+sum(contributions);risk=1/(1+math.exp(-max(-30,min(30,logit))))
    items=sorted([{'feature':name,'contribution':c,'value':value,'baseline':b} for name,c,value,b in zip(feature_names,contributions,features,base)],key=lambda x:(-abs(x['contribution']),x['feature']))
    return {'method':'linear_contribution','method_version':'1','logit':logit,'probability':risk,
            'baseline_logit':bias,'features':items[:top_k],
            'limitations':['Associative model contributions; not causal evidence.','Contributions depend on the selected baseline and model version.']}

def perturbation_fidelity(score,features:list[float],explanation:dict,k:int=1,delta:float=1e-4)->dict:
    if k<1 or delta<=0:raise ValueError('invalid perturbation settings')
    selected=explanation['features'][:k];before=float(score(features));modified=list(features)
    name_index={item['feature']:i for i,item in enumerate(explanation['features'])}
    # The caller supplies top-ranked feature names in a complete ordered feature list.
    if any(item['feature'] not in name_index for item in selected):raise ValueError('unknown feature')
    for item in selected:
        index=name_index[item['feature']]
        if index>=len(modified):raise ValueError('explanation feature order mismatch')
        modified[index]=item['baseline']
    after=float(score(modified))
    return {'before':before,'after':after,'absolute_score_change':abs(before-after),'removed_features':len(selected),'delta':delta}
