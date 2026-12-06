# VPS hardening for a Hermes server

Key-only SSH, no root login, firewall, fail2ban and optional encrypted DNS on a fresh Ubuntu 24.04 server, before you install Hermes.

Guide: [Hermes Agent on a VPS: Ubuntu 24.04](https://factnetize.com/2026/11/24/hermes-agent-vps-setup-ubuntu-24-04/).
Tested on: Ubuntu 24.04, Hermes Agent v0.23.0 (one real build, November 2026). Replace every `YOUR_…` and `youruser` first.

## Before you start
1. Get a VPS with Ubuntu 24.04 and the root password from your provider.
2. Run `free -h` and note the RAM. The Hermes gateway alone uses 300 to 570 MB.
3. Keep one root session open until `sudo` works for your new user.

## Steps
1. Create an SSH key on your PC (Windows PowerShell):
   ```
   mkdir $env:USERPROFILE\.ssh
   ssh-keygen -t ed25519 -f $env:USERPROFILE\.ssh\id_ed25519
   ```
2. Put the public key on the server once:
   ```
   ssh root@YOUR_SERVER_IP "umask 077; mkdir -p ~/.ssh; echo 'YOUR_PUBLIC_KEY' >> ~/.ssh/authorized_keys"
   ```
3. Log in as root and run `01-update.sh`, then reboot.
4. Log in as root again and edit the placeholders in `02-user-and-firewall.sh`, then run it.
5. Set the user's password: `passwd youruser`.
6. Copy `jail.d/sshd-local.conf` to `/etc/fail2ban/jail.d/` and run `systemctl enable --now fail2ban`.
7. Copy `sshd_config.d/00-hardening.conf` to `/etc/ssh/sshd_config.d/`.
8. Run `sshd -t`, then `systemctl reload ssh`.
9. Test from your PC in fresh connections:
   ```
   ssh youruser@YOUR_SERVER_IP                              # must work
   ssh root@YOUR_SERVER_IP                                  # must fail: Permission denied (publickey)
   ssh -o PubkeyAuthentication=no youruser@YOUR_SERVER_IP   # must fail as well
   ```
10. Optional: copy `resolved.conf.d/99-quad9-dot.conf` to `/etc/systemd/resolved.conf.d/` and run `sudo systemctl restart systemd-resolved`. Check that outgoing port 853 works first. Some providers rewrite `/etc/resolv.conf` at boot; the article explains the fix and how to test with `getent hosts ubuntu.com`.
11. Install Hermes as your normal user, never as root.

## Why the file is called 00-hardening.conf
Ubuntu 24.04 reads `/etc/ssh/sshd_config.d/*.conf` alphabetically and the first value wins. A provider's `50-cloud-init.conf` may set `PasswordAuthentication yes`, so your file must sort earlier.

## Telegram on a server
Use a second bot (one token per running Hermes), allow only your own user ID, and enable lingering so the gateway survives logout:
```
sudo loginctl enable-linger youruser
hermes gateway status
```
