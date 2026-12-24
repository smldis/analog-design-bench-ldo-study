"""Parse and flatten literal SKY130 geometry for the device estimator."""
import math
def lines(text):
 out=[]
 for raw in text.splitlines():
  x=raw.split('$',1)[0].split(';',1)[0].strip()
  if not x or x.startswith('*'):continue
  if x.startswith('+'):
   if not out: raise ValueError('continuation without preceding line')
   out[-1]+=' '+x[1:].strip()
  else:out.append(x)
 return out

def parse(text):
 subs={};pins={};cur=None
 for line in lines(text):
  a=line.split(); h=a[0].lower()
  if h=='.subckt':
   cur=a[1].lower()
   if cur in subs:raise ValueError('duplicate subckt '+cur)
   subs[cur]=[]; j=next((i for i,t in enumerate(a[2:],2) if '=' in t or t.lower()=='params:'),len(a)); pins[cur]=[x.lower() for x in a[2:j]]
  elif h=='.ends':cur=None
  elif cur and h.startswith('x'):
   k=next((i for i,t in enumerate(a) if '=' in t or t.lower()=='params:'),len(a)); target=a[k-1].lower(); params={}
   for word in a[k:]:
    if word.lower()=='params:':continue
    key,val=word.split('=',1);params[key.lower()]=float(val)
   subs[cur].append((a[0],target,params,[x.lower() for x in a[1:k-1]]))
  elif cur and not h.startswith('.'):raise ValueError('unsupported non-X primitive '+line)
 return subs,pins

def mult(p): return math.prod(p.get(k,1.) for k in ('m','mult'))


def estimate(path,top):
 subs,pins=parse(path.read_text()); rows=[]; errors=[]
 def walk(cell,factor,prefix,stack,mapping):
  if cell in stack:raise ValueError('recursive hierarchy '+cell)
  for name,target,p,nodes in subs[cell]:
   full=prefix+name
   if target in subs:
    if set(p)-{'m','mult'}:errors.append(f'{full}: unsupported hierarchy parameters');continue
    if len(nodes)!=len(pins[target]):errors.append(f'{full}: subckt pin count mismatch'); continue
    walk(target,factor*mult(p),full+'/',stack+[cell],{})
   else:
    try:
     w,l=p['w'],p['l'];count=mult(p)*factor
     if not all(math.isfinite(x) and x>0 for x in (w,l,count)) or int(count)!=count:raise ValueError('bad geometry/multiplicity')
     if '__nfet_' in target or '__pfet_' in target:
      nf=p.get('nf',1.)
      if nf!=int(nf) or nf<1:raise ValueError('invalid nf')
      kind='MOS';geometry=dict(w_total=w,l=l,nf=int(nf),w_finger=w/nf)
     elif '__res_' in target:kind='poly resistor';geometry=dict(w=w,l=l)
     elif '__cap_mim_' in target:kind='MIM capacitor';geometry=dict(w=w,l=l,mf=p.get('mf',1.))
     else:raise ValueError('unsupported PDK model')
     rows.append(dict(instance=full,model=target,count=int(count),kind=kind,geometry=geometry))
    except (ValueError, KeyError) as e:errors.append(f'{full}: {e}')
 walk(top.lower(),1.,'',[],{});return dict(status='complete' if not errors else 'partial',devices=rows,errors=errors)
