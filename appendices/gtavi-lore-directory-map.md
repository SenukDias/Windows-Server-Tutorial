---
title: "🌴 Appendix: GTA VI Lore & Directory Map"
nav_order: 81
---

# 🌴 GTA VI "State of Leonida" Infrastructure & Directory Map

This dossier is your **single source of truth** for every domain, IP subnet, server hostname, Active Directory Site, Organizational Unit (OU), character user account, security group, file share, and service account used across Missions `00` through `15`.

---

## 1. Active Directory Forest & DNS Namespaces

| Parameter | Canonical Value | Architectural Rationale |
| :--- | :--- | :--- |
| **Forest Root Domain** | `ad.leonida.vc` | Dedicated AD subdomain under routable `leonida.vc` (avoids `.local` mDNS conflicts & enables clean Entra ID / PKI integration). |
| **NetBIOS Domain Name** | `LEONIDA` | Legacy pre-Windows 2000 short identifier (`LEONIDA\l.caminos`). |
| **Child / Branch Domain** *(Optional Mission 03.3)* | `keys.ad.leonida.vc` | Demonstrates parent-child transitive Kerberos trusts for Leonida Keys Maritime subsidiaries. |
| **Public / Split-Brain Web Zone** | `onlyraw.vc` | Hosts *Only Raw Records* IIS intranet/extranet web apps (`portal.onlyraw.vc`). |
| **Forest / Domain Functional Level** | `Windows Server 2025` | Unlocks **32 KB AD database pages**, **dMSA** service accounts, and default LDAP sealing. |

---

## 2. Multi-Site Subnets & Server Fleet Inventory

| Hostname | OS Mode | AD Site & Subnet | Static IPv4 | Installed Roles & Mission Purpose |
| :--- | :--- | :--- | :--- | :--- |
| **`VC-DC01`** | 🖥️ Desktop Exp | `ViceCity-HQ` (`10.60.10.0/24`) | `10.60.10.10` | Primary DC, AD-Integrated DNS, DHCP Partner A, all 5 FSMO Roles, Authoritative PDC NTP. |
| **`VC-DC02-CORE`** | ⚡ Server Core | `ViceCity-HQ` (`10.60.10.0/24`) | `10.60.10.11` | Replica DC, DNS Secondary, DHCP Failover Partner B, DNSSEC Validator. |
| **`VC-WAC01`** | ⚡ Core *or* Desktop | `ViceCity-HQ` (`10.60.10.0/24`) | `10.60.10.15` | **Windows Admin Center v2 HTTPS Gateway (`:443`)**, Storage Migration Service Orchestrator. |
| **`VC-CA01`** | 🖥️ Desktop Exp | `ViceCity-HQ` (`10.60.10.0/24`) | `10.60.10.18` | *Leonida Syndicate Issuing Enterprise CA* (AD CS Tier-2 PKI, CRL/AIA HTTP Responder). |
| **`VC-FS01`** | 🖥️ Desktop Exp | `ViceCity-HQ` (`10.60.10.0/24`) | `10.60.10.20` | *Only Raw Records* File Server: Storage Spaces ReFS Dedup, FSRM, VSS, DFS-N/DFSR, **SMB over QUIC**, Azure File Sync. |
| **`VC-WEB01`** | ⚡ Server Core | `ViceCity-HQ` (`10.60.10.0/24`) | `10.60.10.25` | IIS Web Portal (`portal.onlyraw.vc`), Windows Containers (`containerd`), DSC & JEA Target, Azure Arc Hotpatch Node. |
| **`VC-RDS01`** | 🖥️ Desktop Exp | `ViceCity-HQ` (`10.60.10.0/24`) | `10.60.10.30` | Remote Desktop Services (Session Host/Web Access), Print Management Server, RRAS VPN & NPS RADIUS. |
| **`VC-PAW01`** | 💻 Windows 11 Ent | `ViceCity-HQ` (`10.60.10.0/24`) | `10.60.10.50` *(or DHCP Reservation)* | **Privileged Admin Workstation**: Browser for WAC (`Mode B`), RSAT Consoles (`Mode A`), PowerShell 7 + SSH (`Mode C`). |
| **`KEYS-RODC01`** | ⚡ Server Core | `LeonidaKeys` (`10.60.20.0/24`) | `10.60.20.10` | **Read-Only Domain Controller** & Read-Only DNS at Brian Heder's Boatyard (high physical theft risk!). |
| **`KEYS-FS01`** | 🖥️ Desktop Exp | `LeonidaKeys` (`10.60.20.0/24`) | `10.60.20.20` | Leonida Keys DFSR Branch Replica for Maritime Manifests. |
| **`PG-HV01`** | ⚡ Server Core | `PortGellhorn` (`10.60.30.0/24`) | `10.60.30.11` | Failover Cluster Node 1 (`PG-CLUST01` VIP `10.60.30.50`), S2D NVMe Pool, Network ATC, GPU-P. |
| **`PG-HV02`** | ⚡ Server Core | `PortGellhorn` (`10.60.30.0/24`) | `10.60.30.12` | Failover Cluster Node 2 (`PG-CLUST01`), Hyper-V Live Migration Partner. |
| **`GR-EDGE01/02`** | ⚡ Server Core | `Grassrivers-Edge` (`10.60.40.0/24`) | `10.60.40.11–12` | Off-Grid **AD-Less Workgroup Failover Cluster** using PKI certificates & BitLocker. |

