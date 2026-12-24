#!/usr/bin/env python3
"""Independent 0.8 V variant; imports and adapts the pinned upstream verifier at run time."""
from __future__ import annotations
import argparse, csv, hashlib, importlib.util, json, math, os, re, subprocess, sys, tempfile, time, tomllib
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from types import SimpleNamespace

HERE=Path(__file__).resolve().parent
PIN="33909bf718bcce4be2bb5359718a3b90df5c92b39b2d2726abb7ce9f522fb2a3"
BENCH_PINS={
"dropout":"fa6325c9c187a370f2424021689347dd97bdd80e79fdf5c9d39b82863a9b0a56",
"line_tran":"5e9fdd9a0fec80a585428b4f0198f6cf5230a52273b281e20287a48d63a2e963",
"load_tran":"4f5ede8b269ac230ed33f8715b2587b2bbb0cad841bad22654cdfc854763ee92",
"loop":"e618108c610ac4a6bbbac03f3456debaa32dbfeaf66b87a8049cbcc9ccaa0b13",
"noise":"d44766f3990c0fbd2fa926ab155258c31ee25d5f6d6631e88a7b929715497b39",
"op":"be5eb48df24558949385fa46c08d25ca22c1360f3bfd772899b1b01b526b829b",
"psrr":"5b81b87d30d776961c9e10e98f7ccc488a1bbac78fb2cee89a07e4121cbdb80d",
"pvt_dc":"82e92892776bd8bf2f950e7f6b5c60ff09681153231e6e452f3d5bfbe27802dc",
"startup":"5704d8d7ef38cd01596b01340ee064d1ef25d38489238991468a5ac870c384ad"}
MOS={"sky130_fd_pr__"+n for n in ("nfet_01v8","nfet_01v8_lvt","pfet_01v8","pfet_01v8_lvt","pfet_01v8_hvt")}
PASSIVE={"sky130_fd_pr__"+n for n in ("res_high_po","res_xhigh_po","res_generic_nd","res_generic_pd","res_generic_po","res_iso_pw","cap_mim_m3_1","cap_mim_m3_2")}
SPEC=tomllib.loads((HERE/"spec.toml").read_text())

def checked(path,sha):
    b=path.read_bytes()
    if hashlib.sha256(b).hexdigest()!=sha: raise ValueError(f"Upstream pin mismatch: {path}")
    return b.decode()

def load_upstream(path):
    checked(path, PIN)
    spec=importlib.util.spec_from_file_location("pinned_ldo_verifier",path)
    m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m);m.SPEC=SPEC
    # Bound each simulator process; a stalled evaluation is an execution error.
    m.subprocess=SimpleNamespace(run=lambda *a, **k: subprocess.run(*a,timeout=120,**k), PIPE=subprocess.PIPE, STDOUT=subprocess.STDOUT)
    return m

def replace(text,old,new,count=1):
    if text.count(old)!=count: raise ValueError(f"Expected {count} occurrences: {old}")
    return text.replace(old,new)

def generate_benches(original,dest):
    dest.mkdir(parents=True,exist_ok=True)
    for name,pin in BENCH_PINS.items():
        t=checked(original/f"tb_{name}.spi",pin)
        t=replace(t,"VREF vref vss 0.8",f"VREF vref vss {SPEC['device']['reference_voltage_v']:.17g}")
        if name=="pvt_dc":
            t=replace(t,"dc VIN 1.62 1.98 0.18","dc VIN 1.08 1.32 0.12",3)
        elif name=="dropout":
            t=replace(t,".dc VIN 1.15 1.8 0.005",".dc VIN 0.76 1.20 0.005")
        elif name=="line_tran":
            t=replace(t,"PULSE(1.98 1.62","PULSE(1.32 1.08")
        elif name=="startup":
            t=replace(t,"RLOAD vout vss 120","RLOAD vout vss 80")
        elif name=="noise":
            t=replace(t,".nodeset v(vout)=1.2 v(fb_div)=0.8",f".nodeset v(vout)=0.8 v(fb_div)={SPEC['device']['reference_voltage_v']:.17g}")
        (dest/f"tb_{name}.spi").write_text(t)

def class_check(circuit,checker):
    p=subprocess.run([sys.executable,str(checker),str(circuit),"--require-subcircuit",
        "ldo_ota5","vin","vout","vss","vref","ibias","fb","gate_drive","gate"],text=True,capture_output=True)
    notes=[p.stdout.strip(),p.stderr.strip()]
    # Parse logical continuation lines; no bypass via a nested high-voltage leaf.
    lines=[]
    for raw in circuit.read_text().splitlines():
        t=raw.split("$",1)[0].split(";",1)[0].strip().lower()
        if not t or t.startswith("*"):continue
        if t.startswith("+") and lines:lines[-1]+=" "+t[1:].strip()
        else:lines.append(t)
    local={t.split()[1] for t in lines if t.startswith(".subckt ") and len(t.split())>1}
    bad=[]
    for t in lines:
        if not t.startswith("x"):continue
        words=t.split();target=""
        for w in words[1:]:
            if "=" in w or w=="params:":break
            target=w
        if target not in local|MOS|PASSIVE:bad.append(target)
    if bad:notes.append("Unsupported 1.8 V variant leaf(s): "+", ".join(sorted(set(bad))))
    return p.returncode==0 and not bad,"\n".join(x for x in notes if x)

