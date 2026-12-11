---
title: "Mission 01: Getting Started with Windows Server 2025"
nav_order: 3
---

# 🏙️ Mission 01: Getting Started with Windows Server 2025

![Mission 01 Banner](../images/chapters/ch01-banner.svg)

> **🎙️ Vice City Briefing — Ocean Beach Server Closet (`10.60.10.0/24`)**
>
> *"Welcome to Street Level. **Boobie Ike** just signed the lease on our Ocean Beach data suite, and **Dre'Quan Priest** needs *Only Raw Records* online before **Real Dimez** drop their midnight single. Meanwhile, **Raul Bautista** is auditing every core license and subnet mask so our books survive scrutiny.*
>
> *Today you and **Jason Duval** bring our first two Windows Server 2025 nodes to life: **`VC-DC01`** running full **Desktop Experience** (`10.60.10.10/24`) and **`VC-DC02-CORE`** running lean, headless **Server Core** (`10.60.10.11/24`). Master the new Build 26100 architecture, choose the right edition and CAL strategy, lock in our post-install baseline, and wire up deterministic static IPv4/IPv6 networking across all three management planes."*
> — **Lucia Caminos**, Lead Infrastructure Architect
>
> | Mission Metadata | Details |
> | :--- | :--- |
> | **Handlers** | Lucia Caminos, Jason Duval, Boobie Ike, Dre'Quan Priest, Real Dimez, Raul Bautista |
> | **Estimated Time** | `60 Minutes` |
> | **Lab Targets** | `VC-DC01` (`10.60.10.10/24` • Desktop Exp) & `VC-DC02-CORE` (`10.60.10.11/24` • Server Core) |
> | **Official Microsoft Learn** | [What's New in Windows Server 2025](https://learn.microsoft.com/en-us/windows-server/get-started/whats-new-in-windows-server-2025) • [Comparison of WS 2025 Editions](https://learn.microsoft.com/en-us/windows-server/get-started/editions-comparison) • [Manage Server Core with SConfig](https://learn.microsoft.com/en-us/windows-server/manage/sconfig/sconfig) |
> | **Video Lab Briefing** | [Greene Tech WS 2025 Hands-On Playlist (Videos #01 & #05)](https://www.youtube.com/playlist?list=PLiJmqP3yqkxLvS5tlOtMQVQFbDQs7XlYT) |

---

## 🧭 Mission 01 Architecture & First-Boot Topology

```mermaid
flowchart LR
    GW["🔀 Leonida-NAT Gateway\n10.60.10.1/24 (vSwitch)"]

    subgraph VCHQ["🏙️ ViceCity-HQ Subnet (10.60.10.0/24 • Mask 255.255.255.0)"]
        DC1["🖥️ VC-DC01 (10.60.10.10)\nWS 2025 Datacenter • Desktop Experience\nServer Manager + MMC + WinRM + SSH"]
        DC2["⚡ VC-DC02-CORE (10.60.10.11)\nWS 2025 Datacenter • Server Core\nSConfig + PowerShell + OpenSSH (TCP/22)"]
    end

    GW <-->|"Default Gateway 10.60.10.1"| DC1
    GW <-->|"Default Gateway 10.60.10.1"| DC2
    DC1 <-->|"ICMP • WinRM (5985) • SSH (22)"| DC2
```

---

## 🆕 Sub-Module 01.1: Introduction to Windows Server 2025 & Architectural Breakthroughs

If you have only ever used Windows 10 or Windows 11, **Windows Server 2025 (OS Build `26100`, Long-Term Servicing Channel / LTSC)** shares the same modern NT kernel generation as Windows 11 24H2—but its scheduler, memory manager, I/O stack, and built-in server roles are engineered for multi-tenant, 24/7 enterprise workloads:

- **Extreme Hardware Ceiling**: Supports up to **240 TB of RAM**, **2,048 logical processors** on bare metal, and **240 TB / 2,048 vCPUs** inside a single Generation 2 Hyper-V virtual machine.
- **10-Year LTSC Lifecycle**: 5 years of Mainstream Support + 5 years of Extended Security Updates (through **October 2034**).

### Headline Innovations in Windows Server 2025

| Pillar | What's New in Windows Server 2025 | Where You Build It in Leonida |
| :--- | :--- | :--- |
| **👑 Active Directory Next-Gen** | Optional **32 KB Database Page Size** (lifting multi-valued attribute limits beyond ~1,200 values), **Delegated Managed Service Accounts (dMSA)** replacing legacy password-based service accounts, and default **LDAP Sealing + TLS 1.3**. | **Mission 03, 08 & 14** |
| **🔒 SMB over QUIC for Everyone** | Previously locked exclusively to Azure Edition, **SMB over QUIC (`UDP/443` TLS 1.3)** is now unlocked in **Standard and Datacenter** on-premises! Includes SMB firewall hardening and NTLM blocking controls. | **Mission 07** |
| **☁️ Zero-Reboot Hotpatching** | Onboard any on-premises or multi-cloud WS 2025 server to **Azure Arc** and subscribe to **Hotpatch** to patch in-memory code without monthly reboots (reducing forced reboots from 12+/year to 4 quarterly baselines). | **Mission 13** |
| **⚡ Inbox OpenSSH, `winget` & `dtrace`** | **OpenSSH Server (`sshd`)** is pre-installed out-of-the-box with a 1-click toggle in Server Manager; **`winget`** (Desktop App Installer) and native kernel **`dtrace`** ship natively! | **Mission 01, 02 & 15** |
| **💾 Storage & Hyper-V Leap** | Up to **60% higher NVMe IOPS**, native **ReFS Deduplication & Compression**, **Workgroup (AD-less) Failover Clusters** with certificates, **Network ATC**, and **Hyper-V GPU Partitioning (GPU-P)** with Live Migration. | **Mission 07 & 11** |

### Hands-On: Audit Your Windows Server 2025 Build (`26100`) & Kernel Telemetry

Boot `VC-DC01` and `VC-DC02-CORE` for the first time after Sysprep OOBE, log in as local `Administrator`, and inspect your OS build and hardware capabilities across all three modes.

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. Log in to **`VC-DC01`** (Desktop Experience). Notice **Server Manager** launches automatically (alongside an optional *Set up Azure Arc* tray prompt introduced in WS 2025).
2. In **Server Manager**, click **Local Server** in the left navigation pane:
   - Verify **Operating system version** reads `Microsoft Windows Server 2025 Datacenter Evaluation`.
   - Notice the brand-new WS 2025 row: **Remote SSH Access** right underneath *Remote Desktop*!
3. Press `Win + R`, type `winver`, and press **Enter** to confirm **Version 24H2 (OS Build 26100.xxxx)**.
4. Press `Win + R`, type `msinfo32`, and press **Enter**:
   - Confirm **BIOS Mode** = `UEFI`, **Secure Boot State** = `On`, and expand **Components → Storage → Disks** to inspect your Hyper-V Virtual Disk.

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

> 💡 *If `VC-WAC01` isn't deployed yet (we build it in Mission 02!), connect from your host's Local Client WAC (`https://localhost:6516`) using the VM's initial IP.*

1. Open Windows Admin Center in your browser and click **+ Add** → **Servers** → **Add one** → enter `VC-DC01` (or its IP) and authenticate with local `Administrator`.
2. Open the **Overview** blade (the default landing tool):
   - Inspect **Operating system** (`Microsoft Windows Server 2025 Datacenter`), **Version** (`10.0.26100`), **Processors**, **Memory**, and live CPU/Memory sparkline charts.
3. Click **System insights** or **Devices** in the left Tools menu to verify the **Trusted Platform Module 2.0** device provisioned in Mission 00 is healthy.

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# Run on VC-DC01 or VC-DC02-CORE (in Server Core SConfig, press 15 + Enter to drop to PowerShell):
Get-ComputerInfo -Property WindowsProductName, WindowsVersion, OsBuildNumber,
                           BiosFirmwareType, CsProcessors, CsTotalPhysicalMemory

# Verify TPM 2.0 readiness (Required for Raul Bautista's BitLocker & Secured-Core missions):
Get-Tpm | Select-Object TpmPresent, TpmReady, TpmEnabled, ManufacturerVersion

# Confirm inbox OpenSSH Server capability is pre-installed in Windows Server 2025:
Get-WindowsCapability -Online -Name 'OpenSSH.Server*'
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐)

> **🚨 Dispatch Alert:** *"Server mysteriously shuts itself down cleanly every 60 minutes on the dot!"*
>
> - **Culprit & Event IDs**:
>   - **System Log → `WLMS` (Windows License Monitoring Service) Event ID `100`** followed by **`USER32` Event ID `1074`**: The 180-day Windows Server Evaluation grace timer expired (or the VM never contacted the internet once to initialize its evaluation token).
> - **🖥️ Mode A (Desktop GUI Fix)**: Open **Settings** (`Win + I`) → **System** → **Activation** to view remaining days or enter a KMS/MAK key.
> - **🌐 Mode B (WAC Web Fix)**: Open WAC → **Events** → **System** → filter for Source `WLMS` or Event ID `1074` to confirm license-triggered shutdowns, then run `slmgr.vbs` in WAC **PowerShell**.
> - **⚡ Mode C (PowerShell / CLI Fix)**:
>   ```powershell
>   # Check exact remaining Evaluation days & Rearm count:
>   cscript.exe //Nologo C:\Windows\System32\slmgr.vbs /dlv
>
>   # Reset the 180-day Evaluation clock (supported up to 6 times!):
>   cscript.exe //Nologo C:\Windows\System32\slmgr.vbs /rearm
>   Restart-Computer
>   ```

---

## 📜 Sub-Module 01.2: Editions, Licensing (Cores & CALs) & Desktop Experience vs. Server Core

**Raul Bautista** never buys enterprise software blind. Before deploying production workloads, every Windows Server architect must master two decisions: **Edition + Licensing** and **Installation Option**.

### 1. Windows Server 2025 Editions & Per-Core / CAL Licensing Rules

| Feature / Right | **Essentials** *(OEM Only)* | **Standard** | **Datacenter** | **Datacenter: Azure Edition** |
| :--- | :---: | :---: | :---: | :---: |
| **Licensing Model** | Specialty OEM (≤ 1 CPU / 10 Cores) | **Per Physical Core + CALs** | **Per Physical Core + CALs** | Azure PAYG / Azure Hybrid Benefit |
| **CALs Required?** | ❌ No (Max 25 Users / 50 Devices) | ✅ **Yes** (User or Device CALs) | ✅ **Yes** (User or Device CALs) | Included in Azure IaaS / Arc rules |
| **Included Virtual Machines (OSEs)** | 1 Physical *or* 1 VM | **2 Hyper-V VMs** *(+1 Host if Hyper-V only)* | **Unlimited Hyper-V VMs** | Unlimited on Azure Local (Stack HCI) |
| **Windows Containers** | N/A | 2 Hyper-V Containers / Unlimited Process | **Unlimited Hyper-V & Process** | Unlimited |
| **SMB over QUIC (`UDP/443`)** | ✅ Included in WS 2025! | ✅ **New in WS 2025!** | ✅ **New in WS 2025!** | ✅ Included |
| **Storage Spaces Direct (S2D) & SDN** | ❌ No | ❌ No | ✅ **Yes** (Mission 11) | ✅ Yes |
| **Hotpatching** | Via Azure Arc Subscription | Via **Azure Arc Subscription** | Via **Azure Arc Subscription** | Native Free on Azure IaaS |

> 🧮 **The 3 Golden Rules of Per-Core & CAL Licensing**:
> 1. **Physical Core Minimums**: Every physical server requires a minimum of **8 core licenses per physical processor** AND **16 core licenses per physical server** (sold in 2-core packs). Need **4 Hyper-V VMs** on a 16-core **Standard** host? License all 16 cores **twice** (32 core licenses total) — whereas once you hit ~10–12 VMs on one host, **Datacenter** becomes cheaper!
> 2. **User CAL vs. Device CAL**:
>    - **User CAL**: Best when one employee (**Boobie Ike** or **Dre'Quan Priest**) connects to `ad.leonida.vc` from a laptop, iPad, and phone (1 User CAL covers all their devices!).
>    - **Device CAL**: Best when three warehouse/boatyard shifts at **Brian Heder's** dock share a single rugged PC (1 Device CAL covers unlimited shift workers on that terminal!).
> 3. **Additive Specialty Licenses**: Running **Remote Desktop Services (RDS)** in Mission 03.11 or **Active Directory Rights Management (AD RMS)** requires an extra **RDS User/Device CAL** *on top of* the base Windows Server CAL.

### 2. Installation Options: Desktop Experience (`VC-DC01`) vs. Server Core (`VC-DC02-CORE`)

| Dimension | 🖥️ Server with Desktop Experience (`VC-DC01`) | ⚡ Server Core (`VC-DC02-CORE`) |
| :--- | :--- | :--- |
| **Local Interface** | Full Windows 11-style Start Menu, Taskbar, Explorer, Server Manager, MMC | Text-based **`SConfig`** menu over PowerShell / `cmd.exe` *(no `explorer.exe`)* |
| **Idle RAM & Disk** | `~2.0 – 2.5 GB` RAM • `~15 GB` disk | **`~650 – 900 MB` RAM** • `~9 GB` disk |
| **Security & Patching** | Larger attack surface (browsers, shell, GUI DLLs) | **40–60% fewer critical CVEs & fewer patch reboots** |
| **How You Manage It** | Local GUI, RDP, Windows Admin Center, RSAT, or PowerShell | **Remotely** via Windows Admin Center (`Mode B`), Win 11 RSAT (`Mode A`), or SSH/PowerShell (`Mode C`)! |

> ⛔ **Point of No Return**: Since Windows Server 2016 (and continuing in **Windows Server 2025**), **you CANNOT switch between Server Core and Desktop Experience after installation**. If you need the other mode, you deploy a fresh VM! Microsoft recommends **Server Core** as the default production standard unless an application strictly requires a local GUI.

### Hands-On: Inspect Edition Conversion Paths & Core vs. GUI Footprint

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. On **`VC-DC01`**, open **Task Manager** (`Ctrl + Shift + Esc`) → click **Performance** → **Memory** and note idle memory consumption (`~1.8–2.2 GB` with Desktop Experience).
2. Open **Server Manager** → **Local Server** → confirm **Operating system version** shows `Datacenter Evaluation`.
3. Open **VMConnect** on your host for **`VC-DC02-CORE`**. Notice there is **no Start Menu, no Desktop wallpaper, and no File Explorer**—it boots straight into the blue **`SConfig` (Server Configuration)** console while consuming under `900 MB` of RAM!

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

1. In Windows Admin Center, add both `VC-DC01` and `VC-DC02-CORE` to your **All connections** list.
2. Click **`VC-DC02-CORE`** → **Overview**. Notice that even though `VC-DC02-CORE` has zero local GUI, WAC renders rich graphical blades for **Roles & features**, **Certificates**, **Events**, **Firewall**, **Networks**, **Processes**, **Registry**, and **Services** identically to `VC-DC01`!
3. Open **Processes** on both servers in two browser tabs to compare `explorer.exe` / `ServerManager.exe` overhead on `VC-DC01` versus the minimal process list on `VC-DC02-CORE`.

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# 1. Detect programmatically whether a server is running Desktop Experience or Server Core:
$InstallType = (Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion').InstallationType
Write-Host "Host: $env:COMPUTERNAME | InstallationType: $InstallType"
# Returns 'Server' on Desktop Experience (VC-DC01) and 'Server Core' on Server Core (VC-DC02-CORE)!

# 2. Check current Edition and valid in-place upgrade targets (e.g., Eval -> Retail Standard/Datacenter):
DISM.exe /Online /Get-CurrentEdition
DISM.exe /Online /Get-TargetEditions

# (Reference only) How enterprises convert Evaluation to Retail licensed Datacenter without reinstalling:
# DISM.exe /Online /Set-Edition:ServerDatacenter /ProductKey:XXXXX-XXXXX-XXXXX-XXXXX-XXXXX /AcceptEula
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐)

> **🚨 Dispatch Alert:** *"Help! A junior tech installed Windows Server 2025 expecting a Desktop GUI, clicked the very first option in Setup, and now the server boots into a blue text screen (`SConfig`)—or they tried running `DISM /Set-Edition` on a Domain Controller and it errored out!"*
>
> - **Culprit & Event IDs**:
>   - In the Windows Server 2025 Setup wizard, option #1 (`Windows Server 2025 Standard/Datacenter Evaluation`) is **Server Core**! Option #2 (`... (Desktop Experience)`) is the GUI.
>   - **`CBS` / `DISM` Error `50` (`0x80070032`)**: Microsoft blocks `DISM /Online /Set-Edition` once a server has been promoted to an **Active Directory Domain Controller**! You must either convert Eval-to-Retail *before* running `Install-ADDSForest`, or demote the replica DC first.
> - **🖥️ Mode A (Desktop GUI Fix)**: If the server genuinely requires local GUI apps, reinstall using the `(Desktop Experience)` image index (or deploy a new differencing VM from `WS2025-Desktop-Golden.vhdx` in 15 seconds!).
> - **🌐 Mode B (WAC Web Fix)**: If the server only runs AD, DNS, DHCP, IIS, or Hyper-V, **keep it on Server Core** and manage it 100% visually from **Windows Admin Center**!
> - **⚡ Mode C (PowerShell / CLI Fix)**:
>   ```powershell
>   # Verify exact WIM image index names inside the WS 2025 ISO before deploying:
>   Get-WindowsImage -ImagePath 'D:\sources\install.wim' |
>       Select-Object ImageIndex, ImageName
>   ```

---

## 🛠️ Sub-Module 01.3: Clean First-Boot & Enterprise Post-Installation Checklist

Every Leonida server follows a strict **5-point Day-0 Post-Installation Checklist** *before* joining a domain or hosting roles:
1. **Strong Local Administrator Credential** (managed later by **Windows LAPS** in Mission 12).
2. **Canonical Time Zone** (`Eastern Standard Time` — UTC-05:00 for Vice City / Leonida) so Kerberos tickets and SOC logs align.
3. **Deterministic Hostname** (`VC-DC01` and `VC-DC02-CORE` — ≤ 15 characters so DNS hostname and NetBIOS computer name match cleanly!).
4. **Remote Management Enabled** (WinRM `TCP/5985`, **OpenSSH Server `TCP/22`**, and NLA-enforced RDP `TCP/3389` where applicable).
5. **Latest Security Servicing Stack & Cumulative Updates**.

### Hands-On: Execute the Day-0 Post-Install Baseline on `VC-DC01` & `VC-DC02-CORE`

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

Perform these steps on **`VC-DC01`** via **Server Manager → Local Server**:
1. **Set Time Zone**: Click the hyperlink next to **Time zone** → click **Change time zone...** → select **`(UTC-05:00) Eastern Time (US & Canada)`** → **OK** → **OK**.
2. **Enable Remote Management & RDP (with NLA)**:
   - Confirm **Remote management** reads `Enabled`.
   - Click `Disabled` next to **Remote Desktop** → select **Allow remote connections to this computer** and ensure ✅ **Allow connections only from computers running Remote Desktop with Network Level Authentication (recommended)** remains checked → **OK**.
3. **Enable Native WS 2025 OpenSSH Server**:
   - Click `Disabled` next to **Remote SSH Access** in Server Manager (*new in Windows Server 2025!*) to start `sshd` and open Windows Firewall `TCP/22` automatically!
4. **Rename Server to `VC-DC01`**:
   - Click the random `WIN-XXXXXXX` hyperlink next to **Computer name** → click **Change...**
   - Type **`VC-DC01`** under *Computer name* → click **OK** → **Close** → **Restart Now**.

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

Perform these steps remotely on **`VC-DC02-CORE`** (or `VC-DC01`):
1. Connect to the target node in Windows Admin Center → **Overview** → click **Edit computer ID** on the top action bar:
   - Select **Rename this computer**, enter **`VC-DC02-CORE`**, check **Restart the computer so the changes take effect**, and click **Save** *(wait 15 seconds and reconnect)*.
2. Navigate to **Settings** (gear icon at bottom of the server's Tools list) → **Remote Desktop**:
   - Select **Allow remote connections to this computer** + check ✅ **Require computers to use Network Level Authentication (NLA)** → **Save**.
3. Navigate to **Services** → search for **`sshd`** (*OpenSSH SSH Server*):
   - Select `sshd` → click **Settings** → set **Startup mode** to **Automatic** → click **Save**, then click **Start**.
4. Navigate to **Updates** → click **Check for updates** to verify Windows Update state.

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

On **`VC-DC02-CORE`**, you can either step through the interactive **`SConfig`** menu:
- Press **`9`** *(Date and time)* → set `(UTC-05:00) Eastern Time`.
- Press **`4`** *(Configure remote management)* → **`1`** *(Enable remote management)*.
- Press **`7`** *(Remote desktop)* → **`E`** *(Enable)* → **`1`** *(Allow only clients running RD with NLA)*.
- Press **`6`** *(Install updates)* → **`1`** *(All quality updates)*.
- Press **`2`** *(Computer name)* → type **`VC-DC02-CORE`** → confirm restart.

Or automate the entire post-install checklist in pure **PowerShell** (press **`15`** in `SConfig` to exit to PowerShell):

```powershell
# Run on VC-DC01 (set $TargetName = 'VC-DC01') AND on VC-DC02-CORE (set $TargetName = 'VC-DC02-CORE'):
$TargetName = 'VC-DC02-CORE'

# 1. Set Leonida / Vice City Time Zone:
Set-TimeZone -Id 'Eastern Standard Time'

# 2. Enable WinRM PowerShell Remoting & OpenSSH Server (TCP/22) on startup:
Enable-PSRemoting -Force
Set-Service -Name sshd -StartupType Automatic
Start-Service -Name sshd
if (-not (Get-NetFirewallRule -Name 'OpenSSH-Server-In-TCP' -ErrorAction SilentlyContinue)) {
    New-NetFirewallRule -Name 'OpenSSH-Server-In-TCP' -DisplayName 'OpenSSH Server (sshd)' `
        -Enabled True -Direction Inbound -Protocol TCP -Action Allow -LocalPort 22
}

# 3. Enable Remote Desktop with strict Network Level Authentication (NLA = 1):
Set-ItemProperty -Path 'HKLM:\System\CurrentControlSet\Control\Terminal Server' -Name 'fDenyTSConnections' -Value 0
Set-ItemProperty -Path 'HKLM:\System\CurrentControlSet\Control\Terminal Server\WinStations\RDP-Tcp' -Name 'UserAuthentication' -Value 1
Enable-NetFirewallRule -DisplayGroup 'Remote Desktop'

# 4. Rename host cleanly and reboot:
Rename-Computer -NewName $TargetName -Restart
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐)

> **🚨 Dispatch Alert:** *"Hostname was set to `VC-DC02-SERVERCORE-HQ` (21 characters) causing NetBIOS truncation mismatch, OR RDP connections fail with `'An authentication error has occurred (CredSSP / NLA)'`!"*
>
> - **Culprit & Event IDs**:
>   - Legacy NetBIOS computer names cap at **15 bytes** (`VC-DC02-SERVERC`), which causes confusing SPN/NetBIOS mismatches in old scripts—always keep Windows Server hostnames **≤ 15 characters** (`VC-DC02-CORE` = 12 chars!).
>   - **`TerminalServices-RemoteConnectionManager` Event ID `1149`** + **`Security` Log Event ID `4625` (`0xC0000133` or `0xC000006D`)**: Clock skew > 5 minutes or connecting via raw IP in NLA mode with mismatched domain credentials.
> - **🖥️ Mode A (Desktop GUI Fix)**: Open `sysdm.cpl` → **Change** → **More...** to verify the NetBIOS computer name matches the DNS host prefix; check `wf.msc` → **Inbound Rules** → ensure `Remote Desktop - User Mode (TCP-In)` is Enabled.
> - **🌐 Mode B (WAC Web Fix)**: Open WAC → **Firewall** → **Incoming Rules** → verify both `OpenSSH Server (sshd)` (`TCP/22`) and `Windows Remote Management (HTTP-In)` (`TCP/5985`) are **Enabled** and **Allowed**.
> - **⚡ Mode C (PowerShell / CLI Fix)**:
>   ```powershell
>   # Audit Hostname, NetBIOS Name, Time Zone, and active listening ports (22, 3389, 5985):
>   [PSCustomObject]@{
>       DnsHostName = $env:COMPUTERNAME
>       TimeZone    = (Get-TimeZone).Id
>       Listeners   = (Get-NetTCPConnection -State Listen -LocalPort 22,3389,5985 -ErrorAction SilentlyContinue).LocalPort -join ','
>   }
>   ```

---

## 🔢 Sub-Module 01.4: IPv4 / IPv6 Addressing, Subnetting & Static Network Configuration

Infrastructure servers—especially Domain Controllers, DNS servers, DHCP servers, PKI CAs, and File Servers—**must never rely on dynamic DHCP leases**. Let's lock in our Vice City HQ (`10.60.10.0/24`) network plan (see **[Subnetting & Port Matrix Appendix](../appendices/subnetting-ipv4-guide.md)** for full VLSM tables):

- **Network ID & CIDR**: `10.60.10.0/24` → Subnet Mask `255.255.255.0` (`256` total addresses; `254` usable hosts `.1`–`.254`; `.255` broadcast).
- **Default Gateway**: `10.60.10.1` (`Leonida-Internal-vSwitch` WinNAT router created in Mission 00).
- **Static Server Block (`.2` – `.49`)**:
  - **`VC-DC01`**: `10.60.10.10/24` | Preferred DNS: `10.60.10.10` *(points to itself for AD promotion in Mission 03)* | Alternate DNS: `127.0.0.1` *(updated to cross-point `10.60.10.11` first, `127.0.0.1` second once `VC-DC02-CORE` becomes a replica DC!)*.
  - **`VC-DC02-CORE`**: `10.60.10.11/24` | Preferred DNS: `10.60.10.10` (`VC-DC01`) | Alternate DNS: `10.60.10.11`.

> ⚠️ **Enterprise IPv6 Rule — Never Uncheck `Internet Protocol Version 6 (TCP/IPv6)`!**
> Microsoft explicitly advises **against** disabling IPv6 on Windows Server NICs. Core Windows components (Failover Clustering heartbeats, DirectAccess, AD DS locator, and loopback `[::1]`) expect the IPv6 stack (`ms_tcpip6`) to remain enabled! Leave IPv6 checked (SLAAC / link-local `fe80::` is completely safe, or bind static ULA `fd60:10::10/64` & `fd60:10::11/64` alongside IPv4).

### Hands-On: Bind Static IPv4 & DNS Resolvers on `VC-DC01` (`.10`) and `VC-DC02-CORE` (`.11`)

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

![Desktop GUI](../images/screenshots/ch01/desktop.svg)

Configure **`VC-DC01`** (`10.60.10.10/24`):
1. In **Server Manager → Local Server**, click the link next to **Ethernet** (or press `Win + R` → `ncpa.cpl` → **Enter**).
2. Right-click **`Ethernet`** (or **`Ethernet0`**) → **Properties**.
3. Confirm **Internet Protocol Version 6 (TCP/IPv6)** remains **checked**, then double-click **Internet Protocol Version 4 (TCP/IPv4)**.
4. Select **Use the following IP address**:
   - **IP address**: `10.60.10.10`
   - **Subnet mask**: `255.255.255.0`
   - **Default gateway**: `10.60.10.1`
5. Under **Use the following DNS server addresses**:
   - **Preferred DNS server**: `10.60.10.10` *(Note: if you want to test `winget` internet downloads in Mission 02 BEFORE promoting AD DNS in Mission 03, temporarily set Alternate DNS to `1.1.1.1`, then remove `1.1.1.1` right before Mission 03 AD promotion!)*
   - **Alternate DNS server**: `127.0.0.1`
6. Click **OK** → **OK**. If Windows prompts *"Do you want to allow your PC to be discoverable by other PCs on this network?"*, click **Yes** so the firewall profile switches to **Private** prior to domain promotion.

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

![WAC Web](../images/screenshots/ch01/wac.svg)

Configure **`VC-DC02-CORE`** (`10.60.10.11/24`) via browser:
1. Open **`VC-DC02-CORE`** in Windows Admin Center → select **Networks** in the left Tools pane.
2. Select the active virtual adapter (`Ethernet` / `Ethernet0`) → click **Settings** on the top toolbar.
3. Under **IPv4**:
   - Select **Use static IP address**.
   - **IP address**: `10.60.10.11`
   - **Subnet mask**: `255.255.255.0`
   - **Default gateway**: `10.60.10.1`
   - **DNS server addresses**: `10.60.10.10`, `10.60.10.11`
4. Click **Save** *(WAC automatically handles the brief WinRM reconnect to the new static IP `10.60.10.11`)*.

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

![PowerShell CLI](../images/screenshots/ch01/cli.svg)

On **`VC-DC02-CORE`**, you can use **`SConfig` Option `8` (*Network settings*)** → select adapter index → **`1`** *(Set network adapter address → `S` Static → `10.60.10.11` / `255.255.255.0` / `10.60.10.1`)* → **`2`** *(Set DNS servers → `10.60.10.10` and `10.60.10.11`)*.

Or execute clean, repeatable `NetTCPIP` cmdlets in **PowerShell**:

```powershell
# --- RUN ON VC-DC01 (10.60.10.10/24) ---
$Nic = (Get-NetAdapter | Where-Object Status -eq 'Up' | Select-Object -First 1).Name
Set-NetIPInterface -InterfaceAlias $Nic -Dhcp Disabled
Get-NetIPAddress -InterfaceAlias $Nic -AddressFamily IPv4 -ErrorAction SilentlyContinue |
    Remove-NetIPAddress -Confirm:$false
Get-NetRoute -InterfaceAlias $Nic -DestinationPrefix '0.0.0.0/0' -ErrorAction SilentlyContinue |
    Remove-NetRoute -Confirm:$false

New-NetIPAddress -InterfaceAlias $Nic -IPAddress '10.60.10.10' -PrefixLength 24 -DefaultGateway '10.60.10.1'
Set-DnsClientServerAddress -InterfaceAlias $Nic -ServerAddresses ('10.60.10.10', '127.0.0.1')
Set-NetConnectionProfile -InterfaceAlias $Nic -NetworkCategory Private

# --- RUN ON VC-DC02-CORE (10.60.10.11/24) ---
$Nic = (Get-NetAdapter | Where-Object Status -eq 'Up' | Select-Object -First 1).Name
Set-NetIPInterface -InterfaceAlias $Nic -Dhcp Disabled
Get-NetIPAddress -InterfaceAlias $Nic -AddressFamily IPv4 -ErrorAction SilentlyContinue |
    Remove-NetIPAddress -Confirm:$false
Get-NetRoute -InterfaceAlias $Nic -DestinationPrefix '0.0.0.0/0' -ErrorAction SilentlyContinue |
    Remove-NetRoute -Confirm:$false

New-NetIPAddress -InterfaceAlias $Nic -IPAddress '10.60.10.11' -PrefixLength 24 -DefaultGateway '10.60.10.1'
Set-DnsClientServerAddress -InterfaceAlias $Nic -ServerAddresses ('10.60.10.10', '10.60.10.11')
Set-NetConnectionProfile -InterfaceAlias $Nic -NetworkCategory Private
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐⭐)

> **🚨 Dispatch Alert:** *"`VC-DC01` (`10.60.10.10`) and `VC-DC02-CORE` (`10.60.10.11`) time out when pinging each other, OR `ipconfig /all` shows an APIPA `169.254.x.x` Duplicate Address error!"*
>
> - **Culprit & Event IDs**:
>   - **Windows Defender Firewall (`NetProfile` Operational Log Event ID `10000`)**: Unidentified static networks without a domain controller initially classify as **`Public`**, which silently drops inbound ICMP Echo Requests (`ping`) and restricts WinRM subnet rules!
>   - **`System` Log → `Tcpip` Event ID `4199`**: Duplicate IPv4 address conflict detected via gratuitous ARP on `Leonida-Internal-vSwitch` (both VMs accidentally assigned `.10`!).
>   - **Wrong Virtual Switch**: One VM is attached to `Default Switch` while the other is attached to `Leonida-Internal-vSwitch`.
> - **🖥️ Mode A (Desktop GUI Fix)**: Open `wf.msc` (*Windows Defender Firewall with Advanced Security*) → **Inbound Rules** → enable **`File and Printer Sharing (Echo Request - ICMPv4-In)`** for *Private, Domain*. Confirm both VMs connect to `Leonida-Internal-vSwitch` in Hyper-V VM Settings.
> - **🌐 Mode B (WAC Web Fix)**: Open WAC → **Firewall** → **Incoming Rules** → search `Echo Request - ICMPv4-In` → click **Enable**. Check **Networks** to confirm IPv4 address uniqueness.
> - **⚡ Mode C (PowerShell / CLI Fix)**:
>   ```powershell
>   # Switch unidentified lab LAN to Private & allow ICMPv4 ping across both servers:
>   Get-NetConnectionProfile | Set-NetConnectionProfile -NetworkCategory Private
>   Enable-NetFirewallRule -Name 'FPS-ICMP4-ERQ-In'
>   ```

---

## 🧪 Sub-Module 01.5: Hands-On Mission Verification Lab

Before **Jason Duval** signs off on Street Level Networking, verify bidirectional connectivity, OpenSSH (`TCP/22`), WinRM (`TCP/5985`), and outbound NAT routing (`10.60.10.1`) between **`VC-DC01`** and **`VC-DC02-CORE`**.

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. On **`VC-DC01`**, open **Server Manager** → click **Manage** → **Add Servers** → select the **DNS** tab → type `10.60.10.11` → click the search arrow and add `10.60.10.11` (`VC-DC02-CORE`).
2. Click **All Servers** in the left pane of Server Manager:
   - *(Note: Because both servers are still in a Workgroup prior to Mission 03 AD promotion, right-click `10.60.10.11` → **Manage As...** and supply `VC-DC02-CORE\Administrator` credentials if prompted).*
   - Verify **Manageability** turns **`Online`**!

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

1. In Windows Admin Center, select **`VC-DC01`** → open the **PowerShell** or **Networks** blade (or **Packet Monitoring** if installed) and confirm `Ethernet0` displays `10.60.10.10`.
2. Switch to **`VC-DC02-CORE`** in WAC → confirm **Overview** shows computer name `VC-DC02-CORE`, OS `Microsoft Windows Server 2025 Datacenter`, and IPv4 `10.60.10.11`.

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# Run from VC-DC01 (10.60.10.10) to validate the entire Mission 01 network & management matrix:
@('10.60.10.1', '10.60.10.11') | ForEach-Object {
    Test-NetConnection -ComputerName $_ -InformationLevel Detailed |
        Select-Object ComputerName, PingSucceeded, SourceAddress
}

# Verify TCP/22 (OpenSSH) and TCP/5985 (WinRM) on headless Server Core node VC-DC02-CORE:
Test-NetConnection -ComputerName '10.60.10.11' -Port 22   | Select-Object ComputerName, RemotePort, TcpTestSucceeded
Test-NetConnection -ComputerName '10.60.10.11' -Port 5985 | Select-Object ComputerName, RemotePort, TcpTestSucceeded

# Test an interactive encrypted OpenSSH jump directly into VC-DC02-CORE!
# ssh Administrator@10.60.10.11 "hostname && ipconfig"
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐)

> **🚨 Dispatch Alert:** *"`Server Manager → All Servers` or `Enter-PSSession -ComputerName 10.60.10.11` fails with `'WinRM cannot process the request... TrustedHosts configuration setting'`!"*
>
> - **Culprit & Event IDs**:
>   - **`Microsoft-Windows-WinRM/Operational` Event ID `142` / `10154`**: Prior to joining Active Directory (`ad.leonida.vc` in Mission 03), Kerberos mutual authentication cannot validate raw IP addresses or untrusted Workgroup hostnames unless the target is added to WSMan `TrustedHosts` (or connected via OpenSSH `TCP/22`).
> - **🖥️ Mode A (Desktop GUI Fix)**: Once you add `10.60.10.11` to `TrustedHosts` below, right-click the server in **Server Manager → All Servers → Manage As...** and authenticate with `VC-DC02-CORE\Administrator`.
> - **🌐 Mode B (WAC Web Fix)**: Windows Admin Center automatically manages `TrustedHosts` / HTTPS WinRM negotiation when connecting to Workgroup servers!
> - **⚡ Mode C (PowerShell / CLI Fix)**:
>   ```powershell
>   # Temporarily trust the Vice City HQ workgroup node on VC-DC01 until AD Kerberos goes live in Mission 03:
>   Set-Item WSMan:\localhost\Client\TrustedHosts -Value '10.60.10.11,VC-DC02-CORE' -Force
>   Enter-PSSession -ComputerName '10.60.10.11' -Credential (Get-Credential 'VC-DC02-CORE\Administrator')
>   ```

---

## ✅ Mission 01 Readiness Checklist

- [x] Audited **Windows Server 2025 (Build `26100`)** capabilities, vTPM 2.0 readiness, and 180-day Evaluation timer.
- [x] Selected **Desktop Experience** for `VC-DC01` and headless **Server Core** for `VC-DC02-CORE`, understanding Per-Core + User/Device CAL rules.
- [x] Completed Day-0 Post-Install Baseline (`Eastern Standard Time`, hostnames `VC-DC01` & `VC-DC02-CORE`, NLA RDP, WinRM, and inbox `sshd`).
- [x] Bound static IPv4 **`10.60.10.10/24`** (`VC-DC01`) and **`10.60.10.11/24`** (`VC-DC02-CORE`) routing via `10.60.10.1` with IPv6 left enabled and TCP `22`/`5985` verified.

---

[![Previous Mission](../images/buttons/nav-prev.svg)](../00-prologue-leonida-lab-setup/README.md)&ensp;[![Vice City HQ](../images/buttons/nav-hq.svg)](../README.md)&ensp;[![Next Mission](../images/buttons/nav-next.svg)](../02-managing-server-2025/README.md)
