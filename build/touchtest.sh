#!/bin/sh
# Record raw touch events for 40 s and summarise coordinates (struct input_event is 24 bytes on arm64).
timeout 40 cat /dev/input/event3 > /tmp/touch.bin
echo "bytes: $(wc -c < /tmp/touch.bin)"
od -An -v -w24 -tu2 /tmp/touch.bin | awk '$9==3 && $10==53 {x=$11; n++; if(minx==""||x<minx)minx=x; if(x>maxx)maxx=x}
  $9==3 && $10==54 {y=$11; if(miny==""||y<miny)miny=y; if(y>maxy)maxy=y}
  END{printf "x events: %d  x: %s..%s  y: %s..%s\n", n, minx, maxx, miny, maxy}'
dmesg | grep -c 'novatek-nvt-ts.*Error'
