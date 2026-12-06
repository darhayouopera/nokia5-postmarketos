#!/bin/sh
# Nokia 5: faster replacement for the stock Megapixels post-processing (about 12 s instead of 31 s for
# 13 MP). Lighter colour interpolation (PPG instead of AHD), no extra sharpening, JPEG quality 90.
# Arguments: burst directory, target name without extension, 1 to keep the raw .dng
# To undo: delete this file.
set -e
[ "$#" -eq 3 ] || { echo "usage: $0 burst-dir target save-dng"; exit 2; }
B=$1; T=$2; KEEP=$3
export PATH="$PATH:/usr/sbin"
if [ -f "$B/1.jpg" ]; then
	cp "$B/1.jpg" "$T.jpg"
else
	dcraw_emu +M -o 1 -q 2 -Z "$B/1.ppm" "$B/1.dng" >/dev/null
	python3 -I -c 'import sys, gi
gi.require_version("GdkPixbuf", "2.0")
from gi.repository import GdkPixbuf
GdkPixbuf.Pixbuf.new_from_file(sys.argv[1]).savev(sys.argv[2], "jpeg", ["quality"], ["90"])' "$B/1.ppm" "$T.jpg"
	exiftool -tagsFromFile "$B/1.dng" -Make -Model -DateTimeOriginal -CreateDate -ExposureTime -ISO \
		-Software=Megapixels -overwrite_original "$T.jpg" >/dev/null 2>&1 || true
	[ "$KEEP" -eq 0 ] || cp "$B/1.dng" "$T.dng"
fi
rm -rf "$B"
echo "$T.jpg"
