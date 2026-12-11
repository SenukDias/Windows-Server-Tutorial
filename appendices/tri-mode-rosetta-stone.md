---
title: "🎛️ Appendix: Tri-Mode Rosetta Stone"
nav_order: 80
---

# 🎛️ The Tri-Mode Rosetta Stone: Desktop GUI ↔ Windows Admin Center ↔ PowerShell

Use this side-by-side translation matrix whenever you know how to perform an administration task in one interface and want the **exact equivalent** across the other two planes in Windows Server 2025.

---

## 1. Core System, Networking & Roles (Missions 01–02)

| Admin Task | 🖥️ Mode A: Desktop GUI / MMC | 🌐 Mode B: Windows Admin Center v2 | ⚡ Mode C: PowerShell / CLI |
| :--- | :--- | :--- | :--- |
| **Rename Server** | `sysdm.cpl` → *Computer Name* → *Change* | *Overview* → *Edit Computer ID* | `Rename-Computer -NewName 'VC-DC01' -Restart` |
| **Set Static IPv4** | `ncpa.cpl` → *Ethernet0* → *IPv4 Properties* | *Networks* → Select NIC → *Settings (IPv4 Static)* | `New-NetIPAddress -InterfaceAlias 'Ethernet0' -IPAddress 10.60.10.10 -PrefixLength 24 -DefaultGateway 10.60.10.1` |
| **Set DNS Resolver** | `ncpa.cpl` → *IPv4 Properties* → *DNS* | *Networks* → Select NIC → *DNS Servers* | `Set-DnsClientServerAddress -InterfaceAlias 'Ethernet0' -ServerAddresses '10.60.10.10','10.60.10.11'` |
| **Install Server Role** | `ServerManager.exe` → *Manage* → *Add Roles and Features* | *Roles & Features* → Select Role → *Install* | `Install-WindowsFeature -Name AD-Domain-Services -IncludeManagementTools` |
| **Manage Windows Services** | `services.msc` | *Services* → Start / Stop / Startup Mode | `Get-Service sshd \| Set-Service -StartupType Automatic -PassThru \| Start-Service` |
| **Enable Remote SSH** | *Server Manager* → *Local Server* → *Remote SSH Access* | *Settings* → *Remote Desktop / OpenSSH* *(or Services: `sshd`)* | `Start-Service sshd; Set-Service sshd -StartupType Automatic` |
| **Encrypt Volume (BitLocker)** | *Control Panel* → *BitLocker Drive Encryption* | *Storage* → *Volumes* *(status view; full protector config via PS)* | `Enable-BitLocker -MountPoint 'E:' -EncryptionMethod XtsAes256 -RecoveryPasswordProtector` |
| **Firewall Rule Mgmt** | `wf.msc` (*Windows Defender Firewall w/ Adv Security*) | *Firewall* → *Incoming Rules* → *+ New* | `New-NetFirewallRule -DisplayName 'Allow QUIC' -Direction Inbound -Protocol UDP -LocalPort 443 -Action Allow` |

---

## 2. Active Directory, GPO, DNS & DHCP (Missions 03 & 06)

| Admin Task | 🖥️ Mode A: Desktop GUI / RSAT | 🌐 Mode B: Windows Admin Center v2 | ⚡ Mode C: PowerShell / CLI |
| :--- | :--- | :--- | :--- |
| **Promote New Forest DC** | *Server Manager* → Yellow Flag → *Promote to DC* | *(Run via PowerShell blade or Desktop Wizard)* | `Install-ADDSForest -DomainName 'ad.leonida.vc' -ForestMode Win2025 -DomainMode Win2025 -InstallDns` |
| **Enable AD Recycle Bin** | `dsac.exe` (ADAC) → `ad (local)` → *Enable Recycle Bin* | *(ADAC or PowerShell blade — not in WAC AD ext)* | `Enable-ADOptionalFeature 'Recycle Bin Feature' -Scope ForestOrConfigurationSet -Target 'ad.leonida.vc'` |
| **Create OU / User / Group** | `dsa.msc` (ADUC) *or* `dsac.exe` (ADAC) | *Active Directory* extension → *+ Create (User/Group/OU)* | `New-ADOrganizationalUnit`, `New-ADUser`, `New-ADGroup`, `Add-ADGroupMember` |
| **Reset User Password / Unlock** | `dsa.msc` → Right-click User → *Reset Password* | *Active Directory* → Search User → *Reset Password* | `Unlock-ADAccount b.ike; Set-ADAccountPassword b.ike -Reset -NewPassword $SecPwd` |
| **Create & Link GPO** | `gpmc.msc` (*Group Policy Management*) | *(⚠️ WAC Gap: Full GPO policy editing requires `gpmc.msc` / PS)* | `New-GPO -Name 'GPO-ViceCity' \| New-GPLink -Target 'OU=ViceCity,DC=ad,DC=leonida,DC=vc'` |
| **Audit Applied GPOs** | `rsop.msc` | *PowerShell* blade → export HTML report | `gpupdate /force; gpresult /h C:\Temp\gpo-report.html` |
| **Create DNS A + PTR Record** | `dnsmgmt.msc` → Expand Zone → *New Host (A)* | *DNS* extension → Select Zone → *+ Add Record (A)* | `Add-DnsServerResourceRecordA -Name 'portal' -ZoneName 'ad.leonida.vc' -IPv4Address '10.60.10.25' -CreatePtr` |
| **Create & Authorize DHCP Scope** | `dhcpmgmt.msc` → *IPv4* → *New Scope* | *DHCP* extension → *+ New Scope* | `Add-DhcpServerInDC; Add-DhcpServerv4Scope -Name 'ViceCity' -StartRange 10.60.10.100 -EndRange 10.60.10.200 -SubnetMask 255.255.255.0` |
| **Transfer FSMO Roles** | `dsa.msc` + `domain.msc` + `schmmgmt.msc` (*Operations Master*) | *(⚠️ WAC Gap: Use MMC or PowerShell)* | `Move-ADDirectoryServerOperationMasterRole -Identity 'VC-DC01' -OperationMasterRole 0,1,2,3,4` |
| **Check AD Replication** | `dssite.msc` (*AD Sites and Services* → *Replicate Now*) | *PowerShell* blade diagnostic output | `repadmin /replsummary; Get-ADReplicationPartnerMetadata -Target *` |

