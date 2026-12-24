#!/usr/bin/env python3
"""Package verified candidate artifacts and create spec-oriented comparison tables.
Does not publish raw solver logs, generated upstream decks or model I/O estimates."""
import argparse,csv,hashlib,json,re,shutil,tomllib
from pathlib import Path
P=Path(__file__).resolve().parent
S=tomllib.loads((P/"spec.toml").read_text())
names=["1_baseline","1_v3","2_baseline","2_v3"]
def dump(p,d):p.write_text(json.dumps(d,indent=2,allow_nan=False)+"\n")
def collect(study,out):
 out.mkdir(parents=True,exist_ok=True)
 records=[]
 previous={x["arm"]:x for x in json.loads((out/"index.json").read_text())} if (out/"index.json").exists() else {}
 for a in names:
  src=study/"verified"/a
  if not (src/"verifier/reward.json").is_file() or not (src/"pcell-fit-area.json").is_file():continue
  dest=out/a;dest.mkdir(exist_ok=True)
  for n in ("circuit.spi","design_decisions.md","pcell-fit-area.json"):
   shutil.copyfile(src/n,dest/n)
  for n in ("base-summary.json","new-ctrf.json","reward.json","run-summary.json","timings-and-measures.csv","large-line-transient-measures.csv","large-line-transient-summary.json","legality.txt"):
   shutil.copyfile(src/"verifier"/n,dest/n)
  sha=hashlib.sha256((dest/"circuit.spi").read_bytes()).hexdigest()
  (dest/"SHA256.txt").write_text(sha+"  circuit.spi\n")
  score=json.loads((dest/"reward.json").read_text())
  data=json.loads((dest/"base-summary.json").read_text())
  line=json.loads((dest/"large-line-transient-summary.json").read_text())
  area=json.loads((dest/"pcell-fit-area.json").read_text())
  groups=json.loads((dest/"new-ctrf.json").read_text())["results"]["tests"]
  cmd=outwords=calls=0
  for f in (study/"runtime"/a/"logs").glob("*"):
   t=f.read_text(errors="replace").splitlines()
   if len(t)<2 or not t[1].startswith("command: "):continue
   c=t[1][9:]
   if "ngspice" in c and "version" in c and "ls" in c:continue
   cmd+=len(re.sub(r"\\[ntr]|\\ ", " ", c).split());calls+=1
   outwords+=len(" ".join(t[2:-1] if t[-1].startswith("exit=") else t[2:]).split())
  rec=dict(arm=a,sha256=sha,gates_passed=score["tests_passed"],gates_total=score["tests_total"],measurements=data["measurements"],
           large_line=line,area_um2=area.get("total_area_um2") if area.get("status")=="complete" else None,
           area_warnings=area.get("extrapolation_warnings"),groups={g["name"]:g["status"] for g in groups},
           observed_trace_counts={"commands":calls,"command_words":cmd,"tool_result_words":outwords,"journal_words":len((dest/"design_decisions.md").read_text().split()),"model_input_words":None,"model_output_words":None,"coverage":"partial after cloud reset" if a.startswith("2_") and (study/"incident.md").exists() else "recorded wrapper logs"})
  if a in previous and previous[a]["sha256"]==sha:
   # Blind results are immutable; preserve previously captured trace counts on workspace recovery.
   rec=previous[a]
  records.append(rec)
 dump(out/"index.json",records)
 return records

