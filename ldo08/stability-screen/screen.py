import concurrent.futures as cf, importlib.util,sys,pathlib,tempfile,subprocess,math,cmath,json,os
p=pathlib.Path('/app');s=importlib.util.spec_from_file_location('verifier',pathlib.Path('/tests/verify.py'));m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
cases=[j for a in ('1_baseline','1_v3','2_baseline') for j in json.loads((p/f'{a}.json').read_text())]
def one(j):
  row=dict(j)
  try:
   with tempfile.TemporaryDirectory() as td:
    t=pathlib.Path(td)
    vals={k:float(j[k]) for k in ('temp','vin','load','cap','esr')}
    deck=f'''* Supplemental dual loop measurement
.lib "/opt/sky130/continuous/sky130.lib.spice" {j['corner']}
.include "/app/{j['arm']}.spi"
.options filetype=ascii reltol=2e-4 abstol=1e-12 vntol=1e-6
.temp {vals['temp']}
VSS vss 0 0
VIN vin vss {vals['vin']}
VREF vref vss 0.53333333333333333
IBIAS vin ibias 50u
ILOAD vout vss {vals['load']}
XLDO vin vout vss vref ibias fb_div gate_drive gate ldo_ota5
RFBTOP vout fb_div 300k
RFBBOT fb_div vss 600k
RESR vout vcap {vals['esr']}
COUT vcap vss {vals['cap']}
'''
    vdeck=deck+'VLOOP gate_drive gate DC 0 AC 1\n.save v(gate_drive) v(gate)\n.ac dec 100 1 100Meg\n.end\n'
    ideck=deck+'VLEFT inj gate_drive DC 0\nVRIGHT inj gate DC 0\nIINJ 0 inj DC 0 AC 1\n.save i(vleft) i(vright)\n.ac dec 100 1 100Meg\n.end\n'
    vv=[]
    for name,src in (('v',vdeck),('i',ideck)):
     d=t/f'{name}.spi';r=t/f'{name}.raw';d.write_text(src)
     proc=subprocess.run(['ngspice','-b','-r',str(r),str(d)],cwd=t,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=60)
     if proc.returncode or not r.exists():raise RuntimeError('ngspice failed: '+proc.stdout[-400:].decode(errors='replace'))
     vv.append(m.parse_ascii_raw(r)[-1])
    pv,pi=vv;freq=[x.real for x in pv.vector('frequency')]; fi=[x.real for x in pi.vector('frequency')]
    if len(freq)!=len(fi) or any(abs(x-y)>1e-8*max(1,x) for x,y in zip(freq,fi)):raise ValueError('frequency mismatch')
    v1,v2,i1,i2=(pv.vector('v(gate_drive)'),pv.vector('v(gate)'),pi.vector('i(vleft)'),pi.vector('i(vright)'))
    T=[(-a*c-b*d)/(-a*d+b*c+2*b*d) for a,b,c,d in zip(v1,v2,i1,i2)]
    if not all(math.isfinite(x.real) and math.isfinite(x.imag) for x in T):raise ValueError('nonfinite ratio')
    db=[20*math.log10(max(abs(x),1e-300)) for x in T];ph=[math.degrees(cmath.phase(x)) for x in T]
    for k in range(1,len(ph)):
     while ph[k]-ph[k-1]>180:ph[k]-=360
     while ph[k]-ph[k-1]<-180:ph[k]+=360
    crossings=[]
    for k in range(1,len(db)):
     if (db[k-1]>=0 and db[k]<0) or (db[k-1]<0 and db[k]>=0):
      a=-db[k-1]/(db[k]-db[k-1]); fr=10**(math.log10(freq[k-1])+a*(math.log10(freq[k])-math.log10(freq[k-1])));ang=ph[k-1]+a*(ph[k]-ph[k-1]);crossings.append({'direction':'down' if db[k-1]>=0 else 'up','frequency_hz':fr,'phase_deg':ang,'phase_margin_deg':180+ang})
    row.update(status='ok',gain_1hz_db=db[0],phase_1hz_deg=ph[0],gain_100mhz_db=db[-1],min_return_difference=min(abs(1+x) for x in T),crossings=crossings)
  except Exception as e:row.update(status='error',error=str(e))
  return row
with (p/'progress.jsonl').open('w',buffering=1) as f,cf.ThreadPoolExecutor(max_workers=4) as ex:
 for fu in cf.as_completed([ex.submit(one,j) for j in cases]):f.write(json.dumps(fu.result())+'\n')
