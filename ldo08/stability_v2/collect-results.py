#!/usr/bin/env python3
"""Build a read-only public comparison from scored, frozen v2 candidates."""
import argparse, csv, hashlib, json, math
from pathlib import Path
ARMS=['1_baseline','1_v3','2_baseline','2_v3']
def load(p):return json.loads(p.read_text())
def traces(runtime):
    logs=list((runtime/'logs').glob('*')); n=cw=rw=partial=0
    for p in logs:
        if not p.is_file():continue
        lines=p.read_text(errors='replace').splitlines()
        i=next((k for k,l in enumerate(lines) if l.startswith('command:')),None)
        if i is None:continue
        n+=1;cw+=len(lines[i].split()[1:])
        end=next((k for k in range(len(lines)-1,i,-1) if lines[k].startswith('exit=')),len(lines))
        rw+=sum(len(l.split()) for l in lines[i+1:end]);partial+=int(end==len(lines))
    return dict(recorded_commands=n,command_words=cw,recorded_tool_output_words=rw,unclosed_logs=partial,design_journal_words=len((runtime/'tmp/design_decisions.md').read_text().split()),model_input_words=None,model_output_words=None,model_tokens=None)
def record(p,runtime):
    o=p/'verifier';a=load(p/'pcell-fit-area.json')
    return dict(sha256=hashlib.sha256((p/'circuit.spi').read_bytes()).hexdigest(),reward=load(o/'reward.json'),run=load(o/'run-summary.json'),metrics=load(o/'base-summary.json')['measurements'],loops=load(o/'loop-summary.json'),surge=load(o/'large-line-transient-summary.json'),gates={t['name']:t['status'] for t in load(o/'new-ctrf.json')['results']['tests']},area_um2=a['total_area_um2'],area_extrapolation_warnings=a.get('extrapolation_warnings'),trace=traces(runtime))
def val(x,scale=1,threshold=None,op='max',fmt='.2f'):
    if x is None or not math.isfinite(x):return 'NC ❌' if threshold is not None else '—'
    y=x*scale;t=format(y,fmt)
    if threshold is not None:t+=' '+('✅' if (y<=threshold if op=='max' else y>=threshold) else '❌')
    return t
