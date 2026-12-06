# Deploy build\msm8937-nokia-nd1.dtb (and optionally the touch module), regenerate initramfs, verify, reboot, wait.
param([switch]$Module)
$o=@('-i',"$HOME\.ssh\nokia5_ed25519",'-o','IdentitiesOnly=yes','-o','BatchMode=yes','-o','ConnectTimeout=6','-o','ServerAliveInterval=10')
$b=$PSScriptRoot
function Find-Phone([int]$sec) { $end=(Get-Date).AddSeconds($sec); do { foreach($x in '192.168.1.186','172.16.42.1'){ if ("$(ssh @o user@$x 'echo UP' 2>&1)" -match 'UP'){ return $x } }; Start-Sleep 5 } while ((Get-Date) -lt $end); return $null }
$h = Find-Phone 60; if (-not $h) { throw 'phone unreachable' }
scp @o "$b\msm8937-nokia-nd1.dtb" user@${h}:/tmp/
if ($Module) { scp @o "$b\novatek-nvt-ts.ko" user@${h}:/tmp/ }
$s = @'
set -e
if [ -f /tmp/novatek-nvt-ts.ko ]; then k=$(uname -r); cp /tmp/novatek-nvt-ts.ko /lib/modules/$k/updates/; depmod $k; rm /tmp/novatek-nvt-ts.ko; fi
cp /boot/msm8937-nokia-nd1.dtb /root/nd1-boot-backup/msm8937-nokia-nd1.last-good.dtb
cp /boot/initramfs /root/nd1-boot-backup/initramfs.last-good
cp /tmp/msm8937-nokia-nd1.dtb /boot/dtbs/qcom/; cp /tmp/msm8937-nokia-nd1.dtb /boot/
mkinitfs >/tmp/mkinitfs.log 2>&1 || { tail -15 /tmp/mkinitfs.log; cp /root/nd1-boot-backup/initramfs.last-good /boot/initramfs; exit 1; }
cmp /boot/msm8937-nokia-nd1.dtb /tmp/msm8937-nokia-nd1.dtb
grep -q lk2nd.pass-simplefb /boot/extlinux/extlinux.conf; grep -q pmos_root_uuid /boot/extlinux/extlinux.conf
sync; echo BOOT-OK
'@ -replace "`r",''
$b64=[Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($s))
$r = ssh @o user@$h "echo $b64 | base64 -d | sudo -n sh 2>&1"
$r
if ("$r" -notmatch 'BOOT-OK') { throw 'boot files not verified; NOT rebooting' }
ssh @o user@$h "sudo -n systemctl reboot" 2>&1
Start-Sleep 35
$h = Find-Phone 220
"back: $h"
if ($h) { Start-Sleep 25 }
