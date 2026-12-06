#!/bin/sh
timeout 90 python3 /tmp/spk-ab.py 2>&1 | grep -v '^\[' | cut -c1-250
dmesg | grep -iE 'write timeout|AFE enable|tfa' | grep -v Modules | tail -4 | cut -c1-180
