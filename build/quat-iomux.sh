#!/bin/sh
# Experiment: factory msm8952 code ORs 0x02020002 into the mic iomux for quaternary MI2S; mainline sets only 0x00020002.
dm="python3 /tmp/devmem.py"
echo "mic=$($dm 0x0c051000) spkr=$($dm 0x0c051004)"
t() {
  amixer -q -c 0 cset name='PRI_MI2S_RX Audio Mixer MultiMedia1' 0; amixer -q -c 0 cset name='QUAT_MI2S_RX Audio Mixer MultiMedia1' 1
  if timeout 20 aplay -D hw:0,0 -c 2 -r 48000 -f S16_LE -d 1 /dev/zero >/dev/null 2>&1; then echo "$1: PLAYS"; else echo "$1: timeout"; fi
  amixer -q -c 0 cset name='QUAT_MI2S_RX Audio Mixer MultiMedia1' 0
}
t baseline
o=$($dm 0x0c051000); $dm 0x0c051000 $(printf '0x%08x' $(( o | 0x02020002 ))); echo "mic now $($dm 0x0c051000)"; t with-factory-bits
echo "mic after=$($dm 0x0c051000)"
dmesg | grep -E 'write timeout|q6afe|AFE' | tail -4 | cut -c16-200
