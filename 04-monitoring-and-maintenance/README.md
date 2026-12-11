---
title: "Mission 04: Monitoring, Backup & Maintenance"
nav_order: 6
---

![Mission 04 Banner](../images/chapters/ch04-banner.svg)

# 📡 Mission 04: Monitoring, Backup & Maintenance

> 🌴 **GTA VI Mission Briefing — Cal Hampton's Vice City Watchtower**
> * **Handlers:** **Cal Hampton** (`c.hampton` — Paranoid SOC & Signal Analyst), **Boobie Ike** (`b.ike` — *Jack of Hearts* Mogul), **Dre'Quan Priest** (`d.priest` — CEO of *Only Raw Records*), & **Real Dimez — Bae-Luxe & Roxy** (`baeluxe`, `roxy` — Viral Rap Duo)
> * **Tier & Estimated Time:** 🟢 **Tier 1 — Street Level (Beginner Section 4)** • `75–90 Minutes`
> * **Target Lab Nodes:** `VC-DC01` (`10.60.10.10` — AD System State Backup), `VC-FS01` (`10.60.10.20` — VSS, FSRM Quotas/Screens & PerfMon), `VC-WAC01` (`10.60.10.15` — WAC v2 Gateway), & `VC-PAW01` (`10.60.10.50` — Admin Workstation)
> * **Mission Objective:** An empire without backups, disk quotas, and telemetry collapses on its first bad night. Today, **Boobie Ike** accidentally nuked a VIP real-estate contract at 2:00 AM, **Real Dimez (Bae-Luxe & Roxy)** filled the studio SAN with unedited 4K bloopers, and **Cal Hampton** caught midnight brute-force logon probes against `ad.leonida.vc`. You will deploy **Windows Server Backup**, **Volume Shadow Copy Service (VSS)** self-service recovery, **Event Viewer XML hunting**, **File Server Resource Manager (FSRM)** quotas + ransomware screens, **Performance Monitor (`perfmon`)**, and **Resource Monitor (`resmon`)**.
> * **Official Authorities & Video Briefings:**
>   * 📘 [Microsoft Learn — Windows Server Backup (`wbadmin`) Overview](https://learn.microsoft.com/en-us/windows-server/administration/windows-server-backup/wbadmin-overview)
>   * 📘 [Microsoft Learn — File Server Resource Manager (FSRM) Overview](https://learn.microsoft.com/en-us/windows-server/storage/fsrm/fsrm-overview)
>   * 📘 [Microsoft Learn — Windows Server Performance & Storage Tuning](https://learn.microsoft.com/en-us/windows-server/administration/performance-tuning/role/file-server/)
>   * 🎬 [Greene Tech WS 2025 Hands-On Training Playlist (Video #15: File Server Configuration)](https://www.youtube.com/playlist?list=PLiJmqP3yqkxLvS5tlOtMQVQFbDQs7XlYT)
>   * 📋 Cross-References: [Event ID Wanted List](../appendices/event-id-wanted-list.md) • [Tri-Mode Rosetta Stone](../appendices/tri-mode-rosetta-stone.md) • [GTA VI Lore & Directory Map](../appendices/gtavi-lore-directory-map.md)

---

## 🗺️ Mission Architecture: Leonida Resilience & Telemetry Pipeline

Before touching production disks, inspect how backup tiers, self-service shadow snapshots, FSRM storage guardrails, and SOC telemetry interlock across Vice City HQ:

```mermaid
flowchart LR
    subgraph DC["👑 VC-DC01 (10.60.10.10)"]
        AD["NTDS.dit + SYSVOL\nAD System State"]
        SEC["Security & System Logs\nIDs 4624 • 4625 • 4740 • 1058"]
    end

    subgraph FS["💾 VC-FS01 (10.60.10.20)"]
        VOL_E["Volume E: Studio & VIP Shares\nJackOfHearts$ + RealDimez"]
        VSS["VSS Shadow Copies\n07:00 & 12:00 Snapshots"]
        FSRM["FSRM Engine (fsrm.msc)\n10 GB Hard Quota + Ransomware Screen"]
        PERF["PerfMon & ResMon\nCPU • Pages/sec • Disk Latency • Handles"]
    end

    subgraph BKP["🛡️ Dedicated Backup Target"]
        VOL_F["Volume F: SyndicateBackups\nBare-Metal + System State VHDX"]
    end

    subgraph SOC["🕵️ Cal Hampton SOC (VC-WAC01 / VC-PAW01)"]
        WAC["WAC v2 Events & Live PerfMon\nGet-WinEvent XML Threat Hunting"]
    end

    AD -->|"Daily wbadmin System State"| VOL_F
    VOL_E -->|"Block-Level VSS Incremental"| VOL_F
    VOL_E <-->|"10-Second Self-Service Restore"| VSS
    FSRM -->|"Enforces Cap & Blocks *.lockbit"| VOL_E
    SEC -->|"WinRM / Event Collector"| WAC
    PERF -->|"15s Data Collector Set (.blg)"| WAC
```

---

## 4.1 Backing Up Windows Server 2025 with Windows Server Backup

Deleting an Active Directory user is recoverable from the AD Recycle Bin, and deleting a single Word contract is recoverable via VSS—but surviving a catastrophic storage failure, corrupted boot loader, or domain-wide ransomware detonation requires **Windows Server Backup (`Windows-Server-Backup`)**.

### Backup Scope & Architecture Matrix

| Backup Type | What It Captures | Storage Cost & Speed | When to Use It in `ad.leonida.vc` |
| :--- | :--- | :--- | :--- |
| **Full Backup (VSS Full)** | Every selected volume/file; truncates application transaction logs. | Highest initial space; baseline speed. | Initial seed backup to `F:\SyndicateBackups` or weekly off-site archive. |
| **Incremental Backup** | Only changed disk blocks since the last backup (powered by VSS fast-diff!). | Ultra-fast & minimal disk footprint. | Automated nightly runs on `VC-FS01` (`Set-WBPerformanceConfiguration`). |
| **System State Backup** | `NTDS.dit` (AD database), `SYSVOL`, Registry, `COM+`, Boot files, & AD CS DB. | Compact (`~2–6 GB`); mandatory for DCs. | Daily on **`VC-DC01`** (never restore a DC older than the 180-day tombstone lifetime!). |
| **Bare-Metal Recovery (BMR)** | System State + EFI/System Reserved partitions + OS `C:` volume (`VHDX` image). | Full OS footprint; boots from WS 2025 ISO *Repair* mode. | Rebuilding `VC-FS01` or `VC-DC01` onto brand-new virtual or physical hardware. |

> 💡 **Lab Preparation:** Attach a dedicated virtual disk (`Disk 2`, e.g., `40 GB`, initialized as **GPT** and formatted as **`F:\`** labeled `SyndicateBackups`) to `VC-DC01` or `VC-FS01` so backups reside on an isolated spindle/VHDX separate from `C:` and `E:`.

### Hands-On: Install Windows Server Backup & Schedule AD System State + Bare-Metal Protection

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. Sign into **`VC-DC01`** (or **`VC-FS01`**) and open **Server Manager** (`ServerManager.exe`).
2. Click **Manage → Add Roles and Features**, click **Next** through to the **Features** page, check **Windows Server Backup**, and click **Install** (no reboot required).
3. Launch **Windows Server Backup** (`Tools → Windows Server Backup`, or press `Win + R` → `wbadmin.msc`).
4. In the right **Actions** pane, click **Backup Schedule...** → **Next**:
   * Select **Custom** (so you can pick exact System State + Bare-Metal items) → **Next**.
   * Click **Add Items**:
     * On **`VC-DC01`**, check **System state** and **Bare metal recovery**.
     * On **`VC-FS01`**, check **Bare metal recovery** and data volume **`E:`** (`StudioShares`).
   * Click **Advanced Settings → VSS Settings**, choose **VSS full backup** (if Windows Server Backup is your sole backup product) or **VSS copy backup** (if a 3rd-party agent also backs up logs), and click **OK → Next**.
5. On **Specify Backup Time**, select **Once a day** at **`02:00 AM`** → **Next**.
6. On **Specify Destination Type**, choose **Back up to a volume** (or *Back up to a hard disk that is dedicated for backups* in production to hide the drive letter from ransomware!) → Add **`F:` (`SyndicateBackups`)** → **Finish**.
7. To trigger an immediate baseline snapshot, click **Backup Once... → Scheduled backup options → Next → Backup** and watch the block transfer complete.

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

1. Open Edge on **`VC-PAW01`** and browse to **`https://vc-wac01.ad.leonida.vc`**.
2. Select **`vc-fs01.ad.leonida.vc`** (or **`vc-dc01.ad.leonida.vc`**) from your Server Connections list.
3. Navigate to **Roles & features** in the left tool menu, scroll to **Features**, check **Windows Server Backup**, and click **Install**.
4. **Understand the WAC Backup Planes:**
   * **Cloud-Native Hybrid Backup:** Click **Azure Backup** in the left WAC menu to register `VC-FS01` directly with an Azure Recovery Services Vault (covered end-to-end in Tier 3 Hybrid Cloud).
   * ⚠️ **WAC Gap Callout (Local Disk `wbadmin` Policies):** Windows Admin Center v2 does not render a GUI wrapper for local `wbadmin.msc` schedules. Instead, open the **PowerShell** tool inside WAC (left navigation) to apply the `WBPolicy` schedule directly in your browser, then verify the automated task under **Scheduled tasks → Microsoft → Windows → Backup**!

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# Run in an elevated PowerShell session on VC-DC01 or VC-FS01 (or remotely via Invoke-Command)
# 1. Install the Windows Server Backup feature + PowerShell cmdlets
Install-WindowsFeature -Name Windows-Server-Backup -IncludeManagementTools

# 2. Configure Windows Server Backup to use fast VSS incremental block tracking
Set-WBPerformanceConfiguration -OverallPerformanceSetting AlwaysIncremental

# 3. Build a comprehensive Daily System State + Bare-Metal Backup Policy
$SyndicateBackupPolicy = New-WBPolicy
Add-WBSystemState -Policy $SyndicateBackupPolicy
Add-WBBareMetalRecovery -Policy $SyndicateBackupPolicy

# Optional on VC-FS01: Include data volume E: in the backup policy
if (Test-Path 'E:\') {
    $DataVol = Get-WBVolume -VolumePath 'E:'
    Add-WBVolume -Policy $SyndicateBackupPolicy -Volume $DataVol
}

# 4. Bind destination target Volume F: (SyndicateBackups) & set VSS Full mode
$BackupVol    = Get-WBVolume -VolumePath 'F:'
$BackupTarget = New-WBBackupTarget -Volume $BackupVol
Add-WBBackupTarget -Policy $SyndicateBackupPolicy -Target $BackupTarget
Set-WBVssBackupOption -Policy $SyndicateBackupPolicy -VssFullBackup

# 5. Schedule nightly backups at 02:00 AM and commit the policy
Set-WBSchedule -Policy $SyndicateBackupPolicy -Schedule 02:00
Set-WBPolicy -Policy $SyndicateBackupPolicy -Force

# 6. Trigger an immediate asynchronous baseline backup & verify recovery catalog
Start-WBBackup -Policy $SyndicateBackupPolicy -Async
Get-WBJob
wbadmin get versions
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module 4.1 Troubleshooting (Wanted Level ⭐⭐)

> **🚨 Incident Report:** Nightly backup on `VC-DC01` aborts at 2:01 AM with status **Failed**. Cal Hampton finds **Event ID `517` / `521`** (`Backup failed to complete — The volume selected for backup destination cannot be included in the backup items`) or **Event ID `546`** (`VSS Writer 'NTDS' failed or timed out`) inside `Applications and Services Logs → Microsoft → Windows → Backup → Operational`.
>
> * **🖥️ Desktop GUI Fix:** Open `wbadmin.msc` → inspect the failure alert details. If `F:` was accidentally checked under **Backup Items** (or hosted a system pagefile/service executable pulled in by **Bare Metal Recovery**), click **Backup Schedule → Modify backup → Remove `F:`** from source items and verify no service binaries run from `F:\`.
> * **🌐 WAC Web Fix:** In WAC on `vc-dc01.ad.leonida.vc`, open **Events → Microsoft-Windows-Backup/Operational** to confirm Event ID `517` or `521`. If a VSS writer hung, open **Services** in WAC and restart **Volume Shadow Copy (`VSS`)** and **Windows Backup (`wbengine`)** (never restart `NTDS` during business hours unless planned!).
> * **⚡ PowerShell Fix:** Audit every VSS writer's health—if `NTDS` or `System Writer` shows a transient error, inspect with `vssadmin` and verify target exclusions:
>   ```powershell
>   vssadmin list writers | Select-String -Pattern 'Writer name|State|Last error' -Context 0,1
>   Get-WinEvent -LogName 'Microsoft-Windows-Backup' -MaxEvents 5 | Format-List TimeCreated, Id, Message
>   ```

---

## 4.2 Volume Shadow Copy Service (VSS) & Self-Service Recovery

At 2:14 AM after VIP bottle service at the *Jack of Hearts* club, **Boobie Ike** (`b.ike`) opened `\\VC-FS01\JackOfHearts$\JackOfHearts_Deed.docx`, accidentally pasted tracklist lyrics over his \$14M Ocean Beach property deed, saved it, and then deleted the file in panic.

Spinning up a 60 GB bare-metal restore for one `.docx` file wastes precious time. **Volume Shadow Copy Service (VSS) for Shared Folders** captures point-in-time, copy-on-write block snapshots of `E:` twice a day (`07:00` and `12:00`), letting Boobie (or an admin) right-click the folder and restore a pristine copy via **Previous Versions** in under 10 seconds!

### Hands-On: Enable VSS on `VC-FS01` & Rescue Boobie Ike's Deleted *Jack of Hearts* Contract

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. Sign into **`VC-FS01`** (`10.60.10.20`), ensure `E:\Shares\JackOfHearts` exists and is shared as `\\VC-FS01\JackOfHearts$`, and create a sample contract `E:\Shares\JackOfHearts\JackOfHearts_Deed.docx` containing `"OFFICIAL DEED: Jack of Hearts Club - Owner: Boobie Ike"`.
2. Open **Computer Management** (`compmgmt.msc`), right-click **Shared Folders**, and select **All Tasks → Configure Shadow Copies...** *(or open File Explorer → right-click `E:` → **Configure Shadow Copies...**)*.
3. Select volume **`E:`** and click **Settings...**:
   * **Located on this volume:** Choose **`F:`** (best practice for heavy I/O) or **`E:`** (lab single-data-disk setups).
   * **Maximum size:** Set **`Use limit: 10240 MB`** (at least 10%–15% of volume capacity so Windows doesn't purge snapshots early).
   * Click **Schedule...** to confirm the default **7:00 AM** and **12:00 PM** weekday snapshots → **OK → OK**.
4. Select **`E:`**, click **Enable** → **Yes**, and click **Create Now** to confirm an immediate `12:00`-style baseline snapshot appears in the list.
5. **Simulate Boobie's 2:00 AM Disaster & Restore:**
   * Delete `E:\Shares\JackOfHearts\JackOfHearts_Deed.docx` permanently (`Shift + Delete`).
   * From **`VC-PAW01`** (or locally via UNC path `\\VC-FS01\JackOfHearts$`), right-click inside the empty `JackOfHearts$` share → **Properties → Previous Versions** tab.
   * Select today's snapshot → click **Open** to preview the intact contract, or click **Restore → Restore** to drop `JackOfHearts_Deed.docx` right back into production with original NTFS ACLs intact!

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

1. Connect to **`vc-fs01.ad.leonida.vc`** in Windows Admin Center v2 (`https://vc-wac01.ad.leonida.vc`).
2. Open **Storage → Volumes** to verify free space on **`E:`** (confirming at least 15% headroom for VSS copy-on-write diff blocks).
3. ⚠️ **WAC Gap Callout:** WAC's **Storage** blade manages volume sizing, deduplication, and formatting, while **VSS Shared Folder Shadow Schedules** must be initialized via RSAT `compmgmt.msc` or WAC's integrated **PowerShell** tool.
4. Click **PowerShell** in WAC's left sidebar, run the `vssadmin` + `Win32_ShadowCopy` commands from Mode C to create a snapshot and restore `JackOfHearts_Deed.docx`, then click **Files & file sharing → Files → `E:\Shares\JackOfHearts`** to verify the restored contract directly in your browser!

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# Run in an elevated PowerShell session on VC-FS01
# 1. Seed Boobie Ike's Jack of Hearts contract before taking a VSS snapshot
New-Item -Path 'E:\Shares\JackOfHearts' -ItemType Directory -Force | Out-Null
'OFFICIAL DEED: Jack of Hearts Club (Ocean Beach) - Owner: Boobie Ike (b.ike)' |
    Set-Content -Path 'E:\Shares\JackOfHearts\JackOfHearts_Deed.docx' -Encoding UTF8

# 2. Allocate VSS Shadow Storage on E: (capped at 10 GB) and take a ClientAccessible snapshot
vssadmin add shadowstorage /for=E: /on=E: /maxsize=10GB
$Snap = Invoke-CimMethod -ClassName Win32_ShadowCopy -MethodName Create -Arguments @{
    Volume  = 'E:\'
    Context = 'ClientAccessible'
}
vssadmin list shadows /for=E:

# 3. Schedule automated twice-daily ClientAccessible VSS snapshots (07:00 & 12:00)
$Action   = New-ScheduledTaskAction -Execute 'wmic.exe' -Argument 'shadowcopy call create Volume=E:\'
$Triggers = @(
    (New-ScheduledTaskTrigger -Daily -At '07:00'),
    (New-ScheduledTaskTrigger -Daily -At '12:00')
)
Register-ScheduledTask -TaskName 'Leonida-VSS-VolumeE' -Action $Action -Trigger $Triggers -User 'SYSTEM' -RunLevel Highest -Force

# 4. Simulate Boobie Ike deleting the contract at 2:14 AM!
Remove-Item -Path 'E:\Shares\JackOfHearts\JackOfHearts_Deed.docx' -Force
Test-Path 'E:\Shares\JackOfHearts\JackOfHearts_Deed.docx'   # Returns: False

# 5. Direct CLI recovery straight from the mounted GLOBALROOT VSS Shadow DeviceObject!
$LatestShadow = Get-CimInstance -ClassName Win32_ShadowCopy |
    Where-Object VolumeName -eq (Get-Volume -DriveLetter E).UniqueId |
    Sort-Object InstallDate -Descending | Select-Object -First 1

cmd.exe /c "copy `"$($LatestShadow.DeviceObject)\Shares\JackOfHearts\JackOfHearts_Deed.docx`" `"E:\Shares\JackOfHearts\JackOfHearts_Deed.docx`""
Get-Content -Path 'E:\Shares\JackOfHearts\JackOfHearts_Deed.docx'
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module 4.2 Troubleshooting (Wanted Level ⭐⭐)

> **🚨 Incident Report:** Boobie Ike clicks the **Previous Versions** tab on `\\VC-FS01\JackOfHearts$` and sees *"There are no previous versions available"*, even though snapshots ran yesterday! Cal Hampton checks `VC-FS01`'s **System** log and spots **`VolSnap` Event ID `36`** (`The shadow copies of volume E: were aborted because the shadow copy storage could not grow due to a user imposed limit`) or **Event ID `25`**.
>
> * **🖥️ Desktop GUI Fix:** When *Real Dimez* wrote 15 GB of 4K video onto `E:`, VSS copy-on-write diff blocks exceeded the small default cap, forcing `VolSnap` to purge all older snapshots! Open File Explorer on `VC-FS01` → right-click **`E:` → Configure Shadow Copies → Settings** → move the storage location to dedicated volume **`F:`** and raise **Maximum size** to **`25600 MB`** (`25 GB`) or **No limit**.
> * **🌐 WAC Web Fix:** In WAC, open **Events → System** and filter by Event IDs `25, 36` to confirm `VolSnap` eviction, then open **Storage → Volumes** to expand volume `E:` / `F:` online without downtime.
> * **⚡ PowerShell Fix:** Dynamically expand the VSS shadow storage cap in one command without deleting remaining snapshots:
>   ```powershell
>   vssadmin list shadowstorage
>   vssadmin resize shadowstorage /for=E: /on=E: /maxsize=20%
>   ```

---

## 4.3 Event Logs & XML Threat Hunting with Cal Hampton

From his cluttered signal-monitoring bunker, **Cal Hampton** (`c.hampton` in `OU=SecOps_SOC`) watches every authentication packet and Group Policy heartbeat across Leonida. Instead of scrolling blindly through 50,000 raw log rows, Windows Server 2025 administrators hunt surgical **Event IDs** using **Custom XML Filter Views**, **WAC Events**, and **`Get-WinEvent`**.

### Cal Hampton's Core Event ID Triage Cheat Sheet

| Event ID | Log Channel | What Happened | Critical XML Data Fields to Inspect |
| :---: | :---: | :--- | :--- |
| **`4624`** | `Security` | **Successful Logon** | **`LogonType`**: `2` (Local Console), `3` (SMB/Network), `10` (RDP RemoteInteractive). |
| **`4625`** | `Security` | **Failed Logon Attempt** | **`SubStatus`**: `0xC000006A` (Wrong Password), `0xC0000234` (Locked Out), `0xC0000133` (Kerberos Clock Skew > 5m!), plus **`IpAddress`**. |
| **`4740`** | `Security` *(PDC)* | **User Account Locked Out** | Logged on PDC Emulator **`VC-DC01`**! **`TargetDomainName`** (`Caller Computer Name`) exposes the exact PC locking out an executive. |
| **`1058`** | `System` | **Group Policy Read Failure** | `Microsoft-Windows-GroupPolicy` failed to read `gpt.ini` from `\\ad.leonida.vc\SYSVOL` (DNS, DFSR, or SMB signing mismatch). |

### Hands-On: Build Custom XML Views & Hunt Brute-Force Lockouts

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. Sign into **`VC-PAW01`** (using RSAT) or **`VC-DC01`** and open **Event Viewer** (`eventvwr.msc`).
2. *(Remote Connection Tip:)* Right-click **Event Viewer (Local)** at the top of the tree → **Connect to Another Computer...** → type `vc-dc01.ad.leonida.vc` → **OK**.
3. Right-click **Custom Views** → **Create Custom View...**:
   * **By log:** Check `Windows Logs → Security` and `Windows Logs → System`.
   * Click the **XML** tab at the top, check **Edit query manually → Yes**, and paste Cal Hampton's multi-channel SOC XPath query:
     ```xml
     <QueryList>
       <Query Id="0" Path="Security">
         <Select Path="Security">*[System[(EventID=4625 or EventID=4740) and TimeCreated[timediff(@SystemTime) &lt;= 86400000]]]</Select>
         <Select Path="System">*[System[(EventID=1058) and TimeCreated[timediff(@SystemTime) &lt;= 86400000]]]</Select>
       </Query>
     </QueryList>
     ```
   * Click **OK**, name the view **`Leonida SOC — Lockouts, Brute-Force & GPO Failures`**, and click **OK**.
4. Test your trap: from another terminal or login prompt, intentionally enter a bad password for `b.ike@ad.leonida.vc` three times, press **F5** in your Custom View, and double-click **Event `4625`** → **Details (XML View)** to read the exact `IpAddress` and `WorkstationName`!

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

1. In Windows Admin Center (`https://vc-wac01.ad.leonida.vc`), connect to **`vc-dc01.ad.leonida.vc`**.
2. Click **Events** in the left navigation pane.
3. Expand **Windows Logs** and select **Security**.
4. Click the **Filter** (funnel) icon in the top-right workspace bar:
   * **Event IDs:** Enter `4624, 4625, 4740`
   * **Level:** Check `Information`, `Warning`, `Error`, and Audit Failure keywords
   * Click **Apply**.
5. Click any **`4625`** or **`4740`** row to open the right-hand **Event Details** drawer showing the offending source workstation, then click **Export** at the top bar to download a clean `.csv` audit trail for Cal Hampton's incident dossier.

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# Run from VC-PAW01 or directly on VC-DC01
# 1. Hunt Failed Logons (4625) in the last 24 hours with parsed XML fields
Get-WinEvent -ComputerName 'VC-DC01' -FilterHashtable @{
    LogName   = 'Security'
    Id        = 4625
    StartTime = (Get-Date).AddHours(-24)
} -MaxEvents 15 -ErrorAction SilentlyContinue | ForEach-Object {
    $Xml = [xml]$_.ToXml()
    $Data = @{}
    foreach ($Node in $Xml.Event.EventData.Data) { $Data[$Node.Name] = $Node.'#text' }
    [PSCustomObject]@{
        TimeCreated = $_.TimeCreated
        TargetUser  = $Data['TargetUserName']
        LogonType   = $Data['LogonType']
        SourceHost  = $Data['WorkstationName']
        SourceIP    = $Data['IpAddress']
        SubStatus   = $Data['SubStatus']
    }
} | Format-Table -AutoSize

# 2. Pinpoint Account Lockouts (Event ID 4740) on PDC Emulator VC-DC01
Get-WinEvent -ComputerName 'VC-DC01' -FilterHashtable @{ LogName='Security'; Id=4740 } -MaxEvents 10 -ErrorAction SilentlyContinue |
    Select-Object TimeCreated,
        @{N='LockedUser'; E={$_.Properties[0].Value}},
        @{N='CallerWorkstation'; E={$_.Properties[1].Value}}

# 3. Sweep all Vice City servers for Group Policy SYSVOL failures (Event ID 1058)
Invoke-Command -ComputerName 'VC-DC01','VC-FS01' -ScriptBlock {
    Get-WinEvent -FilterHashtable @{ LogName='System'; Id=1058 } -MaxEvents 5 -ErrorAction SilentlyContinue
}
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module 4.3 Troubleshooting (Wanted Level ⭐⭐⭐)

> **🚨 Incident Report:** Two problems hit Cal Hampton (`c.hampton`) at once: (1) connecting remotely to `VC-DC01`'s Event Viewer throws **`Computer VC-DC01 cannot be connected. Access is denied (5)`** or **`RPC server is unavailable (1722)`**, and (2) when `b.ike` locks out his account, **zero Event ID `4740` records appear** in the `Security` log!
>
> * **🖥️ Desktop GUI Fix:**
>   1. Add `GG_SecOps_Auditors` (`c.hampton`) to the built-in **`Event Log Readers`** domain local group in `dsa.msc` (note: `c.hampton` must log off/on to refresh Kerberos group tokens!).
>   2. In `wf.msc` on target servers, enable the inbound rule group **`Remote Event Log Management (RPC)`**.
>   3. Open `gpmc.msc` → edit **Default Domain Controllers Policy** → `Computer Configuration → Policies → Windows Settings → Security Settings → Advanced Audit Policy Configuration → Audit Policies → Account Management → Audit User Account Management` → enable **Success and Failure** so `4740` is recorded!
> * **🌐 WAC Web Fix:** In WAC on `vc-dc01.ad.leonida.vc`, open **Local users & groups / Active Directory** to verify `Event Log Readers` membership, then open **Firewall → Incoming rules**, filter for `Remote Event Log Management`, and click **Enable**.
> * **⚡ PowerShell Fix:** Enable remote Event Log firewall rules and verify lockout auditing immediately:
>   ```powershell
>   Add-ADGroupMember -Identity 'Event Log Readers' -Members 'GG_SecOps_Auditors'
>   Invoke-Command -ComputerName 'VC-DC01','VC-FS01' -ScriptBlock {
>       Enable-NetFirewallRule -DisplayGroup 'Remote Event Log Management'
>       auditpol /set /subcategory:"User Account Management" /success:enable /failure:enable
>   }
>   ```

---

## 4.4 File Server Resource Manager (`fsrm.msc`) — Quotas & Ransomware File Screens

**Real Dimez (Bae-Luxe & Roxy — `baeluxe`, `roxy`)** shoot 4K vertical reels around Ocean Beach all night and dump raw 80 GB camera cards straight into `E:\Shares\RealDimez` (`\\VC-FS01\StudioDrops`), threatening to choke **Dre'Quan Priest's** entire *Only Raw Records* Pro Tools mix server. Worse, if a compromised artist laptop drags crypto-ransomware onto the share, every master recording could be encrypted in seconds.

**File Server Resource Manager (`FS-Resource-Manager`)** solves both threats natively in the Windows storage stack:
1. **Hard vs. Soft Storage Quotas:** Enforce a strict **10 GB Hard Quota** on `E:\Shares\RealDimez` (blocking writes at 10.0 GB while firing an 85% early-warning event at 8.5 GB).
2. **Active Ransomware File Screens:** Kernel mini-filter driver (`datascrn.sys`) intercepts file writes in real time and **blocks known ransomware extensions** (`*.lockbit`, `*.ryuk`, `*.wnry`, `*.encrypted`, `*.zepto`) before a single encrypted byte hits NTFS/ReFS!

### Hands-On: Enforce the 10 GB *Real Dimez* Quota & Active Ransomware Canary Screen

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

![Desktop GUI](../images/screenshots/ch04/desktop.svg)

1. On **`VC-FS01`**, open **Server Manager → Manage → Add Roles and Features**. Expand **File and Storage Services → File and iSCSI Services**, check **File Server Resource Manager**, click **Add Features**, and click **Install**.
2. Launch **File Server Resource Manager** (`Tools → File Server Resource Manager`, or `Win + R` → `fsrm.msc`).
3. **Create the 10 GB Hard Quota for Real Dimez:**
   * Expand **Quota Management → Quotas** and click **Create Quota...** in the Actions pane.
   * **Quota path:** Browse to `E:\Shares\RealDimez` (create the folder if needed).
   * Select **Define custom quota properties → Custom Properties...**:
     * **Description:** `Real Dimez (Bae-Luxe & Roxy) 10 GB Studio Drop Cap`
     * **Space limit:** `10` **GB** • Select **Hard quota** (*Do not allow users to exceed limit*).
     * Under **Notification thresholds**, click **Add...** → enter `85`% → open the **Event Log** tab → check **Send warning to event log** → **OK → OK → Create** (save as template `Leonida-10GB-Artist-HardCap`).
4. **Create an Active Ransomware File Screen across `E:\Shares`:**
   * Expand **File Screening Management → File Groups** → click **Create File Group...**:
     * **File group name:** `Leonida-Ransomware-Extensions`
     * **Files to include:** Add `*.lockbit`, `*.wnry`, `*.ryuk`, `*.encrypted`, `*.zepto`, `*.cryptolocker` one by one → **OK**.
   * Click **File Screens → Create File Screen...**:
     * **File screen path:** `E:\Shares`
     * Select **Define custom file screen properties → Custom Properties...**:
       * **Screening type:** **Active screening** (*Do not allow users to save unauthorized files*).
       * Check **`Leonida-Ransomware-Extensions`**.
       * Open the **Event Log** tab → check **Send warning to event log** → **OK → Create**.

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

![WAC Web](../images/screenshots/ch04/wac.svg)

1. Open Windows Admin Center (`https://vc-wac01.ad.leonida.vc`) and select **`vc-fs01.ad.leonida.vc`**.
2. Navigate to **Roles & features**, expand **File and Storage Services → File and iSCSI Services**, check **File Server Resource Manager**, and click **Install**.
3. ⚠️ **WAC Gap Callout:** WAC v2's **Files & file sharing** tool creates SMB shares and NTFS/Share permissions, and **Storage → Volumes** tracks volume capacity, but WAC does not include a dedicated graphical FSRM Quota/Screen editor.
4. **Manage & Audit FSRM Cleanly from WAC:**
   * Open WAC's **PowerShell** blade on `vc-fs01.ad.leonida.vc` and run the `New-FsrmQuota` and `New-FsrmFileScreen` commands (Mode C) directly in your browser.
   * Then switch to WAC's **Events → Application** log and **Performance Monitor** workspace (pictured above) to watch FSRM quota warnings (**Event ID `12325`**) and blocked ransomware attempts (**Event ID `8215`**) in real time!

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

![PowerShell CLI](../images/screenshots/ch04/cli.svg)

```powershell
# Run in an elevated PowerShell session on VC-FS01
# 1. Install File Server Resource Manager role service + PowerShell module
Install-WindowsFeature -Name FS-Resource-Manager -IncludeManagementTools
New-Item -Path 'E:\Shares\RealDimez' -ItemType Directory -Force | Out-Null

# 2. Enforce a 10 GB Hard Quota with an 85% Event Log warning threshold
$WarnAction = New-FsrmAction -Type Event -EventType Warning `
    -Body 'ALERT [Only Raw Records]: User [Source Io Owner] hit [Quota Threshold]% of the 10 GB cap on [Quota Path]!'
$Threshold85 = New-FsrmQuotaThreshold -Percentage 85 -Action $WarnAction

New-FsrmQuota -Path 'E:\Shares\RealDimez' `
    -Size 10GB `
    -Description 'Real Dimez (baeluxe & roxy) 10 GB Hard Studio Drop Cap' `
    -Threshold $Threshold85

# 3. Deploy an Active Ransomware File Screen across all shares in E:\Shares
New-FsrmFileGroup -Name 'Leonida-Ransomware-Extensions' `
    -IncludePattern @('*.lockbit','*.wnry','*.ryuk','*.encrypted','*.zepto','*.crypt*')

$RansomAlert = New-FsrmAction -Type Event -EventType Error `
    -Body 'CRITICAL SOC ALERT: [Source Io Owner] attempted to write blocked ransomware file [Source File Path]!'

New-FsrmFileScreen -Path 'E:\Shares' `
    -IncludeGroup @('Leonida-Ransomware-Extensions') `
    -Active `
    -Notification $RansomAlert

# 4. Live Verification: Test Ransomware Block & 10 GB Quota Cap!
# 4a. Attempt to drop a fake ransomware canary file (MUST FAIL with Access Denied!)
try {
    'FAKE_ENCRYPTED_PAYLOAD' | Out-File 'E:\Shares\RealDimez\StudioTrack01.wav.lockbit' -ErrorAction Stop
} catch {
    Write-Host "[BLOCKED BY FSRM] $($_.Exception.Message)" -ForegroundColor Green
}

# 4b. Attempt to allocate an 11 GB sparse test file (MUST FAIL with Not Enough Disk Space!)
fsutil file createnew E:\Shares\RealDimez\BaeLuxe_Raw4K_Blooper.mov 11811160064
Get-FsrmQuota -Path 'E:\Shares\RealDimez' | Select-Object Path, Size, Usage, SoftLimit
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module 4.4 Troubleshooting (Wanted Level ⭐⭐⭐)

> **🚨 Incident Report:** Two calls hit Dre'Quan Priest's desk: (1) **Roxy (`roxy`)** gets *"There is not enough space on StudioDrops"* trying to upload a 500 MB vocal stem even though `E:` has 300 GB free, and (2) a junior admin accidentally added `*.crypt*` or Audio/Video media templates to the File Screen, blocking Pro Tools from saving a legitimate file named `Encrypted_Love_Master.wav` (**Application Log `SRMSVC` Event ID `8215`** & **`12325`**)!
>
> * **🖥️ Desktop GUI Fix:**
>   1. Open `fsrm.msc` → **Quota Management → Quotas** → inspect **% Used** on `E:\Shares\RealDimez`. Either delete stale 4K outtakes or right-click the quota → **Edit Quota Properties** to temporarily raise the limit to `25 GB` during album launch week.
>   2. For a false-positive file screen block on a trusted studio subfolder, expand **File Screening Management → File Screens** → click **Create File Screen Exception...** on `E:\Shares\OnlyRaw_Masters` to exempt specific project patterns.
> * **🌐 WAC Web Fix:** In WAC on `vc-fs01.ad.leonida.vc`, open **Events → Application** and filter for Event IDs `8215` (File Screen Audit) and `12325` (Quota Limit Reached) to identify the exact user (`LEONIDA\roxy`) and blocked filename, then clean stale blooper files under **Files & file sharing**.
> * **⚡ PowerShell Fix:** Audit current quota usage and add a targeted File Screen Exception or emergency quota bump:
>   ```powershell
>   Get-FsrmQuota | Format-Table Path, @{N='LimitGB';E={$_.Size/1GB}}, @{N='UsedGB';E={[math]::Round($_.Usage/1GB,2)}}
>   Set-FsrmQuota -Path 'E:\Shares\RealDimez' -Size 15GB
>   New-FsrmFileScreenException -Path 'E:\Shares\OnlyRaw_Masters' -IncludeGroup 'Leonida-Ransomware-Extensions'
>   ```

---

## 4.5 Performance Monitor (`perfmon`) — Baselines & Data Collector Sets

When Dre'Quan complains *"the file server feels sluggish every Friday at 4 PM,"* guessing whether you need more vCPUs, more RAM, or faster NVMe storage wastes budget. **Performance Monitor (`perfmon.exe`)** and WAC's live **Performance Monitor workspace** measure the four hardware subsystems with mathematical precision.

### Cal Hampton's "Golden 4" Subsystem Counter Matrix

| Subsystem | Exact PerfMon Counter Path | Healthy Baseline | 🚨 Bottleneck Threshold & Meaning |
| :--- | :--- | :---: | :--- |
| **CPU** | `\Processor(_Total)\% Processor Time` & `\System\Processor Queue Length` | `< 75%` CPU; Queue `< 2` per core | Sustained **`> 85%`** + Queue `> 2x vCPUs` = threads starving for CPU cycles. |
| **Memory** | `\Memory\Available MBytes` & `\Memory\Pages/sec` | `> 10%` RAM free; `Pages/sec < 5` | Sustained **`Pages/sec > 20`** = severe **hard page faults** thrashing disk pagefile! |
| **Storage I/O** | `\PhysicalDisk(_Total)\Avg. Disk sec/Transfer` | `< 0.005s` (`5 ms`) on SSD/NVMe | **`> 0.020s` (`20 ms`)** sustained = storage latency bottleneck slowing SMB/AD! |
| **Network** | `\Network Interface(*)\Bytes Total/sec` & `Output Queue Length` | `< 70%` link speed; Queue `0` | **`> 85%` wire utilization** or `Output Queue > 2` = saturate 1GbE → upgrade to 10GbE/SET. |

### Hands-On: Stream Live Telemetry & Schedule a 24-Hour `.blg` Data Collector Set

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. On **`VC-FS01`**, press `Win + R` → type `perfmon.msc` → press **Enter**.
2. **Live Real-Time Graph:** Click **Monitoring Tools → Performance Monitor**, click the green **`+` (Add)** icon on the toolbar, add `\Processor(_Total)\% Processor Time`, `\Memory\Pages/sec`, and `\PhysicalDisk(_Total)\Avg. Disk sec/Transfer` → click **Add >> → OK**. *(Press `Ctrl + H` on any counter at the bottom to highlight its line in bold black/neon!)*
3. **Create a Persistent Data Collector Set (Baseline Recording):**
   * Expand **Data Collector Sets → User Defined**, right-click **User Defined → New → Data Collector Set**.
   * Name it **`Leonida-FS01-Baseline`**, select **Create manually (Advanced)** → **Next**.
   * Check **Performance counter** → **Next → Add...** → add the four Golden Counters above → set **Sample interval** to **`15` seconds** → **Next**.
   * Save root directory as `C:\PerfLogs\Admin\Leonida-FS01-Baseline` → **Finish**.
   * Right-click **`Leonida-FS01-Baseline` → Properties → Stop Condition** tab → check **Overall duration: `24` Hours** (so `.blg` binary logs never fill `C:`!) → **OK**.
   * Right-click **`Leonida-FS01-Baseline` → Start**, wait 1 minute, stop it, and inspect the generated report under **Reports → User Defined → Leonida-FS01-Baseline**.

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

1. In Windows Admin Center (`https://vc-wac01.ad.leonida.vc`), either open **`vc-fs01.ad.leonida.vc → Performance Monitor`** or switch the top-left WAC context switcher to **Performance Monitor** (multi-server view!).
2. Click **Blank workspace** → click **+ Add target** → add both **`vc-fs01.ad.leonida.vc`** and **`vc-dc01.ad.leonida.vc`** side-by-side!
3. Click **+ Add counter** and configure three live streaming charts:
   * Object `Processor` → Counter `% Processor Time` → Instance `_Total` (Graph type: **Line**)
   * Object `Memory` → Counter `Pages/sec` (Graph type: **Line**)
   * Object `PhysicalDisk` → Counter `Avg. Disk sec/Transfer` → Instance `_Total` (Graph type: **Line**)
4. Click **Save → Save as...** and name the workspace **`OnlyRaw-Studio-Perf`** so Cal Hampton can reopen multi-server performance charts in one click from any browser.

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# Run on VC-FS01 (works identically on headless Server Core nodes like VC-DC02-CORE!)
# 1. Sample the Golden 4 bottleneck counters live 3 times at 2-second intervals
$GoldenCounters = @(
    '\Processor(_Total)\% Processor Time',
    '\Memory\Available MBytes',
    '\Memory\Pages/sec',
    '\PhysicalDisk(_Total)\Avg. Disk sec/Transfer'
)
Get-Counter -Counter $GoldenCounters -SampleInterval 2 -MaxSamples 3 |
    Select-Object -ExpandProperty CounterSamples |
    Format-Table Path, @{N='Value';E={[math]::Round($_.CookedValue, 4)}} -AutoSize

# 2. Create & start a background 24-hour Binary Log (.blg) Data Collector Set via logman.exe
New-Item -Path 'C:\PerfLogs\LeonidaBaseline' -ItemType Directory -Force | Out-Null
logman create counter 'Leonida-FS01-Baseline' `
    -c '\Processor(_Total)\% Processor Time' '\Memory\Available MBytes' '\Memory\Pages/sec' '\PhysicalDisk(_Total)\Avg. Disk sec/Transfer' `
    -si 00:00:15 `
    -rf 24:00:00 `
    -f bin `
    -max 250 `
    -o 'C:\PerfLogs\LeonidaBaseline\FS01_Perf.blg'

logman start 'Leonida-FS01-Baseline'
logman query 'Leonida-FS01-Baseline'

# 3. Parse recorded .blg binary logs later directly in PowerShell!
# Import-Counter -Path (Get-ChildItem 'C:\PerfLogs\LeonidaBaseline\*.blg').FullName | Select-Object -First 5
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module 4.5 Troubleshooting (Wanted Level ⭐⭐)

> **🚨 Incident Report:** Opening `perfmon.exe` or WAC Performance Monitor on `VC-FS01` shows raw numbers (`1848`, `238`) instead of counter names (`Processor`, `Memory`), or `logman start` fails with **`Error 0x80300024`** while the Application log floods with **`Microsoft-Windows-Perflib` Event ID `1008` / `1023`**!
>
> * **🖥️ Desktop GUI Fix:** The Windows Performance Counter Registry string table (`Perflib\009`) became desynchronized after a role install or crash. Close `perfmon.exe`, open an **Administrator Command Prompt**, rebuild the registry counter strings, and relaunch `perfmon.exe`.
> * **🌐 WAC Web Fix:** If WAC's **Performance Monitor** blade hangs on *"Waiting for counter metadata..."*, open WAC **Services** on `vc-fs01.ad.leonida.vc`, confirm **Performance Logs & Alerts (`pla`)** and **Windows Management Instrumentation (`Winmgmt`)** are running, then run the rebuild commands in WAC's **PowerShell** tool.
> * **⚡ PowerShell Fix:** Rebuild WMI and Performance Counter string tables cleanly (note: run `lodctr /R` twice if executed from `System32` + `SysWOW64` on 64-bit Server 2025):
>   ```powershell
>   C:\Windows\System32\lodctr.exe /R
>   C:\Windows\SysWOW64\lodctr.exe /R
>   winmgmt.exe /resyncperf
>   Restart-Service -Name pla -Force -ErrorAction SilentlyContinue
>   ```

---

## 4.6 Task Manager & Resource Monitor (`resmon`) — Locked Handles & TCP Sockets

Ten minutes before *Only Raw Records* uploads a single to streaming platforms, **Dre'Quan Priest** tries to rename `E:\Shares\OnlyRaw_MasterMix.wav` and hits: *"The action can't be completed because the file is open in another program."* Rebooting `VC-FS01` mid-session would kick every producer offline.

At the same time, Cal Hampton asks which exact process PID owns an active outbound TCP socket on `VC-FS01`. **Task Manager (`taskmgr`)** and **Resource Monitor (`resmon`)** let you surgically sever a single file handle or inspect per-process TCP connections live.

### Hands-On: Trace & Release Locked File Handles and Audit Active TCP Connections

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. On **`VC-FS01`**, press `Ctrl + Shift + Esc` to launch **Task Manager** (`taskmgr.exe`) → click **More details** if compact:
   * Open the **Performance** tab to inspect real-time CPU core topology, Memory composition, Disk active time, and Ethernet throughput.
   * Click the **`...` menu** (or bottom bar) → **Open Resource Monitor** *(or press `Win + R` → `resmon.exe`)*.
2. **Hunt a Local Locked File Handle (`resmon.exe`):**
   * Click the **CPU** tab in Resource Monitor and expand the **Associated Handles** bar in the lower pane.
   * In the **Search Handles** box on the right, type **`OnlyRaw_MasterMix.wav`** (or any open test file name).
   * Resource Monitor instantly reveals the exact **Image** (e.g., `notepad.exe`, `powershell.exe`, or `ntoskrnl.exe` for SMB), **PID**, and **Handle Name** locking the file! Right-click a hung local app → **End Process** to free the lock.
   * *(For remote SMB locks over the network:)* Open `fsmgmt.msc` (**Shared Folders → Open Files**), find `OnlyRaw_MasterMix.wav`, right-click it, and click **Close Open File**.
3. **Audit Per-Process Network Sockets:**
   * Click the **Network** tab in `resmon.exe` and expand **TCP Connections** and **Listening Ports** to see every local/remote IP, port, packet loss %, PID, and **Windows Firewall** allowance status!

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

1. Connect to **`vc-fs01.ad.leonida.vc`** in Windows Admin Center (`https://vc-wac01.ad.leonida.vc`).
2. Click **Processes** in the left tool navigation (WAC's browser-native equivalent of Task Manager + Resource Monitor!).
3. Click the **Find Handles** tab at the top of the Processes workspace:
   * Type **`OnlyRaw_MasterMix.wav`** into the handle search box and press **Search**.
   * WAC lists the exact locking process name and **PID**—even on headless **Server Core** machines that have no `resmon.exe` GUI!
   * Select the hung process on the **Processes** tab and click **End process** (or create a memory dump for debugging).

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# Run in an elevated PowerShell session on VC-FS01
# 1. Create & hold an open file lock to test surgical handle detection
New-Item -Path 'E:\Shares' -ItemType Directory -Force | Out-Null
$LockPath = 'E:\Shares\OnlyRaw_MasterMix.wav'
$Stream   = [System.IO.File]::Open($LockPath, 'OpenOrCreate', 'ReadWrite', 'None')

# 2. Release network SMB file locks without dropping the user's entire SMB session!
Get-SmbOpenFile | Where-Object Path -like '*OnlyRaw_MasterMix.wav*' |
    Select-Object FileId, ClientComputerName, ClientUserName, Path
# Close-SmbOpenFile -FileId <FileId> -Force

# Clean up our local test stream lock
$Stream.Close(); $Stream.Dispose()

# 3. Audit all ESTABLISHED & LISTENING TCP sockets mapped to their owning Process Name
Get-NetTCPConnection -State Established, Listen |
    Select-Object LocalAddress, LocalPort, RemoteAddress, RemotePort, State, OwningProcess,
        @{N='ProcessName'; E={(Get-Process -Id $_.OwningProcess -ErrorAction SilentlyContinue).ProcessName}} |
    Sort-Object State, LocalPort |
    Format-Table -AutoSize
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module 4.6 Troubleshooting (Wanted Level ⭐⭐)

> **🚨 Incident Report:** Bae-Luxe closed her MacBook/Windows laptop on studio Wi-Fi mid-save, leaving an orphaned **SMB Durable Handle** locking `OnlyRaw_MasterMix.wav` for 15+ minutes (`Microsoft-Windows-SmbServer/Operational` **Event ID `1020` / `551`**), and `resmon.exe` shows the handle owned by **`System` (PID `4`)**—which you obviously cannot kill!
>
> * **🖥️ Desktop GUI Fix:** Never attempt to kill `System` (`PID 4`)—that indicates the kernel SMB driver (`srv2.sys`) holds the lock on behalf of a remote network client! Open **Computer Management (`compmgmt.msc`) → System Tools → Shared Folders → Open Files**, locate `OnlyRaw_MasterMix.wav` under `baeluxe`, right-click THAT single file row, and click **Close Open File**.
> * **🌐 WAC Web Fix:** Open WAC's **PowerShell** blade on `vc-fs01.ad.leonida.vc` and close only the specific `FileId` via `Close-SmbOpenFile` so other studio engineers connected to `VC-FS01` don't lose active DAW streams.
> * **⚡ PowerShell Fix:** Surgically close just the orphaned SMB handle (or stale client session) in two seconds:
>   ```powershell
>   Get-SmbOpenFile | Where-Object Path -like '*OnlyRaw_MasterMix*' | Close-SmbOpenFile -Force
>   # Or view/drop an entire hung client session from IP 10.60.10.145:
>   Get-SmbSession | Where-Object ClientComputerName -eq '10.60.10.145'
>   ```

---

## 4.7 Hands-On Mission Verification Checklist

Run Cal Hampton's automated Mission 04 readiness audit on **`VC-FS01`** (and verify `Windows-Server-Backup` on `VC-DC01`) before advancing to Mission 05:

```powershell
# Mission 04 End-to-End Verification Scorecard (run as Administrator on VC-FS01)
$Checks = @(
    [PSCustomObject]@{
        Component = 'Windows Server Backup Feature'
        Passed    = (Get-WindowsFeature -Name Windows-Server-Backup).Installed
    },
    [PSCustomObject]@{
        Component = 'VSS Shadow Copy Active on Volume E:'
        Passed    = [bool](Get-CimInstance -ClassName Win32_ShadowCopy -ErrorAction SilentlyContinue)
    },
    [PSCustomObject]@{
        Component = 'FSRM 10 GB Hard Quota (Real Dimez)'
        Passed    = [bool](Get-FsrmQuota -Path 'E:\Shares\RealDimez' -ErrorAction SilentlyContinue | Where-Object { $_.Size -eq 10GB -and -not $_.SoftLimit })
    },
    [PSCustomObject]@{
        Component = 'FSRM Active Ransomware File Screen'
        Passed    = [bool](Get-FsrmFileScreen -Path 'E:\Shares' -ErrorAction SilentlyContinue | Where-Object Active -eq $true)
    },
    [PSCustomObject]@{
        Component = 'PerfMon Baseline Data Collector Set'
        Passed    = ($LASTEXITCODE -ge 0) -and ([bool](logman query 'Leonida-FS01-Baseline' 2>$null | Select-String 'Root Path'))
    }
)

$Checks | Format-Table -AutoSize
```

| # | Syndicate Operational Verification Gate | Target Node | Status |
| :---: | :--- | :---: | :---: |
| **1** | `Windows-Server-Backup` installed & nightly `02:00` System State + Bare-Metal policy bound to `F:` | `VC-DC01` / `VC-FS01` | ⬜ |
| **2** | VSS Shadow Copies enabled on `E:` & deleted `JackOfHearts_Deed.docx` restored via *Previous Versions* | `VC-FS01` | ⬜ |
| **3** | Custom XML View / WAC Events / `Get-WinEvent` hunting Event IDs `4624`, `4625`, `4740`, and `1058` | `VC-DC01` / `VC-PAW01` | ⬜ |
| **4** | `FS-Resource-Manager` enforcing `10 GB` Hard Quota on `RealDimez` + Active Ransomware Screen blocking `*.lockbit` | `VC-FS01` | ⬜ |
| **5** | `Leonida-FS01-Baseline` `.blg` Data Collector Set + WAC Performance Monitor workspace tracking Golden 4 counters | `VC-FS01` / `VC-WAC01` | ⬜ |
| **6** | Locked file handle traced in `resmon.exe` / WAC *Find Handles* / `Get-SmbOpenFile` without rebooting | `VC-FS01` | ⬜ |

---

[![Previous Mission](../images/buttons/nav-prev.svg)](../03-active-directory-syndicate/README.md)&ensp;[![Vice City HQ](../images/buttons/nav-hq.svg)](../README.md)&ensp;[![Next Mission](../images/buttons/nav-next.svg)](../05-workloads-web-hyperv-containers/README.md)
