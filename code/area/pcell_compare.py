#!/usr/bin/env python3
"""Use Chennakeshavadasa's measured SKY130 Magic PCell area database with a netlist adapter.
The external estimator and database are fetched by pinned hash, not vendored.
No discrete W/L constraint. Individual PCell footprints include their own local perimeter;
shared-well grouping is a separate alternative, not a feature of this reference estimator.
"""
import argparse,hashlib,importlib.util,json,math,pathlib,urllib.request
from netlist_geometry import estimate
COMMIT='a2e3a042dccc55041b1346c87e394354a4585343'
BASE=f'https://raw.githubusercontent.com/chennakeshavadasa/SCH_AREA_ESTIMATOR/{COMMIT}/sky130/'
PINS={'sky130_area_estimator.py':'723c75ddc4a968d55685b6b1cf32a5d7c4abe8427d35d70e44111a65dfd7aa04','device_db.json':'948b70fc3e94e00b9753c840fc6130e57c9a985ed1adf8bd35949642e6c1b89a'}
def fetch(cache):
 cache.mkdir(parents=True,exist_ok=True)
 for name,sha in PINS.items():
  p=cache/name
  if not p.exists():
   data=urllib.request.urlopen(BASE+name,timeout=30).read();assert hashlib.sha256(data).hexdigest()==sha; p.write_bytes(data)
  assert hashlib.sha256(p.read_bytes()).hexdigest()==sha,f'Unexpected pinned file {name}'
 spec=importlib.util.spec_from_file_location('external_pcell_area',cache/'sky130_area_estimator.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
 return mod,json.loads((cache/'device_db.json').read_text())
def range_warning(data,vals):
 warnings=[]
 pts=data.get('sweep',[])
 for k,v in vals.items():
  seen=[p[k] for p in pts if k in p]
  if seen and not min(seen)-1e-12<=v<=max(seen)+1e-12:warnings.append(f'{k}={v:g} outside measured [{min(seen):g},{max(seen):g}]')
 return warnings
def area_one(mod,db,row):
 dev=row['model'].removeprefix('sky130_fd_pr__');geom=row['geometry'];warnings=[]
 if row['kind']=='MOS':
  w,l,nf=geom['w_finger'],geom['l'],geom['nf']; val=mod._lookup_mosfet(db,dev,w,l,nf);warnings=range_warning(db['mosfets'].get(dev,{}),dict(w=w,l=l,nf=nf)); return val,warnings
 if row['kind']=='poly resistor':
  w,l=geom['w'],geom['l']; family=dev.split('_0p')[0] if '_0p' in dev else dev
  family=family.rsplit('_',1)[0] if family.rsplit('_',1)[-1].replace('p','').isdigit() else family
  models=[]
  for name,data in db['poly_resistors'].items():
   if name.startswith(family+'_') or name==family:
    for coeff in data.get('model',[]):models.append((coeff['w'],coeff['slope']*l+coeff['intercept'],name,data))
  models.sort(key=lambda t:t[0]);
  if not models:return None,['no resistor fit']
  if len(models)==1: return models[0][1],range_warning(models[0][3],dict(l=l,w=w))
  pair=(models[0],models[1]) if w<=models[0][0] else (models[-2],models[-1]) if w>=models[-1][0] else next((a,b) for a,b in zip(models,models[1:]) if a[0]<=w<=b[0]);a,b=pair; frac=(w-a[0])/(b[0]-a[0]);val=a[1]+frac*(b[1]-a[1]);warnings+=range_warning(a[3],dict(l=l));
  if w<models[0][0] or w>models[-1][0]:warnings.append('continuous width extrapolated outside measured resistor family')
  return val,warnings
 if row['kind']=='MIM capacitor':
  w,l=geom['w'],geom['l'];val=mod._lookup_mim(db,dev,w,l);warnings=range_warning(db['mim_caps'].get(dev,{}),dict(w=w,l=l));return val,warnings
 return None,['device type not supported']
def run(netlist,cache,top,routing):
 mod,db=fetch(cache);rows=estimate(netlist,top);costed=[];errors=list(rows.get('errors',[]))
 for row in rows.get('devices',[]):
  val,warnings=area_one(mod,db,row)
  if val is None or not math.isfinite(val) or val<=0:errors.append(f"{row['instance']}: missing/invalid PCell fit");continue
  costed.append({'instance':row['instance'],'model':row['model'],'kind':row['kind'],'count':row['count'],'area_um2':val*row['count'],'warnings':warnings})
 total=sum(r['area_um2'] for r in costed)
 return {'source':f'https://github.com/chennakeshavadasa/SCH_AREA_ESTIMATOR/tree/{COMMIT}/sky130','commit':COMMIT,'file_sha256':PINS,'status':'complete' if not errors else 'partial','device_area_um2':total,'total_area_um2':total*routing,'routing_multiplier':routing,'costed':len(costed),'errors':errors,'extrapolation_warnings':sum(bool(r['warnings']) for r in costed),'per_device':costed,'note':'Published Magic PCell fitted bounding-box calculation; W_total/nf conversion, continuous resistor-width interpolation, no dimension snapping. Individual PCells include their own boundary, not shared-well placement. Extrapolation beyond measured geometry, not DRC-extracted layout; routing is a planning multiplier.'}
if __name__=='__main__':
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('netlist',type=pathlib.Path);a.add_argument('--cache',type=pathlib.Path,required=True);a.add_argument('--output',type=pathlib.Path,required=True);a.add_argument('--top',default='ldo_ota5');a.add_argument('--routing',type=float,default=1.30);args=a.parse_args();d=run(args.netlist,args.cache,args.top,args.routing);args.output.parent.mkdir(exist_ok=True,parents=True);args.output.write_text(json.dumps(d,indent=2)+'\n');print({k:d[k] for k in ('status','total_area_um2','costed','errors','extrapolation_warnings')});raise SystemExit(0 if d['status']=='complete' else 1)
