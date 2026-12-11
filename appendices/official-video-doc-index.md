---
title: "🎬 Appendix: Official MS Learn & Video Index"
nav_order: 86
---

# 🎬 Official Microsoft Learn, Packt & Greene Tech Video Briefing Index

Every mission in *The Leonida Syndicate Lab* synthesizes official Microsoft engineering documentation with the **17-video Greene Tech Hands-On Training Course** and **Packt Practical Labs**. Use this master index for deep supplemental study.

---

## 1. Official Microsoft Learn Authorities (`learn.microsoft.com`)

* 🆕 **[What's New in Windows Server 2025](https://learn.microsoft.com/en-us/windows-server/get-started/whats-new-in-windows-server-2025)** — Official release capabilities across AD DS 32k pages, dMSA, Hotpatching, SMB over QUIC, ReFS dedup, Hyper-V GPU-P, and Azure Arc.
* 🖥️ **[Comparison of Windows Server 2025 Editions](https://learn.microsoft.com/en-us/windows-server/get-started/editions-comparison)** — Standard vs. Datacenter vs. Datacenter: Azure Edition locks & limits.
* 🌐 **[Windows Admin Center Overview & Modernized Gateway](https://learn.microsoft.com/en-us/windows-server/manage/windows-admin-center/overview)** — Architecture, installation, RBKCD SSO delegation, and extensions.
* 👑 **[Active Directory Domain Services (AD DS) Overview](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/virtual-dc/active-directory-domain-services-overview)** — Forests, domains, OUs, FSMO roles, dMSAs, and Windows LAPS.
* 🔒 **[SMB over QUIC in Windows Server 2025](https://learn.microsoft.com/en-us/windows-server/storage/file-server/smb-over-quic)** — Certificate requirements, WAC setup, and PowerShell `New-SmbServerCertificateMapping`.
* ⚡ **[Failover Clustering, Storage Spaces Direct & Network ATC](https://learn.microsoft.com/en-us/windows-server/failover-clustering/failover-clustering-overview)** — Quorum models, workgroup clusters, S2D, and `Add-NetIntent`.
* ☁️ **[Hotpatch for Windows Server 2025 (Azure Arc)](https://learn.microsoft.com/en-us/windows-server/get-started/hotpatch)** — Zero-reboot security update lifecycle for Azure Arc-enabled servers.
* 🛠️ **[Microsoft Official `MSLab` Repo](https://github.com/microsoft/MSLab)** & **[`Windows-Server-on-Azure` Lab](https://github.com/microsoft/Windows-Server-on-Azure)**.

---

## 2. Greene Tech 17-Video Hands-On Playlist Mapping

👉 **Full Playlist:** [Windows Server 2025: Hands-On Training Course (`PLiJmqP3yqkxLvS5tlOtMQVQFbDQs7XlYT`)](https://www.youtube.com/playlist?list=PLiJmqP3yqkxLvS5tlOtMQVQFbDQs7XlYT)

| Video # | Greene Tech Video Title | Mapped Leonida Mission |
| :---: | :--- | :---: |
| **01** | *Windows Server 2025 Training - Course Intro* | [Mission 01](../01-getting-started-ws2025/README.md) |
| **02** | *Hyper-V / Virtualization Lab Deployment* | [Mission 00](../00-prologue-leonida-lab-setup/README.md) |
| **03** | *Active Directory Domain Services Install (Domain Controller)* | [Mission 03](../03-active-directory-syndicate/README.md) |
| **04** | *Active Directory Users, Groups, and OU Management* | [Mission 03](../03-active-directory-syndicate/README.md) |
| **05** | *Server Core Install & Implementing a Second Domain Controller (DC)* | [Mission 01](../01-getting-started-ws2025/README.md) & [Mission 03](../03-active-directory-syndicate/README.md) |
| **06** | *Windows Server 2025 - DNS Overview and Configuration* | [Mission 03](../03-active-directory-syndicate/README.md) |
| **07** | *Windows Server 2025 - DHCP Overview and Configuration* | [Mission 03](../03-active-directory-syndicate/README.md) |
| **08** | *Windows 11 VM & RSAT Tools Installation* | [Mission 03](../03-active-directory-syndicate/README.md) |
| **09** | *Group Policy Objects (GPO) Configuration How-To & Best Practices* | [Mission 03](../03-active-directory-syndicate/README.md) |
| **10** | *Active Directory Sites & Services Configuration / Overview* | [Mission 06](../06-advanced-ad-sites-fsmo-time/README.md) |
| **11** | *Active Directory FSMO Roles & How to Move Them* | [Mission 06](../06-advanced-ad-sites-fsmo-time/README.md) |
| **12** | *Active Directory Time Synchronization: NTP Hierarchy to Prevent Time Skew* | [Mission 06](../06-advanced-ad-sites-fsmo-time/README.md) |
| **13** | *How to Install and Use Windows Admin Center* | [Mission 02](../02-managing-server-2025/README.md) |
| **14** | *Creating Golden Images with Hyper-V* | [Mission 00](../00-prologue-leonida-lab-setup/README.md) |
| **15** | *Windows File Server Configuration (How-To)* | [Mission 03](../03-active-directory-syndicate/README.md) & [Mission 04](../04-monitoring-and-maintenance/README.md) |
| **16** | *Windows Server DFS Configuration* | [Mission 07](../07-modern-storage-dfs-smb-quic/README.md) |
| **17** | *Windows Server DFSR Configuration* | [Mission 07](../07-modern-storage-dfs-smb-quic/README.md) |

---

## 3. Packt Practical Labs Repository Cross-Reference

👉 **Companion Repo:** [`PacktPublishing/Mastering-Windows-Server-2025---Practical-Labs-for-New-Administrators-`](https://github.com/PacktPublishing/Mastering-Windows-Server-2025---Practical-Labs-for-New-Administrators-)

* **`S02`–`S03`** *(Beginner's Guide, What's New, Editions, Post-Install Checklist, IPv4 & Subnetting)* → Integrated into **[Mission 01](../01-getting-started-ws2025/README.md)** & **[Subnetting Appendix](./subnetting-ipv4-guide.md)**.
* **`S04`, `S09`, `S10`** *(AD Basics, DNS Records, DHCP, GPO, Roles, Remote Desktop Services)* → Integrated into **[Mission 02](../02-managing-server-2025/README.md)** & **[Mission 03](../03-active-directory-syndicate/README.md)**.
* **`S05`** *(What is Hyper-V)* → Integrated into **[Mission 00](../00-prologue-leonida-lab-setup/README.md)** & **[Mission 05](../05-workloads-web-hyperv-containers/README.md)**.
* **`S06`** *(Windows Server Storage Spaces Cheat Sheet)* → Expanded with WS 2025 ReFS Native Dedup in **[Mission 07](../07-modern-storage-dfs-smb-quic/README.md)** & **S2D in [Mission 11](../11-failover-clustering-s2d-network-atc/README.md)**.
* **`S07`** *(PowerShell Beginner Cheat Sheet)* → Expanded in **[PowerShell Cheat Sheet](./powershell-cheat-sheet.md)**.
* **`S08`** *(Backup Types & Common Event Logs)* → Integrated into **[Mission 04](../04-monitoring-and-maintenance/README.md)** & **[Event ID Wanted List](./event-id-wanted-list.md)**.

---

[![Vice City HQ](../images/buttons/nav-hq.svg)](../README.md)
