#!/usr/bin/env python3
"""Fresh paired workspaces, public tooling identical except the pinned V3 skill."""
import argparse,importlib.util,sys,shutil
from pathlib import Path
H=Path(__file__).resolve().parent
s=importlib.util.spec_from_file_location('prepare_v1',H.parent/'prepare-solvers.py')
p=importlib.util.module_from_spec(s);s.loader.exec_module(p)
a=argparse.ArgumentParser(description=__doc__);a.add_argument('run_directory',type=Path);a.add_argument('v3_skill',type=Path)
x=a.parse_args();p.prepare(x.run_directory,x.v3_skill)
for d in (x.run_directory/'arms').iterdir():
    shutil.copyfile(H/'TASK.md',d/'instruction.md')
    shutil.copyfile(H/'loop_measure.py',d/'testbench/dual_loop.py')
    (d/'testbench/tb_loop_tt.spi').unlink()
    (d/'testbench/README.md').write_text('Use dual_loop.py for the loop requirements. Run python3 /app/testbench/dual_loop.py --all. All other diagnostic benches identical across arms.\n')
