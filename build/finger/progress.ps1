Write-Host "Сбор образцов. own = свой палец, other = другой. Закрыть окно можно в любой момент."
$cmd = "sudo journalctl -f -u nd1collect -n 200 -o cat | grep --line-buffered -E 'own|other|done|rror'"
ssh -i "$HOME/.ssh/nokia5_ed25519" user@192.168.1.186 $cmd
