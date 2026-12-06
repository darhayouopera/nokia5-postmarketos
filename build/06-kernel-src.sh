#!/bin/bash
# Fetch the exact kernel sources the image was built from and survey similar boards.
P=/root/.local/var/pmbootstrap/cache_git/pmaports
A=$(find $P/device -name APKBUILD -path '*linux-postmarketos-qcom-msm89x7*')
echo "$A"; grep -E '^(pkgver|pkgrel|_tag|_commit|_config|source)|github|\.tar' "$A" | head -20
mkdir -p /root/src && cd /root/src
if [ ! -d linux ]; then
  ver=$(grep -E '^pkgver=' "$A" | cut -d= -f2)
  git clone -q --depth 1 --branch msm89x7/$ver https://github.com/msm89x7-mainline/linux.git linux
fi
cd linux; git log -1 --format="%h %cd %s"
cd arch/arm64/boot/dts/qcom
echo "--- msm8937 boards and PMICs"
for f in msm8937-*.dts; do echo "$f: $(grep -E '#include' $f | grep -oE '(pm[a-z0-9]+)\.dtsi' | tr '\n' ' ') lines=$(wc -l < $f)"; done
echo "--- stock D1 summary"
d=/root/stockdt/stock-03.dts
grep -oE 'qcom,mdss_dsi_[a-z0-9_]+_(video|cmd)' $d | sort | uniq -c | head -20
grep -nE 'compatible = "(synaptics|focaltech|goodix|ilitek|himax|novatek|fts|nt3)[^"]*"' $d | head
grep -nE 'compatible = "[^"]*(pmi89|pm89)[^"]*charger|qcom,qpnp-smbcharger|qcom,qpnp-fg|qcom,qpnp-linear' $d | head
