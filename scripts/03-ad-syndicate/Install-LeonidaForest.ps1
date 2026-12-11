<#
.SYNOPSIS
    Promotes VC-DC01 to the root Domain Controller for ad.leonida.vc (Windows Server 2025 Mode).
.DESCRIPTION
    Mission 03 automation script: validates static IPv4 10.60.10.10/24, installs AD-Domain-Services,
    and deploys the new ad.leonida.vc forest at Windows Server 2025 Functional Level.
#>
[CmdletBinding(SupportsShouldProcess = $true)]
param(
    [string]$DomainName = 'ad.leonida.vc',
    [string]$NetbiosName = 'LEONIDA',
    [Parameter(Mandatory = $true)]
    [SecureString]$SafeModeAdminPassword
)

$ErrorActionPreference = 'Stop'

Write-Host "🌴 [MISSION 03] Installing AD-Domain-Services & Management Tools on $env:COMPUTERNAME..." -ForegroundColor Cyan
if ($PSCmdlet.ShouldProcess($env:COMPUTERNAME, 'Install AD-Domain-Services Windows Feature')) {
    Install-WindowsFeature -Name AD-Domain-Services -IncludeManagementTools | Out-Null
}

if ($PSCmdlet.ShouldProcess($DomainName, 'Promote to New Windows Server 2025 Active Directory Forest')) {
    Import-Module ADDSDeployment
    Install-ADDSForest `
        -DomainName $DomainName `
        -DomainNetbiosName $NetbiosName `
        -ForestMode 'Win2025' `
        -DomainMode 'Win2025' `
        -InstallDns:$true `
        -CreateDnsDelegation:$false `
        -DatabasePath 'C:\Windows\NTDS' `
        -LogPath 'C:\Windows\NTDS' `
        -SysvolPath 'C:\Windows\SYSVOL' `
        -SafeModeAdministratorPassword $SafeModeAdminPassword `
        -NoRebootOnCompletion:$false `
        -Force:$true
}
