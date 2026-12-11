---
title: "Mission 02: Managing Windows Server 2025"
nav_order: 4
---

# 🛠️ Mission 02: Managing Windows Server 2025

![Mission 02 Banner](../images/chapters/ch02-banner.svg)

> **🎙️ Vice City Briefing — Only Raw Records Vault & NOC (`10.60.10.0/24`)**
>
> *"Logging directly into Domain Controllers with Remote Desktop to click around is amateur hour—and **Cal Hampton** will flag you in ten seconds. **Jason Duval** wants headless OpenSSH keys and `winget` automation across every box, **Boobie Ike** and **Dre'Quan Priest** want a unified browser dashboard so ops can check **Real Dimez'** studio servers without touching Tier-0 consoles, and **Raul Bautista** refuses to upload his vault blueprints to `VC-FS01` until Volume `E:` is locked down with `XTS-AES-256` BitLocker and EFS.*
>
> *In Mission 02, you master the complete Windows Server 2025 management arsenal: Server Manager roles & features, custom `Leonida.msc` MMC consoles, native OpenSSH + `winget`, our centralized **Windows Admin Center v2 Gateway (`VC-WAC01`)** with Kerberos SSO delegation, and enterprise EFS vs. BitLocker cryptography."*
> — **Lucia Caminos**, Lead Infrastructure Architect
>
> | Mission Metadata | Details |
> | :--- | :--- |
> | **Handlers** | Lucia Caminos, Jason Duval, Boobie Ike, Dre'Quan Priest, Real Dimez, Raul Bautista |
> | **Estimated Time** | `75 Minutes` |
> | **Lab Targets** | `VC-WAC01` (`10.60.10.15/24`), `VC-FS01` (`10.60.10.20/24`), `VC-DC01` (`.10`), `VC-DC02-CORE` (`.11`) |
> | **Official Microsoft Learn** | [Windows Admin Center Overview](https://learn.microsoft.com/en-us/windows-server/manage/windows-admin-center/overview) • [BitLocker on Windows Server](https://learn.microsoft.com/en-us/windows-server/security/information-protection/bitlocker/bitlocker-how-to-deploy-on-windows-server) • [OpenSSH for Windows Server](https://learn.microsoft.com/en-us/windows-server/administration/openssh/openssh_install_firstuse) |
> | **Video Lab Briefing** | [Greene Tech WS 2025 Hands-On Playlist (Video #13 — Windows Admin Center)](https://www.youtube.com/playlist?list=PLiJmqP3yqkxLvS5tlOtMQVQFbDQs7XlYT) |

---

## 🎛️ Leonida Tri-Mode Management & Cryptography Topology

> 💡 **16 GB RAM Starter Profile Tip**: If you are running the 4-VM Starter footprint, you can install **Windows Admin Center** directly on `VC-PAW01` (`https://localhost:6516`) and attach Raul's `10 GB` `E:` data VHDX directly to `VC-FS01` (or a test member server)—every command below works identically!

```mermaid
flowchart LR
    PAW["💻 VC-PAW01 (10.60.10.50)\nAdmin Workstation\nEdge Browser • RSAT Leonida.msc • PS7 SSH"]
    WAC["🌐 VC-WAC01 (10.60.10.15)\nWindows Admin Center v2 Gateway\nHTTPS TCP/443 • RBKCD Kerberos SSO"]

    subgraph TARGETS["🏢 Managed Windows Server 2025 Fleet (10.60.10.0/24)"]
        DC1["🖥️ VC-DC01 (10.60.10.10)\nServer Manager Multi-Node Pool"]
        DC2["⚡ VC-DC02-CORE (10.60.10.11)\nServer Core • sshd + WinRM"]
        FS1["🔐 VC-FS01 (10.60.10.20)\nVolume E: Raul_Vault\nBitLocker XTS-AES-256 + EFS Folder"]
    end

    PAW -->|"Mode B: HTTPS :443"| WAC
    WAC -->|"WinRM :5985 + SMB :445"| DC1 & DC2 & FS1
    PAW -.->|"Mode A: RPC / MMC Leonida.msc"| DC1 & FS1
    PAW -.->|"Mode C: OpenSSH :22 / PS7"| DC2 & FS1
```

---

## 🧩 Sub-Module 02.1: Roles, Role Services & Features Architecture

Windows Server 2025 ships dormant capabilities on disk (Side-by-Side store `C:\Windows\WinSxS`) so unused code never opens listening ports or consumes RAM until explicitly enabled. Microsoft organizes capabilities into three tiers:

| Tier | Definition | Leonida Examples |
| :--- | :--- | :--- |
| **1. Server Role** | A primary network function defining the server's core purpose. | `AD-Domain-Services`, `DNS`, `DHCP`, `Web-Server` (IIS), `Hyper-V`, `FileAndStorage-Services` |
| **2. Role Service** | Granular sub-modules belonging to a specific parent Role. | `FS-DFS-Namespace`, `FS-Resource-Manager` (FSRM), `ADCS-Cert-Authority`, `RDS-RD-Server` |
| **3. Feature** | Supporting software, security engines, or client tools not tied to one role. | **`BitLocker`**, `Failover-Clustering`, `Telnet-Client`, `GPMC`, `RSAT-AD-PowerShell` |

### Hands-On: Install `BitLocker Drive Encryption` & Diagnostic Features on `VC-FS01`

Boot **`VC-FS01`** (`10.60.10.20/24`, Gateway `10.60.10.1`, DNS `10.60.10.10`) and install **BitLocker Drive Encryption**, **Enhanced Storage**, and **Telnet Client** across any of our three planes.

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. Log into **`VC-FS01`** (or connect remotely from `VC-DC01`'s **Server Manager → All Servers** pool).
2. Click **Manage** (top right) → **Add Roles and Features** → **Next**.
3. Select **Role-based or feature-based installation** → **Next** → select **`VC-FS01`** from the server pool → **Next**.
4. Skip the *Server Roles* page by clicking **Next** to reach **Features**:
   - Check ✅ **BitLocker Drive Encryption** → click **Add Features** in the popup (this automatically includes *RSAT → BitLocker Drive Encryption Administration Utilities* and *Enhanced Storage*!).
   - Scroll down and check ✅ **Telnet Client** → **Next**.
5. On **Confirmation**:
   - *(Pro Tip)*: Notice **Export configuration settings** at the bottom—this exports an XML template (`DeploymentConfigTemplate.xml`) that you can feed directly into `Install-WindowsFeature -ConfigurationFilePath` across 100 servers!
   - Check ✅ **Restart the destination server automatically if required** → click **Yes** → **Install**.

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

1. In Windows Admin Center, select **`VC-FS01`** → click **Roles & features** in the left Tools menu.
2. Scroll down to the **Features** section:
   - Check ✅ **BitLocker Drive Encryption**
   - Check ✅ **Enhanced Storage**
   - Check ✅ **Telnet Client**
3. Click **Install** on the top command bar.
4. In the confirmation slide-out drawer, toggle **Install management tools (if applicable)** to **Yes** and **Reboot the server automatically if required** to **Yes**, then click **Yes**.

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# 1. Search available Roles & Features matching 'BitLocker' or 'FS-' on VC-FS01:
Get-WindowsFeature -Name *BitLocker*, *EnhancedStorage*, *Telnet* |
    Format-Table DisplayName, Name, InstallState -AutoSize

# 2. Install BitLocker + Management Tools (cscript/manage-bde/BitLocker module) + Telnet-Client:
Install-WindowsFeature -Name BitLocker, EnhancedStorage, Telnet-Client `
                       -IncludeAllSubFeature `
                       -IncludeManagementTools `
                       -Restart

# 3. (Bonus) You can even inject Roles/Features OFFLINE into an unbooted VHDX!
# Install-WindowsFeature -Name Web-Server -Vhd 'D:\LeonidaLab\VC-WEB01\VC-WEB01-OS.vhdx'
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐)

> **🚨 Dispatch Alert:** *"`Add Roles and Features` or `Install-WindowsFeature` aborts at 68% with Error `0x800f081f` (`CBS_E_SOURCE_MISSING: The source files could not be found`) or `0x80070bc9`!"*
>
> - **Culprit & Event IDs**:
>   - **`Setup` Operational Log Event ID `3`** / **`ServerManager-DeploymentProvider` Event ID `1281`**: Either a feature's binary payload was previously removed via `Uninstall-WindowsFeature -Remove` (Features on Demand), or Windows Update (`WSUS`) is unreachable to fetch missing `.cab` files.
>   - **Error `0x80070bc9`**: A pending Windows Update reboot is blocking Component-Based Servicing (`CBS`).
> - **🖥️ Mode A (Desktop GUI Fix)**: Mount the Windows Server 2025 ISO as drive `D:`. On the *Confirmation* page of the Add Roles Wizard, click **Specify an alternate source path** and enter `WIM:D:\sources\install.wim:4` (`4` = Datacenter Desktop Experience; `3` = Datacenter Core).
> - **🌐 Mode B (WAC Web Fix)**: Check WAC → **Overview** for a *Pending Reboot* banner and click **Restart** first; if payloads are missing, mount the ISO and run `Install-WindowsFeature -Source` in WAC **PowerShell**.
> - **⚡ Mode C (PowerShell / CLI Fix)**:
>   ```powershell
>   # Check exact WIM index on mounted WS 2025 ISO (D:) and supply -Source directly:
>   Get-WindowsImage -ImagePath 'D:\sources\install.wim' | Select-Object ImageIndex, ImageName
>   Install-WindowsFeature -Name BitLocker -IncludeManagementTools -Source 'WIM:D:\sources\install.wim:4'
>   ```

---

## 🧰 Sub-Module 02.2: Computer Management, Custom `Leonida.msc` Consoles, OpenSSH & `winget`

Every veteran Windows sysadmin builds two fast toolkits:
1. **A Custom Microsoft Management Console (`Leonida.msc`)**: Instead of opening six separate windows (`compmgmt.msc`, `services.msc`, `eventvwr.msc`, `certlm.msc`, `wf.msc`), `mmc.exe` lets you combine local *and* remote server snap-ins into one `.msc` cockpit saved on your desktop.
2. **Modern CLI Tooling (`OpenSSH` + `winget`)**: In Windows Server 2025, **Jason Duval** installs PowerShell 7 (`pwsh`) and Sysinternals via inbox **`winget`** and authenticates over **`ssh`** using Ed25519 keys without typing passwords!

### Hands-On: Craft `Leonida.msc`, Install PowerShell 7 via `winget` & Configure Key-Based SSH

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. **Explore `Computer Management` (`compmgmt.msc`)**:
   - Right-click the **Start** button on `VC-DC01` (or `VC-FS01`) → click **Computer Management**.
   - Expand the three core pillars: **System Tools** (*Task Scheduler, Event Viewer, Shared Folders, Local Users and Groups, Performance, Device Manager*), **Storage** (*Disk Management*), and **Services and Applications** (*Services, WMI Control*).
   - Right-click `Computer Management (Local)` at the top of the tree → **Connect to another computer...** to point the entire console at a remote server!
2. **Build Your Custom `Leonida.msc` Cockpit**:
   - Press `Win + R`, type `mmc.exe`, and press **Enter**.
   - Click **File** → **Add/Remove Snap-in...** (`Ctrl + M`):
     - Select **Computer Management** → **Add >** → *Local computer* → **Finish**.
     - Select **Certificates** → **Add >** → select **Computer account** → **Next** → *Local computer* → **Finish**.
     - Select **Event Viewer** → **Add >** → **Finish**.
     - Select **Windows Defender Firewall with Advanced Security** → **Add >** → **OK**.
   - Click **File** → **Options...** → set *Console mode* to **`User mode - full access`** (prevents accidental snap-in deletion by tier-1 operators) → **OK**.
   - Click **File** → **Save As...** → save to `C:\Users\Administrator\Desktop\Leonida.msc`.

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

Windows Admin Center is Microsoft's modern browser replacement for remote `compmgmt.msc` and `mmc.exe` snap-ins—especially critical because traditional RPC-based MMC snap-ins frequently struggle across strict perimeter firewalls (which require RPC dynamic ports `TCP/49152–65535`), whereas WAC tunnels **everything** over a single `TCP/443` HTTPS session to the gateway and `TCP/5985` WinRM to targets!

1. Select **`VC-DC02-CORE`** in Windows Admin Center.
2. Tour the direct web equivalents of every `compmgmt.msc` node in the left Tools sidebar:
   - **Certificates** (`certlm.msc`) • **Devices** (`devmgmt.msc`) • **Events** (`eventvwr.msc`) • **Files & file sharing** (`fsmgmt.msc`) • **Firewall** (`wf.msc`) • **Local users & groups** (`lusrmgr.msc`) • **Performance Monitor** (`perfmon.exe`) • **Processes** (`taskmgr.exe`) • **Registry** (`regedit.exe`) • **Scheduled tasks** (`taskschd.msc`) • **Services** (`services.msc`) • **Storage** (`diskmgmt.msc`).

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# 1. Use Windows Server 2025's native WinGet to install PowerShell 7 (pwsh.exe) silently:
winget --version
winget install --id Microsoft.PowerShell --source winget --silent `
    --accept-package-agreements --accept-source-agreements

# 2. Upgrade OpenSSH Server's default login shell from legacy cmd.exe to PowerShell 7!
New-Item -Path 'HKLM:\SOFTWARE\OpenSSH' -Force | Out-Null
New-ItemProperty -Path 'HKLM:\SOFTWARE\OpenSSH' -Name 'DefaultShell' `
    -Value 'C:\Program Files\PowerShell\7\pwsh.exe' -PropertyType String -Force

# 3. Generate an Ed25519 SSH Keypair on your admin node (VC-DC01 or VC-PAW01):
ssh-keygen -t ed25519 -C "jason.duval@ad.leonida.vc" -f "$HOME\.ssh\id_ed25519" -N '""'

# 4. Authorize the public key on a target Windows Server (CRITICAL: Admins use ProgramData\ssh!):
$PubKey = Get-Content "$HOME\.ssh\id_ed25519.pub"
$AdminKeysFile = 'C:\ProgramData\ssh\administrators_authorized_keys'
Add-Content -Path $AdminKeysFile -Value $PubKey -Encoding UTF8

# Lock ACLs strictly to SYSTEM and Administrators (sshd rejects keys if permissions are too loose!):
icacls.exe $AdminKeysFile /inheritance:r /grant "Administrators:F" /grant "SYSTEM:F"
Restart-Service sshd
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐)

> **🚨 Dispatch Alert:** *"Jason pasted his public key into `C:\Users\Administrator\.ssh\authorized_keys`, yet `ssh Administrator@10.60.10.11` STILL demands a password—OR remote `compmgmt.msc` fails with `'Computer X cannot be managed (RPC server unavailable)'`!"*
>
> - **Culprit & Event IDs**:
>   - **`OpenSSH/Operational` Log Event ID `4`**: By design in `C:\ProgramData\ssh\sshd_config` (`Match Group administrators`), Windows OpenSSH **ignores** `~/.ssh/authorized_keys` for any user in the `Administrators` group! Admin public keys **must** reside in `C:\ProgramData\ssh\administrators_authorized_keys` with NTFS inheritance stripped (`icacls /inheritance:r`).
>   - **RPC Error `1722` (`0x6BA`)**: Remote MMC (`compmgmt.msc` / `eventvwr.msc`) uses DCOM/RPC (`TCP/135` + dynamic ports), which Windows Firewall blocks by default on remote targets.
> - **🖥️ Mode A (Desktop GUI Fix)**: On the target server, open `wf.msc` → **Inbound Rules** → enable the rule groups **`Remote Event Log Management`**, **`Remote Service Management`**, and **`Remote Volume Management`**.
> - **🌐 Mode B (WAC Web Fix)**: Open WAC → **Events** → expand `Applications and Services Logs` → `OpenSSH/Operational` to read exact `sshd` permission rejection reasons; use WAC **Firewall** to enable `Remote Service Management`.
> - **⚡ Mode C (PowerShell / CLI Fix)**:
>   ```powershell
>   # Enable remote MMC firewall rule groups on a Server Core node in one line:
>   Enable-NetFirewallRule -DisplayGroup 'Remote Event Log Management', `
>                                        'Remote Service Management', `
>                                        'Remote Scheduled Tasks Management'
>   ```

---

## 🌐 Sub-Module 02.3: Deploying Windows Admin Center v2 (`VC-WAC01`) & Kerberos SSO

**Windows Admin Center (WAC) v2** (Modernized Gateway) re-architects WAC onto ASP.NET Core / Kestrel (`TCP/443`), delivering 3x faster blade loads without requiring any SQL database or cloud dependency. See our **[Windows Admin Center v2 Field Guide](../appendices/wac-extensions-guide.md)** for full port and extension references.

### Solving the "Double-Hop" Trap (Resource-Based Kerberos Constrained Delegation)

When **Lucia Caminos** opens her browser on `VC-PAW01` (`Hop 0`), authenticates to `https://vc-wac01.ad.leonida.vc` (`Hop 1`), and clicks `VC-FS01` (`Hop 2`), Active Directory Kerberos refuses to let `VC-WAC01` forward Lucia's ticket to `VC-FS01` unless **`VC-FS01` explicitly trusts `VC-WAC01$` to delegate** (**RBKCD**). Without RBKCD, WAC nags you to re-type credentials on every server click!

### Hands-On: Deploy `VC-WAC01` (`10.60.10.15/24`) & Prep Gateway Extensions + RBKCD

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. Download the latest **Windows Admin Center v2 Installer (`WindowsAdminCenterSetup.exe`)** from `https://aka.ms/WACDownload` onto **`VC-WAC01`** (`10.60.10.15/24`) *(or `VC-PAW01` if running the 16 GB Starter Lab)*.
2. Launch **`WindowsAdminCenterSetup.exe`**:
   - Accept the license terms → select **Express setup** (or **Custom setup** to specify Gateway mode).
   - **Network access**: Select **Allow remote machines to access Windows Admin Center** (*Gateway Server Mode*).
   - **Port**: Confirm HTTPS port **`443`** *(or `6516` if co-located on a Windows 11 Client PC)*.
   - **TLS Certificate**: Select **Generate a self-signed certificate** for bootstrap *(in **Mission 08**, we replace this with a trusted certificate from `VC-CA01`!)*.
   - Check **Automatically update Windows Admin Center and extensions** → click **Install** → **Finish**.

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

1. From your admin browser, navigate to `https://10.60.10.15` (or `https://vc-wac01.ad.leonida.vc` once Mission 03 DNS is live) and accept the bootstrap TLS warning.
2. Click the **Settings (⚙️)** gear icon in the top-right header → **Extensions**:
   - Under **Available extensions**, verify or click **Install** for:
     - **Active Directory** • **DNS** • **DHCP** • **Containers** • **Storage Migration Service**
3. Return to **Windows Admin Center** home (*All connections*) → click **+ Add** → **Servers** → **Add one** (or **Import a list**):
   - Add `VC-DC01` (`10.60.10.10`), `VC-DC02-CORE` (`10.60.10.11`), and `VC-FS01` (`10.60.10.20`).
   - Check **Add with tags** (`ViceCity-HQ`) so your fleet stays cleanly organized!

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# 1. Deploy Windows Admin Center v2 silently on headless Server Core (VC-WAC01 - 10.60.10.15):
# Method A — Using WinGet:
winget install --id Microsoft.WindowsAdminCenter --silent `
    --accept-package-agreements --accept-source-agreements

# Method B — Direct unattended installer flags on TCP/443 with self-signed bootstrap cert:
# Start-Process -FilePath '.\WindowsAdminCenterSetup.exe' `
#     -ArgumentList '/VERYSILENT /NORESTART /InstallMode=Server /Port=443 /GenerateSslCert=true' -Wait

# 2. Verify WindowsAdminCenter service is Running and listening on TCP/443:
Get-Service -Name 'WindowsAdminCenter*'
Get-NetTCPConnection -LocalPort 443 -State Listen

# 3. Bookmark for Mission 03 (Once ad.leonida.vc AD is live, run on VC-DC01 to enable SSO Double-Hop!):
<#
$WacGateway = Get-ADComputer -Identity 'VC-WAC01'
@('VC-DC01','VC-DC02-CORE','VC-FS01') | ForEach-Object {
    Set-ADComputer -Identity $_ -PrincipalsAllowedToDelegateToAccount $WacGateway
    Invoke-Command -ComputerName $_ -ScriptBlock { klist purge -li 0x3e7 }
}
#>
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐⭐)

> **🚨 Dispatch Alert:** *"`https://vc-wac01.ad.leonida.vc` refuses connections (`ERR_CONNECTION_REFUSED`), OR connecting to a server inside WAC fails with `'WinRM cannot complete the operation / Kerberos double-hop Access Denied'`!"*
>
> - **Culprit & Event IDs**:
>   - **`System` Log → `HttpEvent` Event ID `15005` / `WindowsAdminCenter` Event Log**: IIS (`W3SVC`) was installed on the same server and grabbed `0.0.0.0:443` before `WindowsAdminCenter` could bind to port `443`! Never install IIS on your dedicated WAC Gateway (or bind WAC to `:6516`).
>   - **Cached SYSTEM Kerberos Tickets after RBKCD**: Even after running `Set-ADComputer -PrincipalsAllowedToDelegateToAccount`, target servers cache negative machine tickets for up to 10 hours unless `klist purge -li 0x3e7` is executed!
> - **🖥️ Mode A (Desktop GUI Fix)**: Open `services.msc` on `VC-WAC01` → verify `Windows Admin Center` service is **Running** and `World Wide Web Publishing Service` (`W3SVC`) is not colliding on port `443`.
> - **🌐 Mode B (WAC Web Fix)**: If AD RBKCD is not yet active (Workgroup mode), select the server in WAC → click **Manage as** at the top bar → enter explicit target local `Administrator` credentials.
> - **⚡ Mode C (PowerShell / CLI Fix)**:
>   ```powershell
>   # Identify exactly which process PID owns TCP port 443 on VC-WAC01:
>   Get-NetTCPConnection -LocalPort 443 -State Listen |
>       Select-Object LocalAddress, LocalPort, OwningProcess,
>           @{N='ProcessName';E={(Get-Process -Id $_.OwningProcess).ProcessName}}
>   ```

---

## 🔐 Sub-Module 02.4: EFS vs. BitLocker Drive Encryption (`XtsAes256` on Raul Bautista's Vault)

**Raul Bautista** needs two layers of data-at-rest protection on **`VC-FS01`** (`E: [Raul_Vault]`):

| Comparison | **EFS (Encrypting File System)** | **BitLocker Drive Encryption** |
| :--- | :--- | :--- |
| **Granularity** | Individual **files or folders** (shows green in Explorer) | **Entire disk volume** (`C:`, `E:`, Cluster CSV, VHDX) |
| **File System Support** | **NTFS only** *(NOT supported on ReFS or FAT32!)* | **NTFS, ReFS, and FAT32/exFAT (BitLocker To Go)** |
| **Cryptographic Key Owner** | Tied to the **individual User's X.509 EFS certificate** + optional Domain **Data Recovery Agent (DRA)** | Tied to **Machine TPM 2.0**, Startup PIN/Key, Auto-Unlock, & **48-digit Recovery Password** (escrowed in AD!) |
| **Threat Protected Against** | Another logged-in admin/user trying to read Raul's private folder *while the server OS is booted and running* | An attacker **stealing the physical NVMe drive or `.vhdx` file** and mounting it offline on another machine! |

> ⚠️ **Golden Production Rule**: Always back up your **EFS `.pfx` certificate** (or configure an AD Domain **Data Recovery Agent** GPO) AND escrow every **48-digit BitLocker Recovery Password** to Active Directory (`msFVE-RecoveryInformation`)—without recovery keys, encrypted data is mathematically unrecoverable!

### Hands-On: Attach `E: [Raul_Vault]`, Apply Folder EFS & Encrypt Volume with BitLocker `XtsAes256`

First, attach a small `10 GB` dynamic VHDX as Disk 1 to **`VC-FS01`** in Hyper-V (`Add-VMHardDiskDrive -VMName 'VC-FS01' -Path (New-VHD -Path 'D:\LeonidaLab\VC-FS01\Raul_Vault.vhdx' -SizeBytes 10GB -Dynamic).Path`), then configure both EFS and `XTS-AES-256` BitLocker!

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

![Desktop GUI](../images/screenshots/ch02/desktop.svg)

1. **Initialize & Format `E: [Raul_Vault]`**:
   - On `VC-FS01`, press `Win + X` → **Disk Management** (`diskmgmt.msc`).
   - Right-click **Disk 1** → **Online**, then right-click → **Initialize Disk** (`GPT` partition style) → **OK**.
   - Right-click the `10.00 GB Unallocated` space → **New Simple Volume...** → assign drive letter **`E`**, File system **`NTFS`**, Volume label **`Raul_Vault`**, check *Perform a quick format* → **Finish**.
2. **Apply EFS Encryption to `E:\Bautista_Blueprints` & Back Up `.pfx` Key**:
   - Open File Explorer → create folder `E:\Bautista_Blueprints` and save a test file `VaultPlan.txt` inside it.
   - Right-click `E:\Bautista_Blueprints` → **Properties** → **General** tab → click **Advanced...**
   - Check ✅ **Encrypt contents to secure data** → **OK** → **Apply** → select *Apply changes to this folder, subfolders and files* → **OK**. Notice the folder name turns **neon green**!
   - Click the taskbar notification **Back up your file encryption certificate and key** → **Back up now (recommended)** → export the `.pfx` with a strong passphrase to secure offline storage.
3. **Encrypt Volume `E:` with BitLocker (`XTS-AES-256`)**:
   - *(Pro Tip: Set 256-bit default first!)* Press `Win + R` → `gpedit.msc` → **Computer Configuration → Administrative Templates → Windows Components → BitLocker Drive Encryption → Choose drive encryption method and cipher strength (Windows 10 [Version 1511] and later)** → **Enabled** → set Fixed data drives to **`XTS-AES 256-bit`** → **OK**.
   - Open **Control Panel** → **BitLocker Drive Encryption** → under *Fixed Data Drives*, next to **`E: Raul_Vault`**, click **Turn on BitLocker**.
   - Choose a password to unlock the drive (or *Automatically unlock on this computer* if `C:` is also BitLocker-protected) → **Next** → **Save to a file** (save the 48-digit Recovery Key outside `E:`!) → select **Encrypt used disk space only** → **New encryption mode (best for fixed drives)** → **Start encrypting**.

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

![WAC Web](../images/screenshots/ch02/wac.svg)

1. Connect to **`VC-FS01`** in Windows Admin Center → select **Storage** in the left Tools menu:
   - Click the **Disks** tab → select the uninitialized `10 GB` disk → click **Initialize** (`GPT`).
   - Switch to the **Volumes** tab → click **+ Create** → select Disk 1, File system **`NTFS`**, Drive letter **`E`**, Label **`Raul_Vault`** → **Create**.
2. Navigate to **Certificates** in the left Tools menu → expand **Current User → Personal** to inspect the auto-generated **EFS (`1.3.6.1.4.1.311.10.3.4`)** certificate thumbprint and expiration date!
3. *(WAC Engineering Note)*: While WAC **Storage → Volumes** displays encryption/health status, full `XtsAes256` BitLocker protector creation is managed cleanly via WAC's built-in **PowerShell** blade using `Enable-BitLocker` (shown in Mode C).

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

![PowerShell CLI](../images/screenshots/ch02/cli.svg)

```powershell
# 1. Initialize raw 10 GB Disk, create GPT partition E:, and format NTFS as 'Raul_Vault':
Get-Disk | Where-Object PartitionStyle -eq 'RAW' |
    Initialize-Disk -PartitionStyle GPT -PassThru |
    New-Partition -DriveLetter 'E' -UseMaximumSize |
    Format-Volume -FileSystem NTFS -NewFileSystemLabel 'Raul_Vault' -Confirm:$false

# 2. Create Raul's blueprint folder & encrypt at the NTFS file layer with EFS (cipher.exe):
New-Item -ItemType Directory -Path 'E:\Bautista_Blueprints' -Force | Out-Null
Set-Content -Path 'E:\Bautista_Blueprints\VaultPlan.txt' -Value 'CONFIDENTIAL: Ocean Beach Gold Transfer'
cipher.exe /e /s:'E:\Bautista_Blueprints'
cipher.exe /c 'E:\Bautista_Blueprints\VaultPlan.txt'   # Lists authorized User & Recovery thumbprints!

# 3. Encrypt the entire E: volume at the block layer with BitLocker XTS-AES-256 + 48-digit Recovery Key:
Enable-BitLocker -MountPoint 'E:' `
                 -EncryptionMethod XtsAes256 `
                 -UsedSpaceOnly `
                 -RecoveryPasswordProtector

# 4. Print & archive the 48-digit Numerical Recovery Password (and escrow to AD once Mission 03 is live!):
$Vol = Get-BitLockerVolume -MountPoint 'E:'
$RecProtector = $Vol.KeyProtector | Where-Object KeyProtectorType -eq 'RecoveryPassword'
Write-Host "🔑 SAVE THIS 48-DIGIT RECOVERY KEY: $($RecProtector.RecoveryPassword)" -ForegroundColor Yellow

# (Bookmark for Mission 03 — Escrow Recovery Key directly into Active Directory Computer Object!):
# Backup-BitLockerKeyProtector -MountPoint 'E:' -KeyProtectorId $RecProtector.KeyProtectorId
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐⭐)

> **🚨 Dispatch Alert:** *"After rebooting `VC-FS01`, Volume `E:` shows a yellow padlock (`Locked`) and refuses access—OR an admin forcibly reset Raul's password and now `VaultPlan.txt` throws `'Access is denied (EFS)'`!"*
>
> - **Culprit & Event IDs**:
>   - **`Microsoft-Windows-BitLocker-API/Management` Event ID `778` / `813` / `24620`**: Fixed data drives (`E:`) configured with *only* a `RecoveryPasswordProtector` lock on reboot unless **Auto-Unlock** is bound to an encrypted OS drive `C:` (`Enable-BitLockerAutoUnlock`), or unlocked via `Unlock-BitLocker`!
>   - **Forcible Local Password Reset vs. EFS Master Key**: In a non-AD Workgroup (without PKI Credential Roaming), forcibly resetting a user's password via `lusrmgr.msc` breaks DPAPI's ability to unwrap that user's private EFS RSA key unless they import their backed-up `.pfx` or a **Data Recovery Agent (DRA)** decrypts the file!
> - **🖥️ Mode A (Desktop GUI Fix)**: Double-click `E:` in File Explorer → click **More options → Enter recovery key** → paste the 48-digit BitLocker Recovery Password. For EFS recovery, double-click the backed-up `.pfx` to re-import the private key into `certmgr.msc` (*Current User → Personal*).
> - **🌐 Mode B (WAC Web Fix)**: Open WAC → **Events** → `Microsoft-Windows-BitLocker/BitLocker Management` to verify the Protector ID, then unlock `E:` via WAC **PowerShell**.
> - **⚡ Mode C (PowerShell / CLI Fix)**:
>   ```powershell
>   # Unlock a locked BitLocker data volume using its 48-digit Recovery Password:
>   Unlock-BitLocker -MountPoint 'E:' -RecoveryPassword 'XXXXXX-XXXXXX-XXXXXX-XXXXXX-XXXXXX-XXXXXX-XXXXXX-XXXXXX'
>
>   # Audit full encryption percentage, cipher algorithm (XtsAes256), and protectors:
>   manage-bde.exe -status E:
>   ```

---

## 🧪 Sub-Module 02.5: Hands-On Mission Verification Lab

Run this Tri-Mode inspection across your fleet to confirm every Mission 02 management capability is operational before promoting our Active Directory forest in **Mission 03**.

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. Double-click **`Leonida.msc`** on your Desktop and verify *Computer Management*, *Certificates (Local Computer)*, *Event Viewer*, and *Windows Defender Firewall* load with zero snap-in errors.
2. Open File Explorer on `VC-FS01` → verify `E: (Raul_Vault)` displays the **gold/silver unlocked BitLocker drive icon** and `E:\Bautista_Blueprints\VaultPlan.txt` displays in **EFS green**.

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

1. Log into your **Windows Admin Center v2 Gateway** (`https://10.60.10.15` or `https://localhost:6516`).
2. Confirm `VC-DC01`, `VC-DC02-CORE`, and `VC-FS01` appear under **All connections** with tag `ViceCity-HQ` and open **`VC-FS01` → Roles & features** to verify **BitLocker Drive Encryption** status reads **`Installed`**.

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# Run on VC-FS01 in PowerShell 7 (pwsh.exe) to validate Features, SSH Shell, EFS, and BitLocker:
[PSCustomObject]@{
    PSVersion         = $PSVersionTable.PSVersion.ToString()
    BitLockerFeature  = (Get-WindowsFeature -Name BitLocker).Installed
    SshDefaultShell   = (Get-ItemProperty 'HKLM:\SOFTWARE\OpenSSH' -ErrorAction SilentlyContinue).DefaultShell
    VaultCipher       = (Get-BitLockerVolume -MountPoint 'E:').EncryptionMethod
    VaultStatus       = (Get-BitLockerVolume -MountPoint 'E:').VolumeStatus
    VaultEncryptedPct = (Get-BitLockerVolume -MountPoint 'E:').EncryptionPercentage
} | Format-List
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐)

> **🚨 Dispatch Alert:** *"`winget` throws `'Failed in attempting to update the source: winget (0x8a15000f)'` on a newly deployed Windows Server 2025 VM!"*
>
> - **Culprit & Event IDs**:
>   - **`AppXDeploymentServer/Operational` Event ID `404`**: Either `VC-DC01`'s DNS is already pointing solely to `10.60.10.10` *before* the DNS Server role is installed in Mission 03 (so `cdn.winget.microsoft.com` cannot resolve!), or the local CDN source cache needs a reset.
> - **🖥️ Mode A (Desktop GUI Fix)**: In `ncpa.cpl`, ensure temporary Alternate DNS `1.1.1.1` is present until Mission 03 promotes AD DNS (where root hints/forwarders take over!).
> - **🌐 Mode B (WAC Web Fix)**: Open WAC → **Networks** → verify outbound DNS resolution via `Resolve-DnsName cdn.winget.microsoft.com` in the **PowerShell** blade.
> - **⚡ Mode C (PowerShell / CLI Fix)**:
>   ```powershell
>   Resolve-DnsName -Name 'cdn.winget.microsoft.com'
>   winget source reset --force
>   winget source update
>   ```

---

## ✅ Mission 02 Readiness Checklist

- [x] Mastered **Roles vs. Role Services vs. Features** and installed **BitLocker Drive Encryption** across GUI, WAC, and `Install-WindowsFeature`.
- [x] Authored a custom **`Leonida.msc`** console, installed **PowerShell 7 (`pwsh`)** via native **`winget`**, and configured Ed25519 **OpenSSH (`sshd`)** admin keys.
- [x] Deployed **Windows Admin Center v2 (`VC-WAC01` / `:443`)**, installed core AD/DNS/DHCP extensions, and prepared **RBKCD** Kerberos SSO delegation.
- [x] Protected **Raul Bautista's** `E: [Raul_Vault]` with both **NTFS EFS** (with `.pfx` backup) and **`XTS-AES-256` BitLocker** (with 48-digit Recovery Password).

---

[![Previous Mission](../images/buttons/nav-prev.svg)](../01-getting-started-ws2025/README.md)&ensp;[![Vice City HQ](../images/buttons/nav-hq.svg)](../README.md)&ensp;[![Next Mission](../images/buttons/nav-next.svg)](../03-active-directory-syndicate/README.md)
