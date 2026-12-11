<#
.SYNOPSIS
    Mission 15 Capstone Chaos Engineering Injector ("The Leonida Reserve Heist").
.DESCRIPTION
    Deliberately introduces 7 realistic enterprise misconfigurations inside an isolated
    ad.leonida.vc sandbox lab for learners to hunt down and fix using Desktop GUI, WAC Web,
    and PowerShell / DTrace / PktMon diagnostics!
#>
[CmdletBinding(SupportsShouldProcess = $true, ConfirmImpact = 'High')]
param(
    [switch]$IConfirmThisIsAnIsolatedLab
)

$ErrorActionPreference = 'Stop'

if (-not $IConfirmThisIsAnIsolatedLab) {
    throw 'SAFETY BLOCK: Re-run with -IConfirmThisIsAnIsolatedLab ONLY inside your isolated ad.leonida.vc lab VM!'
}

if ((Get-ADDomain).DNSRoot -ne 'ad.leonida.vc') {
    throw 'SAFETY BLOCK: Domain is not ad.leonida.vc. Refusing to inject chaos faults.'
}

Write-Warning '🚓 [LEONIDA CHAOS INJECTOR] Triggering 7-Star Syndicate Outage Drill...'

# Fault 1: Corrupt DNS A record for Only Raw Portal
Remove-DnsServerResourceRecord -ZoneName 'ad.leonida.vc' -RRType 'A' -Name 'portal' -Force -ErrorAction SilentlyContinue
Add-DnsServerResourceRecordA -ZoneName 'ad.leonida.vc' -Name 'portal' -IPv4Address '10.60.10.254'

# Fault 2: Stop & disable Windows Time (W32Time) causing NTP sync failure
Stop-Service -Name 'W32Time' -Force
Set-Service -Name 'W32Time' -StartupType Disabled

# Fault 3: Disable Boobie Ike's executive account during a midnight real-estate closing
Disable-ADAccount -Identity 'b.ike'

# Fault 4: Block SMB over QUIC UDP/443 inbound traffic via rogue firewall rule
Remove-NetFirewallRule -DisplayName 'CHAOS-Block-QUIC-443' -ErrorAction SilentlyContinue
New-NetFirewallRule -DisplayName 'CHAOS-Block-QUIC-443' -Direction Inbound -Protocol UDP -LocalPort 443 -Action Block | Out-Null

# Fault 5: Unlink Vice City baseline GPO if present
$GpoName = 'GPO-ViceCity-Baseline'
if (Get-GPO -Name $GpoName -ErrorAction SilentlyContinue) {
    Set-GPLink -Name $GpoName -Target 'OU=ViceCity,DC=ad,DC=leonida,DC=vc' -LinkEnabled No | Out-Null
}

# Fault 6: Pause OpenSSH Server (sshd) blocking Jason Duval's remote SSH administration
Stop-Service -Name 'sshd' -Force -ErrorAction SilentlyContinue

# Fault 7: Shrink Real Dimez FSRM quota or plant marker registry key for ProcMon investigation
New-Item -Path 'HKLM:\SOFTWARE\LeonidaChaos' -Force | Out-Null
Set-ItemProperty -Path 'HKLM:\SOFTWARE\LeonidaChaos' -Name 'VaultLockdownActive' -Value 1

Write-Host '🔥 7 Faults Injected! Run .\Test-LeonidaHealth.ps1 to view symptoms and start triaging!' -ForegroundColor Magenta
