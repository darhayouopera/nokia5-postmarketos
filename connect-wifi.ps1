Write-Host 'Выберите свою сеть стрелками, нажмите Enter и введите пароль Wi-Fi. Выход: Quit / Esc.' -ForegroundColor Yellow
Start-Sleep 3
ssh -t -i "$HOME\.ssh\nokia5_ed25519" -o IdentitiesOnly=yes user@172.16.42.1 "sudo -n nmtui connect"
Read-Host 'Enter - закрыть окно'
