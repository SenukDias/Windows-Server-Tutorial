---
title: "🌐 Appendix: Windows Admin Center v2 Guide"
nav_order: 83
---

# 🌐 Windows Admin Center v2 (Modernized Gateway) Field Guide

Windows Admin Center (WAC) v2 is our **Mode B** web management plane across *The Leonida Syndicate Lab*, enabling browser-based administration of headless **Server Core** and **Desktop Experience** nodes alike from `https://vc-wac01.ad.leonida.vc`.

---

## 1. WAC Deployment Modes & Port Architecture

| Deployment Mode | Default Port | Best For | Architecture Notes |
| :--- | :---: | :--- | :--- |
| **Local Client Mode** *(Win 11 `VC-PAW01`)* | `https://localhost:6516` | **16 GB RAM Starter Labs** | Zero extra VM needed! Runs directly on your Windows 11 Admin Workstation. |
| **Gateway Server Mode** *(WS 2025 `VC-WAC01`)* | `https://vc-wac01.ad.leonida.vc` (`TCP/443`) | **Standard & Kingpin Labs / Enterprise Production** | Centralized HTTPS gateway allowing multiple admins (`adm-lucia`, `svc-ops-jason`, `c.hampton`) to connect via Edge/Chrome. |

### Network Ports Required by WAC
* **Browser (`VC-PAW01`) → WAC Gateway (`VC-WAC01`)**: `TCP/443` (HTTPS TLS 1.2/1.3).
* **WAC Gateway (`VC-WAC01`) → Managed Target Servers (`VC-DC01`, `VC-DC02-CORE`, etc.)**:
  * **WinRM over HTTP**: `TCP/5985` (encrypted via Kerberos/NTLM payload encryption inside AD!).
  * **WinRM over HTTPS**: `TCP/5986` (required for non-domain Grassrivers workgroup nodes).
  * **SMB (File Transfer / Extension Push)**: `TCP/445`.
  * **Browser RDP Console Blade**: `TCP/3389`.

---

## 2. Solving the "Double-Hop" Problem (Kerberos Constrained Delegation)

When you log into `https://vc-wac01.ad.leonida.vc` from `VC-PAW01` (Hop 1) and ask `VC-WAC01` to connect to `VC-FS01` on your behalf (Hop 2), Kerberos blocks credential forwarding by default unless **Resource-Based Kerberos Constrained Delegation (RBKCD)** is configured!

```powershell
# Run as Tier-0 Admin (adm-lucia) to allow VC-WAC01 to manage all Leonida servers seamlessly via SSO:
$Gateway = Get-ADComputer -Identity 'VC-WAC01'
$Targets = 'VC-DC01','VC-DC02-CORE','VC-FS01','VC-CA01','VC-WEB01','VC-RDS01','KEYS-RODC01','PG-HV01','PG-HV02'

foreach ($Node in $Targets) {
    Set-ADComputer -Identity $Node -PrincipalsAllowedToDelegateToAccount $Gateway
}
```

---

## 3. Essential WAC Extensions Installed in Our Lab

1. **Active Directory, DNS & DHCP** *(Preview/GA Extensions)* — Manage OUs, users, groups, DNS zones/records, and DHCP scopes in browser.
2. **Files & File Sharing** — Includes the dedicated **Configure SMB over QUIC** TLS certificate & client allowlist wizard!
3. **Containers** — Inspect Windows Server 2025 `containerd` / Docker images, logs, and running containers on `VC-WEB01`.
4. **Security** — One-screen **Secured-Core Server** hardware compliance dashboard (TPM 2.0, VBS, HVCI, System Guard, Boot DMA).
5. **Packet Monitoring** — Visual UI wrapper around inbox `pktmon.exe` with 1-click `.pcapng` Wireshark export.
6. **Storage Migration Service (SMS)** — Full GUI orchestrator for migrating legacy Windows/Linux Samba file servers to WS 2025.
7. **Azure Hybrid Center** — Onboard to **Azure Arc**, toggle **WS 2025 Hotpatching**, configure **Azure File Sync**, and link **Azure Backup**.

---

## 4. Honest Engineering Matrix: Where WAC Shines vs. Where You Still Need MMC / PowerShell

| Capability | Use WAC v2 Web? | Recommended Primary Plane |
| :--- | :---: | :--- |
| Server Core day-to-day metrics, Services, Certs, Firewall, Roles, Updates | ✅ **10/10** | **🌐 WAC v2 Web** |
| Configuring **SMB over QUIC**, **S2D Clusters**, **SMS Migrations**, & **Azure Arc** | ✅ **10/10** | **🌐 WAC v2 Web** *or* **⚡ PowerShell** |
| Editing deep **Group Policy Objects (GPO ADMX settings)** | ⚠️ *Gap* | **🖥️ `gpmc.msc` (RSAT / Desktop)** |
| Designing **AD Sites, Subnets, FSMO Seizures, & PKI Certificate Templates** | ⚠️ *Gap* | **🖥️ `dssite.msc` / `certtmpl.msc`** + **⚡ PowerShell** |
| Bulk creating 500 AD users, **dMSA migration**, or **Network ATC intents** | ⚠️ *Partial* | **⚡ PowerShell 7 CLI** |

---

[![Vice City HQ](../images/buttons/nav-hq.svg)](../README.md)
