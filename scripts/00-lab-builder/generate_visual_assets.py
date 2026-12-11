#!/usr/bin/env python3
"""
Generates crisp, zero-dependency SVG visual assets for Windows Server 2025: The Leonida Syndicate Lab:
1. Official-style Technology Vector Logos (images/logos/*.svg)
2. GTA VI Retro-Modern Neon Action Buttons & Tri-Mode Badges (images/buttons/*.svg)
3. 16 GTA VI Mission Chapter Header Banners (images/chapters/ch00-banner.svg .. ch15-banner.svg)
4. 48 Annotated Tri-Mode UI Captures: Desktop GUI, Windows Admin Center Web, and PowerShell/SConfig CLI
   for every chapter 00..15 (images/screenshots/chXX/{desktop,wac,cli}.svg)
"""

import html
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LOGOS_DIR = ROOT / "images" / "logos"
BUTTONS_DIR = ROOT / "images" / "buttons"
CHAPTERS_DIR = ROOT / "images" / "chapters"
SCREENSHOTS_DIR = ROOT / "images" / "screenshots"

for d in (LOGOS_DIR, BUTTONS_DIR, CHAPTERS_DIR, SCREENSHOTS_DIR):
    d.mkdir(parents=True, exist_ok=True)


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


# ============================================================================
# 1. TECHNOLOGY LOGOS & SITE BRAND MARKS
# ============================================================================
def generate_logos() -> None:
    # Windows Server 4-pane geometric mark
    (LOGOS_DIR / "windows-server.svg").write_text(
        """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">
  <defs>
    <linearGradient id="wsBlue" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#00E5FF"/>
      <stop offset="100%" stop-color="#0078D4"/>
    </linearGradient>
  </defs>
  <rect x="6" y="6" width="24" height="24" rx="3" fill="url(#wsBlue)"/>
  <rect x="34" y="6" width="24" height="24" rx="3" fill="url(#wsBlue)"/>
  <rect x="6" y="34" width="24" height="24" rx="3" fill="url(#wsBlue)"/>
  <rect x="34" y="34" width="24" height="24" rx="3" fill="url(#wsBlue)"/>
</svg>""",
        encoding="utf-8",
    )

    # Microsoft Azure mark
    (LOGOS_DIR / "azure.svg").write_text(
        """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">
  <defs>
    <linearGradient id="az1" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#3CCBF4"/>
      <stop offset="100%" stop-color="#0078D4"/>
    </linearGradient>
    <linearGradient id="az2" x1="0%" y1="100%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#005BA1"/>
      <stop offset="100%" stop-color="#00A4EF"/>
    </linearGradient>
  </defs>
  <polygon points="26,8 8,52 23,52 36,20" fill="url(#az1)"/>
  <polygon points="36,20 27,42 42,50 18,56 56,56" fill="url(#az2)"/>
</svg>""",
        encoding="utf-8",
    )

    # Azure Arc hybrid mark
    (LOGOS_DIR / "azure-arc.svg").write_text(
        """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">
  <defs>
    <linearGradient id="arcGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#00E5FF"/>
      <stop offset="55%" stop-color="#7B2CBF"/>
      <stop offset="100%" stop-color="#FF2D95"/>
    </linearGradient>
  </defs>
  <rect x="4" y="4" width="56" height="56" rx="12" fill="#130F2B" stroke="url(#arcGrad)" stroke-width="3"/>
  <path d="M14 42 C14 22, 50 22, 50 42" fill="none" stroke="url(#arcGrad)" stroke-width="5" stroke-linecap="round"/>
  <circle cx="14" cy="42" r="4" fill="#00E5FF"/>
  <circle cx="32" cy="26" r="4.5" fill="#FFD36E"/>
  <circle cx="50" cy="42" r="4" fill="#FF2D95"/>
</svg>""",
        encoding="utf-8",
    )

    # PowerShell 7 console mark
    (LOGOS_DIR / "powershell.svg").write_text(
        """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">
  <defs>
    <linearGradient id="psGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#1A264D"/>
      <stop offset="100%" stop-color="#0B132B"/>
    </linearGradient>
  </defs>
  <polygon points="12,10 58,10 52,54 6,54" rx="6" fill="url(#psGrad)" stroke="#00E5FF" stroke-width="3"/>
  <polyline points="19,22 31,32 17,42" fill="none" stroke="#00E5FF" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>
  <line x1="32" y1="43" x2="45" y2="43" stroke="#FF2D95" stroke-width="4.5" stroke-linecap="round"/>
</svg>""",
        encoding="utf-8",
    )

    # Windows Admin Center Web Portal mark
    (LOGOS_DIR / "wac.svg").write_text(
        """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">
  <rect x="5" y="9" width="54" height="46" rx="8" fill="#151030" stroke="#FF2D95" stroke-width="3"/>
  <line x1="5" y1="20" x2="59" y2="20" stroke="#FF2D95" stroke-width="2"/>
  <circle cx="13" cy="14.5" r="2.2" fill="#FF7A2F"/>
  <circle cx="20" cy="14.5" r="2.2" fill="#FFD36E"/>
  <circle cx="27" cy="14.5" r="2.2" fill="#00E5FF"/>
  <rect x="12" y="26" width="12" height="22" rx="2" fill="#251D4D"/>
  <rect x="28" y="26" width="24" height="9" rx="2" fill="#00E5FF" opacity="0.85"/>
  <rect x="28" y="39" width="11" height="9" rx="2" fill="#FF2D95" opacity="0.85"/>
  <rect x="41" y="39" width="11" height="9" rx="2" fill="#FFD36E" opacity="0.85"/>
</svg>""",
        encoding="utf-8",
    )

    # Active Directory hierarchy mark
    (LOGOS_DIR / "active-directory.svg").write_text(
        """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">
  <rect x="4" y="4" width="56" height="56" rx="12" fill="#14102E" stroke="#FFD36E" stroke-width="2.5"/>
  <polygon points="32,11 13,47 51,47" fill="none" stroke="#00E5FF" stroke-width="3"/>
  <circle cx="32" cy="14" r="5" fill="#FF2D95"/>
  <circle cx="15" cy="46" r="5" fill="#00E5FF"/>
  <circle cx="49" cy="46" r="5" fill="#00E5FF"/>
  <circle cx="32" cy="34" r="4.5" fill="#FFD36E"/>
</svg>""",
        encoding="utf-8",
    )

    # Hyper-V virtualization layers mark
    (LOGOS_DIR / "hyperv.svg").write_text(
        """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">
  <polygon points="32,10 56,22 32,34 8,22" fill="#00E5FF" opacity="0.9"/>
  <polygon points="32,22 56,34 32,46 8,34" fill="#FF2D95" opacity="0.85"/>
  <polygon points="32,34 56,46 32,58 8,46" fill="#7B2CBF" opacity="0.9"/>
</svg>""",
        encoding="utf-8",
    )

    # Leonida Syndicate Header Brand Logo + Favicon
    brand_svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 260 56" width="260" height="56">
  <defs>
    <linearGradient id="viceGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FFD36E"/>
      <stop offset="35%" stop-color="#FF7A2F"/>
      <stop offset="70%" stop-color="#FF2D95"/>
      <stop offset="100%" stop-color="#00E5FF"/>
    </linearGradient>
  </defs>
  <rect x="2" y="4" width="48" height="48" rx="10" fill="#130F2B" stroke="url(#viceGrad)" stroke-width="2.5"/>
  <rect x="11" y="13" width="13" height="13" rx="2" fill="#FFD36E"/>
  <rect x="28" y="13" width="13" height="13" rx="2" fill="#FF7A2F"/>
  <rect x="11" y="30" width="13" height="13" rx="2" fill="#FF2D95"/>
  <rect x="28" y="30" width="13" height="13" rx="2" fill="#00E5FF"/>
  <text x="60" y="25" font-family="Arial Black, Impact, sans-serif" font-size="16" font-weight="900" fill="url(#viceGrad)" letter-spacing="1">LEONIDA LAB</text>
  <text x="60" y="43" font-family="Segoe UI, Arial, sans-serif" font-size="11.5" font-weight="700" fill="#E6DEFF" letter-spacing="1.5">WINDOWS SERVER 2025</text>
