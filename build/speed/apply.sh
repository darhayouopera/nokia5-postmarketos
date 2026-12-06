# root: apply the speed-ups and test the new photo processing on a copy of the saved raw photo
set -e
python3 -I -c 'import re; d=open("/usr/bin/megapixels","rb").read(); print("app looks for:", sorted(set(x.decode() for x in re.findall(rb"[%\w/.-]*postprocess\.sh", d)))[:6])'
install -d -o user -g user /home/user/.config/megapixels
install -m 755 -o user -g user /tmp/postprocess.sh /home/user/.config/megapixels/postprocess.sh
W=$(su user -c 'mktemp -d /tmp/ppt.XXXXXX'); install -o user -g user /home/user/Pictures/IMG20261205235930.dng $W/1.dng
mkdir -p $W.out; chown user $W.out
s=$(cut -d' ' -f1 /proc/uptime); su user -c "sh /home/user/.config/megapixels/postprocess.sh $W $W.out/test 0"; echo "new processing: $(awk -v a=$s '{printf "%.1f", $1-a}' /proc/uptime) s"
python3 -I -c 'import sys,gi; gi.require_version("GdkPixbuf","2.0"); from gi.repository import GdkPixbuf; f,w,h=GdkPixbuf.Pixbuf.get_file_info(sys.argv[1]); print("result", w, "x", h)' $W.out/test.jpg
rm -rf $W $W.out
# animations off (this user)
u() { su user -s /bin/sh -c "XDG_RUNTIME_DIR=/run/user/10000 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/10000/bus $1"; }
u "gsettings set org.gnome.desktop.interface enable-animations false"; echo "animations: $(u 'gsettings get org.gnome.desktop.interface enable-animations')"
# the camera setup must not hold back the login screen
mkdir -p /etc/systemd/system/nokia-nd1-camera.service.d
printf '# do not delay the login screen while the cameras are set up\n[Service]\nType=simple\n' > /etc/systemd/system/nokia-nd1-camera.service.d/nonblocking.conf
systemctl daemon-reload; systemctl show nokia-nd1-camera -p Type --value
sync
