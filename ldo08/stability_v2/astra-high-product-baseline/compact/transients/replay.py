import os,sys,json,subprocess,csv,math
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'/variant/stability_v2')
import verify
m=verify.v1.load_upstream(Path('/upstream/verify.py'))
v1=verify.v1
S=verify.S
OUT=Path('/app')
v1.generate_benches(Path('/upstream/benches'),OUT/'benches')
model=Path('/opt/sky130/continuous/sky130.lib.spice')
design=OUT/'circuit.spi'
normal=[j for j in v1.adapt_jobs(m,False) if j['bench'] in ('load_tran','line_tran')]
surge=v1.surge_jobs(False)
jobs=normal+surge
def run(seq):
 i,j=seq
 k='surge' if j['group'].startswith('large_line') else j['bench']
 if k=='surge':
  s=S['large_line_transient'];d=S['device']
  deck=f"""* Independent 0.8V large-signal line-transient test
.lib "{model}" {j['corner']}
.include "{design}"
.options filetype=ascii method=gear reltol=2e-4 abstol=1e-12 vntol=1e-6
.temp {j['temp']}
VSS vss 0 0
VIN vin vss PWL(0 {j['vin']} {s['start_s']} {j['vin']} {s['start_s']+s['rise_s']} {s['input_high_v']} {s['stop_s']} {s['input_high_v']})
VREF vref vss {d['reference_voltage_v']:.17g}
IBIAS vin ibias 50u
ILOAD vout vss {j['load']}
XLDO vin vout vss vref ibias fb_div gate_drive gate ldo_ota5
RFBTOP vout fb_div 300k
RFBBOT fb_div vss 600k
VLOOP gate_drive gate 0
RESR vout vcap {j['esr']}
COUT vcap vss {j['cap']}
.save v(vin) v(vout)
.tran 10n {s['stop_s']} 0 10n
.end
"""
 else:
  deck=m.instantiate((OUT/'benches'/f"tb_{j['bench']}.spi").read_text(),model=model,design=design,corner=j['corner'],temp=j['temp'],vin=j['vin'],load=j['load'],cap=j['cap'],esr=j['esr'])
 # Save exact waveform; no circuit changes.
 folder=OUT/f'case-{i:02d}';folder.mkdir(exist_ok=True)
 p=folder/'bench.spi';p.write_text(deck)
 raw=folder/'result.raw'
 r=subprocess.run(['ngspice','-b','-r',str(raw),str(p)],cwd=folder,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=120)
 (folder/'ngspice.log').write_text(r.stdout)
 if r.returncode or not raw.exists():raise RuntimeError(f'{i} {r.returncode} {r.stdout[-300:]}')
 plots=m.parse_ascii_raw(raw);plot=plots[-1];t=[x.real for x in plot.vector('time')];v=[x.real for x in plot.vector('v(vout)')]
 if len(t)<10 or t[-1]<69.99e-6 or not all(math.isfinite(x) for x in t+v):raise ValueError(f'incomplete waveform {i}')
 if k=='surge':
  vin=[x.real for x in plot.vector('v(vin)')]
  metrics=v1.surge_metrics(t,v,vin)
 else:
  vin=[x.real for x in plot.vector('v(vin)')] if k=='line_tran' else [j['vin']]*len(t)
  metrics=m.analyze(j['group'],plots,.8,.01)
 with (folder/'wave.csv').open('w') as f:
  w=csv.writer(f);w.writerow(['t_s','vout_v','vin_v']);w.writerows(zip(t,v,vin))
 row=dict(j,index=i,kind=k,samples=len(t),**metrics)
 (folder/'metrics.json').write_text(json.dumps(row,indent=2))
 print(i,k,j['corner'],j['temp'],j['cap'],j['esr'],round(max(abs(x-.8) for x in v)*1000,4),flush=True)
 return row
with ThreadPoolExecutor(max_workers=4) as e:
 rows=list(e.map(run,enumerate(jobs)))
(OUT/'metrics.json').write_text(json.dumps(rows,indent=2))