</svg>"""
    (LOGOS_DIR / "leonida-syndicate-logo.svg").write_text(brand_svg, encoding="utf-8")

    favicon_svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">
  <defs>
    <linearGradient id="fg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FFD36E"/>
      <stop offset="45%" stop-color="#FF2D95"/>
      <stop offset="100%" stop-color="#00E5FF"/>
    </linearGradient>
  </defs>
  <rect x="4" y="4" width="56" height="56" rx="14" fill="#0D0B1E" stroke="url(#fg)" stroke-width="4"/>
  <rect x="14" y="14" width="15" height="15" rx="2.5" fill="#FFD36E"/>
  <rect x="35" y="14" width="15" height="15" rx="2.5" fill="#FF7A2F"/>
  <rect x="14" y="35" width="15" height="15" rx="2.5" fill="#FF2D95"/>
  <rect x="35" y="35" width="15" height="15" rx="2.5" fill="#00E5FF"/>
</svg>"""
    (LOGOS_DIR / "leonida-favicon.svg").write_text(favicon_svg, encoding="utf-8")


# ============================================================================
# 2. GTA VI RETRO-MODERN NEON SVG BUTTONS & TRI-MODE PILLS
# ============================================================================
def make_neon_button(
    filename: str,
    label: str,
    sublabel: str,
    c1: str,
    c2: str,
    width: int = 250,
    height: int = 52,
) -> None:
    uid = filename.replace(".svg", "").replace("-", "")
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}">
  <defs>
    <linearGradient id="g_{uid}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{c1}"/>
      <stop offset="100%" stop-color="{c2}"/>
    </linearGradient>
    <linearGradient id="bg_{uid}" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#1C163B"/>
      <stop offset="100%" stop-color="#0D0B1E"/>
    </linearGradient>
  </defs>
  <rect x="2" y="2" width="{width - 4}" height="{height - 4}" rx="10" fill="url(#bg_{uid})" stroke="url(#g_{uid})" stroke-width="2.5"/>
  <rect x="7" y="7" width="5" height="{height - 14}" rx="2.5" fill="url(#g_{uid})"/>
  <text x="22" y="23" font-family="Segoe UI, Arial Black, sans-serif" font-size="12.5" font-weight="900" fill="#FFFFFF" letter-spacing="0.8">{esc(label)}</text>
  <text x="22" y="39" font-family="Consolas, Segoe UI, sans-serif" font-size="10" font-weight="700" fill="{c1}" letter-spacing="0.6">{esc(sublabel)}</text>
</svg>"""
    (BUTTONS_DIR / filename).write_text(svg, encoding="utf-8")


def make_pill_badge(filename: str, label: str, accent: str, width: int = 290) -> None:
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 32" width="{width}" height="32">
  <rect x="1.5" y="1.5" width="{width - 3}" height="29" rx="7" fill="#130F2B" stroke="{accent}" stroke-width="2"/>
  <circle cx="15" cy="16" r="4.5" fill="{accent}"/>
  <text x="27" y="20.5" font-family="Segoe UI, Arial, sans-serif" font-size="11.5" font-weight="800" fill="#FFFFFF" letter-spacing="0.7">{esc(label)}</text>
</svg>"""
    (BUTTONS_DIR / filename).write_text(svg, encoding="utf-8")


def generate_buttons() -> None:
    make_neon_button("launch-web-portal.svg", "▶ LAUNCH LIVE WEB PORTAL", "WS2025.SENUKDIAS.TECH", "#FF2D95", "#FF7A2F", 255, 52)
    make_neon_button("start-mission-00.svg", "🌴 START LAB PROLOGUE", "DEPLOY LEONIDA HYPER-V LAB", "#00E5FF", "#7B2CBF", 255, 52)
    make_neon_button("powershell-lab-kit.svg", "⚡ POWERSHELL LAB SCRIPTS", "AUTOMATION & CHAOS DRILLS", "#00E5FF", "#0078D4", 255, 52)
    make_neon_button("tri-mode-rosetta.svg", "🎛️ TRI-MODE ROSETTA STONE", "GUI ↔ WAC WEB ↔ POWERSHELL", "#FFD36E", "#FF2D95", 255, 52)
    make_neon_button("ms-learn-official.svg", "📘 MICROSOFT LEARN DOCS", "OFFICIAL WS 2025 GUIDANCE", "#3CCBF4", "#7B2CBF", 255, 52)
    make_neon_button("youtube-playlist.svg", "🎬 VIDEO LAB BRIEFINGS", "17 HANDS-ON WALKTHROUGHS", "#FF7A2F", "#FF2D95", 255, 52)

    # Navigation footer buttons
    make_pill_badge("nav-prev.svg", "◀ PREVIOUS MISSION", "#FF7A2F", 195)
    make_pill_badge("nav-hq.svg", "🏠 VICE CITY HQ (README)", "#FF2D95", 225)
    make_pill_badge("nav-next.svg", "NEXT MISSION ▶", "#00E5FF", 180)

    # Tri-mode inline header pills
    make_pill_badge("mode-desktop.svg", "MODE A • DESKTOP EXPERIENCE GUI / MMC", "#FF7A2F", 320)
    make_pill_badge("mode-wac.svg", "MODE B • WINDOWS ADMIN CENTER v2 WEB", "#FF2D95", 320)
    make_pill_badge("mode-powershell.svg", "MODE C • POWERSHELL 7 & SERVER CORE CLI", "#00E5FF", 330)


