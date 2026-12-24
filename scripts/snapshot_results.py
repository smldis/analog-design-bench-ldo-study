#!/usr/bin/env python3
import csv,hashlib,json,shutil,sys
from pathlib import Path
root=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]).resolve();out.mkdir(parents=True,exist_ok=True)
records=[]
for a in ['baseline','v3','2_baseline','2_v3','3_baseline','3_v3','4_baseline','4_v3']:
 pilot=a in ('baseline','v3');v=root/('verify' if pilot else 'repeats/verify')/a; source=root/('arms_runtime' if pilot else 'repeats/runtime')/a; report=v/'logs/verifier'; reward=report/'reward.json'; circ=v/'app/circuit.spi'
 if not reward.is_file() or not circ.is_file() or not (report/'reports/analog-signoff/timings-and-measures.csv').is_file(): continue
 dst=out/a;dst.mkdir(exist_ok=True);shutil.copy2(circ,dst/'circuit.spi');shutil.copytree(report,dst/'verifier',dirs_exist_ok=True)
 console=v.parent/(a+'_console.log')
 if console.exists():shutil.copy2(console,dst/'verifier_console.log')
 log_dir=source/'logs'
 if log_dir.exists():shutil.copytree(log_dir,dst/'solver_command_logs',dirs_exist_ok=True)
 journal=source/'tmp/design_decisions.md'
 if journal.exists():shutil.copy2(journal,dst/'design_decisions.md')
 digest=hashlib.sha256(circ.read_bytes()).hexdigest();(dst/'SHA256.txt').write_text(digest+'  circuit.spi\n')
 r=json.loads(reward.read_text());ar=report/'area-estimate.json';area=json.loads(ar.read_text()) if ar.exists() else {}
 rows=list(csv.DictReader((report/'reports/analog-signoff/timings-and-measures.csv').open())); startup=[x for x in rows if x['group'].startswith('startup') and x.get('startup_t90_s')];
 record={'arm':a,'circuit_sha256':digest,'gates_passed':r['tests_passed'],'gates_total':r['tests_total'],'reward':r['reward'],'startup_t90_from_ramp_us':round(max(float(x['startup_t90_s']) for x in startup)*1e6-1,4) if startup else None,'startup_overshoot_pct':round(max(float(x['startup_overshoot_v']) for x in startup)*100/1.2,4) if startup else None,'pcell_fit_area_um2':json.loads((report/'pcell-fit-area.json').read_text())['total_area_um2'] if (report/'pcell-fit-area.json').exists() else None,'token_count':None}
 records.append(record)
(out/'index.json').write_text(json.dumps(records,indent=2)+'\n')
with (out/'index.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(records[0]));w.writeheader();w.writerows(records)
print(f'Archived {len(records)} independently verified candidates')
