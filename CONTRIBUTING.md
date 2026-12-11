---
title: Contributing
nav_exclude: true
---

# 🤝 Contributing to *The Leonida Syndicate Lab*

Welcome to **Windows Server 2025: The Leonida Syndicate Lab**! Contributions that expand hands-on lab coverage, improve clarity, or add real-world troubleshooting dispatches are highly appreciated.

## 🌴 Tri-Mode Lab Authoring Standard

Every technical lab exercise in this repository **must** maintain our **Tri-Mode Administration Standard**:

1. **🖥️ Mode A — Desktop Experience (GUI / Server Manager / MMC / RSAT)**: Exact click-path steps with screenshots or UI callouts.
2. **🌐 Mode B — Windows Admin Center v2 (Modern Web UI)**: Browser-based remote management steps via `https://vc-wac01.ad.leonida.vc` (or an explicit *WAC Coverage Gap Note* if the feature is MMC/PowerShell-only).
3. **⚡ Mode C — PowerShell & Server Core CLI**: Idempotent PowerShell 5.1 / PowerShell 7 cmdlets, remote `Invoke-Command` / `ssh` notes, and verification commands.
4. **🚓 Leonida PD Dispatch (Troubleshooting)**: At least 2 realistic failure scenarios with Event IDs, symptoms, and step-by-step fixes across GUI, WAC, and PowerShell.

## 🎨 GTA VI Lore & Naming Consistency

* **Forest / Root Domain**: `ad.leonida.vc` (Child Domain: `keys.ad.leonida.vc`)
* **AD Sites**: `ViceCity-HQ` (`10.60.10.0/24`), `LeonidaKeys` (`10.60.20.0/24`), `PortGellhorn` (`10.60.30.0/24`), `Grassrivers-Edge` (`10.60.40.0/24`)
* **Characters & OUs**: Refer to [GTA VI Lore & Directory Map](./appendices/gtavi-lore-directory-map.md) before introducing new users, groups, or server hostnames.

## 🧪 Local Validation Before Submitting a PR

Run the repository validator to verify internal Markdown links, SVG integrity, and file structure:

```bash
python scripts/00-lab-builder/validate_repo.py
```
