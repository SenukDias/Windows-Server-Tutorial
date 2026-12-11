---
title: "Mission 00: Leonida Lab Architecture & Golden Images"
nav_order: 2
---

# 🌴 Mission 00: Welcome to Leonida — Lab Architecture & Golden Images

![Mission 00 Banner](../images/chapters/ch00-banner.svg)

> **🎙️ Vice City Briefing — Jack of Hearts Penthouse (`10.60.10.0/24`)**
>
> *"Listen up. **Boobie Ike** owns half the commercial real estate on Ocean Beach, **Dre'Quan Priest** has **Real Dimez** (**Bae-Luxe** and **Roxy**) dropping uncompressed 8K studio masters at **Only Raw Records** every night, and **Raul Bautista** won't move a single vault ledger until every server runs hardware-backed encryption. Right now? Their whole operation is held together with consumer routers and sticky notes.*
>
> *Before **Jason Duval** and I promote a single Domain Controller for `ad.leonida.vc`, we build a clean, isolated virtualization range. You're going to engineer an internal NAT network (`10.60.10.1/24`), forge a Sysprepped Windows Server 2025 Golden Parent VHDX, and spin up Generation 2 vTPM 2.0 servers in under thirty seconds using differencing disks."*
> — **Lucia Caminos**, Lead Infrastructure Architect
>
> | Mission Metadata | Details |
> | :--- | :--- |
> | **Handlers** | Lucia Caminos, Jason Duval, Boobie Ike, Dre'Quan Priest, Real Dimez, Raul Bautista |
> | **Estimated Time** | `60–90 Minutes` *(one-time foundation for Missions `01`–`15`)* |
> | **Lab Targets** | Virtualization Host, `Leonida-Internal-vSwitch` (`10.60.10.1/24`), Golden Parent VHDXs, Base Gen 2 VM Fleet |
> | **Official Microsoft Learn** | [Hyper-V on Windows Server](https://learn.microsoft.com/en-us/windows-server/virtualization/hyper-v/hyper-v-overview) • [Sysprep (Generalize) a Windows Installation](https://learn.microsoft.com/en-us/windows-hardware/manufacture/desktop/sysprep--generalize--a-windows-installation) • [Windows Server 2025 Eval Center](https://www.microsoft.com/en-us/evalcenter/evaluate-windows-server-2025) |
> | **Video Lab Briefing** | [Greene Tech WS 2025 Hands-On Playlist (Videos #02 & #14)](https://www.youtube.com/playlist?list=PLiJmqP3yqkxLvS5tlOtMQVQFbDQs7XlYT) |

---

## 🏗️ Leonida Virtualization & Differencing Disk Topology

Instead of installing Windows Server 2025 from an ISO ten separate times (burning 200+ GB of NVMe storage and five hours of waiting), enterprise lab engineers use **Sysprep Golden Parent VHDXs** paired with **Differencing Child Disks** on an isolated **WinNAT Internal Switch**:

```mermaid
flowchart TB
    INET["🌐 Host Physical NIC / Internet\n(Wi-Fi or Ethernet — Protected from Lab DHCP!)"]
    NAT["🔀 WinNAT Router: Leonida-NAT\nSupernet 10.60.0.0/16"]
    VSW["🔌 Leonida-Internal-vSwitch\nHost Gateway IP: 10.60.10.1/24"]

    subgraph BASE["💿 Read-Only Sysprep Golden Parent Images"]
        G_GUI["WS2025-Desktop-Golden.vhdx\n(Datacenter Desktop Exp • IsReadOnly)"]
        G_CORE["WS2025-Core-Golden.vhdx\n(Datacenter Server Core • IsReadOnly)"]
        G_W11["Win11-24H2-Golden.vhdx\n(Win 11 Enterprise PAW • IsReadOnly)"]
    end

    subgraph FLEET["⚡ Generation 2 Differencing VMs (UEFI Secure Boot + vTPM 2.0)"]
        DC1["VC-DC01 (10.60.10.10)\nPrimary DC • Desktop Exp"]
        DC2["VC-DC02-CORE (10.60.10.11)\nReplica DC • Server Core"]
        WAC["VC-WAC01 (10.60.10.15)\nWAC v2 HTTPS Gateway"]
        FS1["VC-FS01 (10.60.10.20)\nOnly Raw File & BitLocker Vault"]
        PAW["VC-PAW01 (10.60.10.50)\nWin 11 Admin Workstation"]
    end

    INET <--> NAT
    NAT <--> VSW
    G_GUI -.->|"Delta Child VHDX"| DC1
    G_GUI -.->|"Delta Child VHDX"| FS1
    G_CORE -.->|"Delta Child VHDX"| DC2
    G_CORE -.->|"Delta Child VHDX"| WAC
    G_W11 -.->|"Delta Child VHDX"| PAW
    VSW --- DC1 & DC2 & WAC & FS1 & PAW
```

---

## 💻 Sub-Module 00.1: Lab Hardware Profiles & Hypervisor Activation

You can run **The Leonida Syndicate Lab** on a single Windows 11 Pro/Enterprise PC, a dedicated bare-metal Windows Server 2025 box, **VMware Workstation Pro**, **Proxmox VE**, or a single **Azure Nested Virtualization VM**. Pick the hardware tier matching your host RAM:

| Lab Profile | Host RAM | SSD Free Space | Simultaneous VMs | Recommended Topology |
| :--- | :---: | :---: | :---: | :--- |
| **🌴 Vice Starter** | **16 GB** | `60 GB` | **3–4 VMs** | `VC-DC01` (`3–4 GB`), `VC-DC02-CORE` (`1.5 GB`), `VC-PAW01` (`4 GB` running WAC locally on `:6516`), + 1 rotating workload node (`VC-FS01` or `VC-WEB01`). |
| **🏙️ Syndicate Standard** | **32 GB** | `110 GB` | **6–8 VMs** | Adds dedicated `VC-WAC01`, `VC-FS01`, `VC-CA01`, and `KEYS-RODC01` simultaneously for live PKI, DFS, and SMB over QUIC exercises. |
| **👑 Leonida Kingpin** | **64 GB** *(or Azure `Standard_D8s_v5`)* | `200 GB` | **10–12 VMs** | Adds Port Gellhorn 2-node Storage Spaces Direct cluster (`PG-HV01`, `PG-HV02`) and Grassrivers AD-less Workgroup cluster (`GR-EDGE01/02`). |

> 💡 **Using VMware Workstation, Proxmox VE, or Azure Nested Virtualization?**
> - **VMware Workstation Pro**: Create a Custom Host-Only + NAT network mapped to `10.60.10.0/24` (disable VMware's built-in DHCP on that vmnet!), select **UEFI + Secure Boot**, add an encrypted **Trusted Platform Module (vTPM)**, and use **Linked Clones** in place of Hyper-V Differencing VHDXs.
> - **Proxmox VE 8.x**: Set CPU type to `host`, BIOS to `OVMF (UEFI)`, Machine to `q35`, add an `EFI Disk` + `TPM State (v2.0)` disk, attach NICs to an isolated Linux Bridge (`vmbr60` routed via `iptables`/`nftables` MASQUERADE at `10.60.10.1/24`), and convert your Sysprepped VM into a **Proxmox Template** for Linked Clones.
> - **Azure Nested Hyper-V**: Provision a single `Standard_D8s_v5` (32 GB RAM) or `Standard_D16s_v5` (64 GB RAM) Windows Server 2025 VM with **Trusted Launch** disabled (Standard security type exposes Intel VT-x / AMD-V cleanly to nested Hyper-V), install the Hyper-V role inside it, and shut it down nightly to spend pennies per lab session!

### Hands-On: Enable Hyper-V & Configure Default Lab Paths

Configure your Windows 11 Pro/Enterprise or Windows Server 2025 host so virtual machines and VHDX disks land on a fast NVMe folder (`D:\LeonidaLab` or `C:\LeonidaLab`).

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. **Enable Hyper-V**:
   - **On Windows 11 Pro / Enterprise**: Press `Win + R`, type `optionalfeatures.exe`, and press **Enter**. Check **Hyper-V** (ensure both *Hyper-V Management Tools* and *Hyper-V Platform* are ticked), click **OK**, and reboot when prompted.
   - **On Windows Server 2025 Host**: Open **Server Manager** → **Manage** → **Add Roles and Features** → select **Role-based or feature-based installation** → select your local host → check **Hyper-V** → click **Add Features** → **Next** through to **Install**, then reboot.
2. **Set Default VM & Disk Storage Folders**:
   - Press `Win`, open **Hyper-V Manager** (`virtmgmt.msc`).
   - In the right-hand **Actions** pane, click **Hyper-V Settings...**
   - Select **Virtual Hard Disks** and set the folder to `D:\LeonidaLab\VHDs` (or `C:\LeonidaLab\VHDs`).
   - Select **Virtual Machines** and set the folder to `D:\LeonidaLab` (or `C:\LeonidaLab`).
   - Select **Enhanced Session Mode Policy** and verify **Allow enhanced session mode** is checked (enables clipboard copy-paste and dynamic resolution with Desktop Experience guests!). Click **OK**.

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://localhost:6516)</summary>

> 💡 **Prologue Bootstrap Note**: Because `VC-WAC01` is one of the VMs we are about to deploy, you can install **Windows Admin Center v2 in Local Client Mode** (`https://localhost:6516`) directly on your host PC to manage your Hyper-V host from a browser!

1. Open Microsoft Edge to `https://localhost:6516` and select your local host connection.
2. In the left **Tools** menu, click **Roles & features**.
3. Scroll to **Hyper-V**, check it, click **Install** at the top bar, check **Reboot the server automatically if required**, and click **Yes**.
4. Once reconnected, click **Settings** (bottom left gear icon) → **Virtual machines** (under *General* / *Host settings*):
   - Set **Virtual Hard Disks path** to `D:\LeonidaLab\VHDs`.
   - Set **Virtual Machines path** to `D:\LeonidaLab`.
   - Toggle **Enhanced Session Mode** to **Enabled** and click **Save**.

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# 1A. Enable Hyper-V on a Windows 11 Pro/Enterprise Host:
Enable-WindowsOptionalFeature -Online -FeatureName Microsoft-Hyper-V -All -NoRestart

# 1B. (Alternative) Enable Hyper-V on a Windows Server 2025 Bare-Metal or Azure Host:
# Install-WindowsFeature -Name Hyper-V -IncludeManagementTools -Restart

# --- REBOOT HOST AFTER STEP 1, THEN RUN BELOW AS ADMINISTRATOR ---

# 2. Verify Hypervisor is active in CPU firmware (Must return True):
Get-CimInstance -ClassName Win32_ComputerSystem |
    Select-Object Name, HypervisorPresent, TotalPhysicalMemory

# 3. Create clean Leonida Lab directory structure & configure Hyper-V defaults:
$LabRoot = 'D:\LeonidaLab'   # Change to 'C:\LeonidaLab' if single-drive host
New-Item -ItemType Directory -Path "$LabRoot\Base", "$LabRoot\ISOs", "$LabRoot\VHDs" -Force | Out-Null

Set-VMHost -VirtualMachinePath $LabRoot `
           -VirtualHardDiskPath "$LabRoot\VHDs" `
           -EnableEnhancedSessionMode $true

# 4. (Optional) If exposing Nested Hyper-V inside a guest VM later (Mission 05 / 11):
# Set-VMProcessor -VMName 'PG-HV01' -ExposeVirtualizationExtensions $true
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐)

> **🚨 Dispatch Alert:** *"Hyper-V Platform is grayed out in `optionalfeatures.exe`, or VMs refuse to start with `'Virtual machine could not be started because the hypervisor is not running'`!"*
>
> - ** Culprit & Event IDs**:
>   - **System Log → `Hyper-V-Hypervisor` Event ID `41` / `42`**: Hardware virtualization (**Intel VT-x** / **AMD-V** / **SVM Mode**) or **SLAT (Second Level Address Translation)** is disabled in motherboard UEFI/BIOS.
>   - **Hyper-V-VMMS Operational Log → Event ID `14098`**: The Windows Boot Configuration Data (`BCD`) has `hypervisorlaunchtype` set to `Off` (often caused by third-party Android emulators or older VirtualBox installs).
> - **🖥️ Mode A (Desktop GUI Fix)**: Press `Win + R` → `msinfo32.exe`. Scroll to the bottom of *System Summary*. If *Hyper-V - Virtualization Enabled in Firmware* says **No**, reboot into BIOS/UEFI (`F2`/`Del`) and enable **SVM Mode** (AMD) or **Intel Virtualization Technology (VT-x) + VT-d**.
> - **🌐 Mode B (WAC Web Fix)**: Open WAC → **Events** → select **System** or **Microsoft-Windows-Hyper-V-VMMS/Admin** → filter for Event ID `41` or `14098` to confirm whether firmware or BCD is blocking launch.
> - **⚡ Mode C (PowerShell / CLI Fix)**:
>   ```powershell
>   # Force the Windows boot loader to start the Hyper-V hypervisor on every boot:
>   bcdedit /set hypervisorlaunchtype auto
>   Restart-Computer
>   ```

---

## 🌐 Sub-Module 00.2: Official Evaluation ISOs & `Leonida-Internal-vSwitch` NAT (`10.60.10.1/24`)

Why don't we connect our lab VMs directly to an **External** Hyper-V Virtual Switch bridged to your home or office Wi-Fi?
1. In **Mission 03**, we authorize an enterprise **DHCP Server** (`10.60.10.100–200`). Bridging an unauthorized DHCP server onto your home router or university/corporate LAN will hijack IP leases for your family's phones or trigger an immediate corporate SOC port-shutdown!
2. Wi-Fi adapters bridged to Hyper-V External switches frequently drop Layer-2 MAC spoofing frames.

By creating an **Internal Virtual Switch (`Leonida-Internal-vSwitch`)** backed by Windows native **WinNAT (`Leonida-NAT`)**, your host acts as the router at `10.60.10.1/24`. Every Leonida subnet (`10.60.10.0/24` through `10.60.40.0/24`) stays 100% isolated from your home LAN while enjoying full outbound HTTPS access for Windows Update, `winget`, and Azure Arc!

### Step 1: Download & Verify Official 180-Day Evaluation ISOs

Download these two free, official Microsoft Evaluation ISOs into `D:\LeonidaLab\ISOs\`:
- **Windows Server 2025 Evaluation (64-bit English ISO — Build 26100)**: [Microsoft Evaluation Center — Windows Server 2025](https://www.microsoft.com/en-us/evalcenter/evaluate-windows-server-2025) *(Contains both Standard and Datacenter, in both Server Core and Desktop Experience!)*
- **Windows 11 Enterprise Evaluation (24H2 64-bit ISO)**: [Microsoft Evaluation Center — Windows 11 Enterprise](https://www.microsoft.com/en-us/evalcenter/evaluate-windows-11-enterprise) *(Powers our Privileged Admin Workstation `VC-PAW01`)*

> 💡 **180-Day Evaluation Timer Tip**: Windows Server 2025 Evaluation runs unrestricted for **180 days** and allows up to **6 legal `slmgr.vbs /rearm` resets** — giving you nearly **3 years** of lab runtime!

### Hands-On: Build `Leonida-Internal-vSwitch` & `Leonida-NAT` (`10.60.10.1/24`)

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. Open **Hyper-V Manager** (`virtmgmt.msc`) on your host machine.
2. In the right **Actions** pane, click **Virtual Switch Manager...**
3. Select **New virtual network switch** → choose **Internal** → click **Create Virtual Switch**.
4. Set **Name** to `Leonida-Internal-vSwitch`, set **Notes** to `Leonida Syndicate 10.60.10.0/24 Lab LAN`, and click **OK**.
5. Assign the Host Gateway IP (`10.60.10.1/24`):
   - Press `Win + R`, type `ncpa.cpl`, and press **Enter**.
   - Right-click **`vEthernet (Leonida-Internal-vSwitch)`** → **Properties**.
   - Double-click **Internet Protocol Version 4 (TCP/IPv4)** → select **Use the following IP address**:
     - **IP address**: `10.60.10.1`
     - **Subnet mask**: `255.255.255.0`
     - **Default gateway**: *(Leave completely blank! Your host already has a real internet gateway on its physical NIC!)*
   - Click **OK** → **OK**.
6. *(GUI Limitation Note)*: Windows does not expose `WinNAT` tables in `ncpa.cpl`. Open an elevated PowerShell prompt once and run `New-NetNat -Name 'Leonida-NAT' -InternalIPInterfaceAddressPrefix '10.60.0.0/16'` to enable outbound internet NAT for your Internal switch.

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://localhost:6516)</summary>

1. In Windows Admin Center connected to your Hyper-V host, select **Virtual switches** in the left Tools pane.
2. Click **+ New**:
   - **Name**: `Leonida-Internal-vSwitch`
   - **Switch type**: Select **Internal**
   - Click **Save**.
3. In the left Tools pane, click **Networks** → select **`vEthernet (Leonida-Internal-vSwitch)`** → click **Settings** at the top bar:
   - Choose **IPv4** → **Use static IP address**.
   - **IP address**: `10.60.10.1` | **Subnet mask**: `255.255.255.0` | **Default gateway**: *(blank)*.
   - Click **Save**.
4. In the left Tools pane, open **PowerShell** (WAC's built-in browser terminal) and run:
   ```powershell
   New-NetNat -Name 'Leonida-NAT' -InternalIPInterfaceAddressPrefix '10.60.0.0/16'
   ```

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# 1. Verify SHA-256 checksum of your downloaded Windows Server 2025 ISO:
Get-ChildItem -Path 'D:\LeonidaLab\ISOs\*.iso' | Get-FileHash -Algorithm SHA256

# 2. Create the isolated Internal Hyper-V Switch:
$SwitchName = 'Leonida-Internal-vSwitch'
New-VMSwitch -Name $SwitchName -SwitchType Internal

# 3. Bind Host Gateway IP 10.60.10.1/24 to the host virtual adapter (NO DefaultGateway!):
$Adapter = Get-NetAdapter -Name "vEthernet ($SwitchName)"
New-NetIPAddress -InterfaceIndex $Adapter.ifIndex `
                 -IPAddress '10.60.10.1' `
                 -PrefixLength 24

# Set interface category to Private so Windows Firewall treats lab traffic cleanly:
Set-NetConnectionProfile -InterfaceIndex $Adapter.ifIndex -NetworkCategory Private

# 4. Create WinNAT supernet rule covering all 4 Leonida sites (10.60.0.0/16):
New-NetNat -Name 'Leonida-NAT' -InternalIPInterfaceAddressPrefix '10.60.0.0/16'

# 5. Verify Switch, Gateway IP, and NAT object:
Get-VMSwitch -Name $SwitchName
Get-NetNat -Name 'Leonida-NAT'
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐)

> **🚨 Dispatch Alert:** *"`New-NetNat` fails with `'Element not found'` / `'Multiple NAT instances are not supported'`, OR lab VMs can ping `10.60.10.1` but cannot reach `8.8.8.8`!"*
>
> - **Culprit & Event IDs**:
>   - Windows Client/Server `WinNAT` supports **one** `NetNat` instance at a time (Docker Desktop, WSL2 custom NAT, or Internet Connection Sharing `SharedAccess` may already own a `NetNat` table).
>   - Alternatively, you accidentally typed a **Default Gateway** onto the host's `vEthernet (Leonida-Internal-vSwitch)` adapter in `ncpa.cpl`, breaking the host's `0.0.0.0/0` routing table (**System Log → `Tcpip` Event ID `4227`** or **`Hyper-V-VmSwitch` Event ID `106`**).
> - **🖥️ Mode A (Desktop GUI Fix)**: Open `ncpa.cpl` → right-click `vEthernet (Leonida-Internal-vSwitch)` → **Properties** → **TCP/IPv4** → ensure **Default gateway** is completely **empty** on the host! Also open `services.msc` and ensure **Internet Connection Sharing (ICS)** is stopped if using `WinNAT`.
> - **🌐 Mode B (WAC Web Fix)**: Open WAC → **Networks** → `vEthernet (Leonida-Internal-vSwitch)` → **Settings** → clear the Default Gateway field; then check **Firewall** → **Incoming Rules** to confirm ICMPv4 Echo Request is allowed on the Private profile.
> - **⚡ Mode C (PowerShell / CLI Fix)**:
>   ```powershell
>   # Inspect existing WinNAT tables & verify IP Forwarding is Enabled on the vSwitch NIC:
>   Get-NetNat
>   Get-NetIPInterface -InterfaceAlias 'vEthernet (Leonida-Internal-vSwitch)' -AddressFamily IPv4 |
>       Set-NetIPInterface -Forwarding Enabled
>   ```

---

## 💿 Sub-Module 00.3: Forging the Sysprep Golden Parent VHDX

> ⚠️ **Critical Active Directory Rule — Never Clone Without Sysprep!**
> Every Windows installation generates a unique cryptographic **Machine Security Identifier (Machine SID)**, WSUS `SusClientId`, KMS Client ID, and local certificate keys. If you copy a `.vhdx` file without generalizing it via **`sysprep.exe /generalize`**, Active Directory replication, Windows LAPS encryption, Kerberos SPNs, and Certificate Services (`VC-CA01`) will suffer catastrophic identity collisions!

In this sub-module, you build two clean, patched, generalized **Golden Parent Disks** inside `D:\LeonidaLab\Base\`:
1. **`WS2025-Desktop-Golden.vhdx`** — Windows Server 2025 Datacenter Evaluation *(Desktop Experience)*
2. **`WS2025-Core-Golden.vhdx`** — Windows Server 2025 Datacenter Evaluation *(Server Core — headless CLI)*

### Hands-On: Install, Generalize (`Sysprep`), Compact & Write-Lock Your Golden VHDXs

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. **Create Temporary Reference VM (`TMPL-WS2025-GUI`)**:
   - In **Hyper-V Manager**, click **New** → **Virtual Machine...** → **Next**.
   - **Name**: `TMPL-WS2025-GUI` → **Generation**: select **Generation 2** → **Startup Memory**: `4096 MB` (check *Use Dynamic Memory*) → **Networking**: `Leonida-Internal-vSwitch`.
   - **Connect Virtual Hard Disk**: Create a dynamically expanding disk named `WS2025-Desktop-Golden.vhdx` in `D:\LeonidaLab\Base\` with size `80 GB`.
   - **Installation Options**: Select **Install an operating system from a bootable image file** and browse to your Windows Server 2025 Eval `.iso` → **Finish**.
2. **Install Windows Server 2025 Datacenter (Desktop Experience)**:
   - Right-click `TMPL-WS2025-GUI` → **Connect...** → **Start** and immediately press any key to boot from DVD.
   - When asked to select the operating system, choose **`Windows Server 2025 Datacenter Evaluation (Desktop Experience)`**! *(Warning: The first option without "(Desktop Experience)" is headless Server Core!)*
   - Select the `80 GB` disk, complete setup, set a temporary Administrator password, and optionally install the latest Windows Cumulative Update.
3. **Run Sysprep Generalization**:
   - Inside `TMPL-WS2025-GUI`, press `Win + R`, type `C:\Windows\System32\Sysprep\sysprep.exe`, and press **Enter**.
   - **System Cleanup Action**: `Enter System Out-of-Box Experience (OOBE)`
   - **Check** ✅ **`Generalize`** *(Do NOT forget this checkbox!)*
   - **Shutdown Options**: `Shutdown` *(Never select Reboot — booting a Golden image even once un-generalizes it!)*
   - Click **OK** and wait for the VM state in Hyper-V Manager to show **Off**.
4. **Delete Wrapper VM & Set Parent VHDX Read-Only**:
   - In Hyper-V Manager, right-click `TMPL-WS2025-GUI` → **Delete...** *(This deletes only the `.vmcx` XML wrapper, NOT the `.vhdx` disk!)*.
   - In File Explorer, browse to `D:\LeonidaLab\Base\WS2025-Desktop-Golden.vhdx` → right-click → **Properties** → check ✅ **Read-only** → **OK**.
5. Repeat once more selecting **`Windows Server 2025 Datacenter Evaluation`** *(no Desktop Experience)* saved as `D:\LeonidaLab\Base\WS2025-Core-Golden.vhdx` (inside Server Core, run `C:\Windows\System32\Sysprep\sysprep.exe /generalize /oobe /shutdown /mode:vm`).

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://localhost:6516)</summary>

1. In Windows Admin Center, navigate to **Virtual machines** → **Inventory** → click **+ Add** → **New**:
   - **Name**: `TMPL-WS2025-GUI` | **Generation**: `Generation 2 ( Recommended )`
   - **Path**: `D:\LeonidaLab` | **Virtual processors**: `2` | **Memory**: `4 GB` (Dynamic Memory enabled)
   - **Network**: `Leonida-Internal-vSwitch`
   - **Storage**: Create a new virtual hard disk (`80 GB`) and check **Install an operating system from an image file (.iso)** pointing to `D:\LeonidaLab\ISOs\SERVER_EVAL_x64FRE_en-us.iso`.
   - Click **Create**.
2. Select `TMPL-WS2025-GUI` → click **Start**, then click **Connect** → **Connect** (or **Download RDP / VMConnect**) to complete OS installation and execute `sysprep.exe /generalize /oobe /shutdown /mode:vm` inside the guest.
3. Once `TMPL-WS2025-GUI` powers **Off**, select it in WAC **Virtual machines** → **More** → **Delete** (ensure **Delete associated virtual hard disks** is **UNCHECKED**!).
4. Open WAC **PowerShell** blade to compact and mark `WS2025-Desktop-Golden.vhdx` and `WS2025-Core-Golden.vhdx` as Read-Only (`Set-ItemProperty -Name IsReadOnly -Value $true`).

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# 1. Create the temporary Gen 2 Reference VM pointing to your WS 2025 Evaluation ISO:
$IsoPath    = 'D:\LeonidaLab\ISOs\SERVER_EVAL_x64FRE_en-us.iso'
$GoldenGui  = 'D:\LeonidaLab\Base\WS2025-Desktop-Golden.vhdx'

New-VHD -Path $GoldenGui -SizeBytes 80GB -Dynamic
New-VM -Name 'TMPL-WS2025-GUI' -Generation 2 -MemoryStartupBytes 4GB `
       -VHDPath $GoldenGui -SwitchName 'Leonida-Internal-vSwitch'
Add-VMDvdDrive -VMName 'TMPL-WS2025-GUI' -Path $IsoPath
Set-VMFirmware -VMName 'TMPL-WS2025-GUI' `
    -FirstBootDevice (Get-VMDvdDrive -VMName 'TMPL-WS2025-GUI')
Start-VM -Name 'TMPL-WS2025-GUI'
vmconnect.exe localhost 'TMPL-WS2025-GUI'

# --- INSIDE THE GUEST VM (Desktop Experience OR Server Core) AFTER OS INSTALL: ---
# Note: /mode:vm skips unnecessary hardware driver rescan on Hyper-V guests, cutting boot time by 50%!
# C:\Windows\System32\Sysprep\sysprep.exe /generalize /oobe /shutdown /mode:vm

# --- BACK ON THE HYPER-V HOST ONCE 'TMPL-WS2025-GUI' STATE IS 'Off': ---
# 2. Remove the temporary VM wrapper (keeps the .vhdx intact), compact zeroed blocks, and write-lock:
Remove-VM -Name 'TMPL-WS2025-GUI' -Force
Optimize-VHD -Path $GoldenGui -Mode Full
Set-ItemProperty -Path $GoldenGui -Name IsReadOnly -Value $true

Get-Item -Path 'D:\LeonidaLab\Base\*.vhdx' |
    Select-Object Name, @{N='SizeGB';E={[math]::Round($_.Length/1GB,2)}}, Attributes
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐⭐)

> **🚨 Dispatch Alert:** *"Sysprep aborts with a fatal popup: `'Sysprep was not able to validate your Windows installation. Review the log file at %WINDIR%\System32\Sysprep\Panther\setupact.log'`!"*
>
> - **Culprit & Event IDs**:
>   - **Error `0x80073cf2` in `setuperr.log` (Application Log Event ID `1001`)**: A per-user Microsoft Store / UWP AppX package was updated for the current Administrator profile via Windows Update, but not provisioned for all users—blocking Sysprep generalization.
>   - **BitLocker Error in `setuperr.log`**: Drive `C:` had BitLocker auto-encryption triggered before generalization.
> - **🖥️ Mode A (Desktop GUI Fix)**: Open Notepad as Administrator inside the guest and open `C:\Windows\System32\Sysprep\Panther\setuperr.log` to read the exact offending package full name (e.g., `Microsoft.WidgetsPlatformRuntime...`). Also open Control Panel → **BitLocker Drive Encryption** and verify `C:` is **Off** on the Golden Image.
> - **🌐 Mode B (WAC Web Fix)**: Connect via WAC → **Files** blade → navigate to `C:\Windows\System32\Sysprep\Panther\setuperr.log` → click **Download** to inspect the last error line in your browser.
> - **⚡ Mode C (PowerShell / CLI Fix)**:
>   ```powershell
>   # Run INSIDE the Reference VM before re-running sysprep.exe:
>   # 1. Suspend/decrypt BitLocker if active:
>   manage-bde -off C:
>
>   # 2. Find the exact blocking AppX package in setuperr.log and remove it cleanly:
>   Get-Content C:\Windows\System32\Sysprep\Panther\setuperr.log -Tail 15
>   # Example removal if a specific user-updated AppX package is listed:
>   # Get-AppxPackage -Name '<OffendingPackageName>' | Remove-AppxPackage -AllUsers
>   ```

---

## ⚡ Sub-Module 00.4: Deploying the Base Fleet with Differencing Disks & vTPM 2.0

Now comes the payoff that **Jason Duval** loves: **Differencing VHDXs** + **Turnkey Automation**.
- Each VM (`VC-DC01`, `VC-DC02-CORE`, `VC-WAC01`, `VC-FS01`, `VC-WEB01`) gets its own tiny child `.vhdx` pointing back to your Read-Only Golden Parent. Ten Windows Server 2025 VMs consume less than **35 GB total disk space** instead of 250 GB!
- To satisfy **Raul Bautista's** cryptographic mandate (and Windows 11 `VC-PAW01` + Mission 12 **Secured-Core Server**), every Generation 2 VM is provisioned with **UEFI Secure Boot (`MicrosoftWindows`)**, a local **Key Protector**, and **Virtual TPM 2.0 (`Enable-VMTPM`)**.

You can build a Differencing VM manually in GUI/WAC to understand the mechanics, or execute our ready-made repository script **[`Deploy-LeonidaBaseVMs.ps1`](../scripts/00-lab-builder/Deploy-LeonidaBaseVMs.ps1)** to deploy the entire base fleet + baseline `00-Clean-PostSysprep` snapshots in 15 seconds!

### Hands-On: Provision Gen 2 Differencing VMs with Secure Boot & vTPM 2.0

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

![Desktop GUI](../images/screenshots/ch00/desktop.svg)

1. **Create the Differencing Child VHDX**:
   - In **Hyper-V Manager**, click **New** → **Hard Disk...** → **Next**.
   - **Disk Format**: `VHDX` → **Disk Type**: select **Differencing** → **Next**.
   - **Specify Name and Location**: Name `VC-DC01-OS.vhdx`, Location `D:\LeonidaLab\VC-DC01\` → **Next**.
   - **Configure Disk**: Browse to your Read-Only parent `D:\LeonidaLab\Base\WS2025-Desktop-Golden.vhdx` → **Finish**.
2. **Create the Generation 2 VM (`VC-DC01`)**:
   - Click **New** → **Virtual Machine...** → Name: `VC-DC01`, Location: `D:\LeonidaLab` → select **Generation 2**.
   - **Startup Memory**: `4096 MB` (check **Use Dynamic Memory**).
   - **Configure Networking**: Select `Leonida-Internal-vSwitch`.
   - **Connect Virtual Hard Disk**: Select **Use an existing virtual hard disk** and choose `D:\LeonidaLab\VC-DC01\VC-DC01-OS.vhdx` → **Finish**.
3. **Enable Secure Boot, 2 vCPUs & Virtual TPM 2.0**:
   - Right-click `VC-DC01` → **Settings...**
   - Click **Security**: Ensure **Enable Secure Boot** is checked (`Microsoft Windows` template), and check ✅ **Enable Trusted Platform Module**.
   - Click **Processor**: Set **Number of virtual processors** to `2`.
   - Click **Memory**: Set **Minimum RAM** to `2048 MB` and **Maximum RAM** to `4096 MB` → **OK**.
4. **Create Baseline Checkpoint**:
   - Right-click `VC-DC01` → **Checkpoint** → rename the checkpoint to `00-Clean-PostSysprep`.

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://localhost:6516)</summary>

![WAC Web](../images/screenshots/ch00/wac.svg)

1. First create the differencing child disk via WAC's **PowerShell** tool (`New-VHD -Path 'D:\LeonidaLab\VC-DC01\VC-DC01-OS.vhdx' -ParentPath 'D:\LeonidaLab\Base\WS2025-Desktop-Golden.vhdx' -Differencing`), as WAC's *New VM* UI defaults to standalone dynamic disks unless attaching an existing VHDX.
2. Navigate to **Virtual machines** → **Inventory** → **+ Add** → **New**:
   - **Name**: `VC-DC01` | **Generation**: `Generation 2` | **Virtual processors**: `2`
   - **Memory**: Startup `4 GB`, Dynamic Memory `Enabled` (`2 GB` Min / `4 GB` Max)
   - **Network**: `Leonida-Internal-vSwitch`
   - **Storage**: Click **Use an existing virtual hard disk** → browse to `D:\LeonidaLab\VC-DC01\VC-DC01-OS.vhdx` → click **Create**.
3. Select `VC-DC01` in the VM list → click **Settings** → **Security**:
   - Verify **Enable Secure Boot** is checked (`Microsoft Windows`).
   - Under **Encryption Support**, check ✅ **Enable Trusted Platform Module** → click **Save**.
4. Select `VC-DC01` → **Settings** / **Checkpoints** → click **+ Create checkpoint** named `00-Clean-PostSysprep`.

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

![PowerShell CLI](../images/screenshots/ch00/cli.svg)

```powershell
# OPTION A — 1-Click Fleet Deployment using our Repository Automation Script:
# Choose -Profile 'Starter' (4 VMs for 16GB RAM) or -Profile 'Standard' (7 VMs for 32GB RAM)
.\scripts\00-lab-builder\Deploy-LeonidaBaseVMs.ps1 `
    -LabRoot 'D:\LeonidaLab' `
    -GoldenDesktopVhdx 'D:\LeonidaLab\Base\WS2025-Desktop-Golden.vhdx' `
    -GoldenCoreVhdx 'D:\LeonidaLab\Base\WS2025-Core-Golden.vhdx' `
    -Profile Starter

# OPTION B — Provisioning a Single Differencing Gen 2 VM Manually (e.g., VC-PAW01 Win 11):
$VmName  = 'VC-PAW01'
$DiffVhd = "D:\LeonidaLab\$VmName\$VmName-OS.vhdx"
New-Item -ItemType Directory -Path "D:\LeonidaLab\$VmName" -Force | Out-Null

New-VHD -Path $DiffVhd -ParentPath 'D:\LeonidaLab\Base\Win11-24H2-Golden.vhdx' -Differencing
New-VM -Name $VmName -Generation 2 -MemoryStartupBytes 4GB `
       -VHDPath $DiffVhd -Path 'D:\LeonidaLab' -SwitchName 'Leonida-Internal-vSwitch'

Set-VMProcessor -VMName $VmName -Count 2
Set-VMFirmware -VMName $VmName -EnableSecureBoot On
Set-VMKeyProtector -VMName $VmName -NewLocalKeyProtector
Enable-VMTPM -VMName $VmName
Checkpoint-VM -Name $VmName -SnapshotName '00-Clean-PostSysprep'

# Verify all deployed Leonida VMs, vTPM status, and Differencing Disk footprints:
Get-VM | Select-Object Name, Generation, State,
    @{N='vTPM';E={(Get-VMSecurity $_.Name).TpmEnabled}},
    @{N='Switch';E={$_.NetworkAdapters[0].SwitchName}} | Format-Table -AutoSize
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐⭐)

> **🚨 Dispatch Alert:** *"Child VM fails to power on with `'The chain of virtual hard disks is broken. The system cannot locate the parent virtual hard disk'` (`0xC03A000D`), OR vTPM throws `'The key protector could not be unwrapped'`!"*
>
> - **Culprit & Event IDs**:
>   - **`Hyper-V-VMMS` Event ID `12290` / `15180`**: Someone moved the Golden Parent `.vhdx` to another folder, or removed Read-Only and booted the parent disk directly (changing its internal modification timestamp GUID and invalidating every child differencing disk!).
>   - **`Hyper-V-VMMS` Event ID `15350` / `HostGuardianService-Client` Event ID `29258`**: The VM was exported/imported to another PC without exporting the local HGS vTPM Guardian certificate (`Cert:\LocalMachine\Shielded VM Local Certificates`).
> - **🖥️ Mode A (Desktop GUI Fix)**: In **Hyper-V Manager**, click **Inspect Disk...** → select `VC-DC01-OS.vhdx` → click **Reconnect** → browse to the relocated parent `WS2025-Desktop-Golden.vhdx` → check *Ignore ID mismatch* if only timestamps drifted slightly → **Finish**.
> - **🌐 Mode B (WAC Web Fix)**: Open WAC → **Events** → `Microsoft-Windows-Hyper-V-VMMS/Admin` to pinpoint which child `.vhdx` lost its parent path, then run `Set-VHD` in WAC's **PowerShell** blade.
> - **⚡ Mode C (PowerShell / CLI Fix)**:
>   ```powershell
>   # 1. Re-link a moved Golden Parent VHDX to a Differencing Child Disk:
>   Set-VHD -Path 'D:\LeonidaLab\VC-DC01\VC-DC01-OS.vhdx' `
>           -ParentPath 'D:\LeonidaLab\Base\WS2025-Desktop-Golden.vhdx' -IgnoreIdMismatch
>
>   # 2. Reset a local vTPM Key Protector on an unencrypted lab VM moved to a new host:
>   Set-VMKeyProtector -VMName 'VC-DC01' -NewLocalKeyProtector
>   Enable-VMTPM -VMName 'VC-DC01'
>   ```

---

## ✅ Mission 00 Readiness Checklist

Before advancing to **Mission 01**, confirm your Vice City staging range passes every check below:

- [x] **Hyper-V (or VMware / Proxmox / Azure Nested Host)** is active with hardware SLAT + hypervisor running.
- [x] **`Leonida-Internal-vSwitch`** is bound to host IP `10.60.10.1/24` (blank Default Gateway on host) with **`Leonida-NAT`** routing `10.60.0.0/16`.
- [x] **`WS2025-Desktop-Golden.vhdx`** and **`WS2025-Core-Golden.vhdx`** are generalized with `sysprep.exe /generalize /oobe /shutdown /mode:vm` and locked **Read-Only**.
- [x] **`VC-DC01`** (Desktop Experience) and **`VC-DC02-CORE`** (Server Core) exist as **Generation 2** VMs with **Secure Boot**, **vTPM 2.0**, and a baseline **`00-Clean-PostSysprep`** checkpoint.

---

[![Vice City HQ](../images/buttons/nav-hq.svg)](../README.md)&ensp;[![Next Mission](../images/buttons/nav-next.svg)](../01-getting-started-ws2025/README.md)
