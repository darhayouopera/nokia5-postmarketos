#!/usr/bin/env python3
"""Russian UI for Firefox ESR: Mozilla language pack through a system policy. Run on the phone as root."""
import json, os, re, urllib.request
v = re.search(r'^Version=(.+)$', open('/usr/lib/firefox-esr/application.ini').read(), re.M).group(1)
url = f'https://releases.mozilla.org/pub/firefox/releases/{v}esr/linux-aarch64/xpi/ru.xpi'
urllib.request.urlopen(urllib.request.Request(url, method='HEAD'), timeout=30)
d = json.load(open('/usr/lib/firefox-esr/distribution/policies.json'))
p = d['policies']
p['RequestedLocales'] = ['ru', 'en-US']
p.setdefault('ExtensionSettings', {})['langpack-ru@firefox.mozilla.org'] = {
    'installation_mode': 'normal_installed', 'install_url': url}
os.makedirs('/etc/firefox/policies', exist_ok=True)
json.dump(d, open('/etc/firefox/policies/policies.json', 'w'), indent=2, ensure_ascii=False)
print('FF-OK', url)
