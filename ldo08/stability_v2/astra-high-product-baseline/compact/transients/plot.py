import json,numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator
from pathlib import Path
from matplotlib.lines import Line2D
p=Path(__file__).parent
rows=json.loads((p/'metrics.json').read_text())
plt.rcParams.update({'font.size':10,'axes.titlesize':11,'axes.labelsize':10,'figure.titlesize':16,'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False})
def load(r):
 a=np.loadtxt(p/f"case-{r['index']:02d}"/'wave.csv',delimiter=',',skiprows=1)
 return a[:,0]*1e6,(a[:,1]-.8)*1e3,a[:,2]
def cond(r):
 return f"{r['corner'].upper()}, {r['temp']}°C, {r['vin']:.2f} V, {r['cap']*1e6:.1f} µF, {r['esr']*1e3:.0f} mΩ"
for kind,title,name in [('load_tran','Load-step response','load-step.png'),('line_tran','Line-step response','line-step.png'),('surge','Large-signal line-step response','line-step-1p8V.png')]:
 group=[r for r in rows if r['kind']==kind]
 surge=kind=='surge'
 worst=max(group,key=lambda r:r['peak_overshoot_pct'] if surge else r['excursion_v'])
 tt=[r for r in group if r['corner']=='tt' and r['temp']==27]
 nom=min(tt,key=lambda r:abs(r['load']-.03)) if surge else tt[0]
 f=plt.figure(figsize=(10.5,8.2),layout='constrained')
 gs=f.add_gridspec(3,2,height_ratios=[.85,2.1,1.8])
 stim=f.add_subplot(gs[0,:]); full=f.add_subplot(gs[1,:]); z1=f.add_subplot(gs[2,0]); z2=f.add_subplot(gs[2,1])
 for ax in (full,z1,z2):
  ax.axhline(0,color='#8698a6',lw=.8,ls=':')
  if not surge:
   ax.axhspan(-10,10,color='#dcefe5',alpha=.48)
  for r in group:
   if r in [worst,nom]:continue
   t,v,_=load(r);ax.plot(t,v,color='#aeb8bf',lw=.8,alpha=.72)
  for r,c,lw in [(nom,'#1769a0',1.8),(worst,'#b63c14',2.0)]:
   t,v,_=load(r);ax.plot(t,v,color=c,lw=lw,zorder=4)
  ax.grid(color='#dfe6ea',linewidth=.6)
  ax.set_ylabel('VOUT − 800 mV (mV)')
  ax.set_xlabel('Time (µs)')
  if not surge:
   for y in [-13.333333,13.333333]:ax.axhline(y,color='#ad5241',ls='--',lw=.9,alpha=.8)
 t,_,vin=load(nom)
 if kind=='load_tran':
  il=np.interp(t,[0,20,20.2,40.2,40.4,70],[1,1,25,25,1,1]);stim.plot(t,il,color='#434951',lw=1.5);stim.set_ylabel('ILOAD (mA)');stim.set_ylim(-1,28)
 else:
  stim.plot(t,vin,color='#434951',lw=1.5)
  if surge:
   for r in group:
    if r['vin']!=nom['vin']:
     t2,_,vin2=load(r);stim.plot(t2,vin2,color='#aeb8bf',alpha=.5,lw=.8)
  stim.set_ylabel('VIN (V)')
 stim.grid(color='#dfe6ea',lw=.6);stim.set_xlim(0,70);stim.set_title("Applied stimulus · 200 ns transition" if not surge else "VIN stepped to 1.8 V and held · 200 ns transition",loc='left')
 full.set_xlim(0,70)
 z1.set_xlim(19,26);z1.set_title('First edge (zoom)',loc='left');z2.set_xlim((26,45) if surge else (39,46));z2.set_title('Recovery (zoom)' if surge else 'Return edge (zoom)',loc='left')
 if surge:
  peak=worst['vout_peak_v']; line=f"Worst peak {peak*1e3:.2f} mV (+{worst['peak_overshoot_pct']:.3f}%); +10% limit = 880 mV (outside zoom)"
 else:
  line=f"Worst excursion {worst['excursion_v']*1000:.2f} mV; limit 13.33 mV"
  # Preserve visibility of fine ringing in zoom/full; limits on full panel.
  full.set_ylim(-15,15)
  for ax in [z1,z2]:
   # fit local waveform ranges on the zoom, avoiding forcing limit into view
   lo,hi=ax.get_xlim()
   vals=np.concatenate([v[(t>=lo)&(t<=hi)] for t,v,_ in map(load,group)])
   a,b=float(vals.min()),float(vals.max());margin=max(.25,(b-a)*.10);ax.set_ylim(a-margin,b+margin)
 full.set_title(line,loc='left',fontweight='bold')
 descriptors=[Line2D([0],[0],color='#1769a0',lw=2,label='TT nominal: '+cond(nom)+(f", {nom['load']*1000:.0f} mA" if surge else '')),
              Line2D([0],[0],color='#b63c14',lw=2,label='Worst: '+cond(worst)+(f", {worst['load']*1000:.0f} mA" if surge else '')),
              Line2D([0],[0],color='#aeb8bf',lw=1.5,label=f"Other signoff cases ({len(group)-1-(nom!=worst)})")]
 full.legend(handles=descriptors,loc='best',fontsize=8,frameon=True,framealpha=.95)
 f.suptitle(f"{title} · Astra High compact 0.8 V LDO\nIndependent ngspice 46 replay of {len(group)} signoff conditions",fontweight='bold')
 f.savefig(p/name,dpi=180,bbox_inches='tight');plt.close(f)
 print(kind,'worst',worst)
