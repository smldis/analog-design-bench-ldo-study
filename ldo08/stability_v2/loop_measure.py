#!/usr/bin/env python3
"""Public, deterministic Middlebrook dual-injection loop diagnostic (stdlib only)."""
from __future__ import annotations
import argparse, cmath, concurrent.futures as cf, json, math, os, subprocess, tempfile, time
from pathlib import Path

POINTS_PER_DECADE=100
FSTART=1.0
FSTOP=100e6
GAIN_MIN=90.0
PM_MIN=60.0
UGB_MIN=50e3
RISE_TOL_DB=0.001  # numerical tolerance, max cumulative rise from any earlier sample

def ratio(vdriver:complex,vgate:complex,idriver:complex,igate:complex)->complex:
    """Equivalent to (Tv*Ti-1)/(Tv+Ti+2); both currents point into the DUT sides."""
    n=-vdriver*idriver-vgate*igate
    d=-vdriver*igate+vgate*idriver+2*vgate*igate
    if d==0:raise ValueError("singular dual-injection ratio")
    return n/d

def analyze(freq,loop,*,strict_grid=True):
    if len(freq)!=len(loop) or len(freq)<2:raise ValueError("missing AC samples")
    if strict_grid and (len(freq)!=801 or not math.isclose(freq[0],FSTART,rel_tol=1e-8) or not math.isclose(freq[-1],FSTOP,rel_tol=1e-8)):
        raise ValueError("incomplete 1 Hz to 100 MHz sweep")
    if any(not math.isfinite(f) or f<=0 for f in freq) or any(b<=a for a,b in zip(freq,freq[1:])):
        raise ValueError("invalid frequency samples")
    if strict_grid and any(not math.isclose(f,10**(k/POINTS_PER_DECADE),rel_tol=1e-8) for k,f in enumerate(freq)):
        raise ValueError("incomplete or unexpected AC grid")
    if any(not math.isfinite(z.real) or not math.isfinite(z.imag) or abs(z)==0 for z in loop):
        raise ValueError("nonfinite or zero complex return ratio")
    db=[20*math.log10(abs(z)) for z in loop]
    phase=[math.degrees(cmath.phase(z)) for z in loop]
    for k in range(1,len(phase)):
        while phase[k]-phase[k-1]>180:phase[k]-=360
        while phase[k]-phase[k-1]<-180:phase[k]+=360
    min_idx=0; rise=0.; rise_from=rise_to=0
    for k,g in enumerate(db[1:],1):
        if g-db[min_idx]>rise:rise=g-db[min_idx];rise_from=min_idx;rise_to=k
        if g<db[min_idx]:min_idx=k
    crossings=[]
    for k in range(1,len(db)):
        down=db[k-1]>=0 and db[k]<0
        up=db[k-1]<0 and db[k]>=0
        if down or up:
            a=-db[k-1]/(db[k]-db[k-1])
            f=10**(math.log10(freq[k-1])+a*math.log10(freq[k]/freq[k-1]))
            ph=phase[k-1]+a*(phase[k]-phase[k-1])
            crossings.append({"direction":"down" if down else "up","frequency_hz":f,"phase_deg":ph,"phase_margin_deg":180+ph})
    single=len(crossings)==1 and crossings[0]["direction"]=="down"
    pm=crossings[0]["phase_margin_deg"] if single else None
    ugb=crossings[0]["frequency_hz"] if single else None
    # Positive low-frequency T is the negative-feedback convention; reject a dubious reference sign.
    sign_ok=abs(phase[0])<90
    mono=rise<=RISE_TOL_DB
    gain_ok=db[0]>=GAIN_MIN
    pm_ok=single and sign_ok and pm>=PM_MIN
    ugb_ok=single and ugb>=UGB_MIN
    return dict(dc_loop_gain_db=db[0],loop_gain_min_db=min(db),loop_gain_end_db=db[-1],
        phase_margin_deg=pm,loop_ugb_hz=ugb,loop_gain_rise_db=rise,loop_gain_rise_from_hz=freq[rise_from],loop_gain_rise_to_hz=freq[rise_to],
        loop_monotonic=mono,loop_crossing_count=len(crossings),loop_crossings=crossings,loop_dc_phase_deg=phase[0],loop_negative_feedback_sign=sign_ok,
        loop_gain_pass=gain_ok,loop_pm_pass=pm_ok,loop_ugb_pass=ugb_ok,loop_pass=bool(mono and gain_ok and pm_ok and ugb_ok),
        min_return_difference=min(abs(1+z) for z in loop),sweep_points=len(freq))
def parse_ac_raw(path:Path,expected):
    lines=path.read_text().splitlines(); v=lines.index("Variables:"); k=lines.index("Values:")
    header=dict(line.split(":",1) for line in lines[:v] if ":" in line)
    n=int(header["No. Variables"]); count=int(header["No. Points"])
    if n!=3 or "complex" not in header["Flags"] or header["Plotname"].strip()!="AC Analysis":raise ValueError("unexpected AC raw header")
    names=[line.split()[1].lower() for line in lines[v+1:v+1+n]]
    if names!=["frequency",*expected]:raise ValueError(f"unexpected AC variables: {names}")
    data=[line for line in lines[k+1:] if line.strip()]
    if len(data)!=count*n:raise ValueError("raw file has incomplete or extra data")
    values=[[],[],[]]
    for i in range(count):
        fields=data[i*n].split()
        if int(fields[0])!=i:raise ValueError("bad raw sample index")
        for j in range(n):
            token=data[i*n+j].split()[-1]; re,im=map(float,token.split(","))
            values[j].append(complex(re,im))
    return [z.real for z in values[0]],values[1],values[2]
