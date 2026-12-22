"""Small deterministic workflow coordinator with explicit steps and time budget."""
from __future__ import annotations
import time
from dataclasses import dataclass

@dataclass
class WorkflowResult:
    status:str
    steps:list[str]
    evidence_ids:list[str]
    report:dict|None
    reason:str|None

def investigate(case_id:str,actor_scope:str,evidence_loader,report_builder,max_steps:int=5,deadline_seconds:float=10.0,clock=time.monotonic)->WorkflowResult:
    if not case_id or not actor_scope or not 1<=max_steps<=12 or deadline_seconds<=0:raise ValueError('invalid workflow configuration')
    started=clock();steps=[]
    def tick(name):
        steps.append(name)
        if len(steps)>max_steps:return 'step budget exceeded'
        if clock()-started>deadline_seconds:return 'deadline exceeded'
        return None
    reason=tick('authorize_case')
    if reason:return WorkflowResult('failed',steps,[],None,reason)
    try:evidence=evidence_loader(case_id,actor_scope)
    except PermissionError:return WorkflowResult('denied',steps,[],None,'case access denied')
    reason=tick('retrieve_evidence')
    if reason:return WorkflowResult('failed',steps,[],None,reason)
    evidence_ids=[e.evidence_id for e in evidence]
    if not evidence:return WorkflowResult('abstained',steps,[],None,'no authorized evidence available')
    reason=tick('draft_report')
    if reason:return WorkflowResult('failed',steps,evidence_ids,None,reason)
    report=report_builder(case_id,evidence,actor_scope)
    reason=tick('verify_claims')
    if reason:return WorkflowResult('failed',steps,evidence_ids,report,reason)
    # No tool in this workflow can mutate a financial account or case disposition.
    return WorkflowResult('draft_ready',steps,evidence_ids,report,None)
