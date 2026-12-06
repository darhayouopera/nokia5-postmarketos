# root: pipe.sh front|rear [width height]: route sensor -> csiphy -> csid -> ispif0 -> vfe0 rdi0, one raw format everywhere
M=/dev/media0
case ${1:-front} in
  front) NAME=s5k4h8; N=0; W=${2:-1632}; H=${3:-1224};;
  rear)  NAME=imx258; N=1; W=${2:-2104}; H=${3:-1560};;
  *) echo "front or rear"; exit 2;;
esac
S=$(media-ctl -d $M -p | sed -n "s/^- entity [0-9]*: \($NAME [0-9]*-00[0-9a-f]*\).*/\1/p")
[ -n "$S" ] || { echo "sensor $NAME not found"; exit 1; }
# the colour order is whatever the sensor reports (it depends on the flip settings)
B=$(media-ctl -d $M --get-v4l2 "\"$S\":0" | sed -n 's/.*fmt:\(S[RGB]*10\)_1X10.*/\1/p' | head -1)
[ -n "$B" ] || { echo "no colour order from $S"; exit 1; }
media-ctl -d $M -r
media-ctl -d $M -l "\"msm_csiphy$N\":1->\"msm_csid$N\":0[1],\"msm_csid$N\":1->\"msm_ispif0\":0[1],\"msm_ispif0\":1->\"msm_vfe0_rdi0\":0[1]" || exit 1
f="fmt:${B}_1X10/${W}x${H} field:none"
media-ctl -d $M -V "\"$S\":0[$f],\"msm_csiphy$N\":0[$f],\"msm_csid$N\":0[$f],\"msm_ispif0\":0[$f],\"msm_vfe0_rdi0\":0[$f]" || exit 1
case $B in SGRBG10) P=pgAA;; SRGGB10) P=pRAA;; SBGGR10) P=pBAA;; SGBRG10) P=pGAA;; esac
v4l2-ctl -d /dev/video0 --set-fmt-video=width=$W,height=$H,pixelformat=$P >/dev/null
