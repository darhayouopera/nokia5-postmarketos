#!/bin/sh
echo "sd-lines on phone: $(find /proc/device-tree -path '*dai@16/qcom,sd-lines' | head -1 | xargs hexdump -e '4/1 "%02x" " "' 2>/dev/null) | quat: $(find /proc/device-tree -path '*dais/dai@22*/qcom,sd-lines' | xargs -r hexdump -e '4/1 "%02x" " "')"
find /proc/device-tree -path '*dais/dai@*' -name reg | while read f; do echo "$(dirname $f | sed 's#.*/##')=$(hexdump -e '4/1 "%02x"' $f)"; done | tr '\n' ' '; echo
dmesg | grep -iE 'q6core|adsp.*version' | tail -3
amixer -q -c 0 cset name='PRI_MI2S_RX Audio Mixer MultiMedia1' 0; amixer -q -c 0 cset name='QUAT_MI2S_RX Audio Mixer MultiMedia1' 1
s=$(date +%s%N); timeout 40 aplay -D hw:0,0 -c 2 -r 48000 -f S16_LE --buffer-time=1000000 --period-time=250000 -d 4 /dev/zero > /tmp/aplay.log 2>&1 & p=$!
for i in 1 2 3 4 5; do sleep 0.5; echo "$(grep -E '^state|hw_ptr|appl_ptr' /proc/asound/card0/pcm0p/sub0/status | tr -s ' ' | tr '\n' ' ')"; done
wait $p; echo "rc=$? took $(( ($(date +%s%N)-s)/1000000 )) ms $(tail -1 /tmp/aplay.log)"
amixer -q -c 0 cset name='QUAT_MI2S_RX Audio Mixer MultiMedia1' 0
