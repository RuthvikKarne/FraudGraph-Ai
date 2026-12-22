"""Small deterministic lexical/vector-proxy/hybrid/graph retrieval evaluation."""
from __future__ import annotations
import math,re
from genai.ingestion.evidence import EvidenceStore

def tokens(text:str)->list[str]:return re.findall(r'[a-z0-9]+',text.casefold())
def vector_proxy(query:str,text:str)->float:
    """Normalized term-vector cosine proxy; not a learned embedding."""
    q,t=tokens(query),tokens(text);vocab=sorted(set(q+t))
    a=[q.count(x) for x in vocab];b=[t.count(x) for x in vocab]
    norm=math.sqrt(sum(x*x for x in a)*sum(x*x for x in b))
    return sum(x*y for x,y in zip(a,b))/norm if norm else 0.0
def reciprocal_rank(items:list[str],relevant:set[str])->float:
    for i,item in enumerate(items,1):
        if item in relevant:return 1/i
    return 0.0
def ndcg(items:list[str],relevant:set[str],k:int)->float:
    dcg=sum((1/math.log2(i+1)) for i,item in enumerate(items[:k],1) if item in relevant)
    ideal=sum(1/math.log2(i+1) for i in range(1,min(k,len(relevant))+1))
    return dcg/ideal if ideal else 0.0
def measure(items:list[str],relevant:set[str],k:int)->dict:
    if k<1:raise ValueError('k must be positive')
    top=items[:k]
    return {'precision_at_k':sum(x in relevant for x in top)/k,'recall_at_k':sum(x in relevant for x in top)/len(relevant) if relevant else 0.0,
            'mrr':reciprocal_rank(items,relevant),'ndcg_at_k':ndcg(items,relevant,k)}
def rank(query:str,docs:dict[str,str],mode:str,graph_edges:set[tuple[str,str]],seed_ids:set[str],alpha:float=0.5)->list[str]:
    if mode not in {'vector','hybrid','graph'} or not 0<=alpha<=1:raise ValueError('invalid mode or alpha')
    q=set(tokens(query));scores={}
    for identity,text in docs.items():
        vec=vector_proxy(query,text);lex=sum(text.casefold().count(term) for term in q)
        graph=sum(1 for a,b in graph_edges if (a in seed_ids and b==identity) or (b in seed_ids and a==identity))
        scores[identity]=(vec if mode=='vector' else (alpha*vec+(1-alpha)*lex) if mode=='hybrid' else graph,identity)
    return [x[1] for x in sorted(scores.values(),key=lambda p:(-p[0],p[1]))]
