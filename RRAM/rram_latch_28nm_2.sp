***write driver testbench
.option post ingold=1
.hdl 'rram.va'

.lib '/packages/process_kit/generic/generic_32nm/SAED32_EDK/tech/hspice/saed32nm.lib' TT

.param tr=10ps          $ Voltage pulse rise time
.param tf=10ps          $ Voltage pulse fall time
.param v_pp=2.5v        $ Programming voltage
.param v_dd=1.05v       $ sensing voltage

***RRAM element
X1  Na  Nb  rram    gap_ini=1.367n  tstep=10ps  $ RRAM


***Write driver transistors
*** First sizing trial: reduce the write devices while keeping L unchanged.
*** This gives us a smaller starting point to compare against the original.
xM1  Na  WL1 pp  pp  p25    w=1.5u l=0.26u       $ reduced from 2u
xM2  Nb  WL2  0  0   n25    w=0.75u l=0.26u      $ reduced from 1u

xM3  Nb  WL2 pp  pp  p25    w=3u  l=0.26u        $ reduced from 4u
xM4  Na  WL4  0  0   n25    w=1.5u l=0.26u       $ reduced from 2u

***write driver control logic
xinv1 pp 0 D DB inv25
xnand1 pp 0 WE D WL1 nand25
xnand2 pp 0 WE DB WL2 nand25
xinv2 pp 0 WL2 WL4 inv25


****sense amplifier****
***precharge
xM5 QB SE  Na  0   n25    w=0.5u  l=0.26u
XM6 QB SEB vdd vdd p105   w=50n   l=30n
***output inverter
XM7 Q  QB  0   0   n105   w=50n   l=30n
XM8 Q  QB  vdd vdd p105   w=100n  l=30n
***feedback
xM9  QB   SEB net1 0   n105    w=50n  l=30n
xM10 net1 Q   0    0   n105    w=50n  l=30n
xM11 QB   SE  net2 vdd p105    w=100n l=30n
xM12 net2 Q   vdd  vdd p105    w=100n l=30n
***SE inverter
xinv3 vdd 0 SE SEB inv105


***programming voltage
vpp pp 0 dc=v_pp
***Regular volatge
vdd vdd 0 dc=v_dd

***Stimulus
VWE WE 0 PULSE (0 v_pp 5n tr tf 10n 30n)
VD  D  0 PULSE (v_pp 0 30n  tr tf 20n 60n) 
VSE SE 0 PULSE (0 v_dd 20n tr tf 10n 30n) 

***Simulation
.tran   40ps 300n

***measurements****
***RRAM resistance and gap values
.print  V(X1.gap_out) V(X1.R_out)

***leakage power
.MEASURE TRAN pleak1 AVG power from=151n to=155n
.MEASURE TRAN pleak2 AVG power from=181n to=185n
.MEASURE TRAN Pleak  PARAM='0.5*(pleak1+pleak2)'

***write, read, and total power
.MEASURE TRAN pwrite AVG power FROM=5n TO=15n
.MEASURE TRAN pread  AVG power FROM=20n TO=30n
.MEASURE TRAN ptotal AVG power FROM=0n TO=300n

***sensing delay
.MEASURE TRAN ts_lh    TRIG V(SE)  VAL='0.5*v_dd' TD=130n RISE=1 TARG V(q)  VAL='0.5*v_dd' RISE=1
.MEASURE TRAN ts_hl    TRIG V(SE)  VAL='0.5*v_dd' TD=160n RISE=1 TARG V(q)  VAL='0.5*v_dd' FALL=1
.MEASURE TRAN tsense  PARAM='MAX(ts_lh,ts_hl)'


****subcircuits****
***2.5V NAND
.subckt nand25 vdd vss in0 in1 out
xmn1 net2 in0 vss vss n25 w=0.5u  l=0.26u
xmn2 out  in1 net2 vss n25 w=0.5u  l=0.26u
xmp1 out in0 vdd vdd p25 w=0.5u  l=0.26u
xmp2 out in1 vdd vdd p25 w=0.5u  l=0.26u
.ends 

***2.5V Inverter
.subckt inv25 vdd vss in out
xmn1 out in vss vss n25 w=0.5u  l=0.26u
xmp1 out in vdd vdd p25 w=0.5u  l=0.26u
.ends 

***1.05V inverter
.subckt inv105 vdd vss in out
xmn1 out in vss vss n105 w=50n  l=30n
xmp1 out in vdd vdd p105 w=50n  l=30n
.ends 


.end