> 💡 **Running on 16 GB RAM?** You can co-locate roles onto just **3–4 VMs** (`VC-DC01`, `VC-DC02-CORE`, `VC-PAW01` with WAC installed locally, plus 1 workload server `VC-SRV01`) without missing a single Tri-Mode concept!

---

## 3. Organizational Unit (OU) Tree & GTA VI Character Accounts

```text
ad.leonida.vc
├── OU=Tier0_Infrastructure
│   ├── OU=Tier0_Admins          --> adm-lucia, adm-jason (Protected Users + Tier-0 Auth Silo)
│   └── OU=PKI_And_Vault_Servers --> VC-CA01
├── OU=ViceCity
│   ├── OU=Executive_Board       --> b.ike (Boobie Ike - Jack of Hearts & Real Estate Mogul)
│   ├── OU=IT_Architecture       --> l.caminos (Lucia Standard), j.duval (Jason Standard), svc-ops-jason
│   ├── OU=OnlyRaw_Records       --> d.priest (Dre'Quan Priest - Label Executive)
│   │   └── OU=Artists_Media     --> baeluxe, roxy (Real Dimez Duo - 10GB FSRM Quota Target)
│   ├── OU=SecOps_SOC            --> c.hampton (Cal Hampton - Event Log, PerfMon & DTrace Analyst)
│   ├── OU=HighStakes_Vault      --> r.bautista (Raul Bautista - EFS/BitLocker & 20-char PSO Target)
│   ├── OU=Servers               --> VC-WAC01, VC-FS01, VC-WEB01, VC-RDS01
│   └── OU=Workstations          --> VC-PAW01, VC-CL01
├── OU=LeonidaKeys
│   ├── OU=Keys_Maritime         --> b.heder (Brian Heder - Boatyard Logistics & RODC Cached User)
│   └── OU=Keys_Servers          --> KEYS-FS01
└── CN=Managed Service Accounts  --> dmsa-onlyrawweb$, dmsa-backup$ (WS 2025 Delegated MSAs!)
```

---

## 4. Security Groups (AGDLP Model) & SMB Shares

| Global Group (Role) | Domain Local Group (ACL) | Target Resource / Policy |
| :--- | :--- | :--- |
| `GG_Tier0_Architects` (`adm-lucia`, `adm-jason`) | `DL_Tier0_PAW_Logon` | Authentication Policy Silo `Tier0-PAW-Only` & LAPS Decryption Rights |
| `GG_Executives` (`b.ike`) | `DL_Share_JackOfHearts_Full` | `\\VC-FS01\JackOfHearts$` (Hidden Executive Deeds Share + VSS) |
| `GG_OnlyRaw_Managers` (`d.priest`) | `DL_Share_OnlyRaw_Modify` | Delegated Password Reset on `OU=Artists_Media` + Studio Share Modify |
| `GG_Media_Creators` (`baeluxe`, `roxy`) | `DL_Share_StudioDrops_RW` | `\\VC-FS01\StudioDrops` (ABE Enabled + 10 GB Hard FSRM Quota + ReFS Dedup) |
| `GG_SecOps_Auditors` (`c.hampton`) | `Event Log Readers` / `DL_SOC_Read` | Remote Event Viewer, PerfMon Data Collectors, Packet Capture & SIEM |
| `GG_Vault_Planners` (`r.bautista`) | `DL_Vault_Encrypted_RW` | `PSO-Vault-20Char` Fine-Grained Password Policy + BitLocker/EFS Vault |
| `GG_Keys_Logistics` (`b.heder`) | `DL_RODC_Allowed_Cache` | Allowed in `KEYS-RODC01` Password Replication Policy + `\\ad.leonida.vc\syndicate\Manifests` over **SMB over QUIC** |

---

[![Vice City HQ](../images/buttons/nav-hq.svg)](../README.md)
