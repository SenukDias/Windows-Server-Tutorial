---
title: "Mission 07: Modern Storage: ReFS Dedup, DFS & SMB over QUIC"
nav_order: 9
---

![Mission 07 Banner](../images/chapters/ch07-banner.svg)

# 💾 Mission 07: Modern Storage: ReFS Dedup, DFS & SMB over QUIC

> 🌴 **GTA VI Mission Briefing — VPN-Less Maritime File Shares & Resilient Studio Storage**
> * **Handlers:** **Brian Heder** (`b.heder` — Leonida Keys Boatyard & Offshore Fleet), **Dre'Quan Priest** (`d.priest` — CEO of *Only Raw Records*), **Real Dimez — Bae-Luxe & Roxy** (`baeluxe`, `roxy`), & **Cal Hampton** (`c.hampton` — SMB Protocol Hardening)
> * **Tier & Estimated Time:** 🟡 **Tier 2 — Syndicate Boss (Intermediate — Next-Gen Storage)** • `85–100 Minutes`
> * **Target Lab Nodes:** `VC-FS01` (`10.60.10.20` — ReFS Mirror Pool, ReFS Native Dedup, DFS Hub, **SMB over QUIC**, & iSCSI Target), `KEYS-FS01` (`10.60.20.20` — Keys DFSR Replica), `VC-WAC01` (`10.60.10.15` — WAC v2 QUIC Wizard), & `VC-PAW01` (`10.60.10.50` — Windows 11 QUIC & iSCSI Client)
> * **Mission Objective:** **Dre'Quan Priest's** studio stems are eating terabytes of raw SSD capacity in Vice City, while **Brian Heder's** captains out on cellular/Starlink boat links in the Leonida Keys and Grassrivers cannot map `TCP/445` SMB shares because every ISP blocks port `445` at the edge! Today you will unleash Windows Server 2025's flagship storage innovations: a **Storage Spaces Mirror Pool** running **WS 2025 Native ReFS Deduplication & ZSTD Compression**, a location-transparent **DFS Namespace (`\\ad.leonida.vc\syndicate`)** backed by bidirectional **DFSR**, **SMB over QUIC (`TLS 1.3` over `UDP/443`)** for VPN-less encrypted file mounts, **WS 2025 SMB Hardening** (NTLM blocking + brute-force auth rate limiting), and **iSCSI SAN Block Storage**.
> * **Official Authorities & Video Briefings:**
>   * 📘 [Microsoft Learn — SMB over QUIC in Windows Server 2025 (Standard & Datacenter!)](https://learn.microsoft.com/en-us/windows-server/storage/file-server/smb-over-quic)
>   * 📘 [Microsoft Learn — ReFS Native Deduplication and Compression](https://learn.microsoft.com/en-us/windows-server/storage/refs/refs-dedup-and-compression)
>   * 📘 [Microsoft Learn — DFS Namespaces & DFS Replication Overview](https://learn.microsoft.com/en-us/windows-server/storage/dfs-namespaces/dfs-overview)
>   * 📘 [Microsoft Learn — SMB Security Hardening in Windows Server 2025](https://learn.microsoft.com/en-us/windows-server/storage/file-server/smb-security-hardening)
>   * 🎬 [Greene Tech WS 2025 Hands-On Training Playlist (Videos #15 File Server, #16 DFS & #17 DFSR)](https://www.youtube.com/playlist?list=PLiJmqP3yqkxLvS5tlOtMQVQFbDQs7XlYT)
>   * 📋 Cross-References: [Tri-Mode Rosetta Stone](../appendices/tri-mode-rosetta-stone.md) • [Event ID Wanted List](../appendices/event-id-wanted-list.md) • [GTA VI Lore & Directory Map](../appendices/gtavi-lore-directory-map.md)

---

## 🗺️ Mission Architecture: ReFS v3.14, Multi-Site DFS & VPN-Less SMB over QUIC

```mermaid
flowchart LR
    subgraph BOAT["🚤 Offshore / Grassrivers Field Laptops"]
        QUIC_CL["Brian Heder Crew (b.heder)\nISP Blocks TCP/445!\nnet use Z: /TRANSPORT:QUIC"]
    end

    subgraph VC["🏙️ VC-FS01 (10.60.10.20 • ViceCity-HQ)"]
        POOL["Storage Pool: LeonidaMediaPool\n2-Way Mirror • Thin Provisioned\nReFS v3.14 + Native Dedup & ZSTD"]
        QUIC_SRV["SMB over QUIC Listener\nTLS 1.3 Cert • UDP/443\nNTLM Blocked + 2s Auth Rate Limiter"]
        ISCSI["iSCSI Target (TCP/3260)\nOnlyRaw-DB-LUN01.vhdx (25 GB)"]
    end

    subgraph DFS["🌐 Domain DFS Namespace"]
        DFSN["\\\\ad.leonida.vc\\syndicate\\Manifests\nSite-Aware Referral Engine"]
    end

    subgraph KEYS["🏝️ KEYS-FS01 (10.60.20.20 • LeonidaKeys)"]
        K_REP["Local Manifests Replica\n8 GB Staging Quota"]
    end

    QUIC_CL ==>|"TLS 1.3 Tunnel over UDP/443 (Zero VPN!)"| QUIC_SRV
    QUIC_SRV --> POOL
    POOL <-->|"Bidirectional RDC Delta DFSR"| K_REP
    DFSN -.->|"In-Site Referral"| VC
    DFSN -.->|"In-Site Referral"| KEYS
```

---

## 7.1 Storage Spaces Pools & WS 2025 Native ReFS Deduplication + Compression

Software-defined **Storage Spaces** aggregates raw SAS/SATA/NVMe disks into resilient virtual pools without proprietary hardware RAID cards—and **Windows Server 2025 (`ReFS v3.14`)** eliminates one of the oldest painful trade-offs in Windows storage engineering!

### Resiliency Layouts & The WS 2025 ReFS Breakthrough

| Storage Layout / Feature | Minimum Disks | Fault Tolerance & Profile | Syndicate Production Use Case |
| :--- | :---: | :--- | :--- |
| **Simple** *(Stripe)* | `1+` | **0 disks** (1 disk failure loses all data!) | Temporary render scratch disks only—never production! |
| **Two-Way / Three-Way Mirror** | `2` / `5` | **1 disk** (`2-Way`) or **2 disks** (`3-Way`); blazing random I/O | **Primary choice for `LeonidaMediaPool` (`VC-FS01`) & Hyper-V VHDXs!** |
| **Single / Dual Parity** | `3` / `7` | **1 disk** (`Single`) or **2 disks** (`Dual`); slower parity writes | Cold archival vault backups & sequential media compliance logs. |
| **🆕 WS 2025 Native ReFS Dedup + Compression** | Any **ReFS** Volume | Block-clone deduplication + **`ZSTD` / `LZ4`** compression on **active open files**! | Previously, Windows Dedup was NTFS-only! WS 2025 unlocks up to **50%–90% savings** on ReFS studio masters & VHDXs! |

> 💡 **Lab Preparation:** Attach two raw uninitialized virtual disks (e.g., `2 x 50 GB` dynamically expanding `.vhdx` drives) to **`VC-FS01`** in Hyper-V so `Get-PhysicalDisk -CanPool $true` detects two clean spindles!

### Hands-On: Build Mirror Pool `LeonidaMediaPool` & Enable WS 2025 ReFS Deduplication

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. Sign into **`VC-FS01`**, open **Server Manager → Manage → Add Roles and Features**, expand **File and Storage Services → File and iSCSI Services**, check **Data Deduplication**, and click **Install**.
2. In Server Manager, navigate to **File and Storage Services → Volumes → Storage Pools**:
   * Under **STORAGE POOLS**, click **Tasks → New Storage Pool...** → Name: **`LeonidaMediaPool`** → select your two raw `CanPool` disks (**Automatic** allocation) → **Create**.
   * Check *Create a virtual disk when this wizard closes* → Name: **`OnlyRawVault_VD01`** → Storage layout: **Mirror** → Provisioning: **Thin** → Size: **`80` GB** → **Create**.
   * Launch the **New Volume Wizard** → Drive letter **`E:`** → File system: **`ReFS`** → Allocation unit size: **`64 KB`** (recommended for ReFS block cloning & large media/VHDX workloads) → Volume label: **`LeonidaReFS`** → **Create**.
3. For classic NTFS volumes, Server Manager allows right-clicking the volume → *Configure Data Deduplication*; for **Windows Server 2025 Native ReFS Deduplication & Compression**, activate via **Windows Admin Center (Mode B)** or **`Enable-DedupVolume -DataAccess` (Mode C)**!

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

1. Connect to **`vc-fs01.ad.leonida.vc`** in Windows Admin Center (`https://vc-wac01.ad.leonida.vc`).
2. Click **Storage** in the left navigation → open the **Disks** and **Volumes** tabs.
3. Select your **ReFS** volume **`E: (LeonidaReFS)`**:
   * Click **Turn on deduplication** (or **Settings → Deduplication and compression** in WAC's modernized WS 2025 Storage blade!).
   * Choose **Deduplication and compression** mode (combines ReFS block-clone dedup with fast **`ZSTD`** compression) and save!
   * Watch the live **Deduplication savings %** donut chart update right in your browser after running an optimization pass on *Only Raw Records'* duplicate studio stems.

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# Run in an elevated PowerShell session on VC-FS01
# 1. Install Data Deduplication feature & inspect poolable raw disks
Install-WindowsFeature -Name FS-Data-Deduplication -IncludeManagementTools
$PoolDisks = Get-PhysicalDisk -CanPool $true
$PoolDisks | Format-Table FriendlyName, MediaType, Size, CanPool

# 2. Create Storage Pool 'LeonidaMediaPool' + Thin-Provisioned 2-Way Mirror Virtual Disk + ReFS Volume E:
$SubSys = Get-StorageSubsystem -FriendlyName 'Windows Storage*'
New-StoragePool -FriendlyName 'LeonidaMediaPool' `
    -StorageSubsystemFriendlyName $SubSys.FriendlyName `
    -PhysicalDisks $PoolDisks

New-VirtualDisk -StoragePoolFriendlyName 'LeonidaMediaPool' `
    -FriendlyName 'OnlyRawVault_VD01' `
    -ResiliencySettingName Mirror `
    -ProvisioningType Thin `
    -Size 80GB

Get-VirtualDisk -FriendlyName 'OnlyRawVault_VD01' |
    Get-Disk | Initialize-Disk -PartitionStyle GPT -PassThru |
    New-Partition -DriveLetter E -UseMaximumSize |
    Format-Volume -FileSystem ReFS -AllocationUnitSize 65536 -NewFileSystemLabel 'LeonidaReFS' -Confirm:$false

# 3. WS 2025 FLAGSHIP: Enable Native ReFS Deduplication + ZSTD Compression on Open Active Files!
Enable-DedupVolume -Volume 'E:' -DataAccess

# Seed two identical 50 MB Pro Tools master stems to test ReFS block-clone dedup savings
New-Item -Path 'E:\Shares\StudioDrops' -ItemType Directory -Force | Out-Null
$Payload = [byte[]]::new(50MB); (New-Object Random 42).NextBytes($Payload)
[IO.File]::WriteAllBytes('E:\Shares\StudioDrops\RealDimez_Chorus_Take1.wav', $Payload)
[IO.File]::WriteAllBytes('E:\Shares\StudioDrops\RealDimez_Chorus_BackupCopy.wav', $Payload)

# Run immediate ReFS Dedup + ZSTD Compression pass & inspect space saved!
Start-DedupJob -Volume 'E:' -Type Optimization -CompressionFormat ZSTD -Wait
Update-DedupStatus -Volume 'E:'
Get-DedupStatus -Volume 'E:' | Select-Object Volume, SavingsRate, SavedSpace, OptimizedFilesCount
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module 7.1 Troubleshooting (Wanted Level ⭐⭐⭐)

> **🚨 Incident Report:** Two storage alerts page Cal Hampton: (1) thin-provisioned volume `E:` suddenly flips **Offline / Read-Only** mid-recording even though File Explorer claimed `35 GB free` (`Microsoft-Windows-StorageSpaces-Driver/Operational` **Event ID `203` / `103`**), OR (2) running `Enable-DedupVolume -Volume 'E:' -DataAccess` on an upgraded server fails with **`0x8056530b — The specified volume is not supported for deduplication`**!
>
> * **🖥️ Desktop GUI Fix:**
>   1. **Thin-Provisioning Exhaustion (`Event 203`):** Thin provisioning lets you create an `80 GB` virtual disk atop `2 x 50 GB` mirrored physical disks (`50 GB` usable physical capacity). Once real writes hit `50 GB`, the pool pauses the virtual disk to prevent corruption! Open **Server Manager → Storage Pools**, right-click **`LeonidaMediaPool` → Add Physical Disk...**, attach another raw disk, and bring the virtual disk back online.
>   2. **Legacy ReFS Version:** WS 2025 Native ReFS Dedup requires **`ReFS v3.14`** (Windows Server 2025 format). Volumes formatted on older WS 2019 builds must be migrated onto a fresh WS 2025 ReFS volume via Storage Migration Service.
> * **🌐 WAC Web Fix:** In WAC **Storage → Storage Pools**, monitor **Physical capacity used %** (set alerts at `70%`!) rather than logical volume free space.
> * **⚡ PowerShell Fix:** Verify exact ReFS major/minor version (`3.14`) and inspect underlying physical pool free space:
>   ```powershell
>   fsutil.exe fsinfo refsinfo E:
>   Get-StoragePool -FriendlyName 'LeonidaMediaPool' |
>       Select-Object FriendlyName, HealthStatus, @{N='SizeGB';E={$_.Size/1GB}}, @{N='AllocatedGB';E={$_.AllocatedSize/1GB}}
>   ```

---

## 7.2 DFS Namespaces (`\\ad.leonida.vc\syndicate`) & Bidirectional DFSR

Hardcoding server names like `\\VC-FS01\Manifests` into syndicate scripts creates an operational nightmare: if `VC-FS01` reboots, Keys captains go dark, and if you replace `VC-FS01` with `VC-FS02`, every shortcut breaks.

**Distributed File System (DFS)** decouples logical share paths from physical servers using two independent role services:
1. **DFS Namespaces (`FS-DFS-Namespace`):** Publishes a domain-unified path **`\\ad.leonida.vc\syndicate\Manifests`** (*Windows Server 2008 Mode*—required for Access-Based Enumeration and >5,000 folders). Using the AD Sites you built in Mission 06, DFS automatically refers `ViceCity-HQ` clients to `VC-FS01` and `LeonidaKeys` clients to `KEYS-FS01`!
2. **DFS Replication (`FS-DFS-Replication`):** Multi-master replication engine using **Remote Differential Compression (RDC)**—when Brian Heder edits one row of a 100 MB shipping manifest Excel workbook in the Keys, DFSR transmits **only the changed ~4 KB byte blocks** back to Vice City!

### Hands-On: Deploy `\\ad.leonida.vc\syndicate\Manifests` & Bidirectional DFSR (`VC-FS01` ↔ `KEYS-FS01`)

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. On **`VC-FS01`** and **`KEYS-FS01`** (if running the full Standard lab; single-FS labs can test DFS-N standalone on `VC-FS01`!), install **DFS Namespaces** and **DFS Replication** under **Server Manager → File and Storage Services → File and iSCSI Services**.
2. Create shared folder `E:\Shares\Manifests` (`\\VC-FS01\Manifests`) on `VC-FS01` and `E:\Shares\Manifests` (`\\KEYS-FS01\Manifests`) on `KEYS-FS01`.
3. Open **DFS Management (`dfsmgmt.msc`)**:
   * **Create Domain Namespace:** Right-click **Namespaces → New Namespace...** → Server: **`VC-FS01`** → Name: **`syndicate`** → select **Domain-based namespace** and verify **Enable Windows Server 2008 mode** is checked → **Create**.
   * *(Enable ABE on Namespace:)* Right-click `\\ad.leonida.vc\syndicate` → **Properties → Advanced** → check **Enable access-based enumeration for this namespace** → **OK**.
   * **Add Folder & Trigger DFSR:** Right-click `\\ad.leonida.vc\syndicate` → **New Folder...** → Name: **`Manifests`** → click **Add...** to add both `\\VC-FS01\Manifests` and `\\KEYS-FS01\Manifests` → click **OK → Yes** when prompted to create a Replication Group!
   * Walk through the **Replicate Folder Wizard**: Topology **Full mesh**, Primary member **`VC-FS01`**, Bandwidth **Full** (24/7), and raise the **Staging quota** on both members from `4096 MB` to **`8192 MB`** (`8 GB`).

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

1. Connect to **`vc-fs01.ad.leonida.vc`** (and **`keys-fs01.ad.leonida.vc`**) in WAC (`https://vc-wac01.ad.leonida.vc`):
   * Open **Roles & features**, expand **File and Storage Services → File and iSCSI Services**, check **DFS Namespaces** and **DFS Replication**, and click **Install**.
   * Open **Files & file sharing → File shares → + New share** to publish `E:\Shares\Manifests` with **Access-based enumeration** checked.
2. ⚠️ **WAC Gap Callout:** WAC v2 does not render a visual `dfsmgmt.msc` namespace tree or DFSR topology wizard. Provision the namespace and replication group cleanly via WAC's **PowerShell** blade (Mode C), and monitor **`Applications and Services Logs → DFS Replication`** directly inside WAC **Events**!

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# Run in an elevated PowerShell session on VC-FS01
# 1. Install DFS Namespaces, DFS Replication & Management PowerShell modules
Install-WindowsFeature -Name FS-DFS-Namespace, FS-DFS-Replication, RSAT-DFS-Mgmt-Con -IncludeManagementTools

# 2. Create Namespace Root backing share + Manifests share on VC-FS01
New-Item -Path 'C:\DFSRoots\syndicate', 'E:\Shares\Manifests' -ItemType Directory -Force | Out-Null
if (-not (Get-SmbShare -Name 'syndicate' -ErrorAction SilentlyContinue)) {
    New-SmbShare -Name 'syndicate' -Path 'C:\DFSRoots\syndicate' -FullAccess 'Everyone'
}
if (-not (Get-SmbShare -Name 'Manifests' -ErrorAction SilentlyContinue)) {
    New-SmbShare -Name 'Manifests' -Path 'E:\Shares\Manifests' `
        -FullAccess 'LEONIDA\Domain Admins','LEONIDA\DL_RODC_Allowed_Cache' `
        -FolderEnumerationMode AccessBased
}

# 3. Publish DomainV2 DFS Namespace \\ad.leonida.vc\syndicate with Access-Based Enumeration!
New-DfsnRoot -Path '\\ad.leonida.vc\syndicate' -TargetPath '\\VC-FS01\syndicate' -Type DomainV2 `
    -EnableAccessBasedEnumeration $true
New-DfsnFolder -Path '\\ad.leonida.vc\syndicate\Manifests' -TargetPath '\\VC-FS01\Manifests'

# 4. (When KEYS-FS01 10.60.20.20 is online) Add Second Folder Target & Bidirectional DFSR Full-Mesh!
if (Test-Connection -ComputerName 'KEYS-FS01' -Count 1 -Quiet -ErrorAction SilentlyContinue) {
    New-DfsnFolderTarget -Path '\\ad.leonida.vc\syndicate\Manifests' -TargetPath '\\KEYS-FS01\Manifests'
    New-DfsReplicationGroup -GroupName 'RG-Syndicate-Manifests' |
        New-DfsReplicatedFolder -FolderName 'Manifests' -DfsnPath '\\ad.leonida.vc\syndicate\Manifests'
    Add-DfsrMember -GroupName 'RG-Syndicate-Manifests' -ComputerName 'VC-FS01','KEYS-FS01'
    Add-DfsrConnection -GroupName 'RG-Syndicate-Manifests' `
        -SourceComputerName 'VC-FS01' -DestinationComputerName 'KEYS-FS01'
    Set-DfsrMembership -GroupName 'RG-Syndicate-Manifests' -FolderName 'Manifests' `
        -ComputerName 'VC-FS01' -ContentPath 'E:\Shares\Manifests' -PrimaryMember $true -StagingPathQuotaInMB 8192 -Force
    Set-DfsrMembership -GroupName 'RG-Syndicate-Manifests' -FolderName 'Manifests' `
        -ComputerName 'KEYS-FS01' -ContentPath 'E:\Shares\Manifests' -StagingPathQuotaInMB 8192 -Force
    Update-DfsrConfigurationFromAD -ComputerName 'VC-FS01','KEYS-FS01'
}

# Verify location-transparent UNC path resolves cleanly!
Get-DfsnFolderTarget -Path '\\ad.leonida.vc\syndicate\Manifests'
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module 7.2 Troubleshooting (Wanted Level ⭐⭐⭐)

> **🚨 Incident Report:** After an abrupt dockyard power blackout on `KEYS-FS01`, new cargo manifests saved in Vice City stop appearing in the Keys! Cal Hampton opens `Applications and Services Logs → DFS Replication` on `KEYS-FS01` and finds **`DFSR` Event ID `2213`** (`The DFS Replication service stopped replication on volume E:. This occurs when a DFSR JET database is not shut down cleanly...`) or **Event ID `4202` / `4206`** (Staging space exhausted).
>
> * **🖥️ Desktop GUI Fix:** Starting in Windows Server 2012 R2 through 2025, DFSR intentionally disables auto-recovery on dirty shutdowns so you can verify disk integrity first! Open **Event Viewer (`eventvwr.msc`) → Applications and Services Logs → DFS Replication**, double-click **Event ID `2213`**, and copy the **exact Volume GUID** recovery command printed directly inside the event message!
> * **🌐 WAC Web Fix:** Open WAC on `keys-fs01.ad.leonida.vc → Events → DFS Replication` to copy the Volume GUID from Event `2213`, then paste the CIM `ResumeReplication` method call into WAC's **PowerShell** blade.
> * **⚡ PowerShell Fix:** Resume a paused DFSR Jet database cleanly via CIM (`DfsrVolumeConfig`) and check pending file backlog (`0` = 100% synced):
>   ```powershell
>   # Resume DFSR after Event 2213 Dirty Shutdown on all affected local DFSR volumes:
>   Get-CimInstance -Namespace 'root\microsoftdfs' -ClassName 'DfsrVolumeConfig' |
>       Invoke-CimMethod -MethodName 'ResumeReplication'
>
>   # Inspect live DFSR file backlog between VC-FS01 and KEYS-FS01:
>   Get-DfsrBacklog -GroupName 'RG-Syndicate-Manifests' -SourceComputerName 'VC-FS01' -DestinationComputerName 'KEYS-FS01' -Verbose
>   ```

---

## 7.3 Windows Server 2025 Flagship — SMB over QUIC (`UDP/443` Without a VPN!)

Why is **SMB over QUIC** one of the single biggest reasons enterprises upgrade to **Windows Server 2025**?
1. Classic SMB runs over **`TCP/445`**—a port blocked at the perimeter by virtually every ISP, cellular 5G network, hotel hotspot, and corporate firewall on Earth.
2. In Windows Server 2022, Microsoft restricted *SMB over QUIC* exclusively to *Datacenter: Azure Edition* running in Azure. **In Windows Server 2025, SMB over QUIC is unlocked on BOTH `Standard` and `Datacenter` editions on-premises and in the cloud**, complete with **Client Access Control**!
3. By encapsulating SMB 3.1.1 inside **QUIC (`UDP/443`) with mandatory TLS 1.3 encryption**, **Brian Heder's** captains can run `\\vc-fs01.ad.leonida.vc\Manifests` across untrusted public Internet links with **zero VPN client**, multi-stream packet loss recovery, and hardware-grade cryptographic secrecy!

### Hands-On: Configure TLS 1.3 SMB over QUIC on `VC-FS01` & Mount Shares with `TCP/445` Blocked!

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

![Desktop GUI](../images/screenshots/ch07/desktop.svg)

1. **Verify TLS 1.3 Server Certificate (`certlm.msc`):**
   * On **`VC-FS01`**, press `Win + R` → `certlm.msc` (**Manage Computer Certificates**) → expand **Personal → Certificates**.
   * Your SMB over QUIC certificate must meet four rules:
     1. Trusted by client workstations (issued by `VC-CA01` Enterprise PKI in Mission 08, or trusted lab root imported into `Trusted Root Certification Authorities`).
     2. **Enhanced Key Usage:** `Server Authentication (1.3.6.1.5.5.7.3.1)`.
     3. **TLS 1.3 Key Algorithm:** `ECDSA P-256` (recommended) or `RSA >= 2048` with `SHA256+`.
     4. **Subject Alternative Name (SAN):** DNS Name matching **`vc-fs01.ad.leonida.vc`** (and `ad.leonida.vc` if mounting DFS root over QUIC).
2. **Verify Inbound `UDP/443` Firewall Rule (`wf.msc`):**
   * Open `wf.msc` on `VC-FS01` → **Inbound Rules** → confirm **`File and Printer Sharing over SMBDirect`** / **`SMB over QUIC (UDP-In 443)`** is **Enabled**.
3. **Bind Certificate & Test Client Explorer Mount:**
   * Legacy MMC has no QUIC binding snap-in—bind the certificate in 3 clicks via **Windows Admin Center (Mode B)** or 1 command in **PowerShell (Mode C)**, then open File Explorer on Windows 11 **`VC-PAW01`** and browse directly to **`\\vc-fs01.ad.leonida.vc\Manifests`**!

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

![WAC Web](../images/screenshots/ch07/wac.svg)

Windows Admin Center v2 delivers Microsoft's premier graphical wizard for **SMB over QUIC**:
1. Browse to **`https://vc-wac01.ad.leonida.vc`** and connect to **`vc-fs01.ad.leonida.vc`**.
2. Click **Settings → File shares (SMB server settings)** or open **Files & file sharing** in the left menu and click **Configure SMB over QUIC** on the top toolbar!
3. Inside the **SMB over QUIC** configuration drawer:
   * Select your **`vc-fs01.ad.leonida.vc`** TLS 1.3 certificate from the dropdown.
   * Under **SMB addresses**, select **Select all (Recommended)** so QUIC listens on `UDP/443`.
   * *(WS 2025 Exclusive — Client Access Control:)* Optionally enable **Client certificate access control** to allow *only* approved Keys Boatyard & Grassrivers laptops holding syndicate client certificates to complete the QUIC handshake!
   * Click **Enable** (or **Update**)!

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

![PowerShell CLI](../images/screenshots/ch07/cli.svg)

```powershell
# ==============================================================================
# PART A — Run on File Server VC-FS01 (10.60.10.20): Enable SMB over QUIC (UDP/443)
# ==============================================================================
# 1. Generate a TLS 1.3-compliant ECDSA P-256 Certificate with SAN = vc-fs01.ad.leonida.vc
#    (In Mission 08, we will replace this with an auto-enrolled VC-CA01 Enterprise PKI cert!)
$QuicCert = New-SelfSignedCertificate -DnsName 'vc-fs01.ad.leonida.vc' `
    -CertStoreLocation 'Cert:\LocalMachine\My' `
    -FriendlyName 'Leonida-SMB-Over-QUIC-TLS13' `
    -KeyAlgorithm ECDSA_nistP256 `
    -KeyExportPolicy Exportable `
    -TextExtension @('2.5.29.37={text}1.3.6.1.5.5.7.3.1') `
    -NotAfter (Get-Date).AddYears(2)

# Export public .cer to share temporarily so Win 11 client VC-PAW01 trusts our lab cert
Export-Certificate -Cert $QuicCert -FilePath 'E:\Shares\Manifests\vc-fs01-quic.cer' | Out-Null

# 2. Enable SMB over QUIC & Map the TLS 1.3 Certificate to vc-fs01.ad.leonida.vc!
Set-SmbServerConfiguration -EnableSMBQUIC $true -Force
New-SmbServerCertificateMapping -Name 'vc-fs01.ad.leonida.vc' `
    -Thumbprint $QuicCert.Thumbprint `
    -StoreName 'My'

# Ensure Inbound UDP/443 is open on VC-FS01 Firewall
if (-not (Get-NetFirewallRule -DisplayName 'Leonida SMB over QUIC (UDP 443)' -ErrorAction SilentlyContinue)) {
    New-NetFirewallRule -DisplayName 'Leonida SMB over QUIC (UDP 443)' `
        -Direction Inbound -Protocol UDP -LocalPort 443 -Action Allow
}
Get-SmbServerCertificateMapping

# ==============================================================================
# PART B — Run on Windows 11 Client VC-PAW01: Prove QUIC Works When TCP/445 is BLOCKED!
# ==============================================================================
# 1. Trust VC-FS01's public certificate once (while TCP/445 is still open)
Import-Certificate -FilePath '\\vc-fs01.ad.leonida.vc\Manifests\vc-fs01-quic.cer' `
    -CertStoreLocation 'Cert:\LocalMachine\Root'

# 2. SIMULATE A HOSTILE ISP / HOTEL NETWORK: Explicitly BLOCK outbound TCP/445 to VC-FS01!
Get-SmbMapping | Remove-SmbMapping -Force -ErrorAction SilentlyContinue
New-NetFirewallRule -DisplayName 'SIMULATE-ISP-BLOCK-TCP445' `
    -Direction Outbound -RemoteAddress '10.60.10.20' -Protocol TCP -RemotePort 445 -Action Block

# 3. Mount the share explicitly over QUIC (TLS 1.3 UDP/443) — Zero TCP/445, Zero VPN!
New-SmbMapping -LocalPath 'Z:' -RemotePath '\\vc-fs01.ad.leonida.vc\Manifests' -TransportType QUIC

# 4. PROOF: Inspect TransportName == 'QUIC' & Dialect == '3.1.1'!
Get-SmbConnection | Select-Object ServerName, ShareName, TransportName, Dialect, Encrypted

# Cleanup ISP block rule after celebrating your QUIC mount:
Remove-NetFirewallRule -DisplayName 'SIMULATE-ISP-BLOCK-TCP445'
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module 7.3 Troubleshooting (Wanted Level ⭐⭐⭐⭐)

> **🚨 Incident Report:** Brian Heder runs `net use Z: \\VC-FS01\Manifests /TRANSPORT:QUIC` from his Keys laptop and gets **`System error 53 / The network path was not found`**, while `VC-FS01` logs **`Microsoft-Windows-SmbServer/Connectivity` Event ID `30809` / `30815`** and his Windows 11 laptop logs **`Microsoft-Windows-SMBClient/Connectivity` Event ID `30820`**!
>
> * **🖥️ Desktop GUI Fix — Check the 3 Classic QUIC Killers:**
>   1. **Short NetBIOS Name vs. SAN FQDN:** Brian typed `\\VC-FS01\...` instead of **`\\vc-fs01.ad.leonida.vc\...`**! TLS 1.3 strictly validates the certificate's **Subject Alternative Name (SAN)**—connecting via short NetBIOS name or raw IP fails certificate hostname verification every time!
>   2. **Untrusted Root CA:** Verify the issuing CA certificate lives in the client's **Local Computer → Trusted Root Certification Authorities** (`certlm.msc`, *not* Current User!).
>   3. **Off-LAN Kerberos Visibility:** When clients are truly off-premises on the public Internet without sight of a Domain Controller (`TCP/UDP 88`), either deploy a **KDC Proxy (`KPSSVC`)** over HTTPS `443` so Kerberos works over the Internet, or ensure client/server NTLM policy aligns.
> * **🌐 WAC Web Fix:** In WAC on `vc-fs01.ad.leonida.vc`, open **Events → Microsoft-Windows-SmbServer/Connectivity** (`30809`/`30815`) and re-verify certificate expiration and SAN mapping under **Files & file sharing → Configure SMB over QUIC**.
> * **⚡ PowerShell Fix:** Audit server QUIC certificate mappings, confirm `UDP/443` isn't hijacked by another UDP listener, and inspect live client QUIC handshake events:
>   ```powershell
>   Get-SmbServerCertificateMapping
>   Get-WinEvent -LogName 'Microsoft-Windows-SmbServer/Connectivity' -MaxEvents 10 -ErrorAction SilentlyContinue |
>       Format-List TimeCreated, Id, Message
>   ```

---

## 7.4 Windows Server 2025 SMB Hardening — Signing, Encryption, NTLM Block & Rate Limiter

On internal LANs, unhardened SMB has historically been red-teamers' favorite playground (NTLM Relay via *Responder*, Pass-the-Hash, and high-speed SMB password spraying). **Cal Hampton** locks down **`VC-FS01`** using four native **Windows Server 2025 SMB Security Controls**:

1. **Mandatory SMB Signing (Default in WS 2025!):** Cryptographically signs every SMB packet (`AES-128-GMAC` in WS 2025—up to 3x faster on modern CPUs!), completely defeating NTLM/SMB man-in-the-middle relay attacks.
2. **End-to-End SMB Encryption (`AES-256-GCM` / `AES-128-GCM`):** Encrypts payload data over internal `TCP/445` LANs so packet sniffers on a compromised switch VLAN see only ciphertext.
3. **🆕 WS 2025 Native SMB NTLM Blocking (`BlockNTLM`):** Blocks legacy NTLMv1/NTLMv2 authentication over SMB outright—forcing strong **Kerberos** authentication!
4. **🆕 WS 2025 SMB Brute-Force Authentication Rate Limiter:** Injects a configurable delay (`InvalidAuthenticationDelayTimeInMs`, default `2000 ms`) after every failed bad-password SMB attempt—throttling automated brute-force scanners from thousands of guesses per minute down to 20–30!

### Hands-On: Harden `VC-FS01` SMB Server & Client Security Policies

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. **Enforce Share-Level Encryption in Server Manager:**
   * On **`VC-FS01`**, open **Server Manager → File and Storage Services → Shares**.
   * Right-click **`JackOfHearts$`** (and **`Manifests`**) → **Properties → Settings** → check **Encrypt data access** → **OK**.
2. **Enforce Fleet-Wide WS 2025 SMB Hardening via Group Policy (`gpmc.msc`):**
   * On `VC-DC01` or `VC-PAW01`, create/edit **`GPO-Leonida-SMB-Hardening`** linked to `OU=Servers` and `OU=Workstations`:
   * Navigate to `Computer Configuration → Policies → Administrative Templates → Network → Lanman Server`:
     * **Configure authentication rate limiter delay (ms):** `Enabled` → **`3000`** (`3` seconds per failed auth!)
     * **Mandate the minimum version of SMB:** `Enabled` → **`SMB 3.1.1`**
   * Navigate to `Computer Configuration → Policies → Administrative Templates → Network → Lanman Workstation`:
     * **Block NTLM (LM, NTLM, NTLMv2):** `Enabled` (forces pure Kerberos across domain SMB mounts!)
   * Navigate to `Computer Configuration → Policies → Windows Settings → Security Settings → Local Policies → Security Options`:
     * **Microsoft network server: Digitally sign communications (always):** `Enabled`
     * **Microsoft network client: Digitally sign communications (always):** `Enabled`

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

1. Connect to **`vc-fs01.ad.leonida.vc`** in Windows Admin Center (`https://vc-wac01.ad.leonida.vc`).
2. Open **Files & file sharing → File shares**, select **`Manifests` → Edit share**, check **Encrypt data access**, and click **Save**.
3. Open **Events → Applications and Services Logs → Microsoft → Windows → SmbServer → Security** in WAC to audit blocked NTLM logon attempts and brute-force rate-limiter triggers in real time!

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# Run in an elevated PowerShell session on VC-FS01
# 1. Harden SMB Server: Require Signing, Encrypt Shares, Enforce SMB 3.1.1 Min Dialect, & Set 3s Brute-Force Delay!
Set-SmbServerConfiguration `
    -RequireSecuritySignature $true `
    -EnableSecuritySignature $true `
    -EncryptData $true `
    -RejectUnencryptedAccess $true `
    -EnableSMB1Protocol $false `
    -Smb2DialectMin SMB311 `
    -InvalidAuthenticationDelayTimeInMs 3000 `
    -Force

# 2. WS 2025 Outbound Client Hardening: Block NTLM Fallback Over SMB (Force Pure Kerberos!)
Set-SmbClientConfiguration -RequireSecuritySignature $true -BlockNTLM $true -Force

# 3. Audit the Hardened WS 2025 SMB Posture
Get-SmbServerConfiguration | Select-Object `
    RequireSecuritySignature, EncryptData, Smb2DialectMin, EnableSMBQUIC, InvalidAuthenticationDelayTimeInMs
Get-SmbClientConfiguration | Select-Object RequireSecuritySignature, BlockNTLM
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module 7.4 Troubleshooting (Wanted Level ⭐⭐⭐)

> **🚨 Incident Report:** Immediately after Cal Hampton enables **`BlockNTLM $true`**, Dre'Quan Priest's desktop shortcut `\\10.60.10.20\StudioDrops` fails with **`The specified network password is not correct / NTLM authentication has been blocked`** (`Microsoft-Windows-SMBClient/Security` **Event ID `31017`**)!
>
> * **🖥️ Desktop GUI Fix:** Why did `\\10.60.10.20\StudioDrops` trigger NTLM? Because **Active Directory Kerberos Service Principal Names (`SPNs`, e.g., `cifs/vc-fs01.ad.leonida.vc`) are registered to DNS hostnames, NOT raw IPv4 addresses**! Connecting to a raw IP forces Windows to fall back to NTLM—which we deliberately blocked! Update all shortcuts, mapped drives, and scripts to use the **DNS FQDN (`\\vc-fs01.ad.leonida.vc\StudioDrops`)** or DFS Namespace (**`\\ad.leonida.vc\syndicate\...`**)!
> * **🌐 WAC Web Fix:** Check WAC **Events → Microsoft-Windows-SMBClient/Security** on client nodes for Event `31017` to identify any legacy script still using hardcoded IPs (and add an exception list if a non-domain NAS appliance legitimately requires NTLM).
> * **⚡ PowerShell Fix:** Verify active sessions are authenticating via Kerberos (`Dialect 3.1.1`, `Encrypted = True`) or add a surgical NTLM exception only if required for a legacy non-AD device:
>   ```powershell
>   Get-SmbSession | Select-Object ClientComputerName, ClientUserName, Dialect, NumOpens
>   # Optional exception for a specific legacy non-domain NAS IP if ever required:
>   # Set-SmbClientConfiguration -BlockNTLMExceptionList '10.60.10.250' -Force
>   ```

---

## 7.5 iSCSI Target & Initiator — Network Block Storage (`TCP/3260`)

While SMB and DFS share *folders* to many users at once, certain enterprise workloads—SQL Server clusters, Hyper-V shared storage labs, or application servers demanding a dedicated local block disk—require **SAN Block Storage**. Windows Server 2025's built-in **iSCSI Target Server (`FS-iSCSITarget-Server`)** encapsulates SCSI block commands over standard TCP/IP Ethernet (**`TCP/3260`**) so **`VC-PAW01`** or **`VC-WEB01`** mounts a remote `.vhdx` on `VC-FS01` as if it were a locally cabled NVMe drive!

### Hands-On: Publish `25 GB` iSCSI LUN on `VC-FS01` & Mount Persistent Block Disk

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. **Configure iSCSI Target Server on `VC-FS01`:**
   * In **Server Manager → Manage → Add Roles and Features**, expand **File and Storage Services → File and iSCSI Services**, check **iSCSI Target Server**, and click **Install**.
   * Navigate to **Server Manager → File and Storage Services → iSCSI** → click **To create an iSCSI virtual disk, start the New iSCSI Virtual Disk Wizard**:
     * Select volume **`E:`** → Name: **`OnlyRaw-DB-LUN01`** (`E:\iSCSIVirtualDisks\OnlyRaw-DB-LUN01.vhdx`) → Size: **`25` GB (Dynamically expanding)** → **Next**.
     * Select **New iSCSI target** → Name: **`OnlyRaw-Target01`** → **Next**.
     * On **Access Servers**, click **Add... → Enter a value for the selected type → Type: `IP Address`** → enter **`10.60.10.25`** (`VC-WEB01`) and **`10.60.10.50`** (`VC-PAW01`) → **Next → Create**.
2. **Connect iSCSI Initiator & Format Local Block Volume (`VC-PAW01` or `VC-WEB01`):**
   * Press `Win + R` → `iscsicpl.exe` (**iSCSI Initiator**) → click **Yes** to set the Microsoft iSCSI service to start automatically!
   * On the **Targets** tab, enter Target: **`10.60.10.20`** → click **Quick Connect... → Done** (verify `iqn.1991-05.com.microsoft:vc-fs01-onlyraw-target01-target` shows **Connected** and appears on the **Favorite Targets** tab so it reconnects across reboots!).
   * Open **Disk Management (`diskmgmt.msc`)** → right-click the brand-new `25 GB` Offline disk → **Online → Initialize Disk (GPT) → New Simple Volume (`S:` — `OnlyRaw_SAN_LUN`)**!

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

1. On **`vc-fs01.ad.leonida.vc`** in WAC (`https://vc-wac01.ad.leonida.vc`), open **Roles & features**, install **iSCSI Target Server**, and run the 3-line Target creation commands in WAC's **PowerShell** blade (Mode C).
2. Switch to headless Server Core **`vc-web01.ad.leonida.vc`** in WAC:
   * Connect the iSCSI Initiator via WAC **PowerShell** (`Connect-IscsiTarget -IsPersistent $true`).
   * Open **Storage → Disks** in WAC—watch the `25 GB` **`MSFT Virtual HD SCSI Disk Device`** (`Bus type: iSCSI`) appear live in your browser! Click **Initialize** and format volume **`S:`** (`ReFS` or `NTFS`) without touching RDP!

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# ==============================================================================
# PART A — Run on VC-FS01 (10.60.10.20): Create 25 GB iSCSI LUN & Target ACL
# ==============================================================================
Install-WindowsFeature -Name FS-iSCSITarget-Server -IncludeManagementTools

New-IscsiVirtualDisk -Path 'E:\iSCSIVirtualDisks\OnlyRaw-DB-LUN01.vhdx' `
    -SizeBytes 25GB -Description 'Only Raw Records Block SAN LUN 01'

New-IscsiServerTarget -TargetName 'OnlyRaw-Target01' `
    -InitiatorIds @('IPAddress:10.60.10.25','IPAddress:10.60.10.50')

Add-IscsiVirtualDiskTargetMapping -TargetName 'OnlyRaw-Target01' `
    -Path 'E:\iSCSIVirtualDisks\OnlyRaw-DB-LUN01.vhdx'

# ==============================================================================
# PART B — Run on Initiator (VC-WEB01 or VC-PAW01): Mount Persistent Block Disk S:
# ==============================================================================
Start-Service -Name MSiSCSI
Set-Service -Name MSiSCSI -StartupType Automatic

New-IscsiTargetPortal -TargetPortalAddress '10.60.10.20'
Get-IscsiTarget | Where-Object NodeAddress -like '*onlyraw-target01*' |
    Connect-IscsiTarget -IsPersistent $true

# Initialize & Format the newly attached iSCSI SAN disk as Drive S:
Get-Disk | Where-Object { $_.BusType -eq 'iSCSI' -and $_.PartitionStyle -eq 'RAW' } |
    Initialize-Disk -PartitionStyle GPT -PassThru |
    New-Partition -DriveLetter S -UseMaximumSize |
    Format-Volume -FileSystem ReFS -NewFileSystemLabel 'OnlyRaw_SAN_LUN' -Confirm:$false

Get-Disk | Where-Object BusType -eq 'iSCSI' | Select-Object Number, FriendlyName, BusType, OperationalStatus, Size
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module 7.5 Troubleshooting (Wanted Level ⭐⭐)

> **🚨 Incident Report:** Two iSCSI pitfalls trap junior admins: (1) after `VC-WEB01` reboots for Windows Updates, drive **`S:` vanishes completely** (`System` `MSiSCSI` **Event ID `20` / `39`**), OR (2) an admin connects **both** `VC-WEB01` and `VC-PAW01` to `OnlyRaw-Target01` simultaneously without Failover Clustering—and files written on `VC-WEB01` corrupt the disk within minutes!
>
> * **🖥️ Desktop GUI Fix:**
>   1. **Vanishing LUN After Reboot:** Ensure `Microsoft iSCSI Initiator Service` (`MSiSCSI`) is set to **Automatic** in `services.msc`, and in `iscsicpl.exe`, confirm the target is listed under the **Favorite Targets** tab!
>   2. **Multi-Host Block Corruption Warning:** Standard NTFS and ReFS are *not* cluster file systems on standalone servers! Never mount the same raw iSCSI LUN on two unclustered OS hosts at the same time (restrict `InitiatorIds` ACL to a **single** host IQN unless managed by a Failover Cluster **Cluster Shared Volume — CSV**, which you will engineer in Mission 11!).
> * **🌐 WAC Web Fix:** In WAC on `vc-web01.ad.leonida.vc`, check **Services → `MSiSCSI`** (`Automatic` / `Running`) and **Storage → Disks** operational health.
> * **⚡ PowerShell Fix:** Verify persistent iSCSI session binding so LUNs survive every reboot:
>   ```powershell
>   Get-IscsiSession | Select-Object TargetNodeAddress, IsConnected, IsPersistent
>   # Register an active non-persistent session into Favorite Targets permanently:
>   Get-IscsiSession | Register-IscsiSession
>   ```

---

## 7.6 Hands-On Mission Verification Checklist

Run this complete Windows Server 2025 storage scorecard on **`VC-FS01`** before building our 2-Tier Enterprise PKI (`AD CS`) and Delegated Managed Service Accounts (`dMSA`) in Mission 08:

```powershell
# Mission 07 Modern Storage, ReFS Dedup, DFS, SMB over QUIC & iSCSI Scorecard (run on VC-FS01)
$SmbCfg = Get-SmbServerConfiguration
[PSCustomObject]@{
    MirrorPool_Healthy   = (Get-StoragePool -FriendlyName 'LeonidaMediaPool' -ErrorAction SilentlyContinue).HealthStatus -eq 'Healthy'
    ReFS_Dedup_Enabled   = [bool](Get-DedupVolume -Volume 'E:' -ErrorAction SilentlyContinue)
    DFS_Namespace_Online = [bool](Get-DfsnRoot -Path '\\ad.leonida.vc\syndicate' -ErrorAction SilentlyContinue)
    SMB_Over_QUIC_Active = $SmbCfg.EnableSMBQUIC -and [bool](Get-SmbServerCertificateMapping -ErrorAction SilentlyContinue)
    SMB_Hardened_WS2025  = $SmbCfg.RequireSecuritySignature -and ($SmbCfg.InvalidAuthenticationDelayTimeInMs -ge 2000)
    iSCSI_Target_Ready   = [bool](Get-IscsiServerTarget -TargetName 'OnlyRaw-Target01' -ErrorAction SilentlyContinue)
} | Format-List
```

| # | Syndicate Operational Verification Gate | Target Node | Status |
| :---: | :--- | :---: | :---: |
| **1** | `LeonidaMediaPool` 2-Way Mirror formatted `ReFS v3.14` (`E:`) with WS 2025 Native Dedup + `ZSTD` Compression saving space | `VC-FS01` | ⬜ |
| **2** | DomainV2 DFS Namespace `\\ad.leonida.vc\syndicate\Manifests` (with ABE) & DFSR replicating with `8 GB` staging quota | `VC-FS01` ↔ `KEYS-FS01` | ⬜ |
| **3** | **SMB over QUIC** bound to TLS 1.3 cert on `UDP/443` & mounted from `VC-PAW01` (`TransportName = QUIC`) even with `TCP/445` blocked | `VC-FS01` / `VC-PAW01` | ⬜ |
| **4** | WS 2025 SMB Hardening active: Mandatory Signing, Share Encryption, Client `BlockNTLM`, & `3000 ms` Auth Rate Limiter | `VC-FS01` | ⬜ |
| **5** | `25 GB` iSCSI LUN (`OnlyRaw-Target01` on `TCP/3260`) persistently mounted & formatted as local block drive `S:` | `VC-FS01` / `VC-WEB01` | ⬜ |

---

[![Previous Mission](../images/buttons/nav-prev.svg)](../06-advanced-ad-sites-fsmo-time/README.md)&ensp;[![Vice City HQ](../images/buttons/nav-hq.svg)](../README.md)&ensp;[![Next Mission](../images/buttons/nav-next.svg)](../08-pki-certificates-identity/README.md)
