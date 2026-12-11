---
title: "⚡ Turnkey PowerShell Lab Scripts"
nav_order: 87
---

# ⚡ Leonida Syndicate Turnkey PowerShell Lab Kit (`scripts/`)

Every configuration in *The Leonida Syndicate Lab* can be performed manually across **🖥️ Desktop GUI**, **🌐 Windows Admin Center Web**, and **⚡ PowerShell CLI**. Once you understand the mechanics—or whenever you want to rebuild a clean sandbox in minutes—use these production-grade PowerShell scripts.

> ⚠️ **Sandbox Warning:** Execute these scripts **only** inside isolated Hyper-V / VMware / Proxmox / Azure lab environments. Never run forest promotion or chaos scripts on a production corporate network.

| Script / Asset | Mission | Purpose |
| :--- | :---: | :--- |
| [`00-lab-builder/Deploy-LeonidaBaseVMs.ps1`](./00-lab-builder/Deploy-LeonidaBaseVMs.ps1) | **00** | Creates `Leonida-Internal-vSwitch` and rapidly clones Gen 2 + vTPM differencing-disk VMs from a Sysprepped Windows Server 2025 Golden VHDX. |
| [`03-ad-syndicate/Install-LeonidaForest.ps1`](./03-ad-syndicate/Install-LeonidaForest.ps1) | **03** | Assigns static IPv4 (`10.60.10.10/24`), promotes `VC-DC01` to the `ad.leonida.vc` Windows Server 2025 forest, and creates reverse DNS zones. |
| [`03-ad-syndicate/leonida-users.csv`](./03-ad-syndicate/leonida-users.csv) | **03** | Canonical GTA VI character dataset (Lucia, Jason, Boobie Ike, Dre'Quan Priest, Bae-Luxe, Roxy, Cal Hampton, Raul Bautista, Brian Heder, & Tier-0 admins). |
| [`03-ad-syndicate/Import-LeonidaSyndicateAD.ps1`](./03-ad-syndicate/Import-LeonidaSyndicateAD.ps1) | **03, 06** | Enables the AD Recycle Bin, builds the complete Leonida OU tree, provisions AGDLP security groups, imports `leonida-users.csv`, and applies Fine-Grained PSOs. |
| [`15-chaos-drill/Invoke-LeonidaChaos.ps1`](./15-chaos-drill/Invoke-LeonidaChaos.ps1) | **15** | **Capstone Heist Chaos Injector**: Simulates 7 realistic enterprise outages across DNS, NTP, AD accounts, GPO links, SMB over QUIC firewall rules, and services. |
| [`15-chaos-drill/Test-LeonidaHealth.ps1`](./15-chaos-drill/Test-LeonidaHealth.ps1) | **15** | **Automated 7-Layer Health Scorecard**: Audits your fixes and awards your *Kingpin of Leonida* pass badge when all 7 checks turn `[PASS]`! |

---

[![Vice City HQ](../images/buttons/nav-hq.svg)](../README.md)
