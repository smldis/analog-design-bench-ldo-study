import sys, math, statistics, subprocess, tempfile, json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0,'/tests')
import verify as v
TARGET=1.2

def crossing_after_last_outside(times, deviations, limit):
    inds=[i for i,d in enumerate(deviations) if d>limit]
    if not inds:return times[0]
    k=inds[-1]
    if k==len(times)-1:return None
    a,b=deviations[k],deviations[k+1]
    return times[k]+(times[k+1]-times[k])*(a-limit)/(a-b) if a!=b else times[k+1]

def step_metrics(t,y,start,end):
    # Exclude the next edge; use the last 2us of this plateau as a steady-state estimate.
    seg=[(a,b) for a,b in zip(t,y) if start<=a<end]
    if len(seg)<2: raise ValueError('missing waveform segment')
    st,sy=zip(*seg)
    tail=[b for a,b in seg if a>=end-2e-6]
    if not tail:raise ValueError('missing plateau')
    final=statistics.median(tail)
    d=[abs(b-final) for b in sy];peak=max(d)
    limit=.1*peak
    cross=crossing_after_last_outside(st,d,limit)
    # A flat waveform has a zero disturbance; otherwise flag non-settled tail instead of hiding oscillation.
    t90=max(0.,cross-start) if cross is not None and (max(tail)-min(tail))<=2*limit+1e-9 else None
    return {'edge_start_us':start*1e6,'plateau_v':final,'peak_disturbance_mv':peak*1e3,'recovery90_us':None if t90 is None else t90*1e6,'overshoot_pct':100*max(0.,max(sy)-TARGET)/TARGET,'undershoot_pct':100*max(0.,TARGET-min(sy))/TARGET,'tail_span_mv':(max(tail)-min(tail))*1e3}

def run(job):
    row=dict(job)
    try:
        bench=Path('/tests/benches')/f"tb_{job['bench']}.spi"
        with tempfile.TemporaryDirectory() as td:
            p=Path(td); deck=v.instantiate(bench.read_text(),model=Path('/opt/sky130/continuous/sky130.lib.spice'),design=Path('/app/circuit.spi'),corner=str(job['corner']),temp=int(job['temp']),vin=float(job['vin']),load=float(job['load']),cap=float(job['cap']),esr=float(job['esr'])); (p/'deck.spi').write_text(deck)
            res=subprocess.run(['ngspice','-b','-r',str(p/'result.raw'),str(p/'deck.spi')],cwd=p,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
            if res.returncode:raise ValueError(res.stdout[-400:])
            plots=v.parse_ascii_raw(p/'result.raw'); plot=plots[-1]; t=[x.real for x in plot.vector('time')]; y=[x.real for x in plot.vector('v(vout)')]
            if job['bench']=='startup':
                orig=v.analyze(str(job['group']),plots,TARGET,.015)
                row.update(startup_t90_from_ramp_us=(orig['startup_t90_s']-1e-6)*1e6,overshoot_pct=100*orig['startup_overshoot_v']/TARGET)
            else:row['edges']=[step_metrics(t,y,s,e) for s,e in [(20e-6,40.2e-6),(40.2e-6,65e-6)]]
    except Exception as exc:row['error']=str(exc)
    return row

jobs=[j for j in v.jobs(v.SPEC,False) if j['bench'] in ('startup','load_tran','line_tran')]
with ThreadPoolExecutor(max_workers=4) as pool: rows=list(pool.map(run,jobs))
Path('/logs/results.json').write_text(json.dumps(rows,indent=2,allow_nan=False))
summary={}
for bench in ('startup','load_tran','line_tran'):
    selected=[r for r in rows if r['bench']==bench]
    good=[r for r in selected if 'error' not in r]
    if bench=='startup':summary[bench]={'cases':len(good),'worst_t90_us':max((r['startup_t90_from_ramp_us'] for r in good),default=None),'worst_overshoot_pct':max((r['overshoot_pct'] for r in good),default=None)}
    else:
        edges=[e for r in good for e in r['edges']]; settled=[e['recovery90_us'] for e in edges if e['recovery90_us'] is not None]
        summary[bench]={'cases':len(good),'edges':len(edges),'not_settled_edges':len(edges)-len(settled),'worst_recovery90_us':max(settled,default=None),'worst_overshoot_pct':max((e['overshoot_pct'] for e in edges),default=None),'worst_undershoot_pct':max((e['undershoot_pct'] for e in edges),default=None),'worst_peak_disturbance_mv':max((e['peak_disturbance_mv'] for e in edges),default=None)}
summary['errors']=[r for r in rows if 'error' in r]
Path('/logs/summary.json').write_text(json.dumps(summary,indent=2)); print(json.dumps(summary,indent=2))
