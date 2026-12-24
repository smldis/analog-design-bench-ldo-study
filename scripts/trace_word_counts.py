#!/usr/bin/env python3
"""Count observable sandbox command/result text, not model input/output words.
Recorded stdout may be longer than a displayed/truncated tool result. Journals often also appear in command text, so never sum these as total model words.
"""
import csv,json,re,sys
from pathlib import Path
r=Path(sys.argv[1]);out=Path(sys.argv[2]); rec=[]
for p in sorted(r.iterdir()):
 if not p.is_dir() or not (p/'solver_command_logs').is_dir():continue
 calls=cmd_words=result_words=0
 for f in sorted((p/'solver_command_logs').iterdir()):
  if not f.is_file():continue
  lines=f.read_text(errors='replace').splitlines()
  if len(lines)<2 or not lines[0].startswith('timestamp=') or not lines[1].startswith('command: '):continue
  cmd=lines[1][9:]
  if 'ngspice\\ --version' in cmd and ('Cpus_allowed_list' in cmd or ('nproc' in cmd and 'ls\\ /app' in cmd)):continue # coordinator probe, not agent work
  # Bash %q transport representation: remove shell whitespace escapes, without executing anything.
  cmd=re.sub(r'\\[ntr]|\\ ', ' ',cmd);calls+=1;cmd_words+=len(cmd.split())
  result=lines[2:];
  if result and re.match(r'^exit=\d+$',result[-1]):result=result[:-1]
  result_words+=len(' '.join(result).split())
 journal=p/'design_decisions.md'; rec.append(dict(arm=p.name,logged_commands=calls,recorded_command_words=cmd_words,recorded_tool_result_words=result_words,design_journal_words=len(journal.read_text(errors='replace').split()) if journal.exists() else None,model_input_words=None,model_output_words=None))
with out.open('w') as f:w=csv.DictWriter(f,fieldnames=list(rec[0]));w.writeheader();w.writerows(rec)
print(json.dumps(rec,indent=2))
