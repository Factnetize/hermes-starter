<#
.SYNOPSIS
  Read-only check of the five Hermes local-mode safety settings (Windows).
.DESCRIPTION
  Runs 'hermes config get' and reads the Hermes .env. Changes nothing.
  Guide: https://factnetize.com/2026/10/26/hermes-local-mode-security/
.EXAMPLE
  powershell -ExecutionPolicy Bypass -File .\check-security.ps1
  (Bypass applies to this one run only; it does not change your system setting.)
#>
$envFile = Join-Path $env:LOCALAPPDATA 'hermes\.env'

function Get-Cfg($key) { (& hermes config get $key 2>&1 | Out-String).Trim() }

$mode = Get-Cfg 'approvals.mode'
"1. approvals.mode = $mode  ->  " + $(if ($mode -match 'smart|manual') { 'OK' } else { 'CHECK (want smart or manual)' })

foreach ($k in 'approvals.cron_mode','approvals.single_query_mode','approvals.unattended_mode') {
  $v = Get-Cfg $k
  "2. $k = $v  ->  " + $(if ($v -match 'deny') { 'OK' } else { 'CHECK (want deny)' })
}

"3. YOLO and command_allowlist: check the YOLO toggle in the status bar, then run: hermes config edit"

if (Test-Path $envFile) {
  $root = Select-String -Path $envFile -Pattern 'HERMES_WRITE_SAFE_ROOT' | Where-Object { $_.Line -notmatch '^\s*#' }
  "4. HERMES_WRITE_SAFE_ROOT  ->  " + $(if ($root) { 'OK (set)' } else { 'CHECK (not set)' })
  if (-not $root) {
    "   Not set means the agent's file tools may write anywhere your account can. To limit them, name your project folder and the Hermes folder, separated by a semicolon, then restart Hermes:"
    "   hermes config set HERMES_WRITE_SAFE_ROOT `"C:\Users\<you>\projects\my-project;C:\Users\<you>\AppData\Local\hermes`""
  }
  $open = Select-String -Path $envFile -Pattern 'GATEWAY_ALLOW_ALL_USERS\s*=\s*true' | Where-Object { $_.Line -notmatch '^\s*#' }
  $users = Select-String -Path $envFile -Pattern 'ALLOWED_USERS' | Where-Object { $_.Line -notmatch '^\s*#' }
  "5. GATEWAY_ALLOW_ALL_USERS  ->  " + $(if ($open) { 'CHECK (anyone can message your bot)' } else { 'OK (not set to true)' })
  "5. *_ALLOWED_USERS         ->  " + $(if ($users) { 'present (check it is only your ID)' } else { 'none (fine if you use no chat app)' })
} else {
  "4/5. No .env found at $envFile"
}
