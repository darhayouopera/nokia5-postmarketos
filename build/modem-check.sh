#!/bin/sh
lsmod | grep -E 'bam_dmux|rpmsg_wwan|qrtr' | awk '{print $1}' | tr '\n' ' '; echo
modprobe qcom_bam_dmux; sleep 3; ip -br link | grep -E 'wwan|rmnet'
apk list -I 2>/dev/null | grep -E 'soc-qcom-modem|msm89x7-modem|qrtr|libqmi|bam' | cut -d' ' -f1 | head
systemctl list-unit-files --no-legend | grep -iE 'modem|qmi|bam|dmux|qrtr|rmtfs'
command -v qrtr-lookup && qrtr-lookup | head -30
ls /sys/class/wwan/ ; journalctl -b --no-pager -u ModemManager | tail -6 | cut -c1-200
systemctl restart ModemManager; sleep 40; mmcli -L; mmcli -m any 2>/dev/null | grep -E 'state|signal|operator|equipment|imei' | grep -v -i imei | head
cat /sys/class/remoteproc/*/state | tr '\n' ' '; dmesg | grep -iE 'crash|fatal' | tail -4 | cut -c1-170
