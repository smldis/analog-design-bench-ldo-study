* Public dual-injection LDO loop diagnostic
.lib "/opt/sky130/continuous/sky130.lib.spice" ss
.include "/tmp/pvdd3_21/design.spi"
.options filetype=ascii reltol=2e-4 abstol=1e-12 vntol=1e-6
.temp -40
VSS vss 0 0
VIN vin vss PULSE(0 1.08 1u 4000u 1u 8m 16m)
VREF vref vss 0.53333333333333333
IBIAS vin ibias 50u
Vseq start vss PWL(0 1.8 4.4m 1.8 4.401m 0)
Ridling vout vss 6800
XLDO vin vout vss vref ibias fb_div gate_drive gate tap start ldo_ota5
RFBTOP vout fb_div 356.25k
Ra vout tap 105
Rz tap vss 245
Rbyp vout highf 0.015
Cbyp highf vss 0.1u
RFBBOT fb_div vss 600k
RESR vout vcap 0.08
COUT vcap vss 9.999999999999999e-06
VLOOP gate_drive gate 0
.save v(vout) v(vin) i(vin) v(gate) v(ibias) v(fb_div) v(xldo.a) v(xldo.y) v(xldo.t1) v(xldo.t2) v(xldo.z) v(xldo.x) v(xldo.an) v(xldo.yn) v(xldo.au) v(xldo.yu)
.tran 400n 6.4m 0 400n
.end