def jobs(held_high=True):
    rows=[]
    def add(group,corner,temp,vin,load,cap=1e-6,esr=.05):
        rows.append(dict(group=group,corner=corner,temp=temp,vin=vin,load=load,cap=cap,esr=esr))
    conditions=[("tt",27,1.2),("ss",125,1.08),("ff",-40,1.32),("sf",125,1.08),("fs",-40,1.32)]
    for vin in (1.08,1.2,1.32):
        for load in (.001,.01,.03):add("loop_nominal","tt",27,vin,load)
    for c,t,v in conditions:
        for i in (.001,.03):
            add("loop_pvt",c,t,v,i)
            for cap in (.8e-6,1.2e-6):
                for esr in (.02,.1):add("loop_output_network",c,t,v,i,cap,esr)
    if held_high:
        for c,t,v in conditions:
            for i in (.001,.03):add("loop_held_1p8v_dynamic",c,t,1.8,i)
        for i in (.001,.03):
            for cap in (.8e-6,1.2e-6):
                for esr in (.02,.1):add("loop_held_1p8v_output_network","ss",125,1.8,i,cap,esr)
    assert len(rows)==(77 if held_high else 59)
    return rows
def deck(j,design,model,current=False):
    inject=("VLEFT inj gate_drive DC 0\nVRIGHT inj gate DC 0\nIINJ 0 inj DC 0 AC 1\n.save i(vleft) i(vright)" if current else "VLOOP gate_drive gate DC 0 AC 1\n.save v(gate_drive) v(gate)")
    return f'''* Public dual-injection LDO loop diagnostic
.lib "{model}" {j['corner']}
.include "{design}"
.options filetype=ascii reltol=2e-4 abstol=1e-12 vntol=1e-6
.temp {j['temp']}
VSS vss 0 0
VIN vin vss {j['vin']}
VREF vref vss 0.53333333333333333
IBIAS vin ibias 50u
ILOAD vout vss {j['load']}
XLDO vin vout vss vref ibias fb_div gate_drive gate ldo_ota5
RFBTOP vout fb_div 300k
RFBBOT fb_div vss 600k
RESR vout vcap {j['esr']}
COUT vcap vss {j['cap']}
{inject}
.ac dec {POINTS_PER_DECADE} {FSTART:g} {FSTOP:g}
.end
'''
def measure(j,design,model,ngspice="ngspice"):
    row=dict(j);started=time.monotonic();calls=0
    try:
        with tempfile.TemporaryDirectory(prefix="ldo08-dual-") as tmp:
            t=Path(tmp);data=[]
            for current,expected in [(False,["v(gate_drive)","v(gate)"]),(True,["i(vleft)","i(vright)"])]:
                d=t/"probe.spi";r=t/"probe.raw";r.unlink(missing_ok=True)
                d.write_text(deck(j,design,model,current))
                calls+=1
                proc=subprocess.run([ngspice,"-b","-r",str(r),str(d)],cwd=t,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=120)
                if proc.returncode or not r.is_file():raise RuntimeError(proc.stdout[-1000:].decode(errors="replace"))
                data.append(parse_ac_raw(r,expected))
            f,v1,v2=data[0];fi,i1,i2=data[1]
            if len(f)!=len(fi) or any(not math.isclose(a,b,rel_tol=1e-9) for a,b in zip(f,fi)):raise ValueError("frequency grids differ")
            row.update(analyze(f,[ratio(a,b,c,d) for a,b,c,d in zip(v1,v2,i1,i2)]))
            row["returncode"]=0
    except Exception as e:row.update(returncode=125,loop_pass=False,diagnostic=str(e))
    row.update(simulator_calls=calls,elapsed_s=time.monotonic()-started)
    return row
def run(rows,design,model,ngspice,workers=4):
    with cf.ThreadPoolExecutor(max_workers=min(workers,len(os.sched_getaffinity(0)))) as e:
        for f in cf.as_completed([e.submit(measure,j,design,model,ngspice) for j in rows]):yield f.result()
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--design",type=Path,default=Path("/app/circuit.spi"));p.add_argument("--model",type=Path,default=Path("/opt/sky130/continuous/sky130.lib.spice"));p.add_argument("--ngspice",default="ngspice")
    p.add_argument("--all",action="store_true",help="All 77 loop conditions");p.add_argument("--normal-only",action="store_true",help="All 59 normal supply conditions")
    p.add_argument("--corner",default="tt",choices=["tt","ff","ss","fs","sf"]);p.add_argument("--temp",type=float,default=27);p.add_argument("--vin",type=float,default=1.2);p.add_argument("--load",type=float,default=.01);p.add_argument("--cap",type=float,default=1e-6);p.add_argument("--esr",type=float,default=.05)
    p.add_argument("--workers",type=int,default=4);p.add_argument("--output",type=Path,help="JSONL, streamed one result per case");a=p.parse_args()
    rows=jobs(not a.normal_only) if a.all or a.normal_only else [dict(group="custom",corner=a.corner,temp=a.temp,vin=a.vin,load=a.load,cap=a.cap,esr=a.esr)]
    results=[];out=a.output.open("w") if a.output else None
    try:
        for row in run(rows,a.design.resolve(),a.model,a.ngspice,a.workers):
            results.append(row);line=json.dumps(row,allow_nan=False);print(line,flush=True)
            if out:out.write(line+"\n");out.flush()
    finally:
        if out:out.close()
    return int(not all(row.get("loop_pass") for row in results))
if __name__=="__main__":raise SystemExit(main())