# ============================================================================
# 3. 16 CHAPTER MISSION HEADER BANNERS + 48 ANNOTATED TRI-MODE UI SCREENSHOTS
# ============================================================================
CHAPTER_SPECS = [
    {
        "num": "00",
        "tier": "PROLOGUE • LAB ARCHITECTURE",
        "tier_color": "#C3A6FF",
        "title": "WELCOME TO LEONIDA: HYPER-V & GOLDEN IMAGES",
        "handler": "Lucia Caminos & Jason Duval",
        "stars": "★☆☆☆☆",
        "target": "Host Hyper-V • Leonida-Internal-vSwitch • Golden VHDX",
        "desktop_win": "Hyper-V Manager — Virtual Switch & Differencing Disk Wizard",
        "desktop_items": [
            ("① Virtual Switch", "Leonida-Internal-vSwitch (Internal Network - VLAN 60)"),
            ("② Golden Parent Disk", "D:\\LeonidaLab\\Base\\WS2025-Sysprep-Golden.vhdx (Read-Only)"),
            ("③ Differencing VMs", "VC-DC01, VC-DC02-CORE, VC-WAC01, VC-FS01, VC-PAW01 (Gen 2 + TPM 2.0)"),
        ],
        "wac_path": "https://localhost:6516/#!/connections/hyperv-host/vms",
        "wac_blade": "Virtual Machines & Switches",
        "wac_items": [
            ("① Host Inventory", "42 GB RAM Free • Nested Virtualization Enabled • 6 Gen2 VMs Ready"),
            ("② VM Settings Blade", "Enable Secure Boot (Microsoft UEFI CA) + vTPM + 2 vCPUs"),
            ("③ Checkpoints", "Clean-PostSysprep Baseline Snapshot Created"),
        ],
        "cli_title": "Administrator: PowerShell 7 — Deploy-LeonidaBase.ps1",
        "cli_lines": [
            "PS C:\\LeonidaLab> New-VMSwitch -Name 'Leonida-Internal' -SwitchType Internal",
            "PS C:\\LeonidaLab> New-VHD -Path .\\VC-DC01.vhdx -ParentPath .\\WS2025-Golden.vhdx -Differencing",
            "PS C:\\LeonidaLab> New-VM -Name 'VC-DC01' -Generation 2 -MemoryStartupBytes 4GB -VHDPath .\\VC-DC01.vhdx",
            "PS C:\\LeonidaLab> Enable-VMTPM -VMName 'VC-DC01'; Start-VM -Name 'VC-DC01'",
            "[OK] VC-DC01 booted cleanly on Leonida-Internal (10.60.10.0/24).",
        ],
    },
    {
        "num": "01",
        "tier": "TIER 1 • STREET LEVEL (BEGINNER)",
        "tier_color": "#00E5FF",
        "title": "GETTING STARTED: WS 2025 INSTALL & IP ADDRESSING",
        "handler": "Lucia Caminos — Vice City HQ",
        "stars": "★☆☆☆☆",
        "target": "VC-DC01 (Desktop Exp 10.60.10.10) & VC-DC02-CORE (Server Core 10.60.10.11)",
        "desktop_win": "Windows Server 2025 Setup & Ethernet0 IPv4 Properties (VC-DC01)",
        "desktop_items": [
            ("① Edition Selected", "Windows Server 2025 Datacenter (Desktop Experience) — Build 26100"),
            ("② Static IPv4 Config", "IP: 10.60.10.10 • Mask: 255.255.255.0 (/24) • Gateway: 10.60.10.1"),
            ("③ DNS Server Config", "Preferred DNS: 10.60.10.10 • Alt DNS: 127.0.0.1 • Hostname: VC-DC01"),
        ],
        "wac_path": "https://vc-wac01.ad.leonida.vc/#!/server/vc-dc02-core/networks",
        "wac_blade": "Overview & Networks (Managing VC-DC02-CORE)",
        "wac_items": [
            ("① Computer ID", "Rename Server Core node to VC-DC02-CORE & trigger clean restart"),
            ("② Network Adapter", "Ethernet0 • Static IPv4: 10.60.10.11/24 • DNS: 10.60.10.10"),
            ("③ Remote SSH Access", "OpenSSH Server (sshd) Running by Default on TCP/22"),
        ],
        "cli_title": "SConfig & PowerShell — VC-DC02-CORE (Server Core Console)",
        "cli_lines": [
            "PS C:\\> New-NetIPAddress -InterfaceAlias 'Ethernet0' -IPAddress 10.60.10.11 -PrefixLength 24 -DefaultGateway 10.60.10.1",
            "PS C:\\> Set-DnsClientServerAddress -InterfaceAlias 'Ethernet0' -ServerAddresses ('10.60.10.10','10.60.10.11')",
            "PS C:\\> Rename-Computer -NewName 'VC-DC02-CORE' -Restart",
            "[OK] Static IP 10.60.10.11/24 bound; ICMP & TCP/22 reachable from VC-DC01.",
        ],
    },
    {
        "num": "02",
        "tier": "TIER 1 • STREET LEVEL (BEGINNER)",
        "tier_color": "#00E5FF",
        "title": "MANAGING WS 2025: MMC, WAC v2 & BITLOCKER / EFS",
        "handler": "Jason Duval & Raul Bautista",
        "stars": "★★☆☆☆",
        "target": "VC-WAC01 (WAC v2 Gateway) • VC-FS01 (BitLocker & EFS Vault)",
        "desktop_win": "Server Manager, Custom MMC Console & BitLocker Drive Encryption",
        "desktop_items": [
            ("① Add Roles Wizard", "Install BitLocker Drive Encryption + Enhanced Storage on VC-FS01"),
            ("② Custom Leonida.msc", "Saved MMC with Computer Mgmt, Services, Event Viewer & Certificates"),
            ("③ EFS & BitLocker", "Volume E: [Raul_Vault] BitLocker XTS-AES 256 Protected + EFS Folder"),
        ],
        "wac_path": "https://vc-wac01.ad.leonida.vc/#!/server/vc-fs01/roles",
        "wac_blade": "Roles & Features / Storage Encryption",
        "wac_items": [
            ("① WAC v2 Gateway", "Modernized .NET Core Gateway active on TCP/443 with TLS Certificate"),
            ("② Roles & Features", "Remote-install BitLocker, Telnet-Client & SNMP-Service in 1 click"),
            ("③ RBAC & SSO", "Kerberos Constrained Delegation enabled for VC-WAC01$ computer account"),
        ],
        "cli_title": "PowerShell 7 — WinGet, OpenSSH & BitLocker Automation",
        "cli_lines": [
            "PS C:\\> winget install --id Microsoft.WindowsAdminCenter --silent",
            "PS C:\\> Install-WindowsFeature BitLocker -IncludeAllSubFeature -IncludeManagementTools -Restart",
            "PS C:\\> Enable-BitLocker -MountPoint 'E:' -EncryptionMethod XtsAes256 -RecoveryPasswordProtector",
            "[OK] Volume E: [Raul_Vault] encrypted (100% XTS-AES-256) & Recovery Key backed up.",
        ],
    },
    {
        "num": "03",
        "tier": "TIER 1 • STREET LEVEL (BEGINNER)",
        "tier_color": "#00E5FF",
        "title": "ACTIVE DIRECTORY SYNDICATE: AD DS, GPO, DNS, DHCP & RDS",
        "handler": "Lucia, Boobie Ike & Dre'Quan Priest",
        "stars": "★★★☆☆",
        "target": "Forest: ad.leonida.vc • VC-DC01, VC-DC02-CORE, VC-RDS01 & VC-PAW01",
        "desktop_win": "AD Administrative Center (ADAC), GPMC, DNS & DHCP Consoles",
        "desktop_items": [
            ("① Forest Promotion", "ad.leonida.vc (WS 2025 Functional Level) + AD Recycle Bin Enabled"),
            ("② Leonida OU Tree", "OU=ViceCity (Executive_Board, OnlyRaw_Records, SecOps_SOC, Tier0_Admins)"),
            ("③ GPO + DNS + DHCP", "GPO-ViceCity-Lockdown linked • Scope 10.60.10.100-200 Authorized"),
        ],
        "wac_path": "https://vc-wac01.ad.leonida.vc/#!/server/vc-dc01/activedirectory",
        "wac_blade": "Active Directory, DNS & DHCP Extensions",
        "wac_items": [
            ("① AD Extension", "Create b.ike, d.priest, baeluxe, roxy & add to GRP_OnlyRaw_Records"),
            ("② DNS Blade", "Zone ad.leonida.vc + Reverse 10.60.10.in-addr.arpa (A & PTR synced)"),
            ("③ DHCP Blade", "Scope [ViceCity-LAN] Active • Options 003=10.60.10.1, 006=10.60.10.10,11"),
        ],
        "cli_title": "PowerShell — Forest Promotion & Bulk GTA VI Character Provisioning",
        "cli_lines": [
            "PS C:\\> Install-ADDSForest -DomainName 'ad.leonida.vc' -ForestMode Win2025 -DomainMode Win2025 -InstallDns",
            "PS C:\\> Enable-ADOptionalFeature 'Recycle Bin Feature' -Scope ForestOrConfigurationSet -Target 'ad.leonida.vc'",
            "PS C:\\> Import-Csv .\\scripts\\03-ad-syndicate\\leonida-users.csv | ForEach-Object { New-ADUser @_ }",
            "[OK] 9 GTA VI OUs, 14 Security Groups, and 18 Syndicate Accounts provisioned.",
        ],
    },
    {
        "num": "04",
        "tier": "TIER 1 • STREET LEVEL (BEGINNER)",
        "tier_color": "#00E5FF",
        "title": "MONITORING & MAINTENANCE: BACKUP, VSS, FSRM & PERFMON",
        "handler": "Cal Hampton — SecOps & SOC",
        "stars": "★★☆☆☆",
        "target": "VC-DC01 (System State Backup) • VC-FS01 (VSS, FSRM Quotas & PerfMon)",
        "desktop_win": "File Server Resource Manager (FSRM), VSS & Event Viewer XML Filter",
        "desktop_items": [
            ("① Windows Backup", "Daily System State + Bare-Metal Backup to F:\\SyndicateBackups"),
            ("② VSS Shadow Copy", "Restored Boobie Ike's deleted JackOfHearts_Deed.docx from 12:00 Snapshot"),
            ("③ FSRM Protection", "10 GB Hard Quota on E:\\Shares\\RealDimez + Ransomware File Screen Active"),
        ],
        "wac_path": "https://vc-wac01.ad.leonida.vc/#!/server/vc-fs01/performance",
        "wac_blade": "Events & Performance Monitor Workspace",
        "wac_items": [
            ("① Event Hunting", "Security Log Filter: IDs 4625 (Failed Logon) & 4740 (Account Lockout)"),
            ("② Live PerfMon", "Streaming CPU %, Available MB, & PhysicalDisk Avg. Disk sec/Transfer"),
            ("③ Process Handles", "Identified & terminated hung handle locking OnlyRaw_MasterMix.wav"),
        ],
        "cli_title": "PowerShell — Backup, FSRM Quota & Security Event Triage",
        "cli_lines": [
            "PS C:\\> New-FsrmQuota -Path 'E:\\Shares\\RealDimez' -Size 10GB -Description 'Real Dimez Studio Cap'",
            "PS C:\\> Get-WinEvent -FilterHashtable @{LogName='Security'; Id=4625,4740} -MaxEvents 10",
            "PS C:\\> Start-WBBackup -Policy $SyndicateBackupPolicy -Async",
            "[OK] FSRM Quota enforced; 3 failed brute-force attempts traced to workstation 10.60.10.145.",
        ],
    },
    {
        "num": "05",
        "tier": "TIER 1 • STREET LEVEL (BEGINNER)",
        "tier_color": "#00E5FF",
        "title": "WORKLOADS: IIS WEB, HYPER-V VMs, CONTAINERS & PRINTING",
        "handler": "Dre'Quan Priest & Real Dimez",
        "stars": "★★☆☆☆",
        "target": "VC-WEB01 (IIS & Containers) • PG-HV01 (Hyper-V) • VC-RDS01 (Print Mgmt)",
        "desktop_win": "IIS Manager (inetmgr) & Print Management Console (printmanagement.msc)",
        "desktop_items": [
            ("① IIS Web Hosting", "Site: portal.onlyraw.vc (AppPool: OnlyRawPool) • HTTPS Port 443 Bound"),
            ("② Hyper-V Manager", "Gen 2 Guest VM [Studio-Render01] • Dynamic Memory 2048-8192 MB"),
            ("③ Print Management", " Crosstown-LaserPool (2 Ports) Deployed via GPO to OU=OnlyRaw_Records"),
        ],
        "wac_path": "https://vc-wac01.ad.leonida.vc/#!/server/vc-web01/containers",
        "wac_blade": "IIS Websites & Windows Containers Extension",
        "wac_items": [
            ("① Containers Blade", "containerd Runtime Active • Image mcr.microsoft.com/windows/nanoserver:ltsc2025"),
            ("② Running Containers", "onlyraw-beats-api (Port 8080:80) — Healthy (CPU 1.2%, RAM 68 MB)"),
            ("③ Virtual Machines", "Live resource metrics & Production Checkpoint control on PG-HV01"),
        ],
        "cli_title": "PowerShell & Nerdctl/Docker — IIS & Windows Server 2025 Containers",
        "cli_lines": [
            "PS C:\\> Install-WindowsFeature Web-Server -IncludeManagementTools",
            "PS C:\\> New-Website -Name 'OnlyRawPortal' -HostHeader 'portal.onlyraw.vc' -PhysicalPath 'C:\\inetpub\\onlyraw'",
            "PS C:\\> docker run -d --name onlyraw-api -p 8080:80 mcr.microsoft.com/windows/nanoserver:ltsc2025",
            "[OK] HTTP 200 OK from https://portal.onlyraw.vc & container onlyraw-api:8080.",
        ],
    },
    {
        "num": "06",
        "tier": "TIER 2 • SYNDICATE BOSS (INTERMEDIATE)",
        "tier_color": "#FF7A2F",
        "title": "MULTI-SITE AD: SITES, FSMO ROLES, NTP TIME & RODC",
        "handler": "Brian Heder — Leonida Keys Boatyard",
        "stars": "★★★☆☆",
        "target": "Sites: ViceCity-HQ, LeonidaKeys (KEYS-RODC01), PortGellhorn",
        "desktop_win": "AD Sites and Services (dssite.msc) & Operations Masters Dialog",
        "desktop_items": [
            ("① Sites & Subnets", "10.60.10.0/24 -> ViceCity-HQ • 10.60.20.0/24 -> LeonidaKeys (15m Link)"),
            ("② 5 FSMO Roles", "Schema, Domain Naming, PDC, RID & Infra verified on VC-DC01"),
            ("③ Keys Boatyard RODC", "KEYS-RODC01 Deployed • PRP allows GRP_Keys_Logistics, blocks Tier0 Admins"),
        ],
        "wac_path": "https://vc-wac01.ad.leonida.vc/#!/server/keys-rodc01/overview",
        "wac_blade": "Remote Server Core RODC & Time Service Management",
        "wac_items": [
            ("① RODC Health", "KEYS-RODC01 (10.60.20.10) Read-Only NTDS & DNS Replicating Cleanly"),
            ("② Services Blade", "Windows Time (W32Time) Running • Synced to PDC Emulator VC-DC01"),
            ("③ WAC Gap Callout", "Note: FSMO Role Seizure & Site Topology edits use dssite.msc / PowerShell"),
        ],
        "cli_title": "PowerShell — FSMO Transfer, Authoritative PDC NTP & Replication Check",
        "cli_lines": [
            "PS C:\\> Move-ADDirectoryServerOperationMasterRole -Identity 'VC-DC01' -OperationMasterRole 0,1,2,3,4",
            "PS C:\\> w32tm /config /manualpeerlist:'time.windows.com,0x8' /syncfromflags:manual /reliable:yes /update",
            "PS C:\\> repadmin /replsummary; dcdiag /q",
            "[OK] 0 replication errors across ViceCity-HQ <-> LeonidaKeys; clock skew < 0.004s.",
        ],
    },
    {
        "num": "07",
        "tier": "TIER 2 • SYNDICATE BOSS (INTERMEDIATE)",
        "tier_color": "#FF7A2F",
        "title": "MODERN STORAGE: ReFS DEDUP, DFS-N/DFSR & SMB OVER QUIC",
        "handler": "Brian Heder & Dre'Quan Priest",
        "stars": "★★★☆☆",
        "target": "VC-FS01 & KEYS-FS01 • \\\\ad.leonida.vc\\syndicate • UDP/443 QUIC",
        "desktop_win": "DFS Management (dfsmgmt.msc) & Server Manager Storage Pools",
        "desktop_items": [
            ("① ReFS Mirror Pool", "Pool [LeonidaMediaPool] Formatted ReFS v3.14 with Native Dedup + Compression"),
            ("② DFS Namespace", "\\\\ad.leonida.vc\\syndicate\\Manifests -> Bidirectional DFSR (VC <-> Keys)"),
            ("③ Hardened SMB", "SMB Signing Required • NTLM Blocked • Brute-Force Rate Limiter Active"),
        ],
        "wac_path": "https://vc-wac01.ad.leonida.vc/#!/server/vc-fs01/files",
        "wac_blade": "Files & File Sharing — Configure SMB over QUIC (WS 2025)",
        "wac_items": [
            ("① SMB over QUIC", "Enabled TLS 1.3 Certificate [vc-fs01.ad.leonida.vc] on UDP Port 443"),
            ("② QUIC Client Access", "Allowlist enabled for Grassrivers & Keys off-VPN field laptops"),
            ("③ ReFS Space Savings", "Deduplication + ZSTD Compression saving 54% across studio masters"),
        ],
        "cli_title": "PowerShell — WS 2025 SMB over QUIC & ReFS Native Deduplication",
        "cli_lines": [
            "PS C:\\> Enable-DedupVolume -Volume 'E:' -DataAccess   # WS 2025 Native ReFS Dedup + Compression",
            "PS C:\\> New-SmbServerCertificateMapping -Name 'vc-fs01.ad.leonida.vc' -Thumbprint $Cert.Thumbprint -StoreName My",
            "PS C:\\> New-NetTransportFilter -SettingName Internet -LocalPortStart 443 -LocalPortEnd 443",
            "PS C:\\> net use Z: \\\\vc-fs01.ad.leonida.vc\\Manifests /TRANSPORT:QUIC",
            "[OK] Share mounted over TLS 1.3 QUIC (UDP/443) with zero VPN tunnel required!",
        ],
    },
    {
        "num": "08",
        "tier": "TIER 2 • SYNDICATE BOSS (INTERMEDIATE)",
        "tier_color": "#FF7A2F",
        "title": "ENTERPRISE PKI (AD CS) & DELEGATED MSA (dMSA)",
        "handler": "Raul Bautista — Vault Cryptography",
        "stars": "★★★★☆",
        "target": "LEONIDA-ROOT-CA (Offline) • VC-CA01 (Issuing CA) • dMSA Accounts",
        "desktop_win": "Certification Authority (certsrv.msc) & Certificate Templates (certtmpl.msc)",
        "desktop_items": [
            ("① 2-Tier Hierarchy", "Offline Root CA -> Leonida Syndicate Issuing CA (VC-CA01) Active"),
            ("② Templates", "Duplicated [Leonida-SMB-QUIC], [Leonida-Web-TLS] & [Workstation-AutoEnroll]"),
            ("③ GPO Auto-Enroll", "Domain Computers auto-enrolling trusted machine certs every renewal cycle"),
        ],
        "wac_path": "https://vc-wac01.ad.leonida.vc/#!/server/vc-web01/certificates",
        "wac_blade": "Certificates Management Blade",
        "wac_items": [
            ("① Local Machine Store", "Issued by Leonida Syndicate Issuing CA • Valid & CRL Check Passed"),
            ("② Expiration Watch", "0 Expired • 0 Expiring in 30 Days • SAN: vc-web01.ad.leonida.vc"),
            ("③ HTTPS Bindings", "WAC Gateway, IIS OnlyRawPortal & LDAPS TCP/636 secured with PKI certs"),
        ],
        "cli_title": "PowerShell — WS 2025 Delegated Managed Service Accounts (dMSA)",
        "cli_lines": [
            "PS C:\\> Add-KdsRootKey -EffectiveTime ((Get-Date).AddHours(-10))",
            "PS C:\\> New-ADServiceAccount -Name 'dmsa-onlyrawweb' -DNSHostName 'vc-web01.ad.leonida.vc' -CreateDelegatedServiceAccount",
            "PS C:\\> Start-ADServiceAccountMigration -Identity 'dmsa-onlyrawweb' -SupersededAccount 'CN=svc_legacy_web,OU=ServiceAccounts,DC=ad,DC=leonida,DC=vc'",
            "[OK] Legacy static-password service account seamlessly superseded by WS 2025 dMSA!",
        ],
    },
    {
        "num": "09",
        "tier": "TIER 2 • SYNDICATE BOSS (INTERMEDIATE)",
        "tier_color": "#FF7A2F",
        "title": "ADVANCED NETWORKING: HA DHCP, DNSSEC, IKEv2 VPN & NPS",
        "handler": "Jason Duval — Syndicate Field Comms",
        "stars": "★★★☆☆",
        "target": "VC-DC01 <-> VC-DC02-CORE (HA DHCP & DNSSEC) • RRAS VPN & NPS",
        "desktop_win": "DHCP Failover Wizard, DNSSEC Signing & NPS RADIUS Policies",
        "desktop_items": [
            ("① DHCP Failover", "VC-DC01 <-> VC-DC02-CORE Load Balance (50/50) • MCLT 1h • Shared Secret"),
            ("② Split-Brain & DNSSEC", "ad.leonida.vc Zone Signed with KSK/ZSK • Geo-Location Subnet Policy Active"),
            ("③ RRAS + NPS RADIUS", "IKEv2 Always-On VPN granting tunnel only to GRP_Field_Operatives"),
        ],
        "wac_path": "https://vc-wac01.ad.leonida.vc/#!/server/vc-dc01/dhcp",
        "wac_blade": "DHCP Scopes, DNS Zones & Virtual Switch Teaming",
        "wac_items": [
            ("① DHCP Lease Health", "Scope 10.60.10.0/24 Healthy • Partner VC-DC02-CORE State: NORMAL"),
            ("② SET NIC Team", "Switch Embedded Team [Leonida-Uplink-SET] Active across 2x 10GbE NICs"),
            ("③ Firewall Rules", "UDP 500/4500 (IKEv2) & UDP 1812/1813 (RADIUS) Scoped to Edge Subnet"),
        ],
        "cli_title": "PowerShell — DHCP Failover, DNSSEC Signing & Switch Embedded Teaming",
        "cli_lines": [
            "PS C:\\> Add-DhcpServerv4Failover -ComputerName 'VC-DC01' -Name 'VC-HA-DHCP' -PartnerServer 'VC-DC02-CORE' -ScopeId 10.60.10.0",
            "PS C:\\> Invoke-DnsServerZoneSign -ZoneName 'ad.leonida.vc' -SignWithDefault -Force",
            "PS C:\\> New-VMSwitch -Name 'SET-Switch' -NetAdapterName 'NIC1','NIC2' -EnableEmbeddedTeaming $true",
            "[OK] HA DHCP state NORMAL; DNSSEC RRSIG records validated; SET team online.",
        ],
    },
    {
        "num": "10",
        "tier": "TIER 2 • SYNDICATE BOSS (INTERMEDIATE)",
        "tier_color": "#FF7A2F",
        "title": "FLEET AUTOMATION: AUTOUNATTEND, POWERSHELL DSC & JEA",
        "handler": "Jason Duval — Zero-Touch Operations",
        "stars": "★★★☆☆",
        "target": "Zero-Touch ISO • DSC Drift Remediation • JEA Constrained Endpoints",
        "desktop_win": "Windows System Image Manager (WSIM) & Task Scheduler Drift Audit",
        "desktop_items": [
            ("① autounattend.xml", "Zero-touch WS 2025 Core install, disk layout, locale & domain join passes"),
            ("② DSC Compliance", "VC-WEB01 IIS & Security baseline auto-healed from unauthorized drift"),
            ("③ JEA Auditing", "Event ID 4104 Script Block Logging tracking delegated operator commands"),
        ],
        "wac_path": "https://vc-wac01.ad.leonida.vc/#!/server/vc-web01/powershell",
        "wac_blade": "Integrated Browser PowerShell & Scheduled Tasks",
        "wac_items": [
            ("① Browser PS Console", "Connected to constrained JEA Endpoint [LeonidaJuniorOps] via WAC"),
            ("② Windows Updates", "Scheduled Maintenance Window: Sundays 03:00 EST with Auto-Snapshot"),
            ("③ Inventory Export", "Fleet-wide OS build & role compliance CSV exported across 10 servers"),
        ],
        "cli_title": "PowerShell — JEA Role Capability & Constrained Endpoint Registration",
        "cli_lines": [
            "PS C:\\> New-PSRoleCapabilityFile -Path .\\LeonidaHelpdesk.psrc -VisibleCmdlets 'Restart-Service','Get-Service','Clear-DnsServerCache'",
            "PS C:\\> New-PSSessionConfigurationFile -Path .\\LeonidaOps.pssc -SessionType RestrictedRemoteServer -RunAsVirtualAccount $true",
            "PS C:\\> Register-PSSessionConfiguration -Name 'LeonidaJuniorOps' -Path .\\LeonidaOps.pssc",
            "[OK] Junior associates restricted to approved cmdlets without Local Admin rights!",
        ],
    },
    {
        "num": "11",
        "tier": "TIER 3 • KINGPIN OF LEONIDA (EXPERT)",
        "tier_color": "#FF2D95",
        "title": "FAILOVER CLUSTERING, S2D, NETWORK ATC & GPU-P",
        "handler": "Lucia Caminos — Port Gellhorn Datacenter",
        "stars": "★★★★☆",
        "target": "PG-CLUST01 (PG-HV01 + PG-HV02 S2D) & GR-EDGE Workgroup Cluster",
        "desktop_win": "Failover Cluster Manager (cluadmin.msc) & Live Migration Wizard",
        "desktop_items": [
            ("① Cluster Validation", "PG-CLUST01 Passed Storage, Network & System Tests • Cloud Witness Quorum"),
            ("② Storage Spaces Direct", "CSVVolume1 (ReFS Mirror-Accelerated Parity) Online across NVMe + SSD"),
            ("③ Live Migration + GPU-P", "Zero-downtime VM Live Migration between PG-HV01 and PG-HV02"),
        ],
        "wac_path": "https://vc-wac01.ad.leonida.vc/#!/cluster/pg-clust01.ad.leonida.vc/dashboard",
        "wac_blade": "Cluster Manager — S2D Drives, Volumes & Performance IOPS",
        "wac_items": [
            ("① Cluster Health", "2/2 Nodes Up • 8/8 NVMe Drives Healthy • 142,000 Cluster IOPS @ 0.4ms"),
            ("② Network ATC Status", "Intents [Mgmt_Compute] & [Storage_RDMA] Provisioned & Drift-Free"),
            ("③ Workgroup Cluster", "GR-EDGE01/02 AD-Less Certificate Cluster managed seamlessly in WAC"),
        ],
        "cli_title": "PowerShell — WS 2025 Network ATC, S2D & Certificate Workgroup Cluster",
        "cli_lines": [
            "PS C:\\> Add-NetIntent -Name 'Compute_Mgmt' -Management -Compute -AdapterName 'NIC01','NIC02'",
            "PS C:\\> Add-NetIntent -Name 'Storage_SMB' -Storage -AdapterName 'RDMA01','RDMA02'",
            "PS C:\\> New-Cluster -Name 'PG-CLUST01' -Node 'PG-HV01','PG-HV02' -StaticAddress 10.60.30.50",
            "PS C:\\> Enable-ClusterStorageSpacesDirect -CacheState Enabled",
            "[OK] Network ATC intents converged; S2D Cluster Shared Volume C:\\ClusterStorage\\Volume1 online.",
        ],
    },
    {
        "num": "12",
        "tier": "TIER 3 • KINGPIN OF LEONIDA (EXPERT)",
        "tier_color": "#FF2D95",
        "title": "ZERO-TRUST HARDENING: SECURED-CORE, LAPS & CREDENTIAL GUARD",
        "handler": "Cal Hampton & Raul Bautista",
        "stars": "★★★★☆",
        "target": "Fleet-Wide VBS / Credential Guard • Native WS 2025 LAPS • Tier-0 Silos",
        "desktop_win": "ADUC LAPS Attribute Tab, GPMC LAPS Policy & System Information (msinfo32)",
        "desktop_items": [
            ("① Windows LAPS 2025", "AD Encrypted Passphrase Rotation (14d) + Auto-Managed Local Admin Account"),
            ("② Credential Guard", "msinfo32: Virtualization-Based Security Running (Credential Guard + HVCI)"),
            ("③ Tier-0 Auth Silo", "adm-lucia bound to Silo [Tier0-PAW-Only] + Protected Users Group"),
        ],
        "wac_path": "https://vc-wac01.ad.leonida.vc/#!/server/vc-dc01/security",
        "wac_blade": "Security & Secured-Core Server Compliance Blade",
        "wac_items": [
            ("① Secured-Core Posture", "6/6 Passed: HVCI, Boot DMA Protection, System Guard, TPM 2.0, VBS, Secure Boot"),
            ("② Virus & Threat", "Microsoft Defender for Servers Active • Tamper Protection Enabled"),
            ("③ IPsec Isolation", "Domain Isolation Rule requiring Kerberos IPsec ESP on Tier-0 Subnet"),
        ],
        "cli_title": "PowerShell — Native Windows LAPS Schema, Passphrases & WDAC Policy",
        "cli_lines": [
            "PS C:\\> Update-LapsADSchema -Confirm:$false",
            "PS C:\\> Set-LapsADComputerSelfPermission -Identity 'OU=ViceCity,DC=ad,DC=leonida,DC=vc'",
            "PS C:\\> Get-LapsADPassword -Identity 'VC-FS01' -AsPlainText",
            "[OK] Retrieved encrypted LAPS passphrase for VC-FS01 (audited via Event ID 4662).",
        ],
    },
    {
        "num": "13",
        "tier": "TIER 3 • KINGPIN OF LEONIDA (EXPERT)",
        "tier_color": "#FF2D95",
        "title": "HYBRID CLOUD: AZURE ARC, HOTPATCHING, ENTRA ID & FILE SYNC",
        "handler": "Lucia Caminos — Hybrid Cloud Architect",
        "stars": "★★★★☆",
        "target": "Azure Arc Onboarding • Zero-Reboot Hotpatching • Entra Sync & Azure File Sync",
        "desktop_win": "Windows Server 2025 Azure Arc Setup Tray & Microsoft Entra Cloud Sync",
        "desktop_items": [
            ("① Built-in Arc Wizard", "VC-FS01 & VC-WEB01 Connected to Resource Group [rg-leonida-hybrid-prod]"),
            ("② Entra Cloud Sync", "OU=ViceCity users synced to leonidasyndicate.onmicrosoft.com with PHS + SSO"),
            ("③ Azure File Sync", "Cloud Tiering keeping 20% hot studio cache locally on VC-FS01"),
        ],
        "wac_path": "https://vc-wac01.ad.leonida.vc/#!/server/vc-web01/azurehybridcenter",
        "wac_blade": "Azure Hybrid Center — Arc, Hotpatching & Azure Update Manager",
        "wac_items": [
            ("① Azure Arc Status", "Connected • Agent v1.46 Healthy • Azure Policy & Defender Enabled"),
            ("② WS 2025 Hotpatching", "Hotpatch Enabled! Latest Security KB applied in-memory (0 Reboots Required)"),
            ("③ Azure File Sync", "Sync Group [OnlyRaw-Archives] Tiered 1.8 TB cold files to Azure Storage"),
        ],
        "cli_title": "PowerShell & azcmagent — Azure Arc Connection & Hotpatch Verification",
        "cli_lines": [
            "PS C:\\> azcmagent connect --resource-group 'rg-leonida-hybrid' --tenant-id $Tenant --location 'eastus2'",
            "PS C:\\> azcmagent show | Select-String 'Agent Status','VM UUID'",
            "PS C:\\> Get-HotFix | Sort-Object InstalledOn -Descending | Select-Object -First 3",
            "[OK] Agent Status: Connected; Monthly Hotpatch KB applied with Uptime unbroken (47 days)!",
        ],
    },
    {
        "num": "14",
        "tier": "TIER 3 • KINGPIN OF LEONIDA (EXPERT)",
        "tier_color": "#FF2D95",
        "title": "DISASTER RECOVERY, SMS MIGRATION & WS 2025 32KB AD PAGES",
        "handler": "Lucia & Jason — Continuity Command",
        "stars": "★★★★★",
        "target": "Hyper-V Replica / ASR • Storage Migration Service • 32KB AD DB Enablement",
        "desktop_win": "Hyper-V Replica Failover Test & AD Forest Functional Level Verification",
        "desktop_items": [
            ("① Hyper-V Replica", "Async 30s Replication VC-HQ -> Port Gellhorn • Test Failover Verified"),
            ("② Authoritative Restore", "Restored accidentally purged OU=OnlyRaw_Records via ntdsutil + Recycle Bin"),
            ("③ 32KB AD Database", "Forest upgraded to WS 2025 32KB JET Page Format for multi-value scaling"),
        ],
        "wac_path": "https://vc-wac01.ad.leonida.vc/#!/tools/storagemigration",
        "wac_blade": "Storage Migration Service (SMS) Orchestrator",
        "wac_items": [
            ("① Inventory & Transfer", "Scanned Legacy-FS2016 (14 Shares, 42,800 Files) -> Transferred to VC-FS01"),
            ("② Seamless Cutover", "Assumed old IP & NetBIOS identity with zero broken client drive mappings!"),
            ("③ Azure Backup Vault", "Recovery Services Vault immutable snapshot verified in East US 2"),
        ],
        "cli_title": "PowerShell — Enabling Windows Server 2025 32KB Active Directory Pages",
        "cli_lines": [
            "PS C:\\> Set-ADForestMode -Identity 'ad.leonida.vc' -ForestMode Windows2025Forest",
            "PS C:\\> Enable-ADOptionalFeature 'Database 32k pages feature' -Scope ForestOrConfigurationSet -Target 'ad.leonida.vc'",
            "PS C:\\> Get-ADOptionalFeature -Filter 'Name -like \"*32k*\"' | Select-Object Name, EnabledScopes",
            "[OK] Windows Server 2025 32KB Database Page Size active across ad.leonida.vc forest!",
        ],
    },
    {
        "num": "15",
        "tier": "TIER 3 • KINGPIN OF LEONIDA (CAPSTONE)",
        "tier_color": "#FFD36E",
        "title": "EXPERT DIAGNOSTICS (DTRACE, PKTMON) & THE CAPSTONE HEIST",
        "handler": "Cal Hampton, Lucia & Jason — Full Syndicate",
        "stars": "★★★★★",
        "target": "Native DTrace • Sysinternals • PktMon • 7-Layer Chaos Recovery Drill",
        "desktop_win": "Sysinternals Process Monitor (ProcMon) & Wireshark PktMon Capture",
        "desktop_items": [
            ("① ProcMon Triage", "Caught ACCESS_DENIED on HKLM\\SYSTEM\\CurrentControlSet\\Services\\DNS"),
            ("② Wireshark (.pcapng)", "Opened pktmon capture showing Kerberos KRB_AP_ERR_SKEW & dropped UDP/443"),
            ("③ Capstone Cleared", "All 7 Chaos Faults neutralized — 0 Wanted Stars Remaining!"),
        ],
        "wac_path": "https://vc-wac01.ad.leonida.vc/#!/server/vc-dc01/packetmonitoring",
        "wac_blade": "Packet Monitoring & Live Performance Diagnostics",
        "wac_items": [
            ("① WAC Packet Capture", "Filtered IP 10.60.10.10 <-> 10.60.20.10 on Ports 53, 88, 389, 443, 445"),
            ("② Export to Wireshark", "1-click ETL -> PCAPNG conversion downloaded directly from browser"),
            ("③ Fleet Health Green", "AllViceCity, Keys, PortGellhorn & Grassrivers nodes 100% Operational"),
        ],
        "cli_title": "PowerShell & Native DTrace — Capstone Health Grader (Test-LeonidaHealth.ps1)",
        "cli_lines": [
            "PS C:\\> dtrace -n 'syscall:::entry { @[execname] = count(); }'   # Native WS 2025 DTrace!",
            "PS C:\\> pktmon start --capture --pkt-size 128; Start-Sleep 10; pktmon stop; pktmon etl2pcap .\\PktMon.etl",
            "PS C:\\> .\\scripts\\15-chaos-drill\\Test-LeonidaHealth.ps1",
            "[PASS 7/7] DNS: OK | NTP: OK | AD Repl: OK | GPO: OK | PKI CRL: OK | SMB-QUIC: OK | Cluster: OK",
            "🏆 CAPSTONE PASSED: YOU ARE NOW KINGPIN OF LEONIDA INFRASTRUCTURE!",
        ],
    },
]


