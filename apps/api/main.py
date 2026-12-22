"""Minimal versioned API boundary. Research modules remain separately callable."""
from __future__ import annotations
from fastapi import FastAPI,HTTPException,Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel,ConfigDict,Field
from uuid import UUID
import secrets
from dotenv import load_dotenv
from genai.providers.base import ProviderUnavailable
from genai.providers.http import configured_provider
import json
from pathlib import Path
from functools import lru_cache

# Load local developer settings; production should inject environment variables.
load_dotenv()

MAX_REQUEST_BYTES=16_384
REPO_ROOT=Path(__file__).resolve().parents[2]
GCN_RUN=REPO_ROOT/'artifacts'/'elliptic-gcn-run-1'
app=FastAPI(title='FraudGraph AI',version='0.1.0',description='Research demo API; no production authentication or fraud decisions.')
app.add_middleware(CORSMiddleware,allow_origins=['http://127.0.0.1:5173','http://localhost:5173','http://127.0.0.1:5174','http://localhost:5174'],allow_methods=['GET','POST'],allow_headers=['Accept','Content-Type'],allow_credentials=False)

class Error(BaseModel):
    code:str;message:str;request_id:str;details:list[dict]=Field(default_factory=list)

class Query(BaseModel):
    model_config=ConfigDict(extra='forbid')
    question:str=Field(min_length=1,max_length=4000)

@app.middleware('http')
async def request_id(request:Request,call_next):
    request.state.request_id=secrets.token_hex(12)
    if request.method in {'POST','PUT','PATCH'}:
        length=request.headers.get('content-length')
        if length and length.isdecimal() and int(length)>MAX_REQUEST_BYTES:
            response=JSONResponse(status_code=413,content={'code':'request_too_large','message':'Request body exceeds the demo limit.','request_id':request.state.request_id,'details':[]})
        else:
            response=await call_next(request)
    else:response=await call_next(request)
    response.headers['X-Request-ID']=request.state.request_id
    response.headers['X-Content-Type-Options']='nosniff'
    response.headers['X-Frame-Options']='DENY'
    response.headers['Referrer-Policy']='no-referrer'
    response.headers['Cache-Control']='no-store'
    response.headers['Content-Security-Policy']="default-src 'none'; frame-ancestors 'none'"
    return response

@app.exception_handler(HTTPException)
async def http_error(request:Request,exc:HTTPException):
    return JSONResponse(status_code=exc.status_code,content={'code':'http_error','message':str(exc.detail),'request_id':getattr(request.state,'request_id','unknown'),'details':[]})

@app.exception_handler(RequestValidationError)
async def validation_error(request:Request,exc:RequestValidationError):
    details=[{'location':[str(part) for part in item.get('loc',[])],'type':str(item.get('type','invalid'))} for item in exc.errors()]
    return JSONResponse(status_code=422,content={'code':'validation_error','message':'Request validation failed.','request_id':getattr(request.state,'request_id','unknown'),'details':details})

@app.get('/health')
def health():return {'status':'ok'}

def _synthetic_rows():
    root=REPO_ROOT/'data'/'synthetic'/'v1'
    result=[]
    for split_name in ('train','validation','test'):
        result.extend(json.loads((root/f'{split_name}.json').read_text(encoding='utf-8')))
    edges=[tuple(edge) for edge in json.loads((root/'edges.json').read_text(encoding='utf-8'))]
    return result,edges

@app.get('/api/v1/status')
def status():
    try:
        provider=configured_provider()
    except ProviderUnavailable:
        provider=None
    gcn_ready=(GCN_RUN/'gcn.pt').is_file() and (GCN_RUN/'report.json').is_file() and (GCN_RUN/'test_predictions.json').is_file()
    return {'stage':'research_demo','model_available':gcn_ready,'provider_available':provider is not None,
            'provider':provider.name if provider else None,'synthetic_data_available':True,
            'research_model_id':'elliptic-gcn-run-1' if gcn_ready else None}

@app.post('/api/v1/assistant/query')
def assistant_query(query:Query):
    try:
        provider=configured_provider()
        if provider is None:
            return {'status':'provider_unavailable','answer':None,'message':'Set LLM_PROVIDER and its server-side API key in .env, then restart the API.','human_review_required':True}
        generation=provider.generate(query.question,512)
        return {'status':'answer_ready','answer':generation.text,'provider':generation.provider,'model':generation.model,
                'input_tokens':generation.input_tokens,'output_tokens':generation.output_tokens,
                'message':'This response is not grounded in verified case evidence. Review it before use.','human_review_required':True}
    except ProviderUnavailable:
        return {'status':'provider_unavailable','answer':None,'message':'The selected provider is not configured or did not return a usable response. Check server configuration and try again.','human_review_required':True}

