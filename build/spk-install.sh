#!/bin/sh
set -e
k=$(uname -r)
cp /tmp/snd-soc-tfa989x.ko /lib/modules/$k/updates/
depmod $k
modinfo -n snd-soc-tfa989x
