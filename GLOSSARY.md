---
title: "📖 Glossary (A–Z)"
nav_order: 90
---

# 📖 Windows Server 2025 & Hybrid Cloud Glossary (A–Z)

Quick-reference terminology across Active Directory, Windows Admin Center, PowerShell, Storage, Networking, PKI, Zero-Trust, and Azure Hybrid Services.

| Term | Full Name & Definition | Mission |
| :--- | :--- | :---: |
| **ABE** | **Access-Based Enumeration** — Hides SMB shared folders/files that a user lacks NTFS Read permission to see. | 03 |
| **ADAC** | **Active Directory Administrative Center** (`dsac.exe`) — Modern PowerShell-backed GUI for AD Recycle Bin, Fine-Grained PSOs, and Dynamic Access Control. | 03, 06 |
| **AD CS** | **Active Directory Certificate Services** — Microsoft's enterprise Public Key Infrastructure (PKI) role for issuing TLS, Smart Card, LDAPS, and SMB over QUIC certificates. | 08 |
| **AD DS** | **Active Directory Domain Services** — Centralized LDAP/Kerberos identity, authentication, computer, and policy directory database (`ntds.dit`). | 03 |
| **ADUC** | **Active Directory Users and Computers** (`dsa.msc`) — Classic MMC snap-in for daily OU, user, computer, and group administration. | 03 |
| **AGDLP** | **Accounts → Global Groups → Domain Local Groups ← Permissions** — Microsoft's recommended nested RBAC group model for assigning resource ACLs. | 03 |
| **Azure Arc** | Cloud management bridge projecting on-premises Windows Server 2025 machines into Azure Resource Manager for governance, Defender, and Hotpatching. | 13 |
| **BitLocker** | Full-volume XTS-AES 128/256 encryption tied to TPM 2.0, PIN, or AD-escrowed recovery passwords. | 02 |
| **CSV** | **Cluster Shared Volume** (`C:\ClusterStorage\VolumeX`) — Simultaneous multi-node read/write ReFS/NTFS filesystem namespace for Hyper-V & S2D clusters. | 11 |
| **Credential Guard** | Uses Virtualization-Based Security (VBS) to isolate NTLM hashes and Kerberos TGTs inside `LsaIso.exe`, defeating Pass-the-Hash tools like Mimikatz. | 12 |
| **DFS-N / DFSR** | **Distributed File System Namespaces & Replication** — Unified UNC path (`\\ad.leonida.vc\syndicate`) backed by multi-master block-level delta replication. | 07 |
| **dMSA** | **Delegated Managed Service Account** *(New in WS 2025)* — Machine-bound AD service identity with automatic password management that seamlessly supersedes legacy static service accounts. | 08 |
| **DTrace** | **Dynamic Tracing** *(Native in WS 2025)* — Real-time kernel, syscall, and user-mode instrumentation tool (`dtrace.exe`) built directly into Windows Server 2025. | 15 |
| **EFS** | **Encrypting File System** — Per-file/folder user-certificate NTFS encryption (distinct from full-volume BitLocker). | 02 |
| **FSMO** | **Flexible Single Master Operations** — The 5 special AD roles (Schema, Domain Naming, PDC Emulator, RID, Infrastructure Master) preventing multi-master conflicts. | 06 |
| **FSRM** | **File Server Resource Manager** (`fsrm.msc`) — Enforces folder storage quotas, extension file screens (ransomware blocks), and storage reports. | 04 |
| **GPU-P** | **GPU Partitioning** — Slices a physical GPU across multiple Hyper-V VMs with Live Migration & High Availability support in Windows Server 2025. | 11 |
| **Hotpatching** | *(Broadly expanded in WS 2025 via Azure Arc)* — Patches in-memory OS code for monthly security updates with **zero server reboots**. | 13 |
| **JEA** | **Just Enough Administration** — PowerShell WinRM constrained endpoints allowing non-admin operators to run strictly allowlisted cmdlets. | 10 |
| **KCC / ISTG** | **Knowledge Consistency Checker / Inter-Site Topology Generator** — Automatically calculates intra-site and inter-site AD replication ring topologies. | 06 |
| **LAPS** | **Windows Local Administrator Password Solution** — Native AD/Entra-backed automatic rotation and encryption of unique per-server local admin passwords/passphrases. | 12 |
| **Network ATC** | Intent-based host network automation in WS 2025 configuring Switch Embedded Teaming (SET), VLANs, QoS, and RDMA across cluster nodes automatically. | 11 |
| **PktMon** | **Packet Monitor** (`pktmon.exe`) — Built-in inbox network packet sniffer capable of exporting `.pcapng` files directly for Wireshark without extra drivers. | 15 |
| **PSO** | **Password Settings Object** — Fine-Grained Password Policy applied directly to specific security groups (e.g., 20-char passphrases for Tier-0 Admins). | 06 |
| **ReFS** | **Resilient File System** — Next-gen corruption-healing filesystem featuring block cloning and **native deduplication + compression in WS 2025**. | 07 |
| **RODC** | **Read-Only Domain Controller** — Branch-office DC holding a read-only `ntds.dit` copy and strict Password Replication Policy (PRP) for physical theft resilience. | 06 |
| **RSAT** | **Remote Server Administration Tools** — Optional Windows 11 features providing all MMC consoles (`dsa.msc`, `gpmc.msc`, etc.) on an admin workstation. | 03 |
| **S2D** | **Storage Spaces Direct** — Hyperconverged software-defined storage pooling local NVMe/SSD drives across cluster nodes over SMB3/RDMA. | 11 |
| **SConfig** | **Server Configuration** (`sconfig`) — Built-in PowerShell text menu launching automatically on Windows Server 2025 Server Core for IP, domain, and update setup. | 01 |
| **Secured-Core** | Hardware-rooted security baseline combining TPM 2.0, Secure Boot, System Guard DRTM, DMA protection, VBS, and HVCI. | 12 |
| **SET** | **Switch Embedded Teaming** — Modern Hyper-V vSwitch NIC teaming replacing deprecated LBFO teams, supporting RDMA and Network ATC. | 09, 11 |
| **SMB over QUIC** | *(Included in WS 2025 Standard & Datacenter)* — Wraps SMB file traffic inside TLS 1.3 over UDP/443 ("SMB VPN") for safe file sharing across untrusted networks. | 07 |
| **SMS** | **Storage Migration Service** — Windows Admin Center tool that inventories, transfers, and cuts over legacy file servers (preserving IP, name, and ACLs). | 14 |
| **VSS** | **Volume Shadow Copy Service** — Block-level point-in-time volume snapshots powering Windows Server Backup and "Previous Versions" user file restore. | 04 |
| **WAC v2** | **Windows Admin Center v2** — Modernized `.NET Core` web-based remote management gateway for on-premises and Azure Arc hybrid Windows Servers. | 02 |
| **WDAC** | **Windows Defender Application Control (App Control for Business)** — Kernel-enforced code integrity allowlisting blocking untrusted binaries and scripts. | 12 |
| **32 KB AD Pages** | *(New in WS 2025 AD DS)* — Quadruples JET database page size from legacy 8 KB to 32 KB, lifting multi-valued attribute caps dramatically. | 03, 14 |

---

[![Vice City HQ](./images/buttons/nav-hq.svg)](./README.md)