def generate_chapter_banner(spec: dict) -> None:
    num = spec["num"]
    tier = esc(spec["tier"])
    tcol = spec["tier_color"]
    title = esc(spec["title"])
    handler = esc(spec["handler"])
    stars = esc(spec["stars"])
    target = esc(spec["target"])

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 250" width="1200" height="250">
  <defs>
    <linearGradient id="bg_{num}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0D0B1E"/>
      <stop offset="55%" stop-color="#1A1238"/>
      <stop offset="100%" stop-color="#2B104E"/>
    </linearGradient>
    <linearGradient id="sun_{num}" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#FFD36E"/>
      <stop offset="45%" stop-color="#FF7A2F"/>
      <stop offset="100%" stop-color="#FF2D95"/>
    </linearGradient>
    <linearGradient id="bar_{num}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#FFD36E"/>
      <stop offset="30%" stop-color="#FF7A2F"/>
      <stop offset="65%" stop-color="#FF2D95"/>
      <stop offset="100%" stop-color="#00E5FF"/>
    </linearGradient>
  </defs>

  <!-- Main Card Frame -->
  <rect x="3" y="3" width="1194" height="244" rx="16" fill="url(#bg_{num})" stroke="url(#bar_{num})" stroke-width="3"/>

  <!-- Synthwave Perspective Grid & Vice Sun on Right -->
  <circle cx="1055" cy="135" r="78" fill="url(#sun_{num})" opacity="0.88"/>
  <rect x="965" y="128" width="180" height="5" fill="#1A1238"/>
  <rect x="965" y="143" width="180" height="7" fill="#1A1238"/>
  <rect x="965" y="160" width="180" height="9" fill="#1A1238"/>
  <rect x="965" y="179" width="180" height="12" fill="#1A1238"/>

  <!-- Stylized Vice City Skyline & Server Tower Silhouettes -->
  <polygon points="890,220 890,155 920,155 920,220" fill="#0D0B1E"/>
  <polygon points="928,220 928,125 965,125 965,220" fill="#0D0B1E"/>
  <polygon points="973,220 973,142 1005,142 1005,220" fill="#0D0B1E"/>
  <polygon points="1095,220 1095,132 1132,132 1132,220" fill="#0D0B1E"/>
  <polygon points="1140,220 1140,162 1172,162 1172,220" fill="#0D0B1E"/>
  <!-- Blinking Server Rack LEDs -->
  <circle cx="940" cy="140" r="2.2" fill="#00E5FF"/>
  <circle cx="952" cy="140" r="2.2" fill="#FF2D95"/>
  <circle cx="940" cy="152" r="2.2" fill="#00E5FF"/>
  <circle cx="952" cy="152" r="2.2" fill="#FFD36E"/>
  <circle cx="1110" cy="148" r="2.2" fill="#00E5FF"/>
  <circle cx="1120" cy="148" r="2.2" fill="#FF2D95"/>
  <line x1="860" y1="220" x2="1185" y2="220" stroke="#00E5FF" stroke-width="2" opacity="0.7"/>

  <!-- Top Accent Strip -->
  <rect x="36" y="28" width="295" height="28" rx="6" fill="#120D29" stroke="{tcol}" stroke-width="1.8"/>
  <text x="50" y="47" font-family="Segoe UI, Arial, sans-serif" font-size="12" font-weight="800" fill="{tcol}" letter-spacing="1.2">{tier}</text>

  <rect x="345" y="28" width="210" height="28" rx="6" fill="#120D29" stroke="#FFD36E" stroke-width="1.5"/>
  <text x="359" y="47" font-family="Segoe UI, Arial, sans-serif" font-size="12" font-weight="800" fill="#FFD36E" letter-spacing="1">WANTED DIFFICULTY: {stars}</text>

  <!-- Mission Number & Main Title -->
  <text x="36" y="96" font-family="Consolas, Segoe UI, monospace" font-size="17" font-weight="800" fill="#FF2D95" letter-spacing="2.5">MISSION {num} // WINDOWS SERVER 2025</text>
  <text x="36" y="136" font-family="Arial Black, Impact, Segoe UI, sans-serif" font-size="27" font-weight="900" fill="#FFFFFF" letter-spacing="0.8">{title}</text>

  <!-- Handler & Target Metadata Footer -->
  <line x1="36" y1="158" x2="840" y2="158" stroke="#2E2459" stroke-width="1.5"/>
  <text x="36" y="185" font-family="Segoe UI, Arial, sans-serif" font-size="13.5" font-weight="700" fill="#00E5FF">🌴 STORY HANDLER: <tspan fill="#FFFFFF">{handler}</tspan></text>
  <text x="36" y="212" font-family="Consolas, Segoe UI, monospace" font-size="12.5" font-weight="600" fill="#FFD36E">🎯 LAB TARGETS: <tspan fill="#D9D0F5">{target}</tspan></text>
