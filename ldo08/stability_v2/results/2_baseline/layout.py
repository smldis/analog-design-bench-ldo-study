"""Checked transistor schematic for the frozen ldo08 stability_v2 baseline."""
from pathlib import Path
from vector_output import PngAndSvgSheet

here = Path(__file__).resolve().parent
s = PngAndSvgSheet(here / "circuit.spi", 1580, 1040)
s.supply_names = {"vss"}
wire, mos, passive, port, label = s.wire, s.mos, s.passive, s.port, s.text

label(65, 36, "LDO08  /  stability v2", size=29)
label(1513, 35, "SKY130  •  ldo_ota5", "r", 16)
label(410, 115, "ERROR AMPLIFIER", "m", 13)
label(915, 115, "COMPENSATION NETWORK", "m", 13)
label(1337, 115, "OUTPUT STAGE", "m", 13)

# Supply rails and actual port anchors.
port("vin", 145, 85)
wire((145,85),(1410,85))
port("vss", 660, 995, "b")
wire((175,958),(1265,958))
wire((660,958),(660,995))

# Input OTA: NMOS pair, common tail, and inward-facing PMOS mirror.
p1s,p1d,p1g = mos("XP1",300,170,h=1)
p2s,p2d,p2g = mos("XP2",530,170)
wire(p1s,(300,85)); wire(p2s,(530,85))
wire(p1g,p2g)
wire((395,170),(395,230),(300,230))
i1d,i1s,i1g = mos("XI1",300,470)
i2d,i2s,i2g = mos("XI2",530,470,h=1)
wire(p1d,i1d); wire(p2d,i2d)
label(288,272,"n1","r",13)
label(565,247,"n2","l",13)
wire(i1s,(300,638),(530,638),i2s)
label(429,662,"tail","l",13)
td,ts,tg = mos("XT",415,790)
wire((415,638),td); wire(ts,(415,958))

# Bias reference and fanout to the two current sinks.
bd,bs,bg = mos("XBI",175,790)
wire(bd,(175,730),(115,730),(115,790),bg)
port("ibias",75,730)
wire((75,730),(115,730))
wire(bs,(175,958))
wire((115,790),(115,875),(1210,875),(1210,790))
wire((340,875),(340,790),tg)

# Output driver and pass transistor. GATE and GATE_DRIVE are separate ports.
pss,psd,psg = mos("XPS",1265,260)
nsd,nss,nsg = mos("XNS",1265,790)
wire(pss,(1265,85)); wire(psd,nsd); wire(nss,(1265,958))
wire((1210,790),nsg)
wire((530,260),psg)
passs,passd,passg = mos("XPASS",1410,260)
wire(passs,(1410,85))
port("gate",1330,164,"t")
wire((1330,164),(1330,260),passg)
port("gate_drive",1435,418,"r")
wire((1265,418),(1435,418))
port("vout",1510,380,"r")
wire((1410,380),(1510,380))

# Two VIN-tied PMOS bias devices feed c1 and c2.
for name,x,lower in [("XBR1",690,389),("XBR2",1190,708)]:
    a,b,g = mos(name,x,170)
    wire(a,(x,85))
    wire(g,(x-62,170),(x-62,137),(x,137))
    wire(b,(x,lower))

# Series Miller path: n2, C1, parallel c1–c2 network, C2, GATE_DRIVE.
a,b = passive("XC1",645,389,horiz=True)
wire(a,(595,389),(595,260))
wire(b,(1130,389))
a,b = passive("XC2",1220,708,horiz=True)
wire((770,708),a)
wire(b,(1265,708))
label(700,371,"c1","l",13); label(784,728,"c2","l",13)

# Individual paths between c1 and c2, in the same electrical branches as SPICE.
a,b,g = mos("XCR",770,525,flip=True)
wire((770,389),a); wire(b,(770,708))
wire(g,(720,525),(720,418))
a,b = passive("XRM",894,545)
wire((894,389),a); wire(b,(894,708))
a,b = passive("XCRF",1008,476)
c,d = passive("XCCF",1008,615)
wire((1008,389),a); wire(b,c); wire(d,(1008,708))
label(1019,548,"cx","l",13)
a,b,g = mos("XCR2",1130,482,flip=True)
c,d,k = mos("XSW",1130,615,h=1,flip=True)
wire((1130,389),a); wire(b,c); wire(d,(1130,708))
wire(g,(1080,482),(1080,418))
wire((720,418),(1265,418))
label(1119,557,"c4","r",13)

# VREF feeds both the OTA input and the switched compensation branch.
port("vref",115,470)
wire((115,470),i1g)
wire((208,470),(208,330),(1180,330),(1180,615),k)

# Feedforward capacitor and the FB input to the error amplifier.
a,b = passive("XFBFF",1410,570)
wire(passd,a)
wire(b,(1410,757),(605,757),(605,470),i2g)
port("fb",605,788,"b")
wire((605,757),(605,788))

label(65,1011,"GATE and GATE_DRIVE are separate ports. Bulk ties shown at devices.","l",13)
label(1513,1011,"Frozen baseline  /  e27d06d","r",13)
s.save(here / "ldo08-stability-v2-schematic.png")
