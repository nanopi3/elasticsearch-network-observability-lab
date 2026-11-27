import argparse
import json
import random
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

BASE='http://localhost:19200'
INDEX='network-lab-events'
ROOT=Path(__file__).resolve().parents[1]
def request(method, path, body=None, content_type='application/json'):
    raw = None if body is None else (body.encode() if isinstance(body,str) else json.dumps(body).encode())
    req=urllib.request.Request(BASE+path,data=raw,method=method,headers={'Content-Type':content_type})
    with urllib.request.urlopen(req,timeout=30) as response: return json.load(response)

def make_event(n, now):
    rng=random.Random(n)
    return {'@timestamp':(now-timedelta(seconds=n)).isoformat(), 'event_id':f'event-{n}',
            'node':f'node-{n%4+1}', 'status':rng.choice(['ok','ok','timeout','connection_error']),
            'latency_ms':round(rng.uniform(1,200),2), 'packet_loss_pct':round(rng.uniform(0,20),2)}

def analysis_query(start):
    return {'size':0, 'query':{'range':{'@timestamp':{'gte':start}}}, 'aggs':{
        'by_status':{'terms':{'field':'status'}}, 'by_node':{'terms':{'field':'node'},'aggs':{
            'avg_loss':{'avg':{'field':'packet_loss_pct'}},
            'failures':{'filter':{'terms':{'status':['timeout','connection_error']}}}}}}}

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--count',type=int,default=200);args=parser.parse_args()
    if not 1 <= args.count <= 10000: parser.error('count must be 1..10000')
    mapping=json.loads((ROOT/'config/index.json').read_text())
    try: request('PUT','/'+INDEX,mapping)
    except urllib.error.HTTPError as exc:
        if exc.code != 400 or 'resource_already_exists_exception' not in exc.read().decode(): raise
    now=datetime.now(timezone.utc); lines=[]
    for n in range(args.count):
        value=make_event(n,now);lines.extend([json.dumps({'index':{'_index':INDEX,'_id':value['event_id']}}),json.dumps(value)])
    bulk=request('POST','/_bulk?refresh=true','\n'.join(lines)+'\n','application/x-ndjson')
    if bulk.get('errors'): raise RuntimeError('bulk indexing failed: inspect Elasticsearch output')
    start=time.perf_counter();result=request('POST',f'/{INDEX}/_search',analysis_query((now-timedelta(days=1)).isoformat()));elapsed=(time.perf_counter()-start)*1000
    print(json.dumps({'search_ms':round(elapsed,2),'hits':result['hits']['total'],'aggregations':result['aggregations']},indent=2))
if __name__=='__main__':main()