</svg>"""
    (CHAPTERS_DIR / f"ch{num}-banner.svg").write_text(svg, encoding="utf-8")


def generate_chapter_screenshots(spec: dict) -> None:
    num = spec["num"]
    ch_dir = SCREENSHOTS_DIR / f"ch{num}"
    ch_dir.mkdir(parents=True, exist_ok=True)

    # --- A. Desktop Experience GUI Window SVG ---
    d_title = esc(spec["desktop_win"])
    d_rows = ""
    y = 128
    colors = ["#FF2D95", "#00E5FF", "#FFD36E"]
    for idx, (lbl, val) in enumerate(spec["desktop_items"]):
        c = colors[idx % len(colors)]
        d_rows += f"""
  <rect x="235" y="{y}" width="715" height="68" rx="8" fill="#1E2436" stroke="{c}" stroke-width="1.8"/>
  <rect x="249" y="{y + 14}" width="175" height="26" rx="5" fill="{c}" opacity="0.18"/>
  <text x="259" y="{y + 32}" font-family="Segoe UI, Arial, sans-serif" font-size="13" font-weight="800" fill="{c}">{esc(lbl)}</text>
  <text x="255" y="{y + 55}" font-family="Consolas, Segoe UI, sans-serif" font-size="12.5" font-weight="600" fill="#F0F4FF">{esc(val)}</text>"""
        y += 82

    desktop_svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 410" width="980" height="410">
  <!-- Windows Server 2025 Desktop Experience Chrome -->
  <rect x="2" y="2" width="976" height="406" rx="12" fill="#141824" stroke="#3A4563" stroke-width="2"/>
  <rect x="2" y="2" width="976" height="40" rx="12" fill="#1F2638"/>
  <rect x="16" y="13" width="16" height="16" rx="2" fill="#00A4EF"/>
  <text x="42" y="26" font-family="Segoe UI, Arial, sans-serif" font-size="13.5" font-weight="700" fill="#FFFFFF">{d_title}</text>
  <circle cx="918" cy="21" r="6" fill="#FFD36E"/>
  <circle cx="938" cy="21" r="6" fill="#00E5FF"/>
  <circle cx="958" cy="21" r="6" fill="#FF2D95"/>

  <!-- Left MMC / Server Manager Tree Pane -->
  <rect x="16" y="56" width="198" height="334" rx="8" fill="#191F2E" stroke="#2B344D"/>
  <text x="30" y="82" font-family="Segoe UI, Arial, sans-serif" font-size="12" font-weight="800" fill="#00E5FF">🖥️ SERVER MANAGER / MMC</text>
  <rect x="26" y="96" width="178" height="28" rx="5" fill="#25304A"/>
  <text x="36" y="114" font-family="Segoe UI, Arial, sans-serif" font-size="11.5" font-weight="700" fill="#FFFFFF">▸ ad.leonida.vc</text>
  <text x="36" y="144" font-family="Segoe UI, Arial, sans-serif" font-size="11.5" fill="#B8C4E0">  ├─ VC-DC01 (Local)</text>
  <text x="36" y="168" font-family="Segoe UI, Arial, sans-serif" font-size="11.5" fill="#B8C4E0">  ├─ VC-DC02-CORE</text>
  <text x="36" y="192" font-family="Segoe UI, Arial, sans-serif" font-size="11.5" fill="#B8C4E0">  ├─ VC-FS01</text>
  <text x="36" y="216" font-family="Segoe UI, Arial, sans-serif" font-size="11.5" fill="#B8C4E0">  ├─ VC-WEB01</text>
  <text x="36" y="240" font-family="Segoe UI, Arial, sans-serif" font-size="11.5" fill="#B8C4E0">  └─ KEYS-RODC01</text>
  <rect x="26" y="346" width="178" height="32" rx="6" fill="#130F2B" stroke="#FF7A2F"/>
  <text x="38" y="366" font-family="Segoe UI, Arial, sans-serif" font-size="11" font-weight="800" fill="#FFD36E">MODE A: DESKTOP GUI</text>

  <!-- Right Configuration Pane -->
  <rect x="224" y="56" width="740" height="334" rx="8" fill="#171C29" stroke="#2B344D"/>
  <text x="240" y="85" font-family="Segoe UI, Arial, sans-serif" font-size="14" font-weight="800" fill="#FFFFFF">Mission {num} — Annotated Desktop Configuration Checkpoints</text>
  <text x="240" y="106" font-family="Segoe UI, Arial, sans-serif" font-size="11.5" fill="#9AA8C7">Verify each highlighted setting below in your local GUI or Win 11 RSAT console:</text>
  {d_rows}
</svg>"""
    (ch_dir / "desktop.svg").write_text(desktop_svg, encoding="utf-8")

    # --- B. Windows Admin Center v2 Web Portal SVG ---
    w_url = esc(spec["wac_path"])
    w_blade = esc(spec["wac_blade"])
    w_blade_short = esc(spec["wac_blade"][:23])
    w_rows = ""
    y = 144
    for idx, (lbl, val) in enumerate(spec["wac_items"]):
        c = colors[(idx + 1) % len(colors)]
        w_rows += f"""
  <rect x="235" y="{y}" width="715" height="66" rx="8" fill="#191436" stroke="{c}" stroke-width="1.8"/>
  <text x="252" y="{y + 26}" font-family="Segoe UI, Arial, sans-serif" font-size="13" font-weight="800" fill="{c}">{esc(lbl)}</text>
  <text x="252" y="{y + 49}" font-family="Consolas, Segoe UI, sans-serif" font-size="12.5" font-weight="600" fill="#F2EDFF">{esc(val)}</text>"""
        y += 78

    wac_svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 410" width="980" height="410">
  <!-- Browser & WAC v2 Header -->
  <rect x="2" y="2" width="976" height="406" rx="12" fill="#0F0C24" stroke="#FF2D95" stroke-width="2"/>
  <rect x="2" y="2" width="976" height="44" rx="12" fill="#1A1438"/>
  <circle cx="22" cy="24" r="5.5" fill="#FF7A2F"/>
  <circle cx="40" cy="24" r="5.5" fill="#FFD36E"/>
  <circle cx="58" cy="24" r="5.5" fill="#00E5FF"/>
  <rect x="82" y="11" width="680" height="26" rx="6" fill="#0D0A1E" stroke="#362A6B"/>
  <text x="96" y="28" font-family="Consolas, monospace" font-size="12" fill="#00E5FF">🔒 {w_url}</text>
  <text x="785" y="28" font-family="Segoe UI, Arial, sans-serif" font-size="12" font-weight="800" fill="#FF2D95">Windows Admin Center v2</text>

  <!-- Left WAC Extensions Sidebar -->
  <rect x="16" y="58" width="198" height="334" rx="8" fill="#151030" stroke="#2E2459"/>
  <text x="28" y="84" font-family="Segoe UI, Arial, sans-serif" font-size="12" font-weight="800" fill="#FF2D95">🌐 WAC TOOLS BLADE</text>
  <text x="32" y="112" font-family="Segoe UI, Arial, sans-serif" font-size="11.5" fill="#C9BFE6">Overview &amp; System</text>
  <rect x="24" y="124" width="182" height="28" rx="5" fill="#2A1E5C" stroke="#FF2D95" stroke-width="1.2"/>
  <text x="32" y="142" font-family="Segoe UI, Arial, sans-serif" font-size="11.5" font-weight="700" fill="#FFFFFF">▸ {w_blade_short}</text>
  <text x="32" y="172" font-family="Segoe UI, Arial, sans-serif" font-size="11.5" fill="#C9BFE6">Active Directory &amp; DNS</text>
  <text x="32" y="196" font-family="Segoe UI, Arial, sans-serif" font-size="11.5" fill="#C9BFE6">Files &amp; SMB over QUIC</text>
  <text x="32" y="220" font-family="Segoe UI, Arial, sans-serif" font-size="11.5" fill="#C9BFE6">Security &amp; Certificates</text>
  <text x="32" y="244" font-family="Segoe UI, Arial, sans-serif" font-size="11.5" fill="#C9BFE6">Azure Hybrid Center</text>
  <text x="32" y="268" font-family="Segoe UI, Arial, sans-serif" font-size="11.5" fill="#C9BFE6">PowerShell &amp; Packet Mon</text>
  <rect x="26" y="346" width="178" height="32" rx="6" fill="#0D0B1E" stroke="#FF2D95"/>
  <text x="36" y="366" font-family="Segoe UI, Arial, sans-serif" font-size="11" font-weight="800" fill="#FF85C2">MODE B: WAC WEB UI</text>

  <!-- Right WAC Workspace -->
  <rect x="224" y="58" width="740" height="334" rx="8" fill="#130E2B" stroke="#2E2459"/>
  <text x="240" y="88" font-family="Segoe UI, Arial, sans-serif" font-size="15" font-weight="800" fill="#FFFFFF">{w_blade}</text>
  <text x="240" y="110" font-family="Segoe UI, Arial, sans-serif" font-size="11.5" fill="#B9AEDB">Remote browser administration from VC-PAW01 via VC-WAC01 Gateway (SSO Kerberos):</text>
  {w_rows}
