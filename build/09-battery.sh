#!/bin/bash
d=/root/stockdt/stock-03.dts
grep -nE 'float-voltage|vfloat|max-voltage-uv|fastchg-current|usbin-aicl|battery-type|qcom,nom-batt-capacity|chg-capacity|usb-id|qcom,usbid-gpio|extcon' $d | head -40
for f in /root/stockdt/stock-03.dts; do grep -nE 'qcom,(max-voltage-uv|nom-batt-capacity-mah|fg-profile-data)|qcom,battery-type' $f | head; done
