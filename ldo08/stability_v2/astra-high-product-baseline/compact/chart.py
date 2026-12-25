import json, math
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from pathlib import Path
D=json.load(open('pcell-fit-area.json')); rows=D['per_device']; total=D['total_area_um2']; dev=D['device_area_um2']; route=total-dev
caps=sorted([r for r in rows if r['kind']=='MIM capacitor'],key=lambda r:-r['area_um2']); ps=next(r for r in rows if r['instance']=='Xpass'); other=[r for r in rows if r not in caps and r!=ps]; ca=sum(r['area_um2'] for r in caps); oa=sum(r['area_um2'] for r in other)
assert math.isclose(sum(r['area_um2'] for r in rows),dev)
assert math.isclose(total,ca+oa+route+ps['area_um2'])
bg='#111827'; fg='#F4F7FA'; muted='#B8C6D9'
colors={'pass':'#147A63','route':'#566273','cap':'#347bb5','other':'#A97223','NMOS':'#2D806E','PMOS':'#6B5A9B'}
cc=['#275E91','#347bb5','#4084ad','#356d9e','#2f6d8d']
fig=plt.figure(figsize=(11,12),facecolor=bg)
def pct(a):return 100*a/total
def rect(ax,x,y,w,h,c):ax.add_patch(Rectangle((x,y),w,h,facecolor=c,edgecolor=bg,linewidth=2))
def label(ax,x,y,w,h,title,sub='',fs=13,subfs=10):
 ax.text(x+w/2,y+h/2+(h*.09 if sub else 0),title,ha='center',va='center',color=fg,fontsize=fs,fontweight='bold',clip_on=True)
 if sub:ax.text(x+w/2,y+h/2-h*.09,sub,ha='center',va='center',color=fg,fontsize=subfs,clip_on=True)
def desc(a):return f'{a:,.0f} µm² · {pct(a):.1f}%'
def axes(bounds, ymax):
 ax=fig.add_axes(bounds,facecolor=bg);ax.set_xlim(0,100);ax.set_ylim(0,ymax);ax.axis('off');return ax
fig.text(.055,.957,'Where the silicon area goes',color=fg,fontsize=25,fontweight='bold')
fig.text(.055,.928,'ASTRA HIGH  |  COMPACT 0.8 V LDO  |  SKY130',color='#8ab4e9',fontsize=11,fontweight='bold')
fig.text(.055,.898,f'{total/1e6:.4f} mm² estimated total   ·   {dev:,.0f} µm² devices + 30% routing allowance',color=muted,fontsize=12)
a=axes([.055,.535,.89,.34],60); W=100*ps['area_um2']/total; rw=100-W; rh=60*route/(total-ps['area_um2']); bh=60-rh; cw=rw*ca/(ca+oa)
rect(a,0,0,W,60,colors['pass']);label(a,0,0,W,60,'Xpass ×12',desc(ps['area_um2'])+'\nPMOS pass bank',24,14)
rect(a,W,bh,rw,rh,colors['route']);label(a,W,bh,rw,rh,'ROUTING',desc(route)+'\nPlanning allowance',17,12)
rect(a,W,0,cw,bh,colors['cap']);label(a,W,0,cw,bh,'MIM capacitors',desc(ca),15,11)
rect(a,W+cw,0,rw-cw,bh,colors['other']);label(a,W+cw,0,rw-cw,bh,'Other 19',f'{pct(oa):.1f}%',11,9)
fig.text(.055,.502,f'Capacitors: {pct(ca):.1f}% of total (was 62.8%)  ·  Pass bank now dominates at {pct(ps["area_um2"]):.1f}%',color=fg,fontsize=12,fontweight='bold')
fig.text(.055,.469,'Zoom 1 — all five MIM capacitors',color=muted,fontsize=12,fontweight='bold')
b=axes([.055,.338,.89,.112],20); xx=0
for i,r in enumerate(caps):
 w=100*r['area_um2']/ca; rect(b,xx,0,w,20,cc[i]);
 if w>8:label(b,xx,0,w,20,r['instance'],f"{r['area_um2']:,.0f}",15 if w>20 else 11,10)
 elif w>2: label(b,xx,0,w,20,r['instance'],fs=9)
 xx+=w
fig.text(.055,.32,'Xff 2,692   ·   Xt 1,225   ·   Xb 610   ·   Xlv 242   ·   Xgr 45  µm²',color=muted,fontsize=10)
fig.text(.055,.291,f'Zoom 2 — other 19 components  ·  {oa:,.0f} µm²',color=muted,fontsize=12,fontweight='bold')
def worst(row,side):
 s=sum(v for _,v in row); z=[v for _,v in row];return max(side*side*max(z)/s**2,s**2/(side*side*min(z)))
def pack(vals,x,y,w,h):
 while vals:
  side=min(w,h); rr=[vals.pop(0)]
  while vals and worst(rr+[vals[0]],side)<=worst(rr,side):rr.append(vals.pop(0))
  s=sum(v for _,v in rr)
  if w>=h:
   strip=s/h;yy=y
   for item,v in rr:
    hh=v/strip;yield item,x,yy,strip,hh;yy+=hh
   x+=strip;w-=strip
  else:
   strip=s/w;xx=x
   for item,v in rr:
    ww=v/strip;yield item,xx,y,ww,strip;xx+=ww
   y+=strip;h-=strip
z=axes([.055,.105,.89,.17],30);xx=0
for group,c in [([r for r in other if r['kind']=='poly resistor'],colors['other']),([r for r in other if '__nfet' in r['model']],colors['NMOS']),([r for r in other if '__pfet' in r['model']],colors['PMOS'])]:
 w=100*sum(r['area_um2'] for r in group)/oa
 for row,x,y,ww,hh in pack([(r,r['area_um2']/oa*3000) for r in sorted(group,key=lambda r:-r['area_um2'])],xx,0,w,30):
  rect(z,x,y,ww,hh,c);label(z,x,y,ww,hh,row['instance'],f"{row['area_um2']:.0f}" if ww>6 and hh>10 else '',11 if ww>8 else 7,9)
 xx+=w
fig.text(.055,.083,'ZOOM KEY: ',color=muted,fontsize=9,fontweight='bold')
for x,c,s in [(.18,colors['other'],'Poly resistor'),(.4,colors['NMOS'],'NMOS'),(.6,colors['PMOS'],'PMOS')]:
 fig.text(x,.083,'■',color=c,fontsize=11);fig.text(x+.023,.083,s,color=muted,fontsize=10)
fig.text(.055,.047,'Rectangle area ∝ estimated footprint; zoom panels use separate scales. Labels in µm².',color=muted,fontsize=10)
fig.text(.055,.025,'Magic PCell fit; pre-layout estimate, includes routing allowance, excludes external components.',color=muted,fontsize=10)
fig.savefig('compact-LDO-component-area-map.png',dpi=180,facecolor=bg)
print(f'Pass {pct(ps["area_um2"]):.2f}% caps {pct(ca):.2f}% other {pct(oa):.2f}% routing {pct(route):.2f}%')
