# root: (re)apply the camera test overlay with the receiver; no persistence
sync
if lsmod | grep -q ^nd1_camov; then rmmod nd1_camov && echo "old overlay removed"; sleep 2; fi
rmmod nd1_s5k4h8 2>/dev/null
timeout 60 sh /root/camera/probe.sh | grep -vE "memory leak"
sleep 3
echo "-- media"; ls /dev/media* /dev/video* 2>/dev/null | tr '\n' ' '; echo
for m in /dev/media*; do media-ctl -d $m -p 2>/dev/null | grep -E "model|entity [0-9]+: (s5k|msm_csiphy0|msm_csid0|msm_ispif0|msm_vfe0_rdi0|msm_vfe0_video0)|-> .*ENABLED" | head -30; done
dmesg | grep -iE "camss|iommu|vdda|s5k4h8" | grep -v "memory leak" | cut -c1-170 | tail -12
