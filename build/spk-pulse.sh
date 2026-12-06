#!/bin/sh
# Play a quiet-ish tone through the active session's PulseAudio and listen with the secondary microphone.
u=greetd; id=$(id -u $u); P="sudo -u $u env XDG_RUNTIME_DIR=/run/user/$id"
alsaucm -c nokia-nd1 set _verb HiFi set _enadev Mic2 2>/dev/null
$P pactl set-sink-volume @DEFAULT_SINK@ 60%
amixer -c 0 cget name='QUAT_MI2S_RX Audio Mixer MultiMedia1' | tail -1
arecord -q -D plughw:0,1 -f S16_LE -r 48000 -c 1 -t wav -d 5 /tmp/pa.wav & r=$!
sleep 1; cp /tmp/tone48.wav /tmp/tone-pa.wav; chmod 644 /tmp/tone-pa.wav
$P timeout 15 paplay /tmp/tone-pa.wav; echo "paplay rc=$?"
wait $r
python3 -I - <<'EOF'
import wave, struct, math
w = wave.open('/tmp/pa.wav'); R = w.getframerate(); d = w.readframes(w.getnframes())
x = struct.unpack('<%dh' % (len(d)//2), d)
s = R//4
print('rms per 0.25s:', ' '.join('%d' % math.sqrt(sum(v*v for v in x[i:i+s])/s - (sum(x[i:i+s])/s)**2) for i in range(0, len(x)-s+1, s)))
EOF
rm -f /tmp/pa.wav /tmp/tone-pa.wav
