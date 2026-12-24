#!/usr/bin/env python3
"""Versioned 90 dB / monotonic dual-injection signoff. Historical verifier is unchanged."""
from __future__ import annotations
import argparse, importlib.util, json, math, os, sys, time, tomllib
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import loop_measure as lm
H=Path(__file__).resolve().parent
s=importlib.util.spec_from_file_location('ldo08_v1',H.parent/'verify.py')
v1=importlib.util.module_from_spec(s);sys.modules[s.name]=v1;s.loader.exec_module(v1)
S=tomllib.loads((H/'spec.toml').read_text())
v1.SPEC=S
assert S['limits']['loop_dc_gain_db_min']==lm.GAIN_MIN
assert S['limits']['phase_margin_deg_min']==lm.PM_MIN
assert S['limits']['loop_ugb_hz_min']==lm.UGB_MIN
assert S['loop_measurement']['max_cumulative_rise_db']==lm.RISE_TOL_DB

def loop_summary(rows):
    valid=[r for r in rows if r.get('returncode')==0]
    def vals(k):return [r[k] for r in valid if r.get(k) is not None]
    def ext(k,fn):return fn(vals(k)) if vals(k) else None
    mono=sum(r.get('loop_monotonic') is True for r in valid)
    passed=sum(r.get('loop_pass') is True for r in valid)
    return dict(conditions=len(rows),successful_measurements=len(valid),conditions_passed=passed,
        monotonic_conditions=mono,minimum_gain_db=ext('dc_loop_gain_db',min),
        minimum_phase_margin_deg=ext('phase_margin_deg',min),minimum_ugb_hz=ext('loop_ugb_hz',min),
        maximum_rise_db=ext('loop_gain_rise_db',max),minimum_return_difference=ext('min_return_difference',min),
        single_downward_crossing=sum(r.get('loop_crossing_count')==1 and r.get('loop_ugb_hz') is not None for r in valid))
def finite_json(x):
    if isinstance(x,float) and not math.isfinite(x):return None
    if isinstance(x,dict):return {k:finite_json(v) for k,v in x.items()}
    if isinstance(x,list):return [finite_json(v) for v in x]
    return x
