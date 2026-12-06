#!/bin/bash
# Compare the running kernel's config with the one used to build the module.
cd /root/src/linux
zcat /mnt/c/Users/Darhanelo/Desktop/Nokia5/build/phone-config.gz > /root/nd1/phone.config
diff <(grep -E '^CONFIG_|is not set' /root/nd1/phone.config | sort) <(grep -E '^CONFIG_|is not set' .config | sort) | head -60
echo "--- struct size sources"
grep -E '^CONFIG_(DEBUG_INFO_BTF_MODULES|DEBUG_INFO_BTF|BPF|FTRACE|DYNAMIC_FTRACE|MODULE_|CFI|RUST|SHADOW_CALL|KALLSYMS|TREE_SRCU|KPROBES|STATIC_CALL|PRINTK_INDEX|LIVEPATCH)' /root/nd1/phone.config | head -40
