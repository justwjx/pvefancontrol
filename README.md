# PVE Deterministic Fan Controller (v1.0.0)

A production-grade, deterministic fan control daemon designed for **ASRock X570** motherboards running **Proxmox VE**.

## Features
- **Drift-Proof:** Dynamically locates `nct6775` chip (fixes hwmon path drift).
- **Hardened Failsafe:** Forces 100% fan speed on any error, signal, or service stop.
- **BIOS Override:** Aggressively maintains Manual PWM mode.

## Installation

1. **Prepare Drivers:**
   Edit `/etc/default/grub`:
   \`GRUB_CMDLINE_LINUX_DEFAULT="... acpi_enforce_resources=lax"\`
   Run \`update-grub\` and reboot.

2. **Deploy:**
   \`\`\`bash
   cp src/pve_fan_control.py /usr/local/bin/
   chmod +x /usr/local/bin/pve_fan_control.py
   cp systemd/pve-fanctrl.service /etc/systemd/system/
   systemctl daemon-reload
   systemctl enable --now pve-fanctrl
   \`\`\`

## Safety
See [ADR-0001](docs/ADR-0001.md) for architectural decisions.
