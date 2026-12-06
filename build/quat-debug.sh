#!/bin/sh
mountpoint -q /sys/kernel/debug || mount -t debugfs d /sys/kernel/debug
c=/sys/kernel/debug/dynamic_debug/control
for m in snd_q6afe snd_q6afe_dai snd_q6asm_dai snd_q6routing snd_soc_apq8016_sbc snd_q6asm q6afe q6afe_dai q6asm_dai q6routing; do echo "module $m +p" > $c 2>/dev/null; done
echo "dyndbg lines on: $(grep -c '=p' $c)"; lsmod | grep -E 'q6|apq8016' | awk '{print $1}' | tr '\n' ' '; echo
run() { # $1 = PRI or QUAT
  amixer -q -c 0 cset name='PRI_MI2S_RX Audio Mixer MultiMedia1' 0; amixer -q -c 0 cset name='QUAT_MI2S_RX Audio Mixer MultiMedia1' 0
  amixer -q -c 0 cset name="$1_MI2S_RX Audio Mixer MultiMedia1" 1
  dmesg -C
  timeout 30 aplay -D plughw:0,0 /tmp/tone48.wav > /tmp/aplay.log 2>&1 & p=$!
  sleep 0.7; echo "== $1 at 0.7s: $(grep -E 'state|hw_ptr' /proc/asound/card0/pcm0p/sub0/status | tr '\n' ' ')"
  s=$(date +%s); wait $p; echo "rc=$? ended after +$(( $(date +%s)-s ))s: $(tail -1 /tmp/aplay.log)"
  dmesg | grep -v 'Modules' | cut -c16-200 | tail -14
  grep -E 'quat|pri_mi2s|ibit|QUAD|bclk' /sys/kernel/debug/clk/clk_summary | head -6
  amixer -q -c 0 cset name="$1_MI2S_RX Audio Mixer MultiMedia1" 0
}
run PRI
run QUAT
