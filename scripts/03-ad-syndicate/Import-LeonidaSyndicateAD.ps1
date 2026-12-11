<#
.SYNOPSIS
    Provisions the complete GTA VI Leonida OU hierarchy, AGDLP security groups, character users,
    AD Recycle Bin, Reverse DNS Zone, and Fine-Grained Password Policy (PSO) on ad.leonida.vc.
#>
[CmdletBinding(SupportsShouldProcess = $true)]
param(
    [Parameter(Mandatory = $true)]
    [SecureString]$DefaultUserPassword,
    [string]$CsvPath = "$PSScriptRoot\leonida-users.csv"
)

$ErrorActionPreference = 'Stop'
Import-Module ActiveDirectory
Import-Module DnsServer

$Domain   = Get-ADDomain
$RootDN   = $Domain.DistinguishedName
$DnsRoot  = $Domain.DNSRoot

Write-Host "🌴 [SYNDICATE PROVISIONER] Enabling Active Directory Recycle Bin on $DnsRoot..." -ForegroundColor Cyan
$RecycleBin = Get-ADOptionalFeature -Filter 'Name -like "Recycle Bin*"'
if (-not $RecycleBin.EnabledScopes) {
    Enable-ADOptionalFeature -Identity 'Recycle Bin Feature' `
        -Scope ForestOrConfigurationSet -Target $DnsRoot -Confirm:$false
}

$OuTree = @(
    @{ Name = 'Tier0_Infrastructure'; Path = $RootDN }
    @{ Name = 'Tier0_Admins';         Path = "OU=Tier0_Infrastructure,$RootDN" }
    @{ Name = 'PKI_And_Vault_Servers';Path = "OU=Tier0_Infrastructure,$RootDN" }
    @{ Name = 'ViceCity';             Path = $RootDN }
    @{ Name = 'Executive_Board';      Path = "OU=ViceCity,$RootDN" }
    @{ Name = 'IT_Architecture';      Path = "OU=ViceCity,$RootDN" }
    @{ Name = 'OnlyRaw_Records';      Path = "OU=ViceCity,$RootDN" }
    @{ Name = 'Artists_Media';        Path = "OU=OnlyRaw_Records,OU=ViceCity,$RootDN" }
    @{ Name = 'SecOps_SOC';           Path = "OU=ViceCity,$RootDN" }
    @{ Name = 'HighStakes_Vault';     Path = "OU=ViceCity,$RootDN" }
    @{ Name = 'Servers';              Path = "OU=ViceCity,$RootDN" }
    @{ Name = 'Workstations';         Path = "OU=ViceCity,$RootDN" }
    @{ Name = 'LeonidaKeys';          Path = $RootDN }
    @{ Name = 'Keys_Maritime';        Path = "OU=LeonidaKeys,$RootDN" }
    @{ Name = 'Keys_Servers';         Path = "OU=LeonidaKeys,$RootDN" }
)

foreach ($Ou in $OuTree) {
    $TargetDN = "OU=$($Ou.Name),$($Ou.Path)"
    if (-not (Get-ADOrganizationalUnit -Filter "DistinguishedName -eq '$TargetDN'" -ErrorAction SilentlyContinue)) {
        New-ADOrganizationalUnit -Name $Ou.Name -Path $Ou.Path -ProtectedFromAccidentalDeletion $true
        Write-Host "  [+] Created OU: $TargetDN" -ForegroundColor Green
    }
}

$GlobalGroups = @(
    'GG_Tier0_Architects', 'GG_IT_Architects', 'GG_Tier1_ServerOps',
    'GG_Executives', 'GG_OnlyRaw_Managers', 'GG_Media_Creators',
    'GG_SecOps_Auditors', 'GG_Vault_Planners', 'GG_Keys_Logistics'
)

foreach ($Grp in $GlobalGroups) {
    if (-not (Get-ADGroup -Filter "Name -eq '$Grp'" -ErrorAction SilentlyContinue)) {
        New-ADGroup -Name $Grp -GroupScope Global -GroupCategory Security -Path "OU=ViceCity,$RootDN"
    }
}

$Users = Import-Csv -Path $CsvPath
foreach ($U in $Users) {
    $Sam = $U.SamAccountName
    $FullOu = "$($U.OUPath),$RootDN"
    if (-not (Get-ADUser -Filter "SamAccountName -eq '$Sam'" -ErrorAction SilentlyContinue)) {
        New-ADUser `
            -Name $U.DisplayName `
            -GivenName $U.GivenName `
            -Surname $U.Surname `
            -SamAccountName $Sam `
            -UserPrincipalName "$Sam@$DnsRoot" `
            -DisplayName $U.DisplayName `
            -Title $U.Title `
            -Department $U.Department `
            -Path $FullOu `
            -AccountPassword $DefaultUserPassword `
            -Enabled $true `
            -ChangePasswordAtLogon $false
        Write-Host "  [+] Created GTA VI Character Account: $Sam ($($U.Title))" -ForegroundColor Cyan
    }

    foreach ($GroupName in ($U.Groups -split ';')) {
        if ($GroupName) {
            Add-ADGroupMember -Identity $GroupName -Members $Sam -ErrorAction SilentlyContinue
        }
    }
}

# Fine-Grained Password Policy (PSO) for Raul Bautista's High-Stakes Vault Crew
if (-not (Get-ADFineGrainedPasswordPolicy -Filter "Name -eq 'PSO-Vault-20Char'" -ErrorAction SilentlyContinue)) {
    New-ADFineGrainedPasswordPolicy -Name 'PSO-Vault-20Char' `
        -Precedence 10 -MinPasswordLength 20 -ComplexityEnabled $true `
        -LockoutThreshold 3 -LockoutDuration '00:30:00' -LockoutObservationWindow '00:30:00'
    Add-ADFineGrainedPasswordPolicySubject -Identity 'PSO-Vault-20Char' -Subjects 'GG_Vault_Planners','GG_Tier0_Architects'
}

# Reverse Lookup Zone for Vice City HQ 10.60.10.0/24
if (-not (Get-DnsServerZone -Name '10.60.10.in-addr.arpa' -ErrorAction SilentlyContinue)) {
    Add-DnsServerPrimaryZone -NetworkID '10.60.10.0/24' -ReplicationScope 'Forest'
}

Write-Host '✅ Leonida Syndicate Active Directory cast, OUs, Groups, PSO, and Reverse DNS provisioned!' -ForegroundColor Green
