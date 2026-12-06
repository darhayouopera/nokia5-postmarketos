"""Show the sample collection progress live (numbers only)."""
import os, subprocess
print('Сбор образцов. own = свой палец, other = другой. Пока строк нет, ни одно касание не принято.', flush=True)
p = subprocess.Popen(['ssh', '-i', os.path.expanduser('~/.ssh/nokia5_ed25519'), 'user@192.168.1.186',
                      'sudo journalctl -f -n 1 -u nd1collect -o cat'], stdout=subprocess.PIPE)
for line in p.stdout:
    s = line.decode('utf-8', 'replace').rstrip()
    if 'pam_unix' not in s and 'status after' not in s and 'systemd' not in s:
        print(s, flush=True)
print('Связь закрыта')
