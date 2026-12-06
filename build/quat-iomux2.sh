#!/bin/sh
# Try LPASS audio mux combinations until the quaternary port starts consuming data. Registers are restored each time.
dm="python3 /tmp/devmem.py"
MIC=0x0c051000; SPKR=0x0c051004; PRIM=0x0c055000; QUIN=0x0c052000
m0=$($dm $MIC); s0=$($dm $SPKR); p0=$($dm $PRIM); q0=$($dm $QUIN)
echo "mic=$m0 spkr=$s0 pri=$p0 quin=$q0"
play() { timeout 15 aplay -D hw:0,0 -c 2 -r 48000 -f S16_LE -d 1 /dev/zero >/dev/null 2>&1; }
amixer -q -c 0 cset name='PRI_MI2S_RX Audio Mixer MultiMedia1' 0; amixer -q -c 0 cset name='QUAT_MI2S_RX Audio Mixer MultiMedia1' 1
or() { printf '0x%08x' $(( $1 | $2 )); }
try() { # label mic_or spkr_or quin_or
  $dm $MIC $(or $m0 $2) >/dev/null; $dm $SPKR $(or $s0 $3) >/dev/null; $dm $QUIN $(or $q0 $4) >/dev/null
  if play; then r=PLAYS; else r=-; fi
  echo "$1: $r  (mic=$($dm $MIC) spkr=$($dm $SPKR) quin=$($dm $QUIN))"
  $dm $MIC $m0 >/dev/null; $dm $SPKR $s0 >/dev/null; $dm $QUIN $q0 >/dev/null
}
try none 0 0 0
try spkr-sec 0 0x0004004e 0
try spkr-sec-noWSsel 0 0x0000000e 0
try mic-factory+spkr-sec 0x02020002 0x0004004e 0
try quin 0 0 0x1
try mic-all 0x02a20002 0 0
try mic+spkr+quin 0x02a20002 0x0004004e 0x1
amixer -q -c 0 cset name='QUAT_MI2S_RX Audio Mixer MultiMedia1' 0
