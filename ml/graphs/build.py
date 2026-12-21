"""Build and inspect directed transaction graphs using only Python's stdlib."""
from __future__ import annotations
import argparse
import json
import math
from pathlib import Path
from ml.datasets.pipeline import digest

def build_graph(rows: list[dict], edges: list[tuple[str,str]], dataset_version: str, cutoff: int) -> dict:
    if not dataset_version or cutoff < 0:
        raise ValueError('dataset version and nonnegative cutoff are required')
    nodes = {}
    for row in rows:
        identity = row['id']
        if not identity.startswith(dataset_version + ':tx:'):
            raise ValueError('dataset-qualified transaction ID required')
        if row['step'] <= cutoff and row['observed_step'] <= cutoff:
            nodes[identity] = {'id': identity, 'kind': 'transaction', 'step': row['step'],
                               'observed_step': row['observed_step'], 'features': list(row['features']),
                               'label': row['label'] if row['label_available_step'] <= cutoff else None}
    built, seen = [], set()
    for source, target in edges:
        if source == target:
            raise ValueError('self edges are invalid source relationships')
        if (source,target) in seen:
            raise ValueError('duplicate edge')
        seen.add((source,target))
        if source in nodes and target in nodes:
            built.append({'source':source,'target':target,'kind':'FLOWS_TO',
                          'available_step':max(nodes[source]['observed_step'],nodes[target]['observed_step'])})
    built.sort(key=lambda e:(e['available_step'],e['source'],e['target']))
    ordered=sorted(nodes.values(),key=lambda n:(n['step'],n['id']))
    return {'schema_version':1,'dataset_version':dataset_version,'cutoff':cutoff,
            'node_count':len(ordered),'edge_count':len(built),'nodes':ordered,'edges':built}

def validate(graph: dict) -> None:
    nodes=graph['nodes']; ids=[n['id'] for n in nodes]; known=set(ids)
    if len(known)!=len(ids) or graph['node_count']!=len(nodes) or graph['edge_count']!=len(graph['edges']):
        raise ValueError('node/edge count mismatch or duplicate nodes')
    if ids!=sorted(ids,key=lambda i:(next(n['step'] for n in nodes if n['id']==i),i)):
        raise ValueError('nodes are not in temporal order')
    for n in nodes:
        if n['kind']!='transaction' or n['step']>graph['cutoff'] or n['observed_step']>graph['cutoff']:
            raise ValueError('invalid or future node')
        if n['label'] not in (None,0,1): raise ValueError('invalid label')
        if any(x is not None and not math.isfinite(x) for x in n['features']): raise ValueError('nonfinite feature')
    edge_keys=[]
    for e in graph['edges']:
        if e['source'] not in known or e['target'] not in known or e['kind']!='FLOWS_TO': raise ValueError('dangling or invalid edge')
        expected=max(next(n['observed_step'] for n in nodes if n['id']==e['source']),next(n['observed_step'] for n in nodes if n['id']==e['target']))
        if e['available_step']!=expected or e['available_step']>graph['cutoff']: raise ValueError('future edge')
        edge_keys.append((e['available_step'],e['source'],e['target']))
    if edge_keys!=sorted(set(edge_keys)): raise ValueError('duplicate or unordered edges')

def statistics(graph: dict) -> dict:
    counts={}
    for node in graph['nodes']: counts[node['step']]=counts.get(node['step'],0)+1
    return {'dataset_version':graph['dataset_version'],'cutoff':graph['cutoff'],
            'nodes':graph['node_count'],'directed_edges':graph['edge_count'],
            'nodes_per_step':dict(sorted(counts.items())),
            'unknown_labels':sum(n['label'] is None for n in graph['nodes'])}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data',type=Path,required=True); parser.add_argument('--cutoff',type=int,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args(); manifest=json.loads((args.data/'manifest.json').read_text())
    for name,sha in manifest['files'].items():
        if digest(args.data/name)!=sha: raise ValueError('dataset integrity mismatch: '+name)
    rows=[]
    for name in ('train','validation','test'): rows.extend(json.loads((args.data/(name+'.json')).read_text()))
    edges=[tuple(e) for e in json.loads((args.data/'edges.json').read_text())]
    graph=build_graph(rows,edges,manifest['kind'],args.cutoff); validate(graph)
    if args.output.exists(): raise ValueError('output exists; graph snapshots are immutable')
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(graph,sort_keys=True,indent=2,allow_nan=False)+'\n')
    print(json.dumps(statistics(graph),indent=2))
if __name__=='__main__': main()
