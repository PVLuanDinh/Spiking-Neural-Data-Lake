import json,collections
from snn_data_lake.growth.ng_snn import marginal_holdout
from snn_data_lake.growth.neurogenesis_engine import refit_holdout
rows=collections.defaultdict(dict)
for l in open('P3/rows.jsonl','rb'):
    r=json.loads(l); rows[r['seed']][r['head']]=r
for s in sorted(rows):
    b=rows[s]['r2']['arms']['K1g_POS']['before']; y=b['buf_y']; n=len(y); h=n//2; rot=y[h:]+y[:h]
    ho=refit_holdout(n)
    t0,v0=marginal_holdout(y,ho); t1,v1=marginal_holdout(rot,ho)
    maj=lambda idx,yy: collections.Counter(yy[i] for i in idx).most_common(1)[0][1]/len(idx)
    print(s,'n',n,'holdout',ho,'split same index sets',(t0==t1 and v0==v1),'val maj plain/rot',round(maj(v0,y),3),round(maj(v1,rot),3),'val labels',sorted(set(y[i] for i in v0)),sorted(set(rot[i] for i in v1)),'train labels',sorted(set(y[i] for i in t0)),sorted(set(rot[i] for i in t1)))
