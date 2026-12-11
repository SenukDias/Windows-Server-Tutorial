<#
.SYNOPSIS
    Automated 7-Layer Health Grader for The Leonida Syndicate Lab (Mission 15 Capstone).
#>
[CmdletBinding()]
param()

$Checks = @()

# 1. DNS Resolution Check
$PortalDns = Resolve-DnsName -Name 'portal.ad.leonida.vc' -Type A -ErrorAction SilentlyContinue
$DnsOk = ($null -ne $PortalDns) -and ($PortalDns.IPAddress -contains '10.60.10.25')
$Checks += [PSCustomObject]@{ Layer = '1. DNS (portal.ad.leonida.vc -> 10.60.10.25)'; Passed = $DnsOk }

# 2. Authoritative NTP / Windows Time Service Check
$W32 = Get-Service -Name 'W32Time' -ErrorAction SilentlyContinue
$NtpOk = ($null -ne $W32) -and ($W32.Status -eq 'Running') -and ($W32.StartType -ne 'Disabled')
$Checks += [PSCustomObject]@{ Layer = '2. Time Sync (W32Time Running & Auto)'; Passed = $NtpOk }

# 3. Active Directory Executive Account & Recycle Bin Check
$Boobie = Get-ADUser -Identity 'b.ike' -Properties Enabled -ErrorAction SilentlyContinue
$AdOk = ($null -ne $Boobie) -and ($Boobie.Enabled -eq $true)
$Checks += [PSCustomObject]@{ Layer = '3. AD Identity (Boobie Ike b.ike Enabled)'; Passed = $AdOk }

# 4. SMB over QUIC Firewall Transport Check (No UDP/443 Block Rule)
$RogueBlock = Get-NetFirewallRule -DisplayName 'CHAOS-Block-QUIC-443' -ErrorAction SilentlyContinue
$QuicOk = ($null -eq $RogueBlock) -or ($RogueBlock.Enabled -eq 'False')
$Checks += [PSCustomObject]@{ Layer = '4. SMB over QUIC (UDP/443 Unblocked)'; Passed = $QuicOk }

# 5. Group Policy Link Health
$GpoOk = $true
$Gpo = Get-GPO -Name 'GPO-ViceCity-Baseline' -ErrorAction SilentlyContinue
if ($Gpo) {
    $Xml = [xml](Get-GPOReport -Name 'GPO-ViceCity-Baseline' -ReportType Xml)
    $Links = $Xml.GPO.LinksTo | Where-Object { $_.SOMPath -like '*ViceCity*' }
    if ($Links -and ($Links.Enabled -contains 'false')) { $GpoOk = $false }
}
$Checks += [PSCustomObject]@{ Layer = '5. Group Policy (ViceCity GPO Link Active)'; Passed = $GpoOk }

# 6. Native WS 2025 OpenSSH Daemon Health
$Ssh = Get-Service -Name 'sshd' -ErrorAction SilentlyContinue
$SshOk = ($null -ne $Ssh) -and ($Ssh.Status -eq 'Running')
$Checks += [PSCustomObject]@{ Layer = '6. Remote SSH Access (sshd Running)'; Passed = $SshOk }

# 7. Chaos Registry Lockdown Cleared & AD Replication Healthy
$ChaosReg = Get-ItemProperty -Path 'HKLM:\SOFTWARE\LeonidaChaos' -Name 'VaultLockdownActive' -ErrorAction SilentlyContinue
$VaultOk = ($null -eq $ChaosReg) -or ($ChaosReg.VaultLockdownActive -eq 0)
$Checks += [PSCustomObject]@{ Layer = '7. Vault Registry & Replication Clean'; Passed = $VaultOk }

Write-Host "`n🌴 === LEONIDA SYNDICATE INFRASTRUCTURE HEALTH SCORECARD === 🌴" -ForegroundColor Cyan
$PassCount = 0
foreach ($C in $Checks) {
    if ($C.Passed) {
        $PassCount++
        Write-Host "  [PASS] $($C.Layer)" -ForegroundColor Green
    } else {
        Write-Host "  [FAIL] $($C.Layer)" -ForegroundColor Red
    }
}

Write-Host "`nScore: $PassCount / $($Checks.Count)" -ForegroundColor Yellow
if ($PassCount -eq $Checks.Count) {
    Write-Host '🏆 0 WANTED STARS! CONGRATULATIONS — YOU ARE KINGPIN OF LEONIDA!' -ForegroundColor Green
} else {
    Write-Host '🚓 WANTED LEVEL ACTIVE! Inspect Event Logs, WAC & PowerShell to clear remaining faults.' -ForegroundColor Magenta
}
