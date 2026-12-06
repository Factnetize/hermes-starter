#!/usr/bin/env bash
# Read-only check of the five Hermes local-mode safety settings (Linux/macOS).
# Changes nothing. Guide: https://factnetize.com/2026/10/26/hermes-local-mode-security/
# Run: bash check-security.sh
envfile="$HOME/.hermes/.env"

mode=$(hermes config get approvals.mode 2>&1)
case "$mode" in *smart*|*manual*) r=OK;; *) r="CHECK (want smart or manual)";; esac
echo "1. approvals.mode = $mode -> $r"

for k in approvals.cron_mode approvals.single_query_mode approvals.unattended_mode; do
  v=$(hermes config get "$k" 2>&1)
  case "$v" in *deny*) r=OK;; *) r="CHECK (want deny)";; esac
  echo "2. $k = $v -> $r"
done

echo "3. YOLO and command_allowlist: make sure no session shows a red YOLO warning, then run: hermes config edit"

if [ -f "$envfile" ]; then
  if grep -v '^\s*#' "$envfile" | grep -q HERMES_WRITE_SAFE_ROOT; then echo "4. HERMES_WRITE_SAFE_ROOT -> OK"; else echo "4. HERMES_WRITE_SAFE_ROOT -> CHECK (not set)"; fi
  if grep -v '^\s*#' "$envfile" | grep -Eq 'GATEWAY_ALLOW_ALL_USERS\s*=\s*true'; then echo "5. GATEWAY_ALLOW_ALL_USERS -> CHECK (anyone can message your bot)"; else echo "5. GATEWAY_ALLOW_ALL_USERS -> OK (not set to true)"; fi
  grep -v '^\s*#' "$envfile" | grep ALLOWED_USERS >/dev/null && echo "5. *_ALLOWED_USERS -> present (check it is only your ID)" || echo "5. *_ALLOWED_USERS -> none (fine if you use no chat app)"
else
  echo "4/5. No .env found at $envfile"
fi
