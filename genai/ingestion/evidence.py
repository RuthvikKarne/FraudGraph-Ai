"""Versioned access-scoped evidence store and deterministic graph traversal."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib

@dataclass(frozen=True)
class Evidence:
    evidence_id:str
    source_version:str
    workspace_id:str
    access_scope:str
    kind:str
    text:str
    step:int|None=None

    @property
    def sha256(self):return hashlib.sha256(self.text.encode()).hexdigest()

class EvidenceStore:
    def __init__(self):self.records={};self.edges=set()
    def add(self,evidence:Evidence):
        key=(evidence.evidence_id,evidence.source_version)
        old=self.records.get(key)
        if old and old.sha256!=evidence.sha256:raise ValueError('immutable evidence version conflict')
        self.records[key]=evidence
    def relate(self,source:str,target:str,relation:str):
        if relation not in {'FLOWS_TO','SUPPORTS','RELATED_TO'}:raise ValueError('relation not allowed')
        if source not in {k[0] for k in self.records} or target not in {k[0] for k in self.records}:raise ValueError('unknown evidence endpoint')
        self.edges.add((source,target,relation))
    def retrieve(self,query_terms:list[str],workspace_id:str,access_scope:str,cutoff:int|None=None,limit:int=20)->list[Evidence]:
        if not 1<=limit<=100:raise ValueError('limit outside bounds')
        terms={t.casefold() for t in query_terms if t.strip()}
        candidates=[]
        for item in self.records.values():
            if item.workspace_id!=workspace_id or item.access_scope!=access_scope:continue
            if cutoff is not None and item.step is not None and item.step>cutoff:continue
            score=sum(item.text.casefold().count(term) for term in terms)
            if score:candidates.append((-score,item.evidence_id,item.source_version,item))
        return [row[3] for row in sorted(candidates)[:limit]]
    def neighborhood(self,evidence_id:str,workspace_id:str,access_scope:str,depth:int=1,limit:int=100)->list[Evidence]:
        if not 1<=depth<=2 or not 1<=limit<=200:raise ValueError('bounds exceeded')
        visible={e.evidence_id:e for e in self.records.values() if e.workspace_id==workspace_id and e.access_scope==access_scope}
        if evidence_id not in visible:return []
        found={evidence_id};frontier={evidence_id}
        for _ in range(depth):
            nxt=set()
            for a,b,_ in sorted(self.edges):
                if a in frontier and b in visible:nxt.add(b)
                if b in frontier and a in visible:nxt.add(a)
            frontier=nxt-found;found|=frontier
        return [visible[k] for k in sorted(found)[:limit]]
