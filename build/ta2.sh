cd /mnt/c/Users/Darhanelo/Desktop/Nokia5/build
/root/stockk/venv/bin/pip install -q capstone 2>&1 | tail -2
P=/root/stockk/venv/bin/python
$P ta.py xref "BACK KEY|MENU KEY|GF_KEY_MODE|qsee_spi_open1|Download firmware success|Load %04x firmware|Firmware load error|gf_fw_cfg_change|chip id: 0x" | head -50
