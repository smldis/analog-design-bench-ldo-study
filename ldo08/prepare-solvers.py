#!/usr/bin/env python3
"""Create isolated identical starter workspaces; V3 is optionally added in treatment arms."""
from pathlib import Path
import argparse, shutil, hashlib, tomllib
P=Path(__file__).resolve().parent
S=tomllib.loads((P/"spec.toml").read_text())
def deck(analysis,vin="1.2",load="10m",loop="0",save="v(vin) v(vout)", startup=False):
    l=f"RLOAD vout vss 80" if startup else f"ILOAD vout vss {load}"
    return f"""* LDO08 public diagnostic, TT / 27 C
.lib "/opt/sky130/continuous/sky130.lib.spice" tt
.include "/app/circuit.spi"
.options filetype=ascii reltol=2e-4 abstol=1e-12 vntol=1e-6
.temp 27
VSS vss 0 0
VIN vin vss {vin}
VREF vref vss {S["device"]["reference_voltage_v"]:.17g}
IBIAS vin ibias 50u
{l}
XLDO vin vout vss vref ibias fb_div gate_drive gate ldo_ota5
RFBTOP vout fb_div 300k
RFBBOT fb_div vss 600k
VLOOP gate_drive gate {loop}
RESR vout vcap 50m
COUT vcap vss 1u
.save {save}
{analysis}
.end
"""
def prepare(root,skill):
    if hashlib.sha256(skill.read_bytes()).hexdigest()!="ef6758c25d4691f0e2e11cb48949088e87d3c1e626bd318749cc1d361596cb7c":
        raise ValueError("Skill pin mismatch")
    for pair in (1,2):
        for kind in ("baseline","v3"):
            arm=f"{pair}_{kind}"; a=root/"arms"/arm
            a.mkdir(parents=True,exist_ok=False)
            (a/"testbench").mkdir()
            (a/"circuit.spi").write_text("* Implement an LDO for the supplied requirements.\n.subckt ldo_ota5 vin vout vss vref ibias fb gate_drive gate\n.ends ldo_ota5\n")
            shutil.copyfile(P/"TASK.md",a/"instruction.md")
            benches={
                "dc":deck(".dc VIN 1.08 1.32 0.02"),
                "dropout":deck(".dc VIN 0.76 1.20 0.005",load="30m"),
                "loop":deck(".ac dec 50 1 100Meg",loop="DC 0 AC 1",save="v(gate_drive) v(gate)"),
                "load":deck(".tran 50n 70u",load="PULSE(1m 25m 20u 200n 200n 20u 100u)"),
                "line":deck(".tran 50n 70u",vin="PULSE(1.32 1.08 20u 200n 200n 20u 100u)"),
                "large_line":deck(".tran 10n 70u 0 10n",vin="PWL(0 1.2 20u 1.2 20.2u 1.8 70u 1.8)"),
                "startup":deck(".tran 50n 70u",vin="PULSE(0 1.2 1u 20u 1u 80u 200u)",startup=True),
                "psrr":deck(".ac dec 50 10 10Meg",vin="DC 1.2 AC 1"),
            }
            for name,t in benches.items():(a/"testbench"/f"tb_{name}_tt.spi").write_text(t)
            if kind=="v3":shutil.copyfile(skill,a/"SKILL.md")
            for n in ("home","tmp","logs"):(root/"runtime"/arm/n).mkdir(parents=True)
            (root/"runtime"/arm/"home"/".spiceinit").write_text("set num_threads=1\n")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("run_directory",type=Path);p.add_argument("v3_skill",type=Path)
    a=p.parse_args();prepare(a.run_directory,a.v3_skill)
