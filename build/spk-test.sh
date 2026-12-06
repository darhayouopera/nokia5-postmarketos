#!/bin/sh
# Add the internal-codec speaker path to the UCM profile and measure whether the mics hear it.
U=/usr/share/alsa/ucm2
cp $U/Nokia/nd1/HiFi.conf /root/nd1-boot-backup/HiFi.noSpeaker.conf
sed 's/Motorola G5 Plus/Nokia 5/; s/PM8953 codec/PM8937 codec/' $U/Motorola/potter/HiFi.conf > $U/Nokia/nd1/HiFi.conf
cat $U/codecs/msm8953-wcd/SpeakerEnableSeq.conf
alsaucm -c nokia-nd1 set _verb HiFi set _enadev Speaker && echo UCM-OK
uid=$(id -u user); run() { sudo -u user XDG_RUNTIME_DIR=/run/user/$uid "$@"; }
run pulseaudio -k; sleep 3; run pactl info >/dev/null 2>&1 || run pulseaudio --start; sleep 5
run pactl list cards | grep -E 'HiFi \(|Active' | cut -c1-90
sed 's/Earpiece/Speaker/g; s/earpiece/speaker/g; s/80%/45%/' /tmp/audio-loop.py > /tmp/audio-loop-spk.py
run timeout 60 python3 /tmp/audio-loop-spk.py 2>&1
rm -f /tmp/rec.raw
dmesg | grep -iE 'wcd|q6|spk' | grep -iE 'error|fail|short|ocp' | tail -5
