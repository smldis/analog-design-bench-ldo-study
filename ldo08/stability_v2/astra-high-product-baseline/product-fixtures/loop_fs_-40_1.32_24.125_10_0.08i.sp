* Public dual-injection LDO loop diagnostic
.lib "/opt/sky130/continuous/sky130.lib.spice" fs
.include "/tmp/pvdd3_21/design.spi"
.options filetype=ascii reltol=2e-4 abstol=1e-12 vntol=1e-6
.temp -40
VSS vss 0 0
VIN vin vss 1.32
VREF vref vss 0.53333333333333333
IBIAS vin ibias 50u
ILOAD vout vss 0.024125
XLDO vin vout vss vref ibias fb_div gate_drive gate tap start ldo_ota5
RFBTOP vout fb_div 356.25k
Ra vout tap 105
Vseq start vss 0
Rz tap vss 245
Rbyp vout highf 0.015
Cbyp highf vss 0.1u
RFBBOT fb_div vss 600k
RESR vout vcap 0.08
COUT vcap vss 9.999999999999999e-06
VLEFT inj gate_drive DC 0
VRIGHT inj gate DC 0
IINJ 0 inj DC 0 AC 1
.save i(vleft) i(vright)
.ac dec 100 1 1e+08
.end
