---
title: "Mission 05: Web (IIS), Hyper-V, Containers & Printing"
nav_order: 7
---

![Mission 05 Banner](../images/chapters/ch05-banner.svg)

# 🚀 Mission 05: Web (IIS), Hyper-V, Containers & Network Printing

> 🌴 **GTA VI Mission Briefing — Scaling *Only Raw Records* Production Workloads**
> * **Handlers:** **Dre'Quan Priest** (`d.priest` — CEO of *Only Raw Records*), **Real Dimez — Bae-Luxe & Roxy** (`baeluxe`, `roxy` — Viral Rap Duo), **Boobie Ike** (`b.ike` — *Jack of Hearts* Financier), & **Cal Hampton** (`c.hampton` — SOC Hardening)
> * **Tier & Estimated Time:** 🟢 **Tier 1 — Street Level (Beginner Section 5 — Final Tier 1 Milestone!)** • `80–95 Minutes`
> * **Target Lab Nodes:** `VC-WEB01` (`10.60.10.25` — Server Core IIS & Windows Containers), `PG-HV01` (`10.60.30.11` or Host Hyper-V — Virtualization), `VC-RDS01` (`10.60.10.30` — Enterprise Print Server), `VC-DC01` (`10.60.10.10` — DNS & GPO), & `VC-PAW01` (`10.60.10.50` — RSAT + WAC v2)
> * **Mission Objective:** With Active Directory, networking, and backups locked down, **Dre'Quan Priest** needs *Only Raw Records'* revenue-generating workloads online before tonight's album drop: an isolated **IIS 10 Web Portal** (`https://portal.onlyraw.vc`), a **Generation 2 Hyper-V render appliance** (`Studio-Render01`), a containerized beat-catalog microservice running on **Windows Server 2025 `nanoserver:ltsc2025`**, and a high-availability **2-Port Laser Printer Pool** auto-deployed via Group Policy to **`OU=OnlyRaw_Records`**.
> * **Official Authorities & Video Briefings:**
>   * 📘 [Microsoft Learn — IIS Web Server Overview on Windows Server](https://learn.microsoft.com/en-us/iis/get-started/introduction-to-iis/iis-web-server-overview)
>   * 📘 [Microsoft Learn — Hyper-V on Windows Server Overview](https://learn.microsoft.com/en-us/windows-server/virtualization/hyper-v/hyper-v-overview)
>   * 📘 [Microsoft Learn — Windows Containers Environment Setup (`containerd` & Docker)](https://learn.microsoft.com/en-us/virtualization/windowscontainers/quick-start/set-up-environment)
>   * 📘 [Microsoft Learn — Print and Document Services Reference](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/print-command-reference)
>   * 🎬 [Greene Tech WS 2025 Hands-On Training Playlist (Videos #02 Hyper-V, #06 DNS & #09 GPOs)](https://www.youtube.com/playlist?list=PLiJmqP3yqkxLvS5tlOtMQVQFbDQs7XlYT)
>   * 📋 Cross-References: [Tri-Mode Rosetta Stone](../appendices/tri-mode-rosetta-stone.md) • [Windows Admin Center v2 Guide](../appendices/wac-extensions-guide.md) • [GTA VI Lore & Directory Map](../appendices/gtavi-lore-directory-map.md)

---

## 🗺️ Mission Architecture: The *Only Raw Records* Application & Compute Stack

```mermaid
flowchart TB
    CLIENT["💻 OU=OnlyRaw_Records Clients\nd.priest • baeluxe • roxy"]
    DNS["🌐 VC-DC01 DNS & GPO\nportal.onlyraw.vc -> 10.60.10.25\nGPO-OnlyRaw-Printers"]

    subgraph WEB["⚡ VC-WEB01 (10.60.10.25 • Server Core)"]
        IIS["IIS 10 (HTTP.sys + W3SVC)\nAppPool: OnlyRawPool\nHTTPS :443 SNI portal.onlyraw.vc"]
        CTR["containerd / Docker Engine\nonlyraw-beats-api (:8080->:80)\nnanoserver:ltsc2025 (68 MB RAM)"]
    end

    subgraph HV["🏗️ PG-HV01 (10.60.30.11 • Hyper-V Host)"]
        VM1["Gen 2 VM: Studio-Render01\nUEFI Secure Boot + vTPM 2.0\nDynamic RAM 2-8 GB + Prod Checkpoints"]
    end

    subgraph PRT["🖨️ VC-RDS01 (10.60.10.30 • Print Server)"]
        POOL["Share: Crosstown-LaserPool\nTCP Port 1: 10.60.10.241\nTCP Port 2: 10.60.10.242"]
    end

    CLIENT -->|"DNS Lookup & GPO Sync"| DNS
    CLIENT -->|"HTTPS TCP/443"| IIS
    CLIENT -->|"REST API TCP/8080"| CTR
    CLIENT -->|"SMB/RPC Spool"| POOL
    VM1 -.->|"Internal/External vSwitch"| WEB
```

---

## 5.1 Web Server Hosting with IIS 10 (`portal.onlyraw.vc` on `VC-WEB01`)

**Internet Information Services (IIS) 10.0** on Windows Server 2025 pairs a kernel-mode request listener (**`HTTP.sys`**—which caches static responses directly in kernel RAM and supports **HTTP/3 over QUIC**) with isolated user-mode worker processes (**`w3wp.exe`**).

### Core IIS Architectural Building Blocks
* **Application Pools (`OnlyRawPool`):** Every website should run inside its own dedicated Application Pool under a virtual **`ApplicationPoolIdentity`** (`IIS AppPool\OnlyRawPool`). If one web app leaks memory or crashes, other sites on `VC-WEB01` keep running untouched!
* **Bindings, Host Headers & SNI:** By binding **Host Header** `portal.onlyraw.vc` (with **Server Name Indication — SNI** enabled on `TCP/443`), a single IPv4 address (`10.60.10.25`) can securely host dozens of distinct HTTPS web portals.

### Hands-On: Deploy IIS 10, Configure `OnlyRawPool` & Launch `https://portal.onlyraw.vc`

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

![Desktop GUI](../images/screenshots/ch05/desktop.svg)

1. **Install IIS + Remote Management:**
   * If **`VC-WEB01`** (`10.60.10.25`) runs Desktop Experience (or from **Server Manager** on `VC-PAW01`/`VC-DC01` targeting `VC-WEB01`), click **Manage → Add Roles and Features → Target: `VC-WEB01`**.
   * Check **Web Server (IIS)**. Under **Role Services → Management Tools**, also check **Management Service** (`WMSVC`) so RSAT `inetmgr` can connect remotely to headless Server Core nodes → **Install**.
2. **Create DNS Split-Brain Record (`portal.onlyraw.vc`):**
   * Open **DNS Manager (`dnsmgmt.msc`)** on `VC-DC01` → right-click **Forward Lookup Zones → New Zone** → Primary AD-Integrated Zone **`onlyraw.vc`**.
   * Inside `onlyraw.vc`, right-click → **New Host (A or AAAA)...** → Name: `portal`, IP: **`10.60.10.25`** → **Add Host**.
3. **Create Isolated App Pool & Site in IIS Manager (`inetmgr`):**
   * Launch **Internet Information Services (IIS) Manager** (`inetmgr.exe`).
   * Right-click **Application Pools → Add Application Pool...**: Name **`OnlyRawPool`**, `.NET CLR version`: **No Managed Code** (for static/modern reverse-proxy apps) or `v4.0`, Pipeline: **Integrated** → **OK**.
   * Create folder `C:\inetpub\onlyraw` with a custom `index.html`, then right-click **Sites → Add Website...**:
     * **Site name:** `OnlyRawPortal` • **Application pool:** `OnlyRawPool`
     * **Physical path:** `C:\inetpub\onlyraw`
     * **Binding:** Type **`https`**, IP `10.60.10.25`, Port **`443`**, Host name **`portal.onlyraw.vc`**, check **Require Server Name Indication**, select your server TLS certificate (plus an HTTP `:80` redirect binding) → **OK**.

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

![WAC Web](../images/screenshots/ch05/wac.svg)

1. Browse to **`https://vc-wac01.ad.leonida.vc`** and select **`vc-dc01.ad.leonida.vc → DNS**:
   * Click **+ Create DNS zone** → Primary zone `onlyraw.vc` → open the zone and add an **A Record** `portal` pointing to `10.60.10.25`.
2. Switch to **`vc-web01.ad.leonida.vc`** (headless Server Core!) in WAC:
   * Open **Roles & features**, check **Web Server (IIS)** (including *Web Management Service* and *IIS Management Scripts and Tools*), and click **Install**.
   * Open **Certificates → Local Machine → Personal** to verify or import your TLS certificate for `portal.onlyraw.vc`.
   * Open **Files & file sharing → Files**, create `C:\inetpub\onlyraw`, and upload *Only Raw Records'* `index.html` landing page right from your browser.
   * Open WAC's **PowerShell** blade (or the **IIS** community extension) to bind `OnlyRawPortal` to `OnlyRawPool` on `TCP/443`, then verify port `443` is open under **Firewall → Incoming rules**!

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

![PowerShell CLI](../images/screenshots/ch05/cli.svg)

```powershell
# Step 1 (Run on VC-DC01): Publish Split-Brain DNS Zone & Host Record for portal.onlyraw.vc
if (-not (Get-DnsServerZone -Name 'onlyraw.vc' -ErrorAction SilentlyContinue)) {
    Add-DnsServerPrimaryZone -Name 'onlyraw.vc' -ReplicationScope 'Domain'
}
Add-DnsServerResourceRecordA -ZoneName 'onlyraw.vc' -Name 'portal' -IPv4Address '10.60.10.25' -TimeToLive 00:05:00

# Step 2 (Run on VC-WEB01): Install IIS, isolate AppPool, and bind HTTP + SNI HTTPS!
Install-WindowsFeature -Name Web-Server, Web-Mgmt-Service, Web-Scripting-Tools -IncludeManagementTools
Import-Module WebAdministration

# Create web root & neon Only Raw Records landing page
New-Item -Path 'C:\inetpub\onlyraw' -ItemType Directory -Force | Out-Null
@'
<!DOCTYPE html>
<html><body style="background:#0d0b1e;color:#00e5ff;font-family:sans-serif;text-align:center;padding:4rem;">
  <h1 style="color:#ff2d95;">🎙️ ONLY RAW RECORDS — ARTIST PORTAL</h1>
  <p>Executive Producer: Dre'Quan Priest | Featured Drop: Real Dimez (Bae-Luxe & Roxy)</p>
</body></html>
'@ | Set-Content -Path 'C:\inetpub\onlyraw\index.html' -Encoding UTF8

# Create isolated Application Pool running as virtual ApplicationPoolIdentity
New-WebAppPool -Name 'OnlyRawPool'
Set-ItemProperty -Path 'IIS:\AppPools\OnlyRawPool' -Name 'managedRuntimeVersion' -Value ''

# Create Website bound to Host Header portal.onlyraw.vc on HTTP/80 + SNI HTTPS/443
New-Website -Name 'OnlyRawPortal' -Port 80 -HostHeader 'portal.onlyraw.vc' `
    -PhysicalPath 'C:\inetpub\onlyraw' -ApplicationPool 'OnlyRawPool' -Force

$Cert = New-SelfSignedCertificate -DnsName 'portal.onlyraw.vc','vc-web01.ad.leonida.vc' `
    -CertStoreLocation 'Cert:\LocalMachine\My'
New-WebBinding -Name 'OnlyRawPortal' -Protocol 'https' -Port 443 -HostHeader 'portal.onlyraw.vc' -SslFlags 1
$Binding = Get-WebBinding -Name 'OnlyRawPortal' -Protocol 'https'
$Binding.AddSslCertificate($Cert.Thumbprint, 'my')

# Verify HTTP 200 OK response locally
Invoke-WebRequest -Uri 'http://portal.onlyraw.vc' -UseBasicParsing | Select-Object StatusCode, StatusDescription
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module 5.1 Troubleshooting (Wanted Level ⭐⭐)

> **🚨 Incident Report:** Artists browsing `https://portal.onlyraw.vc` hit **`HTTP Error 503. The service is unavailable`** or **`HTTP Error 401.3 — Unauthorized due to ACL on resource`**. Cal Hampton checks `VC-WEB01`'s **System** log and finds **`Microsoft-Windows-WAS` Event ID `5002`** (`Application pool 'OnlyRawPool' is being automatically disabled due to a series of failures in the process(es) serving that application pool`).
>
> * **🖥️ Desktop GUI Fix:**
>   1. **For `503` (`Event 5002`):** A junior admin changed `OnlyRawPool`'s identity to a custom AD user whose password expired, tripping IIS **Rapid-Fail Protection** (5 crashes in 5 minutes stops the pool). In `inetmgr` → **Application Pools → `OnlyRawPool` → Advanced Settings → Identity**, switch back to **`ApplicationPoolIdentity`** (or a WS 2025 **dMSA** in Mission 08!) and click **Start**.
>   2. **For `401.3`:** Right-click `C:\inetpub\onlyraw` → **Properties → Security → Edit → Add** → enter **`IIS AppPool\OnlyRawPool`** (or `IIS_IUSRS`) with **Read & execute** permissions!
> * **🌐 WAC Web Fix:** In WAC on `vc-web01.ad.leonida.vc`, open **Events → System** to confirm `WAS` Event ID `5002` / `5021`, ensure **World Wide Web Publishing Service (`W3SVC`)** is Running under **Services**, and fix folder ACLs or restart the App Pool via WAC **PowerShell**.
> * **⚡ PowerShell Fix:** Grant least-privilege NTFS read rights to the virtual `IIS AppPool\OnlyRawPool` SID and restart the stopped pool:
>   ```powershell
>   icacls.exe 'C:\inetpub\onlyraw' /grant 'IIS AppPool\OnlyRawPool:(OI)(CI)(RX)' /T
>   Restart-WebAppPool -Name 'OnlyRawPool'
>   Get-WebAppPoolState -Name 'OnlyRawPool'
>   ```

---

## 5.2 Hyper-V Virtual Machine Management on Windows Server 2025

Before *Real Dimez* drops a new music video, Dre'Quan needs an isolated render appliance (**`Studio-Render01`**) running inside **Hyper-V** on **`PG-HV01`** (or via Nested Virtualization on your lab server). Windows Server 2025 pushes Hyper-V scalability to massive new ceilings (up to **240 TB host RAM**, **2,048 logical processors**, and **GPU Partitioning / GPU-P** live migration) while preserving clean administration across all three modes.

### Critical Hyper-V Engineering Decisions

| Design Choice | Option A | Option B (Recommended for WS 2025) | Why It Matters in Production |
| :--- | :--- | :--- | :--- |
| **VM Generation** | **Generation 1** (Legacy BIOS, IDE boot, synthetic/emulated NICs) | **Generation 2** (UEFI, **Secure Boot**, **vTPM 2.0**, SCSI boot) | Gen 2 is **mandatory** for BitLocker vTPM, Secured-Core Server, and Credential Guard! |
| **Virtual Switch** | **Private / Internal** (VM-only or VM ↔ Host NAT) | **External** (Bridged to physical NIC / VLAN trunk) | Use `Internal` + WinNAT for isolated render sandboxes; `External`/SET for datacenter VLANs. |
| **Memory Allocation** | **Static RAM** (Fixed reservation—best for SQL/Exchange/DCs) | **Dynamic Memory** (`Startup`, `Min`, `Max` + Buffer %) | Reclaims idle RAM across dense render/dev guests automatically via `dmvsc` ballooning. |
| **Checkpoint Mode** | **Standard Checkpoints** (Captures live RAM + CPU registers) | **Production Checkpoints** (Guest VSS-consistent disk backup, no RAM snapshot) | **Never** revert a Standard Checkpoint on an Active Directory DC (causes USN Rollback!); always use **Production Checkpoints**! |

### Hands-On: Provision Gen 2 VM `Studio-Render01` with Dynamic Memory & Production Checkpoints

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. Install the **Hyper-V** role via **Server Manager → Add Roles and Features** (requires hardware SLAT/VT-x/AMD-V, or nested virtualization enabled on your host for that VM!) and reboot.
2. Open **Hyper-V Manager** (`virtmgmt.msc`).
3. **Create an Isolated Studio Virtual Switch:**
   * Click **Virtual Switch Manager...** in the Actions pane → select **Internal** → click **Create Virtual Switch**.
   * Name it **`OnlyRaw-Studio-Internal`** → click **OK**.
4. **Build Generation 2 VM `Studio-Render01`:**
   * Click **New → Virtual Machine...** → Name: **`Studio-Render01`** → Store in `D:\HyperV` (or `C:\HyperV`) → **Next**.
   * Select **Generation 2** → **Next**.
   * **Startup memory:** `4096` MB, check **Use Dynamic Memory for this virtual machine** → **Next**.
   * **Connection:** `OnlyRaw-Studio-Internal` → **Next**.
   * **Create a virtual hard disk:** `60` GB dynamically expanding `.vhdx` → **Finish**.
5. **Harden UEFI, vTPM & Production Checkpoints:**
   * Right-click **`Studio-Render01` → Settings...**:
     * **Security:** Verify **Enable Secure Boot** (`Microsoft Windows` template) and check **Enable Trusted Platform Module**.
     * **Memory:** Set **Minimum RAM** `2048` MB, **Maximum RAM** `8192` MB, Memory buffer `20%`.
     * **Checkpoints:** Select **Production checkpoints** (uncheck *"Create standard checkpoints if it's not possible..."* for strict AD/database workloads!) → **OK**.
   * Right-click **`Studio-Render01` → Checkpoint** to capture baseline `Clean-PreRender-Baseline`.

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

1. In Windows Admin Center (`https://vc-wac01.ad.leonida.vc`), connect to **`pg-hv01.ad.leonida.vc`** (headless Server Core Hyper-V host!).
2. Click **Virtual switches** in the left menu → **+ New**:
   * Name: **`OnlyRaw-Studio-Internal`**, Switch type: **Internal** → **Save**.
3. Click **Virtual machines** in the left menu → open the **Inventory** tab → click **+ Add → New**:
   * **Name:** `Studio-Render01` • **Generation:** **Generation 2 (Recommended)**
   * **Virtual processors:** `2` (check **Enable nested virtualization** if testing nested labs!)
   * **Memory:** Startup `4 GB`, check **Use dynamic memory** (`Min: 2 GB`, `Max: 8 GB`)
   * **Network adapter:** `OnlyRaw-Studio-Internal` • **Storage:** Create new empty virtual hard disk (`60 GB`) → **Create**.
4. Select **`Studio-Render01`** → click **Manage → Settings → Security** to enable **Secure Boot + Encryption Support (vTPM)**, and click **More → Create checkpoint** right from your browser!

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# Note: If running inside a lab VM (e.g., PG-HV01), first enable Nested Virtualization ON YOUR PHYSICAL HOST while PG-HV01 is Off:
# Set-VMProcessor -VMName 'PG-HV01' -ExposeVirtualizationExtensions $true

# Run on PG-HV01 (Hyper-V Host):
# 1. Install Hyper-V role & management PowerShell module (reboots once if newly added)
Install-WindowsFeature -Name Hyper-V -IncludeManagementTools
# Restart-Computer -Force

# 2. Create Internal Virtual Switch & Provision Generation 2 VM Studio-Render01
New-Item -Path 'C:\HyperV\VMs' -ItemType Directory -Force | Out-Null
if (-not (Get-VMSwitch -Name 'OnlyRaw-Studio-Internal' -ErrorAction SilentlyContinue)) {
    New-VMSwitch -Name 'OnlyRaw-Studio-Internal' -SwitchType Internal
}

New-VM -Name 'Studio-Render01' `
    -Generation 2 `
    -MemoryStartupBytes 4GB `
    -NewVHDPath 'C:\HyperV\VMs\Studio-Render01.vhdx' `
    -NewVHDSizeBytes 60GB `
    -SwitchName 'OnlyRaw-Studio-Internal' `
    -Path 'C:\HyperV\VMs'

# 3. Configure 2 vCPUs, Dynamic Memory (2 GB - 8 GB), Secure Boot, vTPM 2.0 & Production Checkpoints
Set-VMProcessor -VMName 'Studio-Render01' -Count 2
Set-VMMemory -VMName 'Studio-Render01' -DynamicMemoryEnabled $true -MinimumBytes 2GB -MaximumBytes 8GB -Buffer 20
Set-VMFirmware -VMName 'Studio-Render01' -EnableSecureBoot On -SecureBootTemplate 'MicrosoftWindows'
Enable-VMTPM -VMName 'Studio-Render01'
Set-VM -Name 'Studio-Render01' -CheckpointType ProductionOnly -AutomaticCheckpointsEnabled $false

# 4. Capture baseline checkpoint & verify configuration summary
Checkpoint-VM -Name 'Studio-Render01' -SnapshotName 'Clean-PreRender-Baseline'
Get-VM -Name 'Studio-Render01' | Select-Object Name, Generation, State, DynamicMemoryEnabled, CheckpointType
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module 5.2 Troubleshooting (Wanted Level ⭐⭐⭐)

> **🚨 Incident Report:** Two Hyper-V errors block Dre'Quan's render launch: (1) starting `Studio-Render01` inside a lab Hyper-V host fails with **`Virtual machine 'Studio-Render01' could not be started because the hypervisor is not running`** (`Microsoft-Windows-Hyper-V-VMMS-Admin` **Event ID `14098`** & `Hyper-V-Hypervisor` **Event ID `41`**), or (2) booting an Ubuntu Linux FFmpeg render ISO inside Gen 2 fails UEFI Secure Boot with **`The image's hash and certificate are not allowed (DB)`**!
>
> * **🖥️ Desktop GUI Fix:**
>   1. **For Hypervisor Not Running (`Event 14098`):** Enable Intel VT-x / AMD-V in physical BIOS (or shut down the nested Hyper-V VM on your outer host and enable nested virtualization).
>   2. **For Linux Gen 2 Secure Boot Failure:** Do **not** disable Secure Boot! Instead, open `virtmgmt.msc` → right-click **`Studio-Render01` → Settings → Security**, keep **Enable Secure Boot** checked, and change **Template** from `Microsoft Windows` to **`Microsoft UEFI Certificate Authority`**!
> * **🌐 WAC Web Fix:** In WAC on `pg-hv01.ad.leonida.vc`, open **Events → Microsoft-Windows-Hyper-V-VMMS/Admin** to confirm Event `14098`, or open **Virtual machines → `Studio-Render01` → Settings → Security** to switch the Secure Boot template in one click.
> * **⚡ PowerShell Fix:** Verify hypervisor launch flag in BCD and switch Secure Boot to the cross-platform Microsoft UEFI CA template:
>   ```powershell
>   bcdedit.exe /enum | Select-String 'hypervisorlaunchtype'
>   # If Off, re-enable and reboot: bcdedit /set hypervisorlaunchtype auto
>   Set-VMFirmware -VMName 'Studio-Render01' -EnableSecureBoot On -SecureBootTemplate 'MicrosoftUEFICertificateAuthority'
>   ```

---

## 5.3 Windows Containers on Windows Server 2025 (`containerd` & Docker)

Spinning up a 4 GB full virtual machine just to run *Only Raw Records'* lightweight beat-licensing REST API (`onlyraw-beats-api`) wastes RAM and takes minutes to patch. **Windows Containers** on **`VC-WEB01`** share the Windows Server 2025 kernel via **Process Isolation** (or wrap inside a featherweight VM boundary via **Hyper-V Isolation**), booting in **under 1 second** while consuming just `~68 MB` of RAM!

### Choosing Your Windows Server 2025 Base Container Image (`ltsc2025`)

| Official MCR Base Image | Compressed Size | What's Inside & Ideal *Only Raw Records* Workload |
| :--- | :---: | :--- |
| **`mcr.microsoft.com/windows/nanoserver:ltsc2025`** | **`~110 MB`** | Ultra-minimal, non-admin default (`ContainerUser`), zero PowerShell/WMI bloat. **Best for .NET 8+, Go, Rust, & cloud-native microservices!** |
| **`mcr.microsoft.com/windows/servercore:ltsc2025`** | **`~1.6 GB`** *(~40% smaller vs 2022!)* | Traditional Win32 APIs, IIS, PowerShell, & .NET Framework 4.8. **Best for lifting & shifting existing enterprise Windows apps.** |
| **`mcr.microsoft.com/windows/server:ltsc2025`** | **`~3.4 GB`** | Full Win32 + DirectX / GPU acceleration APIs. **Best for headless media transcoding & AI inference pipelines.** |

### Hands-On: Enable Windows Containers & Launch `onlyraw-beats-api` on `VC-WEB01`

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. Open **Server Manager** (on `VC-PAW01` targeting `VC-WEB01`, or locally on a Desktop Experience lab node) → **Manage → Add Roles and Features**.
2. Advance to **Features**, check **Containers**, click **Install**, and restart **`VC-WEB01`** when prompted.
3. Open **Windows Defender Firewall with Advanced Security (`wf.msc`)** connected to `VC-WEB01`:
   * Click **Inbound Rules → New Rule... → Port → TCP → Specific local ports: `8080`** → **Allow the connection** → Profile: **Domain, Private** → Name: **`OnlyRaw Container Beats API (TCP 8080)`** → **Finish**.
4. 💡 **Architectural Note:** Microsoft intentionally never shipped a legacy `.msc` MMC snap-in for container lifecycle orchestration—instead, Microsoft's official visual GUI for Windows Containers is the **Windows Admin Center Containers extension (Mode B)** paired with `docker` / `nerdctl` CLI (**Mode C**)!

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

1. In Windows Admin Center (`https://vc-wac01.ad.leonida.vc`), click the **Settings (⚙️)** gear in the top-right corner → **Extensions**.
2. Under **Available extensions**, search for **`Containers`**, select it, and click **Install** (WAC reloads automatically in ~10 seconds).
3. Connect to **`vc-web01.ad.leonida.vc`** and click **Containers** in the left tool menu:
   * If `containerd` / Docker is not yet configured on `VC-WEB01`, WAC displays a **1-click Install / Setup Container Host** banner—click it to bootstrap the runtime and reboot automatically!
4. Once online, explore the four WAC **Containers** tabs:
   * **Overview:** Confirm engine status (`Running`), OS architecture (`windows/amd64`), and active container counts.
   * **Images → + Pull:** Registry: *Microsoft Container Registry (MCR)*, Image: `windows/nanoserver`, Tag: `ltsc2025` → **Pull**.
   * **Containers:** Select running container **`onlyraw-beats-api`**, stream live **`stdout` Logs**, inspect mapped port `8080:80` under **Details**, or click **Events** to audit lifecycle starts/stops!

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# Run in an elevated PowerShell session on VC-WEB01 (Internet access required to pull from mcr.microsoft.com)
# 1. Install the official Microsoft Moby/Docker Engine + Containers feature on Windows Server 2025
Invoke-WebRequest -UseBasicParsing 'https://raw.githubusercontent.com/microsoft/Windows-Containers/Main/helpful_tools/Install-DockerCE/install-docker-ce.ps1' -OutFile "$env:TEMP\install-docker-ce.ps1"
& "$env:TEMP\install-docker-ce.ps1"
# Note: Script automatically enables the Containers feature, reboots once if needed, and starts dockerd!

# 2. Verify container runtime & pull ultra-lightweight Windows Server 2025 Nano Server image
docker version
docker pull mcr.microsoft.com/windows/nanoserver:ltsc2025

# 3. Launch 'onlyraw-beats-api' microservice container & open firewall TCP/8080
# (Demonstrates background process-isolated container running on WS 2025 kernel)
docker run -d --name onlyraw-beats-api `
    --restart unless-stopped `
    -p 8080:80 `
    mcr.microsoft.com/windows/nanoserver:ltsc2025 `
    cmd /c "echo OnlyRaw Beats Catalog Microservice Online & ping -t 127.0.0.1 > nul"

New-NetFirewallRule -DisplayName 'Allow OnlyRaw Container API (TCP 8080)' `
    -Direction Inbound -Protocol TCP -LocalPort 8080 -Profile Domain,Private -Action Allow

# 4. Inspect running containers, resource footprint, and live logs
docker ps
docker logs onlyraw-beats-api
docker stats --no-stream onlyraw-beats-api
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module 5.3 Troubleshooting (Wanted Level ⭐⭐⭐)

> **🚨 Incident Report:** Running `docker run` on `VC-WEB01` explodes immediately with **`hcs::System::CreateProcess ... The container operating system does not match the host operating system (0xc0370101)`** (`Microsoft-Windows-Hyper-V-Compute-Operational` **Event ID `10102` / `12010`**), OR `onlyraw-beats-api` starts cleanly on `-p 8080:80` yet testing from inside `VC-WEB01` via `curl http://10.60.10.25:8080` times out while remote workstations connect fine!
>
> * **🖥️ Desktop GUI Fix:** Check host OS build via `winver.exe` (`Build 26100` = Windows Server 2025 `ltsc2025`). While WS 2025 expands backward/forward ABI portability, older `ltsc2019` process-isolated images can still fail kernel syscall matching unless run with Hyper-V isolation (`--isolation=hyperv`) or rebuilt on `:ltsc2025`.
> * **🌐 WAC Web Fix:** In WAC on `vc-web01.ad.leonida.vc`, open **Containers → Images** to verify the pulled tag is **`ltsc2025`** (not a stale `1809` tag), and inspect **Networks** / **Events → Hyper-V-Compute** for `WinNAT` subnet collisions.
> * **⚡ PowerShell Fix:** Run legacy container tags with `--isolation=hyperv` if needed, and when testing a mapped `WinNAT` container port *locally* from the container host itself, query the container's internal NAT IP rather than host external IP (classic `WinNAT` loopback behavior):
>   ```powershell
>   $ContainerIP = docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' onlyraw-beats-api
>   Write-Host "Container Internal NAT IP: $ContainerIP"
>   Get-NetNat
>   ```

---

## 5.4 Enterprise Network Printing, Printer Pooling & GPO Deployment (`VC-RDS01`)

When *Only Raw Records'* legal department prints 400-page artist distribution contracts on Crosstown Boulevard, a paper jam or empty toner cartridge on one printer cannot stall Boobie Ike and Dre'Quan Priest's signing table.

By deploying **Print and Document Services (`Print-Server`)** on **`VC-RDS01` (`10.60.10.30`)**—never on a Domain Controller!—we configure:
1. **Printer Pooling (`Crosstown-LaserPool`):** One logical shared queue bound to **two physical TCP/IP printer ports** (`10.60.10.241` and `10.60.10.242` using identical PCL6 drivers, placed physically side-by-side). If Printer 1 is busy or jammed, Windows automatically routes the next job to Printer 2!
2. **Zero-Touch GPO Deployment:** Automatically maps `\\VC-RDS01\Crosstown-LaserPool` to every user and workstation inside **`OU=OnlyRaw_Records`**.

> 🛡️ **Cal Hampton Security Mandate (Post-*PrintNightmare* Hardening):** The **`Print Spooler` (`Spooler`)** service runs as `SYSTEM` and historically enabled privilege-escalation/remote-code attacks (`CVE-2021-34527`) against Domain Controllers. Always **stop and disable `Spooler` on every Domain Controller (`VC-DC01`, `VC-DC02-CORE`, `KEYS-RODC01`)**, dedicating printing strictly to member print server **`VC-RDS01`** with Type-4 package-aware drivers!

### Hands-On: Build 2-Port `Crosstown-LaserPool` on `VC-RDS01` & Push via GPO

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. On **`VC-RDS01`** (`10.60.10.30`), open **Server Manager → Manage → Add Roles and Features**, check **Print and Document Services**, confirm **Print Server** role service is checked, and click **Install**.
2. Open **Print Management** (`Tools → Print Management`, or `Win + R` → `printmanagement.msc`) and expand **`Print Servers → VC-RDS01 (local)`**:
   * **Add Second Pool Port First:** Right-click **Ports → Add Port... → Standard TCP/IP Port → New Port...** → enter IP **`10.60.10.242`** (Port name `IP_10.60.10.242`) → select *Generic Network Card* (if simulated offline in lab) → **Finish → Close**.
   * **Create Primary Printer & Enable Pooling:** Right-click **Printers → Add Printer... → Add a TCP/IP or Web Services Printer by IP address** → Type: `TCP/IP Device`, IP: **`10.60.10.241`** (*Generic Network Card*) → Select **Install a new driver → Microsoft → Microsoft PCL6 Class Driver** → Printer name & Share name: **`Crosstown-LaserPool`**, check **List in directory** → **Next → Finish**.
   * Right-click **`Crosstown-LaserPool` → Properties → Ports** tab → check **Enable printer pooling** at the bottom, and check **both** `IP_10.60.10.241` and `IP_10.60.10.242` → **Apply → OK**!
3. **Auto-Deploy to `OU=OnlyRaw_Records` via Group Policy:**
   * Open `gpmc.msc` (on `VC-PAW01` or `VC-DC01`), right-click **`OU=OnlyRaw_Records`** (under `OU=ViceCity`), click **Create a GPO in this domain, and Link it here...**, and name it **`GPO-OnlyRaw-Printers`**.
   * Back in **`printmanagement.msc`**, right-click **`Crosstown-LaserPool` → Deploy with Group Policy...**:
     * Click **Browse...** → select **`GPO-OnlyRaw-Printers`** → **OK**.
     * Check **The users that this GPO applies to (per user)** → click **Add** → click **OK**!

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

1. **Harden Domain Controllers First:** In WAC (`https://vc-wac01.ad.leonida.vc`), connect to **`vc-dc01.ad.leonida.vc`** (and **`vc-dc02-core.ad.leonida.vc`**) → open **Services** → select **`Spooler` (Print Spooler)** → click **Stop**, then click **Settings → Startup mode: Disabled → Save**!
2. Connect to **`vc-rds01.ad.leonida.vc`** in WAC:
   * Open **Roles & features**, check **Print and Document Services → Print Server**, and click **Install**.
   * ⚠️ **WAC Gap Callout:** WAC v2 does not include a graphical Print Queue / Printer Pool editor. Manage ports and pooling either from RSAT `printmanagement.msc` (Mode A) or by executing the `PrintManagement` cmdlets inside WAC's browser **PowerShell** blade (Mode C), and monitor `Spooler` health + `Microsoft-Windows-PrintService/Admin` logs directly in WAC **Services** and **Events**!

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# Step 1 (Run on VC-DC01 & VC-DC02-CORE): Enforce Zero-Trust PrintNightmare Hardening on all DCs!
Invoke-Command -ComputerName 'VC-DC01','VC-DC02-CORE' -ScriptBlock {
    Stop-Service -Name Spooler -Force -ErrorAction SilentlyContinue
    Set-Service -Name Spooler -StartupType Disabled
}

# Step 2 (Run on VC-RDS01): Install Print Server & Configure 2-Port High-Availability Printer Pool
Install-WindowsFeature -Name Print-Server -IncludeManagementTools
Import-Module PrintManagement

# Install inbox Type-4 package-aware Microsoft PCL6 Class Driver & two TCP/IP pool ports
Add-PrinterDriver -Name 'Microsoft PCL6 Class Driver'
Add-PrinterPort -Name 'IP_10.60.10.241' -PrinterHostAddress '10.60.10.241'
Add-PrinterPort -Name 'IP_10.60.10.242' -PrinterHostAddress '10.60.10.242'

# Create shared, AD-published Printer Pool spanning BOTH physical TCP/IP ports!
Add-Printer -Name 'Crosstown-LaserPool' `
    -DriverName 'Microsoft PCL6 Class Driver' `
    -PortName 'IP_10.60.10.241,IP_10.60.10.242' `
    -Location 'Vice City - Crosstown Studio Floor 2' `
    -Shared `
    -ShareName 'Crosstown-LaserPool' `
    -Published

# Verify Printer Pool configuration & active queue status
Get-Printer -Name 'Crosstown-LaserPool' | Select-Object Name, DriverName, PortName, Shared, Published, PrinterStatus

# Step 3 (Run on VC-DC01 / VC-PAW01): Create GPO linked to OU=OnlyRaw_Records
New-GPO -Name 'GPO-OnlyRaw-Printers' -ErrorAction SilentlyContinue |
    New-GPLink -Target 'OU=OnlyRaw_Records,OU=ViceCity,DC=ad,DC=leonida,DC=vc' -ErrorAction SilentlyContinue
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module 5.4 Troubleshooting (Wanted Level ⭐⭐)

> **🚨 Incident Report:** Two printing emergencies strike *Only Raw Records*: (1) a corrupt 350 MB album-artwork PDF hangs in `Deleting - Printing` forever, jamming the spooler queue on `VC-RDS01`, and (2) Windows 11 studio PCs in `OU=OnlyRaw_Records` fail to connect to `\\VC-RDS01\Crosstown-LaserPool` with **`Operation failed with error 0x0000011b` or `0x00000709`** (`Microsoft-Windows-PrintService/Admin` **Event ID `372` / `808` / `600`**)!
>
> * **🖥️ Desktop GUI Fix:**
>   1. **Clear Hung Spool Job:** Stop **Print Spooler** in `services.msc`, delete orphaned `.SPL` and `.SHD` files inside `C:\Windows\System32\spool\PRINTERS`, and start **Print Spooler**.
>   2. **Fix Post-PrintNightmare GPO Driver Trust (`Event 808` / `0x11b`):** Ensure both `VC-RDS01` and Windows 11 clients are patched to matching RPC AuthnLevelPrivacy levels, use **Type-4 (`v4`) package-aware drivers** (like `Microsoft PCL6 Class Driver`), and in `gpmc.msc` (`GPO-OnlyRaw-Printers → Computer Config → Policies → Admin Templates → Printers → Point and Print Restrictions`), restrict approved driver installation strictly to **`vc-rds01.ad.leonida.vc`**!
> * **🌐 WAC Web Fix:** On `vc-rds01.ad.leonida.vc` in WAC, stop **`Spooler`** under **Services**, purge stuck `.SPL`/`.SHD` files in **Files → `C:\Windows\System32\spool\PRINTERS`**, and click **Start** on `Spooler`.
> * **⚡ PowerShell Fix:** Flush a hung print spooler queue cleanly in 3 lines:
>   ```powershell
>   Stop-Service -Name Spooler -Force
>   Remove-Item -Path 'C:\Windows\System32\spool\PRINTERS\*' -Force -ErrorAction SilentlyContinue
>   Start-Service -Name Spooler
>   ```

---

## 5.5 Hands-On Mission Verification & Tier 1 Graduation Checklist

Congratulations—completing Mission 05 graduates you from **🟢 Tier 1: Street Level (Core Windows Server 2025 Administration)** into **🟡 Tier 2: Syndicate Boss**! Run this verification audit across your workload nodes before heading south to the Leonida Keys in Mission 06:

```powershell
# Mission 05 Workload Verification Scorecard
Write-Host "=== 1. VC-WEB01: IIS & Windows Containers Check ===" -ForegroundColor Cyan
Invoke-Command -ComputerName 'VC-WEB01' -ScriptBlock {
    [PSCustomObject]@{
        IIS_Running       = (Get-Service W3SVC -ErrorAction SilentlyContinue).Status -eq 'Running'
        OnlyRawPool_State = (Get-WebAppPoolState -Name 'OnlyRawPool' -ErrorAction SilentlyContinue).Value
        Docker_Active     = (Get-Service docker -ErrorAction SilentlyContinue).Status -eq 'Running'
    }
}

Write-Host "=== 2. VC-RDS01 & VC-DC01: Printer Pool & DC Spooler Hardening ===" -ForegroundColor Cyan
[PSCustomObject]@{
    DC01_SpoolerDisabled = (Get-Service -ComputerName 'VC-DC01' -Name Spooler).Status -eq 'Stopped'
    LaserPool_Ports      = (Get-Printer -ComputerName 'VC-RDS01' -Name 'Crosstown-LaserPool' -ErrorAction SilentlyContinue).PortName
}
```

| # | Syndicate Operational Verification Gate | Target Node | Status |
| :---: | :--- | :---: | :---: |
| **1** | Split-brain DNS `portal.onlyraw.vc` resolves to `10.60.10.25` & IIS `OnlyRawPortal` serves `HTTP 200 OK` under `OnlyRawPool` | `VC-DC01` / `VC-WEB01` | ⬜ |
| **2** | Generation 2 VM `Studio-Render01` configured with Secure Boot, vTPM 2.0, Dynamic Memory (`2–8 GB`), & Production Checkpoints | `PG-HV01` | ⬜ |
| **3** | `containerd` / Docker Engine running `onlyraw-beats-api` on `mcr.microsoft.com/windows/nanoserver:ltsc2025` (`:8080`) | `VC-WEB01` / `VC-WAC01` | ⬜ |
| **4** | `Print Spooler` disabled on all DCs & 2-port `Crosstown-LaserPool` deployed via `GPO-OnlyRaw-Printers` to `OU=OnlyRaw_Records` | `VC-RDS01` / `VC-DC01` | ⬜ |

---

[![Previous Mission](../images/buttons/nav-prev.svg)](../04-monitoring-and-maintenance/README.md)&ensp;[![Vice City HQ](../images/buttons/nav-hq.svg)](../README.md)&ensp;[![Next Mission](../images/buttons/nav-next.svg)](../06-advanced-ad-sites-fsmo-time/README.md)
