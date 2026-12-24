"""Run with PYTHONPATH="$PWD/scripts" python3 layout.py /path/to/circuit.spi"""
from pathlib import Path
import hashlib,sys,inspect
import draft

# Local in-memory parser variant. The pinned res_generic_po has r0,r1 only.
original = inspect.getsource(draft.parse)
assert original.count('"res": 3') == 1
exec(original.replace('"res": 3','"res": (2 if model == "sky130_fd_pr__res_generic_po" else 3)'),vars(draft))
src=Path(sys.argv[1])
digest=hashlib.sha256(src.read_bytes()).hexdigest()
assert digest=='3895e775c23e84014e5d2d728ef2f8afffd8ab112aafa6bbd2019f17b615c640'
class Drawing(draft.Sheet):
    def group(self,name):
        pins,model,label=super().group(name)
        return pins,model,'X'+label
    def text(self,x,y,t,align='l',size=16):
        if t in ('Xff','Xb'):
            y-=11
        super().text(x,y,t,align,size)
s=Drawing(src,1820,990)
s.supply_names={'vin','vss'}
rows=[r.split() for r in src.read_text().splitlines() if r.startswith('X')]
assert len(rows)==len(s.parts)==25
for name,*tokens in rows:
    pins,params=s.parts[name]
    assert pins+params==tokens
w,m,p=s.wire,s.mos,s.passive
s.text(38,35,'0.8 V low-dropout regulator',size=27)
s.text(1780,35,'SKY130   /   ldo_ota5', 'r',19)
def port(name,x,y,side,end):
    s.port(name,x,y,side)
    w((x,y),end)
def tag(name,x,y):
    s.text(x,y,name,size=14)
w((300,100),(1640,100))
w((110,810),(1340,810))
port('vin',960,68,'t',(960,100))
port('vss',960,837,'b',(960,810))
# Cascoded precision mirror
def pair(left,right,x,y,height):
    a,b,g=m(left,x,height,1)
    c,d,k=m(right,y,height)
    w(g,k)
    return a,b,c,d
a,b,c,d=pair('Xam','Xao',300,520,170)
w(a,(300,100));w(c,(520,100))
e,f,i,j=pair('Xpc1','Xpc2',300,520,275)
w(b,e);w(d,i)
w((410,170),(410,275),(410,340),(300,340))
a,b,c,d=pair('Xnc1','Xnc2',300,520,430)
w(f,a);w(j,c)
tag('a',310,326)
port('ibias',87,382,'l',(410,382))
w((410,382),(410,430))
# Bias branch and tail gates
u,v=p('Xrc',110,510)
w((110,382),u)
l,r,g=m('Xbias',110,735,1)
w(v,l);w(r,(110,810));w(g,(180,735),(180,670),(110,670))
w((180,670),(940,670))
tag('nb',126,654)
def differential(x,y,left,right,tail):
    mid=(x+y)//2
    a,b,g=m(left,x,540)
    c,d,k=m(right,y,540,1)
    w(b,(x,630),(y,630),d)
    t,u,h=m(tail,mid,735)
    w((mid,630),t);w(u,(mid,810));w(h,(mid-80,735),(mid-80,670))
    tag(tail[1:],mid+10,614)
    return a,c,g,k
l,r,fb,ref=differential(300,520,'Xap','Xan','Xt1')
w(b,l);w(d,r)
port('fb',210,540,'l',fb)
# Second mirror and differential stage
a,b,c,d=pair('Xbo','Xbm',910,1130,170)
w(a,(910,100));w(c,(1130,100))
w((1050,170),(1050,245),(1130,245))
tag('z',1098,230)
l,r,y,ref2=differential(910,1130,'Xbn','Xbp','Xt2')
w(b,l);w(d,r)
w(ref,(595,540),(595,590),(1210,590),(1210,540),ref2)
port('vref',1210,607,'b',(1210,590))
# Charge paths
w((520,340),(815,340),(815,540),y)
tag('y',541,325)
for name,x,start,end,cy in [('Xlv',645,100,340,220),('Xt',645,340,630,435),('Xgr',735,340,810,735)]:
    u,v=p(name,x,cy)
    w((x,start),u);w(v,(x,end))
w((520,630),(645,630))
u,v=p('Xff',1010,340,True,True)
w((815,340),u);w(v,(1640,340))
u,v=p('Xb',1010,895,True)
w((234,540),(234,895),u);w(v,(1640,895),(1640,340))
# Driver and pass gate interface
l,r,g=m('Xsink',1340,735)
w(r,(1340,810))
w((910,405),(1260,405),(1260,735),g)
tag('x',925,390)
a,b=p('Xr',1340,205)
w((1340,100),a);w(b,l)
a,b,g=m('Xdi',1445,205)
w(a,(1445,100));w(b,(1445,285),(1340,285))
w(g,(1395,205),(1395,285))
port('gate_drive',1500,285,'r',(1445,285))
a,b,g=m('Xpass',1640,205)
w(a,(1640,100));w(b,(1640,340))
port('gate',1575,205,'l',g)
port('vout',1710,340,'r',(1640,340))
s.text(38,953,'Xpass ×12 denotes twelve parallel 128-finger banks.   •   Dots mark junctions.',size=16)
s.text(1780,953,'GATE_DRIVE and GATE are separate external pins.','r',16)
s.save('ldo.png')

