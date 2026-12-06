#!/usr/bin/env bash
# Step 1 of the Hermes VPS hardening: update the server and install the base tools.
# Run as root on a fresh Ubuntu 24.04: bash 01-update.sh
# Guide: https://factnetize.com/2026/11/24/hermes-agent-vps-setup-ubuntu-24-04/
set -euo pipefail
apt update && apt full-upgrade -y
apt install -y ufw fail2ban unattended-upgrades git curl xz-utils
echo "Done. Reboot now: reboot"
