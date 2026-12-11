---
title: "🏠 Home: Vice City HQ"
layout: home
nav_order: 1
permalink: /
---

![Windows Server 2025: The Leonida Syndicate Lab](./images/banners/leonida-ws2025-banner.png)

[![License: MIT](https://img.shields.io/badge/License-MIT-FFD36E?style=flat-square&logo=open-source-initiative&logoColor=000)](./LICENSE)&ensp;
[![GitHub Repo](https://img.shields.io/badge/GitHub-Repository-FF2D95?style=flat-square&logo=github&logoColor=fff)](https://github.com/SenukDias/Windows-Server-Tutorial)&ensp;
[![Windows Server 2025](https://img.shields.io/badge/OS-Windows_Server_2025-00E5FF?style=flat-square&logo=windows&logoColor=fff)](https://learn.microsoft.com/en-us/windows-server/get-started/whats-new-in-windows-server-2025)&ensp;
[![Tri-Mode Lab](https://img.shields.io/badge/Modes-Desktop_GUI_%7C_WAC_Web_%7C_PowerShell-7B2CBF?style=flat-square&logo=powershell&logoColor=fff)](./appendices/tri-mode-rosetta-stone.md)

# 🌴 Windows Server 2025: *The Leonida Syndicate Lab*

Welcome to the interactive web training portal for **Windows Server 2025: The Leonida Syndicate Lab**! Track your **Syndicate Rank** in the left sidebar, use instant search (`/` or top search bar) across every Event ID and PowerShell cmdlet, and toggle seamlessly between **🖥️ Desktop GUI**, **🌐 Windows Admin Center Web**, and **⚡ PowerShell CLI** inside every mission.

[![Start Lab Prologue](./images/buttons/start-mission-00.svg)](./00-prologue-leonida-lab-setup/README.md)&ensp;
[![Tri-Mode Rosetta Stone](./images/buttons/tri-mode-rosetta.svg)](./appendices/tri-mode-rosetta-stone.md)&ensp;
[![PowerShell Lab Scripts](./images/buttons/powershell-lab-kit.svg)](./scripts/README.md)

---

## 🎛️ Three Ways to Master Every Mission

![Tri-Mode Showcase](./images/banners/tri-mode-showcase.svg)

Every lab module in this portal provides **1-click Vice City Neon Mode Tabs**:

1. **🖥️ Desktop Experience GUI**: Local Server Manager, MMC snap-ins (`dsa.msc`, `gpmc.msc`, `certsrv.msc`, `cluadmin.msc`), and Windows 11 RSAT with annotated visual checkpoints.
2. **🌐 Windows Admin Center v2 Web (`https://vc-wac01.ad.leonida.vc`)**: Browser-based administration of both Desktop and headless Server Core servers, including Azure Hybrid Center and SMB over QUIC wizards.
3. **⚡ PowerShell 7 & Server Core CLI**: Copyable idempotent cmdlets, `SConfig`, OpenSSH, `dtrace`, `pktmon`, and turnkey automation scripts.

---

## 📚 16-Mission Learning Path (Beginner → Expert)

![3-Tier Learning Path](./images/banners/learning-path.svg)

| Mission | Tier | Chapter | Key Technologies |
| :---: | :---: | :--- | :--- |
| **00** | 🟣 Prologue | [Welcome to Leonida: Lab Setup & Golden Images](./00-prologue-leonida-lab-setup/README.md) | Hyper-V vSwitches, Sysprep Golden VHDX, Differencing Disks |
| **01** | 🟢 Street Level | [Getting Started with Windows Server 2025](./01-getting-started-ws2025/README.md) | Editions, Desktop vs Server Core, `SConfig`, IPv4/IPv6 Subnetting |
| **02** | 🟢 Street Level | [Managing Windows Server 2025](./02-managing-server-2025/README.md) | Server Manager, MMC, OpenSSH, WinGet, **WAC v2**, EFS & BitLocker |
| **03** | 🟢 Street Level | [Active Directory Syndicate Administration](./03-active-directory-syndicate/README.md) | `ad.leonida.vc` Forest, Core 2nd DC, OUs, SMB, GPO, DNS, DHCP, RDS |
| **04** | 🟢 Street Level | [Monitoring, Backup & Maintenance](./04-monitoring-and-maintenance/README.md) | Windows Server Backup, VSS, Event Logs, FSRM Quotas, PerfMon |
| **05** | 🟢 Street Level | [Web (IIS), Hyper-V, Containers & Printing](./05-workloads-web-hyperv-containers/README.md) | IIS *Only Raw* Portal, Nested Hyper-V, `containerd`/Docker, Print GPO |
| **06** | 🟡 Syndicate Boss | [Multi-Site AD, FSMO, NTP & RODCs](./06-advanced-ad-sites-fsmo-time/README.md) | Sites & Services, 5 FSMO Roles, Authoritative NTP, `KEYS-RODC01`, PSOs |
| **07** | 🟡 Syndicate Boss | [Modern Storage: ReFS Dedup, DFS & SMB over QUIC](./07-modern-storage-dfs-smb-quic/README.md) | Storage Spaces, ReFS Native Dedup, DFS-N/DFSR, **SMB over QUIC**, iSCSI |
| **08** | 🟡 Syndicate Boss | [Enterprise PKI (AD CS) & Delegated MSA (dMSA)](./08-pki-certificates-identity/README.md) | 2-Tier PKI, Auto-Enrollment, LDAPS, **WS 2025 dMSA** Service Accounts |
| **09** | 🟡 Syndicate Boss | [Advanced Networking: HA DHCP, DNSSEC, VPN & NPS](./09-advanced-networking-vpn-ipam/README.md) | DHCP Failover, Split-Brain DNS, DNSSEC, IKEv2 VPN, NPS RADIUS, SET |
| **10** | 🟡 Syndicate Boss | [Fleet Automation: Unattended, DSC & JEA](./10-deployment-automation-dsc/README.md) | `autounattend.xml`, PowerShell DSC, Just Enough Administration (JEA) |
| **11** | 🔴 Kingpin | [Failover Clustering, S2D, Network ATC & GPU-P](./11-failover-clustering-s2d-network-atc/README.md) | Quorum, Workgroup Clusters, Storage Spaces Direct, **Network ATC**, GPU-P |
| **12** | 🔴 Kingpin | [Zero-Trust Hardening: Secured-Core, LAPS & VBS](./12-zero-trust-hardening-secured-core/README.md) | Secured-Core, Credential Guard, **WS 2025 LAPS**, Tier-0 Silos, WDAC |
| **13** | 🔴 Kingpin | [Hybrid Cloud: Azure Arc, Hotpatching & Entra ID](./13-hybrid-cloud-azure-arc-hotpatching/README.md) | **Azure Arc**, **Zero-Reboot Hotpatching**, Entra Cloud Sync, File Sync |
| **14** | 🔴 Kingpin | [Disaster Recovery, SMS Migration & 32KB AD Pages](./14-disaster-recovery-migration-upgrades/README.md) | Hyper-V Replica, ASR, Storage Migration Service, **32KB AD Database** |
| **15** | 🏆 Capstone | [Expert Diagnostics (`dtrace`, `pktmon`) & Capstone Heist](./15-capstone-heist-expert-troubleshooting/README.md) | Native `dtrace`, Sysinternals, `pktmon`, **7-Layer Chaos Recovery Drill** |

---

## 📋 Quick-Jump Reference Dossiers

- 🎛️ **[Tri-Mode Rosetta Stone (GUI ↔ WAC ↔ PowerShell)](./appendices/tri-mode-rosetta-stone.md)**
- 🌴 **[GTA VI Lore & Leonida Directory Map](./appendices/gtavi-lore-directory-map.md)**
- ⚡ **[PowerShell Server 2025 Cheat Sheet](./appendices/powershell-cheat-sheet.md)**
- 🌐 **[Windows Admin Center v2 Extensions & Delegation Guide](./appendices/wac-extensions-guide.md)**
- 🔢 **[IPv4 Subnetting & Firewall Port Matrix](./appendices/subnetting-ipv4-guide.md)**
- 🚓 **[Event ID Wanted List](./appendices/event-id-wanted-list.md)**
- 🎬 **[Official Microsoft Learn & Video Briefing Index](./appendices/official-video-doc-index.md)**
- 📖 **[A–Z Windows Server 2025 Glossary](./GLOSSARY.md)**
