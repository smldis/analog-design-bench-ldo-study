#!/usr/bin/env python3
"""Candidate-only measured feedback for the stability_v2 protocol."""
import argparse,importlib.util,json,tomllib
from pathlib import Path
H=Path(__file__).resolve().parent
s=importlib.util.spec_from_file_location('feedback_v1',H.parent/'feedback.py');f=importlib.util.module_from_spec(s);s.loader.exec_module(f)
S=tomllib.loads((H/'spec.toml').read_text());f.S=S;f.L=S['limits'];f.T=S['device']['target_output_v']
# Generate non-loop measurements from the unchanged public result schema.
f.KEYS.pop('loop')
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('verifier_output',type=Path);p.add_argument('feedback_output',type=Path);a=p.parse_args()
    o=f.feedback(a.verifier_output);o['protocol']='stability_v2'
    o['loop_measurement_summary']=json.loads((a.verifier_output/'loop-summary.json').read_text())
    for r in json.loads((a.verifier_output/'loop-cases.json').read_text()):
        if r.get('loop_pass'):continue
        row={k:r[k] for k in ('group','corner','temp','vin','load','cap','esr')}
        for k in ('dc_loop_gain_db','phase_margin_deg','loop_ugb_hz','loop_gain_rise_db','loop_gain_rise_from_hz','loop_gain_rise_to_hz','loop_crossing_count','loop_crossings','min_return_difference','loop_dc_phase_deg','diagnostic'):
            if k in r:row[k]=r[k]
        row['violations']=[]
        for flag,metric,spec in [('loop_gain_pass','dc_loop_gain_db','≥90 dB'),('loop_pm_pass','phase_margin_deg','≥60°'),('loop_ugb_pass','loop_ugb_hz','≥50 kHz'),('loop_monotonic','loop_gain_rise_db','≤0.001 dB cumulative increase')]:
            if not r.get(flag):row['violations'].append(dict(metric=metric,value=r.get(metric),spec=spec))
        if r.get('loop_crossing_count')!=1:row['violations'].append(dict(metric='loop_crossing_count',value=r.get('loop_crossing_count'),spec='one downward unity crossing'))
        if r.get('returncode')!=0:row['violations'].append(dict(metric='execution',value=r.get('returncode'),spec='0'))
        o['failed_or_outlying_measurement_cases'].append(row)
    a.feedback_output.write_text(json.dumps(o,indent=2,allow_nan=False)+'\n')
if __name__=='__main__':main()
