#!/usr/bin/env bash
# Step 2: create a sudo user with your SSH key, enable the firewall, add 2 GB swap.
# Edit USERNAME and PUBKEY first. Run as root: bash 02-user-and-firewall.sh
# Guide: https://factnetize.com/2026/11/24/hermes-agent-vps-setup-ubuntu-24-04/
set -euo pipefail
USERNAME="youruser"
PUBKEY="YOUR_PUBLIC_KEY"
[ "$USERNAME" = "youruser" ] && { echo "Edit USERNAME first"; exit 1; }
[ "$PUBKEY" = "YOUR_PUBLIC_KEY" ] && { echo "Edit PUBKEY first"; exit 1; }

adduser --disabled-password --gecos "" "$USERNAME"
usermod -aG sudo "$USERNAME"
install -d -m 700 -o "$USERNAME" -g "$USERNAME" "/home/$USERNAME/.ssh"
echo "$PUBKEY" > "/home/$USERNAME/.ssh/authorized_keys"
chown "$USERNAME:$USERNAME" "/home/$USERNAME/.ssh/authorized_keys"
chmod 600 "/home/$USERNAME/.ssh/authorized_keys"
ufw allow OpenSSH && ufw --force enable
fallocate -l 2G /swapfile && chmod 600 /swapfile && mkswap /swapfile && swapon /swapfile
echo '/swapfile none swap sw 0 0' >> /etc/fstab
echo "Done. Set the password for sudo: passwd $USERNAME"
