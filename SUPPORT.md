---
title: Support
nav_order: 99
---

# 🙋 Support & Getting Unstuck

Hit a **5-Star Wanted Level (⭐⭐⭐⭐⭐)** error in your Windows Server 2025 lab? Here is how to get back on track fast:

1. **Check the Module's 🚓 Leonida PD Dispatch**: Every chapter (`00`–`15`) includes a dedicated troubleshooting section covering the exact symptoms, Event Log IDs, Windows Admin Center alerts, and PowerShell diagnostic commands for that workload.
2. **Consult the [Event ID Wanted List](./appendices/event-id-wanted-list.md)**: Quick-lookup table for critical Active Directory, Kerberos, DNS, DHCP, SMB, PKI, and Failover Cluster Event IDs.
3. **Consult the [Tri-Mode Rosetta Stone](./appendices/tri-mode-rosetta-stone.md)**: Find the exact equivalent command across Desktop MMC, Windows Admin Center Web, and PowerShell CLI.
4. **Run the Automated Health Checker**: Execute `scripts/15-chaos-drill/Test-LeonidaHealth.ps1` inside your Domain Controller or Admin Workstation to audit DNS, AD replication, NTP, SYSVOL, DHCP, and core services.
5. **Open a GitHub Discussion / Issue**: Include your chapter number, the mode you used (**Desktop GUI**, **WAC Web**, or **PowerShell**), and the output of `Get-ComputerInfo | Select-Object WindowsProductName, OsBuildNumber`.
