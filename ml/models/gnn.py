"""Small NumPy reference implementations of GCN, GraphSAGE and GAT operators.

These are transparent forward passes for contract and CPU smoke testing, not trainable
production GNNs. Phase 5 training remains dependent on PyTorch Geometric availability.
"""
from __future__ import annotations
import math
import numpy as np

def _matrix(value, name):
    result=np.asarray(value,dtype=np.float64)
    if result.ndim!=2 or not np.isfinite(result).all(): raise ValueError(f'{name} must be a finite matrix')
    return result

def _edges(edges,n):
    result=np.asarray(edges,dtype=np.int64)
    if result.size==0:return np.empty((0,2),dtype=np.int64)
    if result.ndim!=2 or result.shape[1]!=2 or np.any(result<0) or np.any(result>=n): raise ValueError('invalid edge index')
    return result

def _aggregate(x,edges,mode):
    n=len(x); out=np.zeros_like(x); degree=np.zeros(n)
    for source,target in edges:
        out[target]+=x[source];degree[target]+=1
        if mode=='undirected': out[source]+=x[target];degree[source]+=1
    if mode=='gcn':
        out+=x;degree+=1
    if mode=='gcn': return out/np.sqrt(degree[:,None]*degree[None,:]).clip(min=1) if False else _symmetric(x,edges)
    if mode=='sum':return out
    return out/np.maximum(degree[:,None],1)

def _symmetric(x,edges):
    n=len(x); a=np.eye(n)
    for s,t in edges:a[t,s]=1
    d=a.sum(axis=1);return (a/np.sqrt(d[:,None]*d[None,:]))@x

def gcn(x,edges,w1,w2):
    x=_matrix(x,'features');e=_edges(edges,len(x));a=_matrix(w1,'w1');b=_matrix(w2,'w2')
    if a.shape[0]!=x.shape[1] or b.shape[0]!=a.shape[1]:raise ValueError('weight dimensions do not match')
    h=np.maximum(_symmetric(x,e)@a,0)
    return _symmetric(h,e)@b

def graphsage(x,edges,w_self,w_neighbour,w_output):
    x=_matrix(x,'features');e=_edges(edges,len(x));a=_matrix(w_self,'w_self');b=_matrix(w_neighbour,'w_neighbour')
    if a.shape[0]!=x.shape[1] or b.shape[0]!=x.shape[1] or a.shape[1]!=b.shape[1]:raise ValueError('weight dimensions do not match')
    output=_matrix(w_output,'w_output')
    if output.shape[0]!=a.shape[1] or output.shape[1]!=1:raise ValueError('output weight dimensions do not match')
    return np.maximum(x@a+_aggregate(x,e,'mean')@b,0)@output

def gat(x,edges,w,attention_source,attention_target):
    x=_matrix(x,'features');e=_edges(edges,len(x));w=_matrix(w,'w');
    if w.shape[0]!=x.shape[1] or w.shape[1]!=1:raise ValueError('reference GAT supports one output head')
    h=x@w; src=np.asarray(attention_source,dtype=float).reshape(-1);dst=np.asarray(attention_target,dtype=float).reshape(-1)
    if len(src)!=1 or len(dst)!=1 or not np.isfinite(src).all() or not np.isfinite(dst).all():raise ValueError('attention vectors must be finite scalars')
    neighbours=[[(i,h[i,0])] for i in range(len(x))]
    for s,t in e:neighbours[t].append((s,h[s,0]))
    out=np.zeros_like(h)
    for target,items in enumerate(neighbours):
        logits=np.array([np.clip(src[0]*h[i,0]+dst[0]*h[target,0],-30,30) for i,_ in items])
        logits=np.where(logits>=0,logits,0.2*logits);weights=np.exp(logits-logits.max());weights/=weights.sum()
        out[target,0]=sum(weights[k]*value for k,(_,value) in enumerate(items))
    return out

def initialize(seed,features,hidden=8):
    if features<1 or hidden<1:raise ValueError('dimensions must be positive')
    rng=np.random.default_rng(seed);scale=lambda fan:math.sqrt(2/fan)
    return {'gcn_w1':rng.normal(0,scale(features),(features,hidden)), 'gcn_w2':rng.normal(0,scale(hidden),(hidden,1)),
            'sage_self':rng.normal(0,scale(features),(features,hidden)), 'sage_neighbour':rng.normal(0,scale(features),(features,hidden)), 'sage_output':rng.normal(0,scale(hidden),(hidden,1)),
            'gat_w':rng.normal(0,scale(features),(features,1)), 'gat_source':np.array([1.0]), 'gat_target':np.array([1.0])}

def forward(kind,x,edges,weights):
    if kind=='gcn':return gcn(x,edges,weights['gcn_w1'],weights['gcn_w2'])
    if kind=='graphsage':return graphsage(x,edges,weights['sage_self'],weights['sage_neighbour'],weights['sage_output'])
    if kind=='gat':return gat(x,edges,weights['gat_w'],weights['gat_source'],weights['gat_target'])
    raise ValueError('unknown architecture')