def sort_key(x):return (x['group'],x['corner'],x['temp'],x['vin'],x['load'],x['cap'],x['esr'])
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--upstream',type=Path,required=True);p.add_argument('--design',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    p.add_argument('--model',type=Path,default=Path('/opt/sky130/continuous/sky130.lib.spice'));p.add_argument('--checker',type=Path,default=Path('/opt/analog-arena/check_circuit.py'));p.add_argument('--ngspice',default='ngspice')
    p.add_argument('--smoke',action='store_true');p.add_argument('--loop-only',action='store_true')
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True)
    m=v1.load_upstream(a.upstream/'verify.py');v1.generate_benches(a.upstream/'benches',a.output/'generated-benches');a.benches=a.output/'generated-benches'
    allowed,description=v1.class_check(a.design,a.checker);(a.output/'legality.txt').write_text(description+'\n')
    if not allowed:
        v1.write_json(a.output/'reward.json',dict(reward=0,tests_passed=0,tests_total=10,partial=0,legal=False,protocol='stability_v2'));print(description);return 2
    old=v1.adapt_jobs(m,a.smoke);nonloop=[j for j in old if not j['group'].startswith('loop')]
    loop=lm.jobs();surge=v1.surge_jobs(a.smoke)
    # Exact original condition matrix retained; 18 new high-VIN conditions are explicitly separate.
    old_loop=sorted((sort_key(j) for j in old if j['group'].startswith('loop')))
    if not a.smoke:
        assert old_loop==sorted(sort_key(j) for j in loop if not j['group'].startswith('loop_held'))
        assert len(nonloop)==102 and len(loop)==77 and len(surge)==18
    else:loop=[j for j in loop if j['corner']=='tt' and j['load']==.001 and j['cap']==1e-6 and j['vin'] in (1.2,1.8)]
    if a.loop_only:nonloop=[];surge=[]
    start=time.monotonic();base=[];loops=[];sr=[]
    with ThreadPoolExecutor(max_workers=min(4,len(os.sched_getaffinity(0)))) as e:
        jobs={e.submit(m.run_one,j,a,S):'base' for j in nonloop}
        jobs.update({e.submit(lm.measure,j,a.design.resolve(),a.model,a.ngspice):'loop' for j in loop})
        jobs.update({e.submit(v1.surge_one,m,j,a):'surge' for j in surge})
        with (a.output/'progress.jsonl').open('w',buffering=1) as progress:
            for f in as_completed(jobs):
                row=finite_json(f.result());kind=jobs[f]
                if kind=='base':base.append(row)
                elif kind=='loop':loops.append(row)
                else:sr.append(row)
                progress.write(json.dumps(row,allow_nan=False)+'\n')
    loops.sort(key=sort_key);sr.sort(key=sort_key);base.sort(key=sort_key)
    normal=[j for j in loops if not j['group'].startswith('loop_held')];held=[j for j in loops if j['group'].startswith('loop_held')]
    rows=sorted(base+normal,key=sort_key)
    v1.csv_write(a.output/'timings-and-measures.csv',rows)
    v1.csv_write(a.output/'loop-measures.csv',loops)
    v1.csv_write(a.output/'large-line-transient-measures.csv',sr)
    v1.write_json(a.output/'loop-cases.json',loops)
    ls={'normal':loop_summary(normal),'held_1p8v':loop_summary(held),'all':loop_summary(loops)}
    v1.write_json(a.output/'loop-summary.json',ls)
    errors=sum(r.get('returncode',125)!=0 for r in base+loops+sr)
    base_errors=sum(r.get('returncode',125)!=0 for r in rows)
    # Count distinct simulator invocations, not just condition rows.
    actual=len(base)+len(sr)+sum(r.get('simulator_calls',0) for r in loops)
    old_summary=dict(ngspice_runs=len(rows),failed_runs=base_errors,wall_clock_s=time.monotonic()-start)
    v1.write_json(a.output/'base-run-summary.json',old_summary)
    v1.write_json(a.output/'run-summary.json',dict(protocol='stability_v2',condition_rows=len(base)+len(loops)+len(sr),ngspice_runs=actual,failed_condition_rows=errors,normal_loop_rows=len(normal),held_high_loop_rows=len(held),wall_clock_s=time.monotonic()-start))
    print('Dual loop:',ls,flush=True)
    if a.smoke:return 0 if errors==0 else 2
    if a.loop_only:return 0 if len(loops)==77 and all(r.get('loop_pass') for r in loops) else 1
    m.score_results(['--input',str(a.output/'timings-and-measures.csv'),'--run-summary',str(a.output/'base-run-summary.json'),'--summary',str(a.output/'base-summary.json'),'--report',str(a.output/'base-ctrf.json'),'--reward',str(a.output/'base-reward.json')])
    report=json.loads((a.output/'base-ctrf.json').read_text());tests=report['results']['tests']
    complete=len(base)==102 and len(normal)==59 and len(held)==18 and len(sr)==18 and errors==0 and actual==274 and tests[0]['status']=='passed'
    tests[0].update(status='passed' if complete else 'failed',message=f'197 condition rows, {actual}/274 simulator invocations, {errors} failed condition rows; PVT and original coverage must pass')
    loop_pass=len(loops)==77 and len(normal)==59 and len(held)==18 and all(j.get('loop_pass') is True for j in loops)
    x=ls['all']
    next(t for t in tests if t['name']=='loop_stability').update(status='passed' if loop_pass else 'failed',
        message=f"{x['conditions_passed']}/77 dual cases; min gain {x['minimum_gain_db']} dB, min PM {x['minimum_phase_margin_deg']} deg, min UGB {x['minimum_ugb_hz']} Hz; monotonic {x['monotonic_conditions']}/77 max rise {x['maximum_rise_db']} dB, single downward crossing {x['single_downward_crossing']}/77")
    sfail=sum(j.get('returncode',125)!=0 for j in sr)
    peak=max((j['vout_peak_v'] for j in sr if 'vout_peak_v' in j),default=None)
    surge_pass=len(sr)==18 and sfail==0 and all(j.get('passed') for j in sr)
    overshoot=None if peak is None else 100*max(0.,peak-S['device']['target_output_v'])/S['device']['target_output_v']
    tests.append(dict(name='large_signal_line_transient',status='passed' if surge_pass else 'failed',message=f'{sum(bool(j.get("passed")) for j in sr)}/18 conditions pass, peak={peak} V; overshoot={overshoot}%'))
    passed=sum(t['status']=='passed' for t in tests);report['results']['summary']=dict(tests=10,passed=passed,failed=10-passed)
    v1.write_json(a.output/'new-ctrf.json',report);v1.write_json(a.output/'reward.json',dict(protocol='stability_v2',reward=passed/10,tests_total=10,tests_passed=passed,partial=passed/10))
    v1.write_json(a.output/'large-line-transient-summary.json',dict(passed=surge_pass,conditions=len(sr),failed_runs=sfail,peak_v=peak,peak_overshoot_pct=overshoot))
    print('STABILITY_V2 SCORE',passed,'/10:',[(t['name'],t['status']) for t in tests],flush=True)
    return 0 if passed==10 else 1
if __name__=='__main__':raise SystemExit(main())
