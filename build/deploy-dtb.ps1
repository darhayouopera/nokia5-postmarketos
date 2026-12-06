# Install build\msm8937-nokia-nd1.dtb on the phone (previous one kept as .prev), reboot and wait for SSH.
$o = @('-i', "$HOME\.ssh\nokia5_ed25519", '-o', 'IdentitiesOnly=yes', '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=5')
$f = "$PSScriptRoot\msm8937-nokia-nd1.dtb"
scp @o $f user@172.16.42.1:/tmp/nd1.dtb
if ($LASTEXITCODE) { throw 'copy failed' }
$h = (Get-FileHash $f).Hash.ToLower()
$r = ssh @o user@172.16.42.1 "set -e; sudo -n cp /boot/msm8937-nokia-nd1.dtb /boot/msm8937-nokia-nd1.dtb.prev; sudo -n cp /tmp/nd1.dtb /boot/msm8937-nokia-nd1.dtb; sync; sha256sum /boot/msm8937-nokia-nd1.dtb"
if ("$r" -notmatch $h) { throw "verify failed: $r" }
ssh @o user@172.16.42.1 "sudo -n systemctl reboot" 2>&1
Start-Sleep 20
$end = (Get-Date).AddSeconds(150)
while ((Get-Date) -lt $end) { if ("$(ssh @o user@172.16.42.1 'echo UP' 2>&1)" -match 'UP') { "back up {0:HH:mm:ss}" -f (Get-Date); return }; Start-Sleep 5 }
throw 'phone did not come back'
