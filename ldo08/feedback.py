#!/usr/bin/env python3
"""Create measurement-only feedback after independent signoff (no verifier source or other arm data)."""
import argparse,csv,json,math,tomllib
from pathlib import Path
S=tomllib.loads(Path(__file__).with_name("spec.toml").read_text())
L=S["limits"];T=S["device"]["target_output_v"]
KEYS={
 "pvt_dc":[("output_error_max_v","dc_output_error_v_max","max"),("quiescent_current_max_a","quiescent_current_a_max","max"),("quiescent_current_min_a","quiescent_current_a_min","min")],
 "dropout":[("dropout_v","dropout_v_max_at_30ma","max")],
 "loop":[("dc_loop_gain_db","loop_dc_gain_db_min","min"),("phase_margin_deg","phase_margin_deg_min","min"),("loop_ugb_hz","loop_ugb_hz_min","min")],
 "psrr":[("psrr_100hz_db","psrr_100hz_db_min","min"),("psrr_1khz_db","psrr_1khz_db_min","min"),("psrr_100khz_db","psrr_100khz_db_min","min"),("psrr_1mhz_db","psrr_1mhz_db_min","min")],
 "noise":[("output_noise_rms_v","output_noise_rms_v_max","max")],
 "startup":[("startup_t90_s","startup_t90_s_max","max"),("startup_settling_after_ramp_s","startup_settling_after_ramp_s_max","max"),("startup_overshoot_v","startup_overshoot_v_max","max")],
 "load_tran":[("excursion_v","load_transient_excursion_v_max","max"),("settling_time_s","transient_settling_time_s_max","max")],
 "line_tran":[("excursion_v","line_transient_excursion_v_max","max"),("settling_time_s","transient_settling_time_s_max","max")],
}
def asfloat(x):
 try:
  f=float(x);return f if math.isfinite(f) else None
 except (ValueError,TypeError):return None
def check(row,name,threshold,op):
 x=asfloat(row.get(name))
 if x is None or (x>threshold if op=="max" else x<threshold):
  return {"metric":name,"value":x,"spec":("≤" if op=="max" else "≥")+str(threshold)}
 return None
def feedback(src):
 report=json.loads((src/"new-ctrf.json").read_text())["results"]
 summary=json.loads((src/"base-summary.json").read_text())
 line=json.loads((src/"large-line-transient-summary.json").read_text())
 records=[]
 def append(row,viol):
  if not viol:return
  keys=("group","corner","temp","vin","load","cap","esr","seed")
  entry={k:row[k] for k in keys if k in row and row[k]!=""}
  entry["violations"]=viol
  if row.get("returncode") not in (0,"0"):entry["execution_error"]=row.get("diagnostic",row.get("returncode"))
  if asfloat(row.get("loop_ugb_hz"))==0 and asfloat(row.get("phase_margin_deg"))==-180:
   entry["note"]="No downward unity crossing detected in frequency sweep; reported PM/UGB are sentinels."
   entry["loop_gain_min_db"]=asfloat(row.get("loop_gain_min_db"));entry["loop_gain_end_db"]=asfloat(row.get("loop_gain_end_db"))
  records.append(entry)
 with (src/"timings-and-measures.csv").open() as f:
  for row in csv.DictReader(f):
   g=row["group"];viol=[]
   for prefix,conditions in KEYS.items():
    if g.startswith(prefix):
     for key,limit,op in conditions:
      x=check(row,key,L[limit],op)
      if x:viol.append(x)
   if g=="mc":
    x=asfloat(row.get("vout_v"))
    if x is None or not S["monte_carlo"]["output_voltage_v_min"]<=x<=S["monte_carlo"]["output_voltage_v_max"]:
     viol.append(dict(metric="vout_v",value=x,spec="0.78..0.82 V (yield >=90%)"))
   if row.get("returncode")!="0" and not viol:viol.append(dict(metric="execution",value=row.get("returncode"),spec="0"))
   append(row,viol)
 with (src/"large-line-transient-measures.csv").open() as f:
  for row in csv.DictReader(f):
   viol=[]
   for k,th in [("pre_error_v",L["dc_output_error_v_max"]),("post_error_v",L["dc_output_error_v_max"]),("peak_overshoot_pct",S["large_line_transient"]["overshoot_pct_max"])]:
    x=check(row,k,th,"max")
    if x:viol.append(x)
   if row.get("returncode")!="0" and not viol:viol.append(dict(metric="execution",value=row.get("returncode"),spec="0"))
   append(row,viol)
 return {"score":report["summary"],"gates":report["tests"],"measurements":summary["measurements"],"large_signal_line_transient":line,"failed_or_outlying_measurement_cases":records}
if __name__=="__main__":
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("verifier_output",type=Path);p.add_argument("feedback_output",type=Path);a=p.parse_args()
 result=feedback(a.verifier_output);a.feedback_output.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
 print(result["score"],len(result["failed_or_outlying_measurement_cases"]))
