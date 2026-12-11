![Windows Server 2025: The Leonida Syndicate Lab](./images/banners/leonida-ws2025-banner.png)

[![License: MIT](https://img.shields.io/badge/License-MIT-FFD36E?style=flat-square&logo=open-source-initiative&logoColor=000)](./LICENSE)&ensp;
[![Live Web Portal](https://img.shields.io/badge/Web_Portal-ws2025.senukdias.tech-FF2D95?style=flat-square&logo=googlechrome&logoColor=fff)](https://ws2025.senukdias.tech)&ensp;
[![Windows Server 2025](https://img.shields.io/badge/OS-Windows_Server_2025-00E5FF?style=flat-square&logo=windows&logoColor=fff)](https://learn.microsoft.com/en-us/windows-server/get-started/whats-new-in-windows-server-2025)&ensp;
[![Windows Admin Center v2](https://img.shields.io/badge/Management-WAC_v2_%2B_Desktop_%2B_PS7-7B2CBF?style=flat-square&logo=powershell&logoColor=fff)](./appendices/tri-mode-rosetta-stone.md)&ensp;
[![Azure Arc Hybrid](https://img.shields.io/badge/Hybrid-Azure_Arc_%26_Hotpatch-FF7A2F?style=flat-square&logo=microsoftazure&logoColor=fff)](./13-hybrid-cloud-azure-arc-hotpatching/README.md)

[🎯 What You'll Build](#-what-youll-learn--build)&ensp;|&ensp;[🎛️ Tri-Mode Standard](#️-the-tri-mode-administration-standard)&ensp;|&ensp;[🌴 Leonida AD Lore](#-welcome-to-adleonidavc--gta-vi-infrastructure-map)&ensp;|&ensp;[📚 16-Mission Roadmap](#-complete-16-mission-course-structure)&ensp;|&ensp;[📋 Cheat Sheets](#-syndicate-appendices--cheat-sheets)&ensp;|&ensp;[⚡ Automation Scripts](#-turnkey-powershell-lab-kit)

# 🌴 Windows Server 2025: *The Leonida Syndicate Lab* (Beginner to Expert)

> ✨ **Master Microsoft Windows Server 2025 from your first static IP and Active Directory Domain Controller to SMB over QUIC, Enterprise PKI, Failover Clustering, Windows LAPS, and Zero-Reboot Azure Arc Hotpatching** — all set inside the neon-soaked enterprise underworld of **Leonida & Vice City (GTA VI)**!

> 📘 **Prefer an interactive dark-neon web experience?** Launch **[ws2025.senukdias.tech](https://ws2025.senukdias.tech)** for instant full-text search, **1-click Tri-Mode Switcher Tabs** (`Desktop GUI` | `Windows Admin Center Web` | `PowerShell CLI`), and persistent **Syndicate Rank Progress Tracking**!

[![Launch Live Web Portal](./images/buttons/launch-web-portal.svg)](https://ws2025.senukdias.tech)&ensp;
[![Start Lab Prologue](./images/buttons/start-mission-00.svg)](./00-prologue-leonida-lab-setup/README.md)&ensp;
[![PowerShell Lab Scripts](./images/buttons/powershell-lab-kit.svg)](./scripts/README.md)

[![Tri-Mode Rosetta Stone](./images/buttons/tri-mode-rosetta.svg)](./appendices/tri-mode-rosetta-stone.md)&ensp;
[![Microsoft Learn Official Docs](./images/buttons/ms-learn-official.svg)](https://learn.microsoft.com/en-us/windows-server/get-started/whats-new-in-windows-server-2025)&ensp;
[![Video Lab Briefings](./images/buttons/youtube-playlist.svg)](https://www.youtube.com/playlist?list=PLiJmqP3yqkxLvS5tlOtMQVQFbDQs7XlYT)

---

## 🎯 What You'll Learn & Build

Forget sterile `contoso.com` examples. Across **16 progressive hands-on missions**, you act as Lead Infrastructure Architect alongside **Lucia Caminos** and **Jason Duval**, building, hardening, automating, and defending the multi-site hybrid enterprise of **Leonida Holdings & Only Raw Records (`ad.leonida.vc`)**:

- **🟢 Street Level (Beginner — Missions `01`–`05`)**: Deploy Windows Server 2025 **Desktop Experience** & **Server Core**, configure IPv4/IPv6 & `SConfig`, stand up **Windows Admin Center v2**, encrypt drives with **BitLocker & EFS**, build the **`ad.leonida.vc` Active Directory forest**, configure **DNS, DHCP, GPOs, SMB Shares, RDS, Backup, VSS, FSRM Quotas, PerfMon, IIS, Hyper-V, Windows Containers, & Network Printing**.
- **🟡 Syndicate Boss (Intermediate — Missions `06`–`10`)**: Architect multi-site AD replication across *Vice City*, *Leonida Keys*, and *Port Gellhorn*, transfer & seize the **5 FSMO roles**, lock down **PDC NTP time sync**, deploy a **Read-Only DC (`KEYS-RODC01`)** at Brian Heder's boatyard, configure **ReFS Native Deduplication**, **DFS-N/DFSR**, **SMB over QUIC** (VPN-less TLS 1.3 file shares!), a **2-Tier Enterprise PKI (AD CS)**, **Delegated Managed Service Accounts (dMSA)**, **HA DHCP, DNSSEC, IKEv2 VPN/NPS**, and **PowerShell DSC + JEA**.
- **🔴 Kingpin of Leonida (Expert — Missions `11`–`15`)**: Engineer **Failover Clusters**, **AD-less Workgroup Clusters**, **Storage Spaces Direct (S2D)**, **Network ATC**, and **Hyper-V GPU-P**; enforce Zero-Trust with **Secured-Core Server**, **Credential Guard**, **Windows LAPS**, & **Tier-0 Authentication Silos**; connect to **Azure Arc** for **Zero-Reboot Hotpatching**, **Entra Cloud Sync**, & **Azure File Sync**; upgrade AD to **32 KB database pages**; trace the kernel with **native `dtrace` & `pktmon`**; and survive the **7-Layer Capstone Chaos Heist**!
- **🚓 Wanted-Level Troubleshooting in Every Single Module**: Every lesson ends with a **Leonida PD Dispatch (`⭐` to `⭐⭐⭐⭐⭐`)** containing real broken-state scenarios, exact Event IDs, and diagnostic fixes across GUI, WAC Web, and PowerShell.

---

## 🎛️ The Tri-Mode Administration Standard

![Tri-Mode Administration Showcase](./images/banners/tri-mode-showcase.svg)

Real-world Windows Server 2025 engineers don't rely on just one interface. **Every hands-on configuration and troubleshooting exercise in this repository teaches all three management planes side-by-side**:

| Mode | Management Plane | Primary Tools Used in Your Lab | Best Used When... |
| :---: | :--- | :--- | :--- |
| <img src="./images/logos/windows-server.svg" width="28" alt="Desktop GUI"/> | **🖥️ Mode A: Desktop Experience GUI** | Server Manager, MMC Snap-ins (`dsa.msc`, `dsac.exe`, `gpmc.msc`, `dnsmgmt.msc`, `dhcpmgmt.msc`, `certsrv.msc`, `cluadmin.msc`, `inetmgr`), & Win 11 **RSAT** | Learning visual architectures, editing complex GPO trees, or inspecting PKI templates locally or via RSAT. |
| <img src="./images/logos/wac.svg" width="28" alt="WAC Web"/> | **🌐 Mode B: Windows Admin Center v2 Web** | Browser Gateway (`https://vc-wac01.ad.leonida.vc`): AD, DNS, DHCP, SMB over QUIC wizard, Storage/S2D, Security/Secured-Core, Packet Mon, & **Azure Hybrid Center** | Managing headless **Server Core** nodes from a browser without RDP overhead, or bridging on-prem servers to Azure Arc. |
| <img src="./images/logos/powershell.svg" width="28" alt="PowerShell"/> | **⚡ Mode C: PowerShell 7 & Server Core CLI** | `pwsh` / Windows PowerShell 5.1, `Invoke-Command`, **OpenSSH (`ssh`)**, `SConfig`, `repadmin`, `dcdiag`, `ntdsutil`, `dtrace`, `pktmon`, & `.ps1` automation | Provisioning 50+ AD users in 2 seconds, automating Server Core clusters, or running rapid remote diagnostics. |

---

## ✅ Prerequisites & Flexible Lab Options

You do **not** need enterprise rack hardware to run *The Leonida Syndicate Lab*. Choose the footprint that matches your PC:

| Lab Profile | Host RAM Needed | Active VMs | What You Can Run |
| :--- | :---: | :---: | :--- |
| **🌴 Vice Starter (Lightweight)** | **16 GB RAM** | 3–4 VMs (using Differencing Disks + Dynamic Memory) | `VC-DC01` (Desktop), `VC-DC02-CORE` (Core), `VC-PAW01` (Win 11 + WAC), & 1 rotating workload VM (`VC-FS01` / `VC-WEB01`). Covers 90% of Missions `00`–`10` & `12`–`15`! |
| **🏙️ Syndicate Standard (Recommended)** | **32 GB RAM** | 6–8 VMs | Adds simultaneous `VC-WAC01`, `VC-FS01`, `VC-CA01`, and `KEYS-RODC01` for live multi-site replication, PKI, DFS, and SMB over QUIC testing. |
| **👑 Leonida Kingpin (Full Cluster / Cloud)** | **64 GB RAM** *or* **Azure Free/Pay-As-You-Go VM** | 10+ VMs (Nested Hyper-V) | Full simultaneous Port Gellhorn 2-node S2D Failover Cluster (`PG-HV01/02`), Grassrivers Workgroup Cluster, plus live Azure Arc & Hotpatching. |

---

## 🌴 Welcome to `ad.leonida.vc` — GTA VI Infrastructure Map

From the first command in Active Directory, every server, site, OU, user, group, share, certificate, and GPO tells a cohesive story across the **State of Leonida**:

```mermaid
flowchart LR
    subgraph VC["🏙️ Site: ViceCity-HQ (10.60.10.0/24)"]
        DC1["VC-DC01\nDesktop Exp • Primary DC/FSMO"]
        DC2["VC-DC02-CORE\nServer Core • Replica DC/DHCP"]
        WAC["VC-WAC01\nWindows Admin Center v2 Hub"]
        FS1["VC-FS01\nOnly Raw File/FSRM/SMB-QUIC"]
        CA1["VC-CA01\nIssuing Enterprise PKI"]
        WEB["VC-WEB01\nCore • IIS & Containers"]
        PAW["VC-PAW01\nWin 11 Admin: WAC + RSAT + PS7"]
    end

    subgraph KEYS["🏝️ Site: LeonidaKeys (10.60.20.0/24)"]
        RODC["KEYS-RODC01\nBrian Heder Boatyard RODC"]
        KFS["KEYS-FS01\nDFSR Branch File Server"]
    end

    subgraph PG["🏗️ Site: PortGellhorn (10.60.30.0/24)"]
        CLU["PG-HV01 & PG-HV02\nS2D Failover Cluster + Network ATC"]
    end

    subgraph GR["🐊 Site: Grassrivers-Edge (10.60.40.0/24)"]
        WG["GR-EDGE01 & GR-EDGE02\nAD-Less Workgroup Cluster"]
    end

    AZ["☁️ Microsoft Azure\nArc • Hotpatch • Entra ID • File Sync"]

    VC <-->|"15m IP Site Link"| KEYS
    VC <-->|"10GbE Backbone"| PG
    VC <-->|"SMB over QUIC (UDP 443)"| GR
    VC <-->|"TLS 1.3 Hybrid"| AZ
```

| GTA VI Character | Leonida Role & Faction | AD Account(s) & OU | Core Lab Missions Powered by This Character |
| :--- | :--- | :--- | :--- |
| **Lucia Caminos** | Lead Infrastructure Architect | `l.caminos` / `adm-lucia` (`OU=Tier0_Admins`) | Forest promotion, Tier-0 admin silos, Failover Clusters, Azure Arc & Hotpatching |
| **Jason Duval** | Server Core & Automation Lead | `j.duval` / `svc-ops-jason` (`OU=Tier1_ServerOps`) | Server Core `SConfig`, OpenSSH, HA DHCP, IKEv2 VPN, PowerShell DSC & JEA |
| **Boobie Ike** | Vice City Mogul (*Jack of Hearts*) | `b.ike` (`OU=Executive_Board`) | VIP GPO exemptions, VSS Shadow Copy recovery of deleted deeds, RDS RemoteApps |
| **Dre'Quan Priest** | CEO of *Only Raw Records* | `d.priest` (`OU=OnlyRaw_Records`) | Delegated OU admin, ABE SMB shares, IIS *Only Raw* web portal & containers |
| **Real Dimez (Bae-Luxe & Roxy)** | Viral Rap Duo & Creators | `baeluxe`, `roxy` (`OU=Artists_Media`) | **FSRM Storage Quotas** (capping 4K studio dumps), ReFS native deduplication |
| **Cal Hampton** | Paranoid SOC & Signal Analyst | `c.hampton` (`OU=SecOps_SOC`) | Event Viewer XML hunting, PerfMon, LAPS, Credential Guard, `dtrace` & `pktmon` |
| **Raul Bautista** | High-Stakes Vault Tactician | `r.bautista` (`OU=HighStakes_Vault`) | BitLocker/EFS encryption, 2-Tier AD CS PKI, 20-char Fine-Grained Password PSOs |
| **Brian Heder** | Leonida Keys Boatyard Smuggler | `b.heder` (`OU=Keys_Maritime`) | **Read-Only DC (`KEYS-RODC01`)** theft protection, DFSR manifests, SMB over QUIC |

👉 *Full IP table, subnet plan, security groups, and service accounts:* **[GTA VI Lore & Directory Map](./appendices/gtavi-lore-directory-map.md)**

---

## 📚 Complete 16-Mission Course Structure

![3-Tier Learning Path Roadmap](./images/banners/learning-path.svg)

### 🟣 Prologue — Lab Engineering

| Mission | Title | Tri-Mode Focus & What You'll Build |
| :---: | :--- | :--- |
| **00** | [🌴 Welcome to Leonida: Lab Architecture & Golden Images](./00-prologue-leonida-lab-setup/README.md) | Hyper-V internal/NAT vSwitches, WS 2025 Evaluation ISOs, **Sysprep Golden Parent VHDX + Differencing Disks**, & 1-click PowerShell VM builder. |

### 🟢 Tier 1: Street Level (Beginner — Core Windows Server 2025 Administration)

| Mission | Title | Tri-Mode Focus & What You'll Build |
| :---: | :--- | :--- |
| **01** | [🏙️ Getting Started with Windows Server 2025](./01-getting-started-ws2025/README.md) | What's New in WS 2025, Standard vs Datacenter vs Azure Edition, **Desktop Experience (`VC-DC01`) vs Server Core (`VC-DC02-CORE`)**, `SConfig`, & static IPv4/IPv6 subnetting. |
| **02** | [🛠️ Managing Windows Server 2025](./02-managing-server-2025/README.md) | Server Manager roles/features, custom **MMC consoles**, native **OpenSSH + WinGet**, deploying **Windows Admin Center v2 (`VC-WAC01`)**, & **EFS + BitLocker** drive encryption. |
| **03** | [👑 Active Directory Creation & Syndicate Administration](./03-active-directory-syndicate/README.md) | Promoting `ad.leonida.vc`, ADUC/ADAC Recycle Bin, **Server Core 2nd DC**, Win 11 + RSAT join, GTA VI OUs/users/groups, SMB shares, **GPOs, DNS, DHCP, AD PowerShell, & RDS**. |
| **04** | [📡 Monitoring, Backup & Maintenance](./04-monitoring-and-maintenance/README.md) | **Windows Server Backup**, **Volume Shadow Copy (VSS)** recovery, Event Log XML hunting, **FSRM Quotas & Ransomware Screens**, **PerfMon**, Task Manager, & Resource Monitor. |
| **05** | [🚀 Web (IIS), Hyper-V, Containers & Network Printing](./05-workloads-web-hyperv-containers/README.md) | Hosting *Only Raw Records* on **IIS**, nested **Hyper-V VM management**, **Windows Containers (`containerd`/Docker)** on WS 2025, & **Print Server** GPO deployment. |

### 🟡 Tier 2: Syndicate Boss (Intermediate — Multi-Site, Storage, PKI & Automation)

| Mission | Title | Tri-Mode Focus & What You'll Build |
| :---: | :--- | :--- |
| **06** | [🏝️ Multi-Site AD, FSMO Mastery, NTP Time & RODCs](./06-advanced-ad-sites-fsmo-time/README.md) | **AD Sites & Services** (`ViceCity-HQ` ↔ `LeonidaKeys`), transferring & seizing the **5 FSMO roles**, authoritative **PDC NTP sync**, **Boatyard RODC**, & Fine-Grained PSOs. |
| **07** | [💾 Modern Storage: ReFS Dedup, DFS & SMB over QUIC](./07-modern-storage-dfs-smb-quic/README.md) | Storage Spaces, **WS 2025 ReFS Native Deduplication & Compression**, **DFS Namespaces & DFSR**, **SMB over QUIC (TLS 1.3 UDP/443)** without VPN, & iSCSI SAN LUNs. |
| **08** | [🔐 Enterprise PKI (AD CS) & Delegated MSA (dMSA)](./08-pki-certificates-identity/README.md) | **2-Tier AD CS PKI** (Offline Root + `VC-CA01` Issuing CA), CRL/AIA, GPO Certificate Auto-Enrollment, LDAPS, & **WS 2025 Delegated Managed Service Accounts (dMSA)**. |
| **09** | [🌐 Advanced Networking: HA DHCP, DNSSEC, VPN & NPS](./09-advanced-networking-vpn-ipam/README.md) | **DHCP Failover**, Split-Brain DNS Policies & **DNSSEC**, **RRAS IKEv2 Always-On VPN**, **NPS RADIUS** policies, **IPAM**, & **Switch Embedded Teaming (SET)**. |
| **10** | [🤖 Fleet Automation: Unattended, PowerShell DSC & JEA](./10-deployment-automation-dsc/README.md) | Zero-touch **`autounattend.xml`**, **PowerShell DSC** drift remediation, **Just Enough Administration (JEA)** constrained endpoints, & automated maintenance windows. |

### 🔴 Tier 3: Kingpin of Leonida (Expert — High Availability, Zero-Trust & Hybrid Cloud)

| Mission | Title | Tri-Mode Focus & What You'll Build |
| :---: | :--- | :--- |
| **11** | [⚡ Failover Clustering, S2D, Network ATC & GPU-P](./11-failover-clustering-s2d-network-atc/README.md) | **Failover Clustering** & Quorum, **AD-less Workgroup Clusters**, **Storage Spaces Direct (S2D)** hyperconverged CSVs, **WS 2025 Network ATC**, & **Hyper-V GPU-P** Live Migration. |
| **12** | [🛡️ Zero-Trust Hardening: Secured-Core, LAPS & VBS](./12-zero-trust-hardening-secured-core/README.md) | **Secured-Core Server**, VBS & **Credential Guard**, native **WS 2025 Windows LAPS** passphrases, **Tier-0 Authentication Silos**, Protected Users, **WDAC**, & IPsec Isolation. |
| **13** | [☁️ Hybrid Cloud: Azure Arc, Hotpatching & Entra ID](./13-hybrid-cloud-azure-arc-hotpatching/README.md) | Built-in **Azure Arc** onboarding, **WS 2025 Zero-Reboot Hotpatching**, **Microsoft Entra Cloud Sync** hybrid identity, **Azure File Sync** cloud tiering, & Defender for Cloud. |
| **14** | [🔄 Disaster Recovery, SMS Migration & 32KB AD Pages](./14-disaster-recovery-migration-upgrades/README.md) | **Hyper-V Replica & Azure Site Recovery**, **Storage Migration Service (SMS)** cutovers, authoritative AD restores, & enabling **WS 2025 32 KB Active Directory DB Pages**. |
| **15** | [🏆 Expert Diagnostics (`dtrace`, `pktmon`) & Capstone Heist](./15-capstone-heist-expert-troubleshooting/README.md) | Native **WS 2025 `dtrace`**, **Sysinternals** (`ProcMon`, `PsExec`), **`pktmon` → Wireshark**, & the **7-Layer Chaos Engineering Capstone (`Invoke-LeonidaChaos.ps1`)**! |

---

## 📋 Syndicate Appendices & Cheat Sheets

| Reference Guide | What's Inside |
| :--- | :--- |
| 🎛️ **[Tri-Mode Rosetta Stone](./appendices/tri-mode-rosetta-stone.md)** | Side-by-side translation of **60+ admin tasks**: `Desktop MMC (.msc)` ↔ `Windows Admin Center Tool` ↔ `PowerShell Cmdlet`. |
| ⚡ **[PowerShell Server 2025 Cheat Sheet](./appendices/powershell-cheat-sheet.md)** | Rapid copy-paste reference for Networking, AD DS, DNS, DHCP, Storage, PKI, Hyper-V, Clustering, LAPS, and Remoting. |
| 🌐 **[Windows Admin Center v2 Guide](./appendices/wac-extensions-guide.md)** | WAC Gateway architecture, port matrix, SSO Kerberos Constrained Delegation setup, top extensions, and known WAC vs MMC gaps. |
| 🔢 **[IPv4 Subnetting & Leonida Network Plan](./appendices/subnetting-ipv4-guide.md)** | Visual CIDR/VLSM cheat sheet (`10.60.0.0/16`) + DNS record types & port firewall matrix for AD and Hybrid services. |
| 🚓 **[Event ID Wanted List](./appendices/event-id-wanted-list.md)** | Must-know Security, AD DS, Kerberos, DNS, Group Policy, Storage, PKI, and Failover Cluster Event IDs for rapid triage. |
| 🌴 **[GTA VI Lore & Directory Map](./appendices/gtavi-lore-directory-map.md)** | Canonical reference of every Leonida server, static IP, AD Site, OU, user account, security group, share, and dMSA. |
| 🎬 **[Official Microsoft Learn & Video Index](./appendices/official-video-doc-index.md)** | Direct chapter-by-chapter mapping to `learn.microsoft.com` WS 2025 docs, Packt lab topics, and all 17 Greene Tech videos. |
| 📖 **[A–Z Windows Server 2025 Glossary](./GLOSSARY.md)** | Clear definitions of 80+ terms from ABE, ADAC, and Network ATC to dMSA, Hotpatching, QUIC, RODC, S2D, and VBS. |

---

## ⚡ Turnkey PowerShell Lab Kit (`scripts/`)

Want to practice manually first and then automate—or spin up the base GTA VI Active Directory cast in seconds? Check out **[`scripts/`](./scripts/README.md)**:

- [`scripts/00-lab-builder/Deploy-LeonidaBaseVMs.ps1`](./scripts/00-lab-builder/Deploy-LeonidaBaseVMs.ps1) — Automates Hyper-V vSwitches and fast differencing-disk VM creation from your WS 2025 Golden VHDX.
- [`scripts/03-ad-syndicate/Install-LeonidaForest.ps1`](./scripts/03-ad-syndicate/Install-LeonidaForest.ps1) — Promotes `VC-DC01` to `ad.leonida.vc` (WS 2025 mode) and enables the AD Recycle Bin.
- [`scripts/03-ad-syndicate/Import-LeonidaSyndicateAD.ps1`](./scripts/03-ad-syndicate/Import-LeonidaSyndicateAD.ps1) — Creates the entire GTA VI OU hierarchy, AGDLP security groups, Fine-Grained PSOs, and character accounts from [`leonida-users.csv`](./scripts/03-ad-syndicate/leonida-users.csv).
- [`scripts/15-chaos-drill/Invoke-LeonidaChaos.ps1`](./scripts/15-chaos-drill/Invoke-LeonidaChaos.ps1) — Injects 7 realistic enterprise outages across your sandbox for the Mission 15 Capstone Heist.
- [`scripts/15-chaos-drill/Test-LeonidaHealth.ps1`](./scripts/15-chaos-drill/Test-LeonidaHealth.ps1) — Automated 7-layer grading & diagnostic scorecard that verifies your fixes!

---

## 🙋 Getting Help & Contributing

- Stuck on an error? Check **[SUPPORT.md](./SUPPORT.md)** or run `Test-LeonidaHealth.ps1`.
- Want to add a new mission or troubleshooting dispatch? Read **[CONTRIBUTING.md](./CONTRIBUTING.md)**.

## 🤝 Credits, Inspiration & Connect

- **Author & Maintainer**: **[Senuk Dias](https://github.com/SenukDias)** — Portfolio: [senukdias.tech](https://senukdias.tech) | Companion Course: [GitHub Copilot CLI Training](https://copilot-training.senukdias.tech)
- **Technical Authorities**: [Microsoft Learn — Windows Server 2025](https://learn.microsoft.com/en-us/windows-server/get-started/whats-new-in-windows-server-2025), [Microsoft MSLab](https://github.com/microsoft/MSLab), [Greene Tech WS 2025 Hands-On Series](https://www.youtube.com/playlist?list=PLiJmqP3yqkxLvS5tlOtMQVQFbDQs7XlYT), and [Packt Mastering Windows Server 2025 Labs](https://github.com/PacktPublishing/Mastering-Windows-Server-2025---Practical-Labs-for-New-Administrators-).
- **License**: Distributed under the **[MIT License](./LICENSE)**. *(Grand Theft Auto, Vice City, and Leonida character/place names are used purely as playful educational homage; all trademarks belong to their respective owners.)*