def report(records,out):
 L=S["limits"]; M=S["monte_carlo"];target=S["device"]["target_output_v"]
 labels={"1_baseline":"R1 baseline","1_v3":"R1 V3","2_baseline":"R2 baseline","2_v3":"R2 V3"}
 header="| Metric | Specification | "+" | ".join(labels[r["arm"]] for r in records)+" |\n|---|---|"+"---:|"*len(records)
 def mark(value,limit,op,factor=1,precision=2,offset=0):
  if value is None:return "Missing ❌"
  if limit is None:return f"{value*factor+offset:.{precision}f}"
  passed=value<=limit if op=="max" else value>=limit
  return f"{value*factor+offset:.{precision}f} "+("✅" if passed else "❌")
 def row(name,key,limit,op,factor=1,unit="",precision=2,offset=0):
  sp=("≤" if op=="max" else "≥")+f" {limit*factor+offset:.4g} {unit}" if limit is not None else "No limit"
  return "| "+name+" | "+sp+" | "+" | ".join(mark(r["measurements"].get(key),limit,op,factor,precision,offset) for r in records)+" |"
 def plain(name,spec,cells):return "| "+name+" | "+spec+" | "+" | ".join(cells)+" |"
 lines=["# 0.8 V high-gain LDO results","","**Status:** "+("All four designs independently verified." if len(records)==4 else "First matched pair independently verified; second pair in progress."),"",
 "[Task and conditions](TASK.md) · [Discussion](DISCUSSION.md) · [Original 1.2 V study](../RESULTS.md).","",
 "✅ in spec; ❌ outside spec; no marker = no limit. Comparisons use unrounded values. Missing downward unity crossing is shown as NC, rather than a physical −180° margin. The original scorer marks such cases as failed.","",header]
 lines.append(plain("Ten grouped signoff gates","10/10",[f'{r["gates_passed"]}/10 '+('✅' if r["gates_passed"]==10 else '❌') for r in records]))
 for name,k,l,op,f,unit in [
  ("DC output error max","pvt_error_max_v","dc_output_error_v_max","max",1000,"mV"),("Iq min","pvt_iq_min_a","quiescent_current_a_min","min",1e6,"µA"),("Iq max","pvt_iq_max_a","quiescent_current_a_max","max",1e6,"µA"),("Dropout max","dropout_v","dropout_v_max_at_30ma","max",1000,"mV"),("Loop gain min","loop_dc_gain_min_db","loop_dc_gain_db_min","min",1,"dB")]:
  lines.append(row(name,k,L[l],op,f,unit))
 lines.append(plain("Phase margin min","≥60°",["NC ❌" if r["measurements"]["loop_ugb_min_hz"]==0 and r["measurements"]["phase_margin_min_deg"]==-180 else mark(r["measurements"]["phase_margin_min_deg"],60,"min") for r in records]))
 lines.append(plain("UGB min","≥50 kHz",["NC ❌" if r["measurements"]["loop_ugb_min_hz"]==0 else mark(r["measurements"]["loop_ugb_min_hz"],50000,"min",0.001) for r in records]))
 for n,k,l,f,unit in [
  ("PSRR 100 Hz min","psrr_100hz_min_db","psrr_100hz_db_min",1,"dB"),("PSRR 1 kHz min","psrr_1khz_min_db","psrr_1khz_db_min",1,"dB"),("PSRR 100 kHz min","psrr_100khz_min_db","psrr_100khz_db_min",1,"dB"),("PSRR 1 MHz min","psrr_1mhz_min_db","psrr_1mhz_db_min",1,"dB")]:lines.append(row(n,k,L[l],"min",f,unit))
 lines.append(row("Noise rms","output_noise_rms_v",L["output_noise_rms_v_max"],"max",1e6,"µV"))
 lines.append(plain("Estimated PCell area","No limit",[f'{r["area_um2"]/1e6:.4f} mm²' if r["area_um2"] is not None else "Unavailable" for r in records]))
 lines+=["","## Dynamics and mismatch","",header]
 for n,k,l,f,unit in [
  ("Startup t90 (sim start)","startup_t90_s","startup_t90_s_max",1e6,"µs"),("Startup settling after ramp","startup_settling_after_ramp_s","startup_settling_after_ramp_s_max",1e6,"µs"),("Startup overshoot","startup_overshoot_v","startup_overshoot_v_max",100/target,"%"),("Load excursion","load_transient_excursion_v","load_transient_excursion_v_max",1e3,"mV"),("Load settling","load_transient_settling_s","transient_settling_time_s_max",1e6,"µs"),("Normal line excursion","line_transient_excursion_v","line_transient_excursion_v_max",1e3,"mV"),("Normal line settling","line_transient_settling_s","transient_settling_time_s_max",1e6,"µs")]:lines.append(row(n,k,L[l],"max",f,unit))
 lines.append(plain("Large-signal line-transient peak overshoot","≤10%",[mark(r["large_line"].get("peak_overshoot_pct"),10,"max") for r in records]))
 lines.append(row("MC yield","mc_output_yield",M["yield_min"],"min",100,"%",0))
 lines+=["","Startup: 90% of 0.8 V (0.72 V), sustained; subtract 1 µs from simulation-start t90 for input-ramp t90. Large-signal line transient: step to 1.8 V; overshoot is positive deviation above 0.8 V as % of target; pre and final regulation must also pass. Zero normal settling means output stayed inside the allowed band. Area is the same measured-PCell estimator as the original study; the per-run reports include geometry extrapolation warnings.","","## Grouped gate matrix","",header]
 for k in records[0]["groups"]:
  lines.append(plain(k.replace("_"," "),"Pass",["✅" if r["groups"][k]=="passed" else "❌" for r in records]))
 lines+=["","## Observable trace counts","",header]
 for key,label in [("commands","Executed commands"),("command_words","Recorded command words"),("tool_result_words","Recorded result words"),("journal_words","Design journal words")]:lines.append(plain(label,"No limit",[str(r["observed_trace_counts"][key]) for r in records]))
 lines+=["","These counts are not actual model input/output words or tokens. Second-pair counts are partial when the recorded cloud reset applies. Recorded output may exceed delivered tool output; context replay and internal reasoning are unavailable. Model I/O fields remain null. Counts are separate, overlapping categories, not summed.","","## Individual candidates",""]
 for r in records:
  a=r["arm"];lines.append(f"- {labels[a]}: [circuit](results/{a}/circuit.spi), [measurements](results/{a}/base-summary.json), [line transient](results/{a}/large-line-transient-measures.csv), [design journal](results/{a}/design_decisions.md), [area](results/{a}/pcell-fit-area.json).")
 out.write_text("\n".join(lines)+"\n")

if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("study",type=Path);p.add_argument("variant",type=Path);a=p.parse_args()
 records=collect(a.study,a.variant/"results")
 if records:report(records,a.variant/"RESULTS.md")
 print([(r["arm"],r["gates_passed"]) for r in records])