</svg>"""
    (ch_dir / "wac.svg").write_text(wac_svg, encoding="utf-8")

    # --- C. PowerShell 7 & Server Core CLI Terminal SVG ---
    c_title = esc(spec["cli_title"])
    c_lines = ""
    cy = 104
    for line in spec["cli_lines"]:
        fill = "#E6F1FF"
        if line.startswith("[OK]") or line.startswith("[PASS") or line.startswith("🏆"):
            fill = "#00F5A0"
        elif line.startswith("PS "):
            fill = "#00E5FF"
        c_lines += f'\n  <text x="28" y="{cy}" font-family="Consolas, JetBrains Mono, monospace" font-size="12.5" font-weight="600" fill="{fill}">{esc(line)}</text>'
        cy += 46

    cli_svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 360" width="980" height="360">
  <rect x="2" y="2" width="976" height="356" rx="12" fill="#0A0E1A" stroke="#00E5FF" stroke-width="2"/>
  <rect x="2" y="2" width="976" height="42" rx="12" fill="#131B30"/>
  <text x="22" y="28" font-family="Consolas, Segoe UI, monospace" font-size="13" font-weight="800" fill="#00E5FF">&gt;_ {c_title}</text>
  <rect x="780" y="10" width="180" height="25" rx="5" fill="#0D0B1E" stroke="#00E5FF"/>
  <text x="794" y="27" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" font-weight="800" fill="#00E5FF">MODE C: POWERSHELL CLI</text>
  {c_lines}
</svg>"""
    (ch_dir / "cli.svg").write_text(cli_svg, encoding="utf-8")


def main() -> None:
    generate_logos()
    generate_buttons()
    for spec in CHAPTER_SPECS:
        generate_chapter_banner(spec)
        generate_chapter_screenshots(spec)
    print(f"Generated logos, buttons, {len(CHAPTER_SPECS)} chapter banners, and {len(CHAPTER_SPECS)*3} Tri-Mode UI captures.")


if __name__ == "__main__":
    main()