def adapt_jobs(m,smoke):
    rows=m.jobs(SPEC,smoke)
    # Upstream default base dictionary is fixed at 1.8 V; explicit corner/grid values are already adapted.
    for j in rows:
        if j["vin"]==1.8:j["vin"]=1.2
    return rows

def surge_jobs(smoke):
    net=SPEC["output_network"]; dyn=SPEC["dynamic_conditions"]
    conditions=list(zip(dyn["corners"],dyn["temperatures_c"],dyn["input_voltages_v"]))
    if smoke:conditions=conditions[:1]
    result=[]
    for corner,temp,vin in conditions:
        for load in (1e-3,30e-3):
            result.append(dict(group="large_line_transient_dynamic",corner=corner,temp=temp,vin=vin,load=load,cap=net["nominal_capacitance_f"],esr=net["nominal_esr_ohm"]))
    if not smoke:
        corner,temp,vin=conditions[dyn["output_network_stress_index"]]
        for c in net["signoff_capacitances_f"]:
            for e in net["signoff_esr_ohm"]:
                for load in (1e-3,30e-3):
                    result.append(dict(group="large_line_transient_output_network",corner=corner,temp=temp,vin=vin,load=load,cap=c,esr=e))
    return result

def surge_metrics(times,vos,vis):
    s=SPEC["large_line_transient"]; target=SPEC["device"]["target_output_v"]; tol=SPEC["limits"]["dc_output_error_v_max"]
    if len(times)<2 or len(times)!=len(vos) or len(times)!=len(vis) or not all(math.isfinite(x) for x in times+vos+vis):raise ValueError("Invalid transient vectors")
    if times[-1]<s["stop_s"]-1e-9:raise ValueError("Incomplete surge waveform")
    pre=[v for t,v in zip(times,vos) if s["pre_window_start_s"]<=t<s["start_s"]]
    surge=[v for t,v in zip(times,vos) if t>=s["start_s"]]
    post=[v for t,v in zip(times,vos) if t>=s["post_window_start_s"]]
    peak=max(surge);preerr=max(abs(v-target) for v in pre);posterr=max(abs(v-target) for v in post)
    if abs(vis[-1]-s["input_high_v"])>1e-6:raise ValueError("Surge did not reach requested input voltage")
    overshoot=100*max(0.0,peak-target)/target
    return dict(pre_error_v=preerr,post_error_v=posterr,vout_peak_v=peak,vout_max_v=max(vos),peak_overshoot_pct=overshoot,
        passed=preerr<=tol and peak<=target*(1+s["overshoot_pct_max"]/100) and posterr<=tol)