---

## 3. Storage, Monitoring, Web, Virtualization & Hybrid Expert Tasks (Missions 04–15)

| Admin Task | 🖥️ Mode A: Desktop GUI / RSAT | 🌐 Mode B: Windows Admin Center v2 | ⚡ Mode C: PowerShell / CLI |
| :--- | :--- | :--- | :--- |
| **Create SMB Share (w/ ABE)** | *Server Manager* → *File & Storage* → *Shares* | *Files & file sharing* → *File Shares* → *+ New share* | `New-SmbShare -Name 'StudioDrops' -Path 'E:\StudioDrops' -FolderEnumerationMode AccessBased` |
| **Configure SMB over QUIC** | *(Certificates MMC + Firewall — best in WAC or PS!)* | *Files & file sharing* → *Configure SMB over QUIC* | `New-SmbServerCertificateMapping -Name 'vc-fs01.ad.leonida.vc' -Thumbprint $Thumb -StoreName My` |
| **Storage Pool & ReFS Dedup** | *Server Manager* → *Storage Pools* | *Storage* → *Storage Spaces / Volumes* (Enable Dedup) | `New-StoragePool ...; Format-Volume -FileSystem ReFS; Enable-DedupVolume -Volume 'E:' -DataAccess` |
| **FSRM Quotas & Screens** | `fsrm.msc` (*File Server Resource Manager*) | *(⚠️ WAC Gap: Use `fsrm.msc` or PowerShell `Fsrm` module)* | `New-FsrmQuota -Path 'E:\Shares\RealDimez' -Size 10GB` |
| **Hunt Event Logs** | `eventvwr.msc` → *Filter Current Log / XML* | *Events* → Select Log → Filter by Event ID / Level | `Get-WinEvent -FilterHashtable @{LogName='Security'; Id=4625,4740} -MaxEvents 20` |
| **Live Performance Counters** | `perfmon.exe` & `resmon.exe` | *Performance Monitor* workspace (blank/preset charts) | `Get-Counter '\Processor(_Total)\% Processor Time','\PhysicalDisk(_Total)\Avg. Disk sec/Transfer'` |
| **Manage PKI Certificates** | `certlm.msc` & `certsrv.msc` (CA Console) | *Certificates* → Inspect / Import / Renew / Request | `Get-ChildItem Cert:\LocalMachine\My; Get-Certificate -Template 'Machine'` |
| **Create WS 2025 dMSA** | `dsac.exe` / ADUC *(view object)* | *(PowerShell `ActiveDirectory` module in WS 2025)* | `New-ADServiceAccount -Name 'dmsa-web' -DNSHostName 'vc-web01.ad.leonida.vc' -CreateDelegatedServiceAccount` |
| **Manage Hyper-V VMs** | `virtmgmt.msc` (*Hyper-V Manager*) | *Virtual machines* & *Virtual switches* blades | `New-VM`, `Set-VMMemory`, `Checkpoint-VM`, `Move-VM` |
| **Failover Cluster & S2D** | `cluadmin.msc` (*Failover Cluster Manager*) | *Cluster Manager* → *Cluster Creation Wizard* & *Drives* | `Test-Cluster`, `New-Cluster`, `Enable-ClusterStorageSpacesDirect`, `Add-NetIntent` |
| **Secured-Core & VBS Audit** | `msinfo32.exe` & *Windows Security* app | *Security* → *Secured-core* tab (6 hardware checks) | `Get-CimInstance -ClassName Win32_DeviceGuard -Namespace root\Microsoft\Windows\DeviceGuard` |
| **Read Windows LAPS Password** | `dsa.msc` (ADUC) → Computer *Properties* → *LAPS* tab | *(ADUC RSAT or PowerShell `LAPS` module)* | `Get-LapsADPassword -Identity 'VC-FS01' -AsPlainText` |
| **Onboard to Azure Arc + Hotpatch** | *Azure Arc Setup* system tray wizard | *Azure hybrid center* → *Set up Azure Arc* & *Updates* | `azcmagent connect --resource-group 'rg-leonida' --tenant-id $Tenant --location 'eastus2'` |
| **Packet Capture (Wireshark)** | Wireshark GUI *(opening converted `.pcapng`)* | *Packet Monitoring* → *+ New capture* → *Download PCAPNG* | `pktmon start --capture; pktmon stop; pktmon etl2pcap .\PktMon.etl` |

---

[![Vice City HQ](../images/buttons/nav-hq.svg)](../README.md)