def md(data):
    names=['R1 baseline','R1 V3','R2 baseline','R2 V3'];cols=[data.get(k) for k in ARMS];rows=[]
    def row(label,spec,compute):
        rows.append('| '+label+' | '+spec+' | '+' | '.join(compute(r) if r else 'Pending' for r in cols)+' |')
    def prop(key,label,spec,scale,threshold,op='max',fmt='.2f'):
        row(label,spec,lambda r:val(r['metrics'].get(key),scale,threshold,op,fmt))
    row('Signoff gates','10/10',lambda r:str(r['reward']['tests_passed'])+'/10 '+('✅' if r['reward']['tests_passed']==10 else '❌'))
    def ncase(key,label):
        row(label,'77/77',lambda r:f"{r['loops']['all'][key]}/77 "+('✅' if r['loops']['all'][key]==77 else '❌'))
    ncase('conditions_passed','Complete dual-injection loop cases')
    ncase('monotonic_conditions','Monotonic magnitude')
    ncase('single_downward_crossing','Single downward crossover')
    row('Max cumulative rise','≤0.001 dB',lambda r:val(r['loops']['all']['maximum_rise_db'],1,.001,fmt='.4f'))
    row('Min loop gain (all)','≥90 dB',lambda r:val(r['loops']['all']['minimum_gain_db'],1,90,'min'))
    for g,title,n in [('normal','normal VIN',59),('held_1p8v','held 1.8 V',18)]:
        row('Min PM ('+title+')','≥60°',lambda r,g=g,n=n:val(r['loops'][g]['minimum_phase_margin_deg'],1,60,'min') if r['loops'][g]['single_downward_crossing']==n else f"NC ({n-r['loops'][g]['single_downward_crossing']}); min valid {r['loops'][g]['minimum_phase_margin_deg']:.2f}° ❌" if r['loops'][g]['minimum_phase_margin_deg'] is not None else 'NC ❌')
    row('Min UGB (all)','≥50 kHz',lambda r:val(r['loops']['all']['minimum_ugb_hz'],.001,50,'min') if r['loops']['all']['single_downward_crossing']==77 else 'NC ❌')
    prop('pvt_error_max_v','DC output error','≤13.333 mV',1000,13.3333333333)
    prop('pvt_iq_min_a','Iq min','≥0 µA',1e6,0,'min')
    prop('pvt_iq_max_a','Iq max','≤200 µA',1e6,200)
    prop('dropout_v','Dropout','≤166.667 mV',1000,166.6666666667)
    for f,threshold in [('100hz',40),('1khz',40),('100khz',20),('1mhz',10)]:
        prop('psrr_'+f+'_min_db','PSRR '+f,'≥'+str(threshold)+' dB',1,threshold,'min')
    prop('output_noise_rms_v','Noise RMS','≤100 µV',1e6,100)
    prop('startup_t90_s','Startup t90','≤30 µs',1e6,30)
    prop('startup_settling_after_ramp_s','Startup settling','≤10 µs',1e6,10)
    prop('startup_overshoot_v','Startup overshoot','≤4.167%',125,4.1666666667)
    prop('load_transient_excursion_v','Load excursion','≤13.333 mV',1000,13.3333333333)
    prop('load_transient_settling_s','Load settling','≤5 µs',1e6,5)
    prop('line_transient_excursion_v','Normal line excursion','≤13.333 mV',1000,13.3333333333)
    prop('line_transient_settling_s','Normal line settling','≤5 µs',1e6,5)
    row('Large line peak overshoot','≤10%',lambda r:val(r['surge']['peak_overshoot_pct'],1,10))
    row('Large line complete gate','Pass',lambda r:'✅' if r['surge']['passed'] else '❌')
    prop('mc_output_yield','MC yield','≥90%',100,90,'min')
    row('PCell area estimate','No limit',lambda r:val(r['area_um2'],1e-6,fmt='.4f')+' mm²')
    intro='# Fresh 0.8 V LDO study — stability verifier v2\n\nOnly new independent designs; historical voltage-only results excluded. Results are blind initial candidates, not later feedback revisions. [Task and specification](TASK.md) · [Protocol](README.md). Second-pair status is pending until independently scored.\n\n✅ in spec, ❌ out of spec; NC = no unique downward crossing. Valid numbers shown for such a case are not full-gate passes. The large-line gate additionally requires original pre/post band checks.\n\n'
    header='| Metric | Spec | '+' | '.join(names)+' |\n|---|---|---:|---:|---:|---:|\n'
    out=intro+header+'\n'.join(rows)+'\n\n## Grouped gates\n\n'+header
    for k in ['complete_signoff','pvt_dc_regulation_and_iq','dropout','loop_stability','psrr_and_output_noise','startup','load_transient','line_transient','monte_carlo_output','large_signal_line_transient']:
        out+='| '+k.replace('_',' ')+' | Pass | '+' | '.join(('✅' if r['gates'][k]=='passed' else '❌') if r else 'Pending' for r in cols)+' |\n'
    out+='\n## Observable traces\n\n'+header
    for k,title in [('recorded_commands','Recorded commands'),('command_words','Recorded command words'),('recorded_tool_output_words','Recorded tool-result words'),('unclosed_logs','Unclosed command logs'),('design_journal_words','Design journal words')]:
        out+='| '+title+' | No limit | '+' | '.join(str(r['trace'][k]) if r else 'Pending' for r in cols)+' |\n'
    out+='\nThese are observable recorded words, not total model I/O words or tokens. Actual model telemetry unavailable; unclosed command logs can be incomplete.\n\n## Individual candidates\n'
    for k,r in data.items():out+=f'\n- {k}: [Frozen netlist](results/{k}/circuit.spi), [verification](results/{k}/verifier/), [journal](results/{k}/design_decisions.md), [area](results/{k}/pcell-fit-area.json).'
    out+='\n\nFeedback-assisted refinements, if any, are recorded separately.\n'
    return out
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('study',type=Path);a.add_argument('output',type=Path);x=a.parse_args();d={}
    for arm in ARMS:
        p=x.study/'verified'/arm
        if not (p/'verifier/reward.json').exists():continue
        d[arm]=record(p,x.study/'runtime'/arm)
    x.output.mkdir(parents=True,exist_ok=True)
    (x.output/'index.json').write_text(json.dumps(d,indent=2,allow_nan=False)+'\n')
    (x.output/'RESULTS.md').write_text(md(d))