def surge_one(m,j,args):
    t0=time.monotonic(); row=dict(j)
    try:
        # Own deck. Start from a settled DC operating point, surge at 20 us and hold.
        s=SPEC["large_line_transient"];d=SPEC["device"]
        deck=f"""* Independent 0.8V large-signal line-transient test
.lib "{args.model.resolve()}" {j['corner']}
.include "{args.design.resolve()}"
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
        with tempfile.TemporaryDirectory(prefix="ldo08-surge-") as tmp:
            t=Path(tmp);(t/"surge.spi").write_text(deck)
            p=subprocess.run([args.ngspice,"-b","-r",str(t/"surge.raw"),str(t/"surge.spi")],cwd=t,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=120)
            row["returncode"]=p.returncode
            if p.returncode or not (t/"surge.raw").is_file():raise RuntimeError(p.stdout[-800:])
            plot=m.parse_ascii_raw(t/"surge.raw")[-1]
            row.update(surge_metrics([v.real for v in plot.vector("time")],[v.real for v in plot.vector("v(vout)")],[v.real for v in plot.vector("v(vin)")]))
    except Exception as e:row.update(returncode=125,passed=False,diagnostic=str(e))
    row["elapsed_s"]=time.monotonic()-t0
    return row

def csv_write(path,rows):
    fields=sorted({k for r in rows for k in r})
    with path.open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(rows)

def write_json(path,x):path.write_text(json.dumps(x,indent=2,allow_nan=False)+"\n")

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--upstream",type=Path,required=True,help="Pinned original task tests directory")
    parser.add_argument("--design",type=Path,required=True)
    parser.add_argument("--model",type=Path,default=Path("/opt/sky130/continuous/sky130.lib.spice"))
    parser.add_argument("--checker",type=Path,default=Path("/opt/analog-arena/check_circuit.py"))
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--ngspice",default="ngspice")
    parser.add_argument("--smoke",action="store_true")
    parser.add_argument("--probe-surge",action="store_true",help="Run just the two nominal surge diagnostics (not a score)")
    parser.add_argument("--probe-loop",action="store_true",help="Run just the nominal loop-gain diagnostic (not a score)")
    args=parser.parse_args();args.output.mkdir(parents=True,exist_ok=True)
    m=load_upstream(args.upstream/"verify.py")
    generate_benches(args.upstream/"benches", args.output/"generated-benches")
    args.benches=args.output/"generated-benches"
    allowed,description=class_check(args.design,args.checker)
    (args.output/"legality.txt").write_text(description+"\n")
    if not allowed:
        if not args.smoke and not args.probe_loop and not args.probe_surge:write_json(args.output/"reward.json",dict(reward=0,tests_passed=0,tests_total=10,partial=0,legal=False))
        print(description);return 2
    j=adapt_jobs(m,args.smoke or args.probe_loop or args.probe_surge); sj=surge_jobs(args.smoke or args.probe_surge)
    if args.probe_loop:
        j=[x for x in j if x["group"]=="loop"];sj=[]
    if args.probe_surge:j=[]
    if not args.smoke and not args.probe_loop and not args.probe_surge:assert len(j)==161 and len(sj)==18
    start=time.monotonic()
    with ThreadPoolExecutor(max_workers=min(4,len(os.sched_getaffinity(0)))) as e:
        jobs={e.submit(m.run_one,job,args,SPEC):"base" for job in j}
        jobs.update({e.submit(surge_one,m,job,args):"surge" for job in sj})
        rows=[];sr=[]
        with (args.output/"progress.jsonl").open("w") as progress:
            for f in as_completed(jobs):
                row=f.result();(rows if jobs[f]=="base" else sr).append(row)
                progress.write(json.dumps(row)+"\n");progress.flush()
    rows.sort(key=lambda x:(x["group"],x["corner"],x["temp"],x["vin"],x["load"],x["cap"],x["esr"]))
    sr.sort(key=lambda x:(x["group"],x["corner"],x["temp"],x["vin"],x["load"],x["cap"],x["esr"]))
    csv_write(args.output/"timings-and-measures.csv",rows)
    csv_write(args.output/"large-line-transient-measures.csv",sr)
    failures=sum(int(r.get("returncode",1))!=0 for r in rows)
    sfail=sum(int(r.get("returncode",1))!=0 for r in sr)
    summary=dict(ngspice_runs=len(rows),failed_runs=failures,wall_clock_s=time.monotonic()-start)
    write_json(args.output/"run-summary.json",summary)
    print(f"Base simulations: {len(rows)} ({failures} errors); large-signal line transient: {len(sr)} ({sfail} errors)",flush=True)
    if args.smoke or args.probe_loop or args.probe_surge:return 0 if failures+sfail==0 else 2
    m.score_results(["--input",str(args.output/"timings-and-measures.csv"),"--run-summary",str(args.output/"run-summary.json"),
        "--summary",str(args.output/"base-summary.json"),"--report",str(args.output/"base-ctrf.json"),"--reward",str(args.output/"base-reward.json")])
    report=json.loads((args.output/"base-ctrf.json").read_text())
    surge_pass=len(sr)==18 and sfail==0 and all(x.get("passed") for x in sr)
    peak=max((x["vout_peak_v"] for x in sr if "vout_peak_v" in x),default=None)
    report["results"]["tests"].append(dict(name="large_signal_line_transient",status="passed" if surge_pass else "failed",message=f"{sum(bool(x.get('passed')) for x in sr)}/18 conditions pass, peak={peak} V; overshoot={100*(peak-SPEC['device']['target_output_v'])/SPEC['device']['target_output_v'] if peak is not None else None}% of target"))
    passed=sum(x["status"]=="passed" for x in report["results"]["tests"])
    # The completeness gate covers the complete new suite, including surge simulations.
    if sfail:
        report["results"]["tests"][0]["status"]="failed"
        report["results"]["tests"][0]["message"]+="; surge simulation error(s)"
        passed=sum(x["status"]=="passed" for x in report["results"]["tests"])
    report["results"]["summary"]={"tests":10,"passed":passed,"failed":10-passed}
    write_json(args.output/"new-ctrf.json",report)
    write_json(args.output/"reward.json",dict(reward=passed/10,tests_total=10,tests_passed=passed,partial=passed/10))
    write_json(args.output/"large-line-transient-summary.json",dict(passed=surge_pass,conditions=len(sr),failed_runs=sfail,peak_v=peak,peak_overshoot_pct=100*max(0,peak-SPEC["device"]["target_output_v"])/SPEC["device"]["target_output_v"] if peak is not None else None))
    print(report["results"]["tests"][-1]["message"])
    return 0 if passed==10 else 1

if __name__=="__main__":sys.exit(main())
