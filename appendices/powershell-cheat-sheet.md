---
title: "⚡ Appendix: PowerShell WS 2025 Cheat Sheet"
nav_order: 82
---

# ⚡ Windows Server 2025 PowerShell Rapid Cheat Sheet

Expanded from Packt's *PowerShell Beginner Cheat Sheet (`S07`)* into a full Beginner-to-Expert reference tailored to **`ad.leonida.vc`**.

---

## 1. Discovery, OS Build & Remoting (`pwsh` / WinRM / OpenSSH)

```powershell
# Confirm exact Windows Server 2025 Edition, OS Build (26100+), & Uptime
Get-ComputerInfo | Select-Object CsName, WindowsProductName, WindowsEditionId, OsBuildNumber, OsUptime

# Find any cmdlet by noun or verb
Get-Command -Module ActiveDirectory -Name *ServiceAccount*
Get-Help New-ADServiceAccount -Examples

# Interactive Remote Session (WinRM Kerberos vs Native WS 2025 OpenSSH)
Enter-PSSession -ComputerName VC-DC02-CORE.ad.leonida.vc
ssh adm-lucia@ad.leonida.vc@10.60.10.11

# Fan-out One-Liner across the Entire Leonida Server Fleet
$Fleet = 'VC-DC01','VC-DC02-CORE','VC-FS01','VC-WEB01','KEYS-RODC01'
Invoke-Command -ComputerName $Fleet -ScriptBlock {
    [PSCustomObject]@{
        Server   = $env:COMPUTERNAME
        FreeGB   = [math]::Round((Get-PSDrive C).Free / 1GB, 1)
        SshState = (Get-Service sshd).Status
    }
}
```

---

## 2. Networking, DNS Client & Firewall

```powershell
# Assign Static IPv4, Default Gateway, and Redundant AD DNS Servers
New-NetIPAddress -InterfaceAlias 'Ethernet0' -IPAddress 10.60.10.20 -PrefixLength 24 -DefaultGateway 10.60.10.1
Set-DnsClientServerAddress -InterfaceAlias 'Ethernet0' -ServerAddresses ('10.60.10.10','10.60.10.11')

# Modern Replacement for ping + telnet + tracert
Test-NetConnection -ComputerName vc-dc01.ad.leonida.vc -Port 389 -InformationLevel Detailed
Resolve-DnsName -Name _ldap._tcp.dc._msdcs.ad.leonida.vc -Type SRV

# Verify Network Profile (DomainAuthenticated vs Private vs Public)
Get-NetConnectionProfile
```

---

## 3. Active Directory, GPO, DNS Server & DHCP Server

```powershell
# Create an Organizational Unit with Accidental Deletion Protection
New-ADOrganizationalUnit -Name 'OnlyRaw_Records' -Path 'OU=ViceCity,DC=ad,DC=leonida,DC=vc' -ProtectedFromAccidentalDeletion $true

# Find Locked-Out or Inactive Syndicate Accounts
Search-ADAccount -LockedOut | Select-Object Name, SamAccountName, LockedOut
Unlock-ADAccount -Identity 'b.ike'

# Check All 5 FSMO Role Holders in 2 Lines
Get-ADForest | Select-Object SchemaMaster, DomainNamingMaster
Get-ADDomain | Select-Object PDCEmulator, RIDMaster, InfrastructureMaster

# Authoritative DNS Record + Reverse PTR Creation
Add-DnsServerResourceRecordA -ZoneName 'ad.leonida.vc' -Name 'vc-wac01' -IPv4Address '10.60.10.15' -CreatePtr

# Audit Active DHCP Leases
Get-DhcpServerv4Lease -ComputerName 'VC-DC01' -ScopeId 10.60.10.0
```

---

## 4. Storage, SMB over QUIC, PKI, LAPS & Clustering (WS 2025 Highlights)

```powershell
# Format ReFS Volume & Enable Native WS 2025 ReFS Deduplication + Compression
Format-Volume -DriveLetter E -FileSystem ReFS -NewFileSystemLabel 'OnlyRaw_Media' -Confirm:$false
Enable-DedupVolume -Volume 'E:' -DataAccess
Start-DedupJob -Volume 'E:' -Type Optimization

# Map SMB over QUIC Share over TLS 1.3 UDP/443 (No VPN Required!)
New-SmbMapping -LocalPath 'Z:' -RemotePath '\\vc-fs01.ad.leonida.vc\Manifests' -TransportType QUIC

# Create a Windows Server 2025 Delegated Managed Service Account (dMSA)
New-ADServiceAccount -Name 'dmsa-onlyrawweb' -DNSHostName 'vc-web01.ad.leonida.vc' -CreateDelegatedServiceAccount

# Retrieve Encrypted Windows LAPS Passphrase from Active Directory
Get-LapsADPassword -Identity 'VC-FS01' -AsPlainText

# Deploy Intent-Based Cluster Networking via WS 2025 Network ATC
Add-NetIntent -Name 'Compute_Mgmt' -Management -Compute -AdapterName 'NIC01','NIC02'
Get-NetIntentStatus
```

---

[![Vice City HQ](../images/buttons/nav-hq.svg)](../README.md)