@app.get('/api/v1/graphs')
def graph_snapshot(cutoff:int=49,center:str|None=None,hops:int=1,limit:int=600):
    if not 1<=cutoff<=49:raise HTTPException(422,'cutoff must be between 1 and 49')
    if not 1<=hops<=3:raise HTTPException(422,'hops must be between 1 and 3')
    if not 1<=limit<=1000:raise HTTPException(422,'limit must be between 1 and 1000')
    rows,edges=_synthetic_rows()
    visible={row['id']:row for row in rows if row['step']<=cutoff and row['observed_step']<=cutoff}
    visible_edges=[(a,b) for a,b in edges if a in visible and b in visible]
    selected=set(visible)
    if center is not None:
        if center not in visible:raise HTTPException(404,'Visible graph entity not found')
        selected={center}; frontier={center}
        for _ in range(hops):
            nxt={other for a,b in visible_edges for current,other in ((a,b),(b,a)) if current in frontier and other not in selected}
            selected.update(nxt);frontier=nxt
    ordered=sorted(selected,key=lambda identity:(visible[identity]['step'],identity))[:limit]
    keep=set(ordered)
    nodes=[{'id':identity,'step':visible[identity]['step'],'features':visible[identity]['features'],
            'label':visible[identity]['label'] if visible[identity]['label_available_step']<=cutoff else None}
           for identity in ordered]
    out_edges=[{'source':a,'target':b,'kind':'FLOWS_TO'} for a,b in visible_edges if a in keep and b in keep]
    return {'dataset':'synthetic-v1','synthetic':True,'cutoff':cutoff,'center':center,'hops':hops,
            'truncated':len(selected)>len(keep),'nodes':nodes,'edges':out_edges,
            'message':'Generated demonstration graph; not real financial activity or a model prediction.'}

@app.get('/api/v1/graphs/{entity_id}')
def graph(entity_id:UUID):
    raise HTTPException(404,'No UUID graph store is configured; use the synthetic graph explorer endpoint.')

@app.get('/api/v1/models')
def models():
    report_path=GCN_RUN/'report.json'
    if not report_path.is_file() or not (GCN_RUN/'gcn.pt').is_file():return {'items':[],'next_cursor':None}
    report=json.loads(report_path.read_text(encoding='utf-8'))
    return {'items':[{'name':'Causal snapshot GCN','version':'elliptic-gcn-run-1','status':'research_only',
                      'data_version':report['dataset_manifest_sha256'][:12],
                      'updated_at':None,'dataset_kind':report['dataset_kind'],'seed':report['seed'],
                      'test_support':report['test_support'],'artifact_included_in_git':False}],
            'next_cursor':None,'message':'Research artifact is local only; not approved for operational decisions.'}

@lru_cache(maxsize=1)
def _gcn_test_predictions():
    path=GCN_RUN/'test_predictions.json'
    if not path.is_file():return ()
    return tuple(json.loads(path.read_text(encoding='utf-8')))

@app.get('/api/v1/predictions')
def predictions(step:int,limit:int=50):
    if not 35<=step<=49:raise HTTPException(422,'step must be between 35 and 49')
    if not 1<=limit<=250:raise HTTPException(422,'limit must be between 1 and 250')
    report_path=GCN_RUN/'report.json'
    if not report_path.is_file():raise HTTPException(404,'Local GCN run is unavailable')
    report=json.loads(report_path.read_text(encoding='utf-8'))
    matches=[row for row in _gcn_test_predictions() if row['step']==step]
    return {'model_id':'elliptic-gcn-run-1','dataset':'Elliptic','split':'held_out_test',
            'step':step,'threshold':report['threshold'],'items':[{'transaction_id':row['id'],
            'risk_score':row['probability'],'review_candidate':row['probability']>=report['threshold']} for row in matches[:limit]],
            'total_at_step':len(matches),'human_review_required':True,
            'message':'Research risk estimates only; not calibrated proof of fraud. True labels are withheld from this endpoint.'}

@app.get('/api/v1/alerts')
def alerts(limit:int=25):
    if not 1<=limit<=100:raise HTTPException(422,'limit must be between 1 and 100')
    return {'items':[],'next_cursor':None}
